"""Narration with the macOS voice, and the time at which each word is spoken."""
import re, subprocess, wave
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
from itertools import accumulate
from pathlib import Path

from draw import CACHE, FFMPEG

SR, GAP = 44100, 0.35  # sample rate; pause after each sentence, in seconds
MODEL = CACHE / "whisper-cpp/ggml-large-v3-turbo.bin"


def narrate(lesson, tmp):
    """Voice track, sentence start times, one (start, word) caption list and the length."""
    def speak(job):
        i, text = job
        for written, said in getattr(lesson, "SPOKEN", {}).items():
            text = text.replace(written, said)
        path = f"{tmp}/{i}.wav"
        subprocess.run(["say", "-v", lesson.VOICE, "-r", str(lesson.RATE), "-o", path,
                        f"--data-format=LEI16@{SR}", text], check=True)
        with wave.open(path) as w:
            return w.readframes(w.getnframes())

    with ThreadPoolExecutor(4) as pool:
        clips = list(pool.map(speak, enumerate(lesson.SCRIPT)))
    silence = bytes(2 * int(SR * GAP))
    starts, words, t = [], [], 0.0
    for text, pcm in zip(lesson.SCRIPT, clips):
        length = len(pcm) / 2 / SR
        starts.append(t)
        tokens = [w.strip(".,:;?!¿¡").lower() for w in text.split()]
        weights = [len(w) + 2 for w in tokens]  # first estimate: longer words take longer
        words += [(t + length * before / sum(weights), w)
                  for w, before in zip(tokens, accumulate(weights, initial=0))]
        t += length + GAP
    voice = f"{tmp}/voice.wav"
    with wave.open(voice, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(c + silence for c in clips))
    words, matched = align(words, listen(voice, lesson.LANG, tmp))
    return voice, starts, words, t + 1.0, matched


def listen(voice, lang, tmp):
    """[(start_seconds, word)] as the speech model hears the voice track."""
    subprocess.run([FFMPEG, "-v", "error", "-i", voice, "-ar", "16000", f"{tmp}/16k.wav"], check=True)
    subprocess.run(["whisper-cli", "-m", str(MODEL), "-f", f"{tmp}/16k.wav", "-l", lang, "-ml", "1", "-sow",
                    "-osrt", "-of", f"{tmp}/heard"], check=True, capture_output=True)
    heard = []
    for h, m, s, ms, text in re.findall(r"(\d+):(\d\d):(\d\d),(\d{3}) --> .*\n(.*)",
                                        Path(tmp, "heard.srt").read_text(encoding="utf-8")):
        if text.strip():
            heard.append((int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000, text.strip()))
    return heard


def align(words, heard):
    """Give every scripted word the time at which the speech model heard it."""
    norm = lambda w: re.sub(r"[\W_]", "", w.lower())
    matcher = SequenceMatcher(None, [norm(w) for _, w in words], [norm(w) for _, w in heard], autojunk=False)
    known = {a + i: heard[b + i][0] for a, b, size in matcher.get_matching_blocks() for i in range(size)}
    anchors = sorted(known)
    out, last = [], 0.0
    for i, (estimate, word) in enumerate(words):
        if i in known:
            when = known[i]
        else:  # shift the estimate by the error of the nearest heard word
            near = min(anchors, key=lambda j: abs(j - i)) if anchors else None
            when = estimate if near is None else estimate + known[near] - words[near][0]
        last = max(when, last + 0.05)
        out.append((last, word))
    return out, len(known)
