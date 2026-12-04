# RV.AI studio: how every episode is made

This folder makes the RV.AI videos. Scheduled runs follow this file exactly. Episode 1
(`examples/ep001_long.py`, `examples/ep001_short.py`) is the reference for look, pace and quality:
read both before writing a new episode.

## Setup (fresh machine)

```bash
cd studio && ./setup.sh        # pip packages + Kokoro voice model into studio/.cache
```

Fonts: Inter (`/usr/share/fonts/opentype/inter/`) and DejaVu Sans Mono must exist. `ffmpeg` must exist.

## What one episode is

| Piece | Spec |
|---|---|
| Long video | 1920×1080, 30 fps, **4 to 6 minutes** (never under 4:00). One episode = one row of the master plan (topic + track). |
| Short | 1080×1920, 30 fps, **25 to 45 seconds**, cut from the same episode's best idea. |
| Thumbnail | `thumbnail.py`, 1280×720 JPEG. 2-3 short headline lines, a yellow pill, track motif. |
| Notes page | `docs/episodes/ep-NNN.md` (template below). |

## Voice and wording rules

- Voice: Kokoro `am_puck`. Speed 1.05 for long videos, 1.12 for Shorts. Lively, not robotic: short sentences.
- Say the channel as **"R.V. dot A.I."** (the `say` text) and show it as **RV.AI** (the `cap` text).
- Write "A.I." in `say` wherever AI is spoken; numbers and symbols spelled out in `say`
  ("twenty twelve", "five dollar"), written normally in `cap` ("2012", "$5").
- Never mention Tech101, Tech 101, Ravi's Tech Lab or any other channel.
- The episode tag on screen is "RV.AI · Episode N". The title card says "Episode N" under the RV.AI logo.
- No copyrighted characters, logos, lyrics or brand mascots. Product names in plain text are fine.

## Long video structure (follow Episode 1)

1. **Hook** (10-15 s): the surprising claim or question.
2. **Title card**: RV.AI logo, "Episode N", episode title.
3. **5-9 teaching segments**, each with its own animated visual (diagram, worked numbers, plot, code
   being typed, network, chip...). Every segment builds something on screen; no static slides.
   Match the track:
   - **T Theory**: intuition, analogies, one real-world example per idea.
   - **M Maths by hand**: a full worked example with small numbers, every step shown and checked.
   - **S Simulation**: animated plots of the algorithm running (parameters changing, error falling).
   - **N From scratch**: Python/NumPy code typed on screen line by line, with its output.
   - **F Frameworks**: the same task in scikit-learn / PyTorch / Keras, code typed on screen.
   - **H Hardware**: STM32 / ESP32 / Pi drawn with `chip()`; show the C or MicroPython code, memory and
     timing numbers (state clearly when numbers are typical, not measured).
   - **P Project**: end-to-end build, step by step.
4. **Quick quiz** (2-3 questions, pause-and-guess, then reveal) and/or **myth vs reality**.
5. **Recap** of the key picture or formula.
6. **Outro**: "Next up: Episode N+1, <title>" card + subscribe pill.

Captions: bottom subtitles with the current word in yellow (the `overlay()` in the example).
Maths must be correct: check every worked number in Python before it goes in the script.

## Short structure (follow Episode 1 Short)

Hook in the first 2 seconds → 3-5 fast beats with one growing visual → payoff → end card
"Full breakdown in RV.AI, Episode N". Big 3-word captions with the current word in yellow.

## Rendering checklist

1. Write `out/epNNN/long.py` and `out/epNNN/short.py` by copying the example structure.
2. `python long.py stills` and look at a contact sheet of every scene **before** the full render.
   Fix overlaps (text on captions, text off-screen, crowded labels).
3. Full render. Check length with `ffprobe`: long ≥ 240 s, short 25-45 s.
4. Grab 3 frames from the finished long video and 1 from the Short and look at them.
5. Name files: `RV.AI Episode N - <Title>.mp4`, `RV.AI Episode N Short - <Title>.mp4`,
   `RV.AI Episode N thumbnail.jpg`.

## YouTube metadata

- Long title: `RV.AI Episode N: <Topic> (<Track suffix>)` plus a hook if it fits in 100 characters.
- Long description: 2-3 sentence summary, then links:
  notes `https://docr247.github.io/rv-ai/episodes/ep-NNN/`, course `https://docr247.github.io/rv-ai/`,
  the Short; then **Chapters** (`0:00 ...`, one per scene, computed from the scene durations), then hashtags.
- Short title ends with `#Shorts`; description links the notes page and the full course.
- Category `27` (Education), language `en`, not made for kids, tags relevant to the topic + `RV.AI`.

## Notes page template (`docs/episodes/ep-NNN.md`)

```markdown
# Episode N: <Topic> (<Track suffix>)

<span class="rv-chip rv-T">:material-lightbulb-on-outline: Theory</span> · [Module M: Name](../modules/<module-slug>.md) · about X minutes

<!-- VIDEO START -->
<div class="rv-video" markdown>
![RV.AI Episode N thumbnail](../assets/ep-NNN.jpg)
<span class="rv-soon">Video releases today</span>
</div>
<!-- VIDEO END -->

<one-paragraph summary>

## Key ideas
### 1. ...
(equations in \( \) or \[ \]; code in fenced blocks with the language)

## Quick quiz
??? question "1. ..."
    **Answer.** Why.

## Next episode
Up next: **Episode N+1: <title>**.
```

Chip classes and icons per track: T `rv-T :material-lightbulb-on-outline:`, M `rv-M :material-pencil-outline:`,
S `rv-S :material-chart-bell-curve-cumulative:`, N `rv-N :material-language-python:`,
F `rv-F :material-layers-triple-outline:`, H `rv-H :material-chip:`, P `rv-P :material-hammer-wrench:`.
Copy the thumbnail to `docs/assets/ep-NNN.jpg`.

When the video goes public, the block between `<!-- VIDEO START -->` and `<!-- VIDEO END -->` becomes:

```markdown
<!-- VIDEO START -->
<div class="rv-video">
<iframe src="https://www.youtube-nocookie.com/embed/<LONG_ID>" title="RV.AI Episode N" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
</div>

[:fontawesome-brands-youtube: Watch on YouTube](https://www.youtube.com/watch?v=<LONG_ID>) · [:material-cellphone: 60-second Short](https://www.youtube.com/shorts/<SHORT_ID>)
<!-- VIDEO END -->
```

and `data/published.json` gets `"N": "<LONG_ID>"`. Then `python scripts/generate.py && mkdocs build --strict`
must pass before pushing.

## Release ledger (`data/releases.json`)

One entry per episode the daily run has produced. Every video is uploaded **private** and goes public
only at its scheduled release time: slot 1 15:50, slot 2 18:50, slot 3 21:50 Dubai (Ravi, 4 Dec 2026).
The "release due episodes" runs read and update this file.

```json
{
  "2": {
    "title": "History of AI (Theory)",
    "release_at": "2026-12-05T15:50:00+04:00",
    "drive_folder_id": "<Drive folder id of Episode 002>",
    "short_id": "<YouTube id or null>",
    "long_id": "<YouTube id or null>",
    "long_file": "RV.AI Episode 2 - History of AI.mp4",
    "status": "private"
  }
}
```

`status` is `private` (uploaded, waiting for its release time), `public` (released and embedded on the
website), or `waiting_long` (release time passed and the Short is public, but the long video is not yet in
Drive; it goes public at the first release run after Ravi adds it).
