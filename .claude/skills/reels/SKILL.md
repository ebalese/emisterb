---
name: reels
description: Make an animated vertical (9:16) explainer reel about AI or maths - narrated by a computer voice, with 3D diagrams, one-word captions and soft piano. Use when the user asks for a reel, short, TikTok or animated video for the site, or to change one. Not for editing filmed footage.
---

# Reels

Turns a lesson file into a 1080x1920 MP4. No camera and no filmed footage: voice (macOS `say`),
caption timing (whisper), 3D shapes (Blender) and encoding (ffmpeg) all run on this Mac.

| Path | Contents |
|---|---|
| `lessons/neuron.py` | "Your brain does math": a neuron as a linear combination, about 60 s. The model for new ones. |
| `lessons/ansible_claude.py` | Ansible folders compared with `.claude` folders, about 60 s. The model for tree layouts. |
| `scripts/make.py` | builds the reel; title, captions, background, sound |
| `scripts/draw.py` | colours, canvas, floating and camera movement |
| `scripts/scene_blender.py` | turns the recorded shapes into 3D |
| `scripts/voice.py` | narration and word timing |

All commands run from the repository root.

```bash
bash .claude/skills/reels/scripts/setup.sh    # first time only
PY=~/.cache/reels/venv/bin/python
$PY .claude/skills/reels/scripts/make.py neuron --still 1 8 17 32 45
$PY .claude/skills/reels/scripts/make.py neuron
```

Setup installs `ffmpeg-full`, `whisper-cpp` and Blender with Homebrew, Pillow into
`~/.cache/reels/venv`, and downloads the speech model (about 1.6 GB), the font and the music.
Tell the user before running it.

Output goes to `~/Downloads/<lesson>_reel/` (`--out` changes it). A new render never overwrites an
earlier one. Videos and music do not belong in Git.

## A new reel

1. **Script first.** Follow the [content](../content/SKILL.md) skill: plain words, one idea, about
   60 s (about 15 short sentences). Show the user the script and wait for approval.
2. **Lesson file.** Copy `lessons/neuron.py` to `lessons/<name>.py` (a valid Python name, not
   `draw`, `voice` or `make`). It defines:

   | Name | Meaning |
   |---|---|
   | `SCRIPT` | spoken sentences; `TITLES` has one heading for each |
   | `LANG`, `VOICE`, `RATE`, `SPOKEN` | caption language, `say` voice, speed, pronunciation fixes |
   | `draw(c, tl, t, s, show)` | draws the diagram for time `t`, during sentence `s` |
   | `focus(cue)` | which parts are bright and when |
   | `morph_time(tl)` | the main transformation, where the camera sweeps wider |
   | `SWELLS` | circles that beat with the signals, or `()` |
   | `SWAY` | optional: how much the diagram floats, 1 by default; lower it for lists and labels |

3. **Cue by words**, not by seconds: `tl.cue(3, "two")` is when "two" is said in the fourth
   sentence. A word that is not found falls back to the start of the sentence, without a warning.
   After editing `SCRIPT`, check every cue.
4. **Layout.** The diagram sits between y 330 and 1215, where it floats and the camera orbits.
   Title at 230, equations from 1300, caption at 1545.

## Check before handing over

- Make stills at each change of scene and read the image: text legible, inside the frame, nothing
  overlapping.
- The render prints how many caption words were timed from the audio. If it is far below the total,
  check `LANG` and `SPOKEN`.
- You cannot hear the result. Ask the user to check the pronunciation and the music level.
- Label invented examples as examples (the taco stand weights are made up).

## Look

MisterB colours and Space Grotesk, from the [brand](../brand/SKILL.md) skill. The colours are
copied into `scripts/draw.py`: change them when the brand changes. `NODE` and `LINE` are extra
shades for the shapes. The background and lights are in `draw.py` and `scene_blender.py`.
The logo is not designed yet, so reels carry none.
