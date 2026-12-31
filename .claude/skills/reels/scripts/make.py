#!/usr/bin/env python3
"""Make an animated 1080x1920 reel from a lesson file in ../lessons.

make.py LESSON                  write the reel
make.py LESSON --still 1 8 17   test frames at these seconds, on one sheet
"""
import argparse, importlib, json, math, subprocess, sys, tempfile, time
from bisect import bisect_right
from multiprocessing import Pool, cpu_count
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lessons"))
sys.dont_write_bytecode = True

from draw import (CACHE, FFMPEG, FPS, H, TEXT, LINE, SS, W, Canvas, Timeline, background, ease, mix)  # noqa: E402
from voice import SR, narrate  # noqa: E402

BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"
MUSIC = CACHE / "reels/piano.mp3"


def canvas(name, tl, t):
    """Title, the lesson's diagram and the current word."""
    lesson = importlib.import_module(name)
    c = Canvas(t, lesson.morph_time(tl), lesson.SWELLS, getattr(lesson, "SWAY", 1.0))
    s = max(bisect_right(tl.starts, t) - 1, 0)

    def show(start, dur=0.4):
        return ease((t - start) / dur)

    title = lesson.TITLES[s]
    title_in = show(tl.starts[lesson.TITLES.index(title)], 0.3)
    c.text((W / 2, 230 + 18 * (1 - title_in)), title, 76, mix(TEXT, title_in))
    lesson.draw(c, tl, t, s, show)
    i = bisect_right(tl.word_starts, t) - 1
    if i >= 0:
        k = show(tl.word_starts[i], 0.09)
        c.text((W / 2, 1545), tl.words[i][1], 100 + 18 * k, TEXT, bold=0.6)
    return c


def record(job):
    name, tl, n = job
    c = canvas(name, tl, n / FPS)
    return {"cam": c.camera(), "prims": c.prims}


def composite(name, tl, n, layer_dir):
    t = n / FPS
    c = canvas(name, tl, t)
    frame = background().reduce(SS)
    d = ImageDraw.Draw(frame)
    for i in range(46):  # faint drifting particles
        x = (i * 233.7 + 22 * math.sin(t * 0.21 + i)) % W
        y = (i * 397.3 - t * (5 + i % 7)) % H
        r = 2 + i % 4
        d.ellipse((x - r, y - r, x + r, y + r), fill=mix(LINE, 0.07 + 0.02 * (i % 5)))
    with Image.open(f"{layer_dir}/{n:05d}.png") as layer:
        frame.paste(layer, (0, 0), layer)
    glow = c.glow.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)
    frame = ImageChops.screen(frame, glow)
    text = c.im.convert("RGBa").reduce(SS).convert("RGBA")
    frame.paste(text, (0, 0), text)
    return frame


def segment(job):
    name, tl, first, last, layer_dir, path = job
    cmd = [FFMPEG, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
           "-threads", "2", path]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for n in range(first, last):
            proc.stdin.write(composite(name, tl, n, layer_dir).tobytes())
    if proc.returncode:
        raise RuntimeError("ffmpeg failed")
    return path


def blender(scenes, out, first, last, samples=24):
    return subprocess.Popen([BLENDER, "-b", "--python-exit-code", "1", "-P", str(HERE / "scene_blender.py"),
                             "--", scenes, out, str(first), str(last), str(samples)],
                            stdout=subprocess.DEVNULL)


def timeline(lesson, tmp):
    voice, starts, words, length, matched = narrate(lesson, tmp)
    print(f"{matched}/{len(words)} caption words timed from the audio")
    return voice, Timeline(starts, words, length, lesson.focus), length


def stills(name, times, out):
    with tempfile.TemporaryDirectory() as tmp:
        _, tl, length = timeline(importlib.import_module(name), tmp)
        numbers = [min(int(t * FPS), int(length * FPS) - 1) for t in times]
        scenes = [None] * (max(numbers) + 1)
        for n in numbers:
            scenes[n] = record((name, tl, n))
        Path(tmp, "scenes.json").write_text(json.dumps(scenes))
        sheet = Image.new("RGB", (540 * len(numbers), 960))
        for i, n in enumerate(numbers):
            if blender(f"{tmp}/scenes.json", tmp, n, n + 1).wait():
                sys.exit("Blender failed")
            sheet.paste(composite(name, tl, n, tmp).resize((540, 960)), (540 * i, 0))
        sheet.save(out / "stills.jpg", quality=92)
    print(out / "stills.jpg")


def reel(name, out):
    start, version = time.perf_counter(), 1
    target = out / f"{name}_reel.mp4"
    while target.exists():  # never overwrite an earlier version
        version += 1
        target = out / f"{name}_reel_v{version}.mp4"
    with tempfile.TemporaryDirectory() as tmp:
        voice, tl, length = timeline(importlib.import_module(name), tmp)
        frames, workers = int(length * FPS), max(cpu_count() - 2, 1)
        with Pool(workers) as pool:
            scenes = pool.map(record, ((name, tl, n) for n in range(frames)), chunksize=32)
            Path(tmp, "scenes.json").write_text(json.dumps(scenes))
            del scenes
            # two Blender processes keep the GPU busy while the other one builds geometry
            half = frames // 2
            jobs = [blender(f"{tmp}/scenes.json", tmp, a, b) for a, b in ((0, half), (half, frames))]
            if any([job.wait() for job in jobs]):
                sys.exit("Blender failed")
            step = -(-frames // workers)
            parts = pool.map(segment, [(name, tl, a, min(a + step, frames), tmp, f"{tmp}/seg{i}.mp4")
                                       for i, a in enumerate(range(0, frames, step))])
        Path(tmp, "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
        subprocess.run([FFMPEG, "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt",
                        "-i", voice, "-stream_loop", "-1", "-i", str(MUSIC), "-filter_complex",
                        f"[1:a]apad[v];[2:a]volume=0.12,afade=t=out:st={length - 2:.2f}:d=2[m];"
                        "[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-16:TP=-1.5[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-ar", str(SR), "-b:a", "192k",
                        "-t", f"{length:.3f}", "-movflags", "+faststart", str(target)], check=True)
    print(f"{target}  {length:.1f} s, made in {time.perf_counter() - start:.0f} s")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("lesson", help="name of a file in ../lessons, without .py")
    parser.add_argument("--still", type=float, nargs="+", metavar="SECONDS")
    parser.add_argument("--out", type=Path, help="output folder (default ~/Downloads/<lesson>_reel)")
    args = parser.parse_args()
    out = (args.out or Path.home() / "Downloads" / f"{args.lesson}_reel").expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    if args.still:
        stills(args.lesson, args.still, out)
    else:
        reel(args.lesson, out)


if __name__ == "__main__":
    main()
