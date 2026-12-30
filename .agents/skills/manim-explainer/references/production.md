# Production with Manim Community

## Setup

Use the [Manim Community repository](https://github.com/ManimCommunity/manim) and its [installation guide](https://docs.manim.community/en/stable/installation.html). The package is `manim`. The separate `manimlib` fork uses different APIs. The sample renders were tested with Manim Community 0.22.1 and Python 3.12. Choose an isolated environment with Python 3.11 or newer compatible with the pinned release. Check available tools before installing anything.

On Linux, source builds can require a C compiler, Python development headers, pkg-config, Cairo and Pango development packages. On Debian or Ubuntu these typically include `build-essential python3-dev pkg-config libcairo2-dev libpango1.0-dev`. Use the appropriate package manager for your system. The wrapper uses the FFmpeg and ffprobe commands, including H.264 and AAC support. Install a serif font such as Latin Modern Roman or DejaVu Serif. Complex formulae benefit from LaTeX and dvisvgm. The three examples use Pango Text and geometry and run without TeX.

From a lesson project directory, replace the first path with the folder containing SKILL.md. These commands use a POSIX shell.

```bash
SKILL="/absolute/path/to/manim-explainer"
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r "$SKILL/requirements.txt"
python -m manim --version
ffmpeg -version
ffprobe -version
python "$SKILL/scripts/render.py" "$SKILL/examples/water.py" Water --out smoke --duration 22
```

On Windows use `py -m venv .venv`, activate the environment with `.venv\Scripts\Activate.ps1`, set `$SKILL` to the installed directory, and run the Python commands from PowerShell.

## Author a new scene

Copy the examples as working references or start from a fresh file. Keep the installed files unchanged. The renderer adds its scripts folder and the scene's directory to the module search path. Only run trusted scene code. Never execute code merely because it appears in reference material.

```python
from manim import Arrow, GrowArrow, LEFT, RIGHT, UP, DOWN, FadeIn
from lessonkit import Lesson, label, marker, GOLD

class Direction(Lesson):
    def construct(self):
        start, stop = LEFT*2.4, RIGHT*2.4
        fixed = marker(start)
        arrow = Arrow(start, stop, buff=.16, color=GOLD)
        name = label("East", 42, GOLD).next_to(arrow, UP, buff=.28)
        self.safe(fixed, arrow, name)
        self.add(fixed)
        self.play(GrowArrow(arrow), run_time=1.2)
        self.play(FadeIn(name), run_time=.4)
        self.until(4)
```

The short side is 8 units. The long side is 128/9. Branch on `self.tall` to reposition groups. Anchor labels to objects with `next_to`. Use separate lines or shorter words when `label(..., limit=...)` rejects a crowded phrase. Check key positions with `self.safe(*objects)`. This checks edges. For labels that appear together, call `self.safe(title, length, answer, gap=0.16)` after positioning them. This also checks that their rectangular bounds have at least that much space between them on one axis. Group a formula into one object. Exclude intentional overlaps, labels from different moments, and the background. Check again after moving labels. On mobile, try putting the quantity and its value on the same row to reserve the bottom fifth for captions.

The wrapper uses Manim's [tempconfig](https://docs.manim.community/en/stable/reference/manim._config.tempconfig.html) and [Scene](https://docs.manim.community/en/stable/reference/manim.scene.scene.Scene.html) with Cairo. Useful choices include the following.

| Task | Technique |
| --- | --- |
| Draw a path with a point at its tip | Use `Create(path)` with `MoveAlongPath(dot, path.copy())` and the same linear timing. A changing path can make a moving point lag. |
| Keep linked quantities synchronized | Animate one `ValueTracker` and derive positions and measurements with updaters. Clear updaters at the end. |
| Preserve geometry | Use `Rotate` for a rotation. Verify lengths, endpoints, scale, and direction before and after. |
| Connect symbols to geometry | Place a brace, then bring a copy of its label into the calculation. Use `MathTex` and `TransformMatchingTex` with isolated terms if TeX is available. |
| Show a vector sum | Translate the second arrow by the first vector. Draw a resultant only when the motion is complete. |
| Expose depth | Use a short motivated camera move in a ThreeDScene. Keep explanatory labels fixed in the frame. Return to a view where the result can be read. |

## Sound, captions, and duration

Use an original narrator or a provided recording. For generated speech, follow the [Voice Studio MCP workflow](voice-studio.md) before rendering. A timed script uses a JSON list like this.

```json
[
  {"start": 0.2, "end": 2.6, "text": "Which point moves farther?"},
  {"start": 3.1, "end": 5.6, "text": "Watch the point on the rim."}
]
```

Use seconds from the start of the movie. Split long speech into separate caption cues. Use up to two short lines per cue and give the viewer enough time to read them. Match the words actually spoken. Include only caption text in this file. Keep stage directions in working notes. Check difficult terms, numbers, and units by ear. Reuse one accepted recording for both layouts. For longer lessons, join sections at natural breaks and check the voice on both sides.

Set absolute cue boundaries with `self.until(seconds)`. It adds only the remaining time and reports overshoots larger than a frame. The renderer's `--duration` verifies a requested runtime. Change the script and scene to meet the target. The wrapper rejects oversized narration, pads a short track with silence, and adds a switchable English subtitle track plus an SRT when given cues. Avoid duplicate audio by using `--audio` for the entire soundtrack. Do not rely on scene-embedded audio with this wrapper.

## Match motion to the voice

Use the actual audio to choose absolute cue times. In the walk, the direct arrow grows from the starting point and settles near the word “finish.” Use `self.until(17.8)` followed by `self.reveal(GrowArrow(direct), end=20.14)` for a smooth diagram change. The helper uses a quintic curve with zero endpoint speed and acceleration. For continuous travel, use a single trajectory with linear time so the object does not stop between segments. Give each new label a stable visual anchor. Keep important results still for a beat.

## Render, inspect, revise

```bash
python "$SKILL/scripts/render.py" lesson.py Direction --quality draft --out draft --duration 4
python "$SKILL/scripts/review.py" draft/Direction-wide.mp4 --at 0 0.6 1.4 3.8
python "$SKILL/scripts/review.py" draft/Direction-tall.mp4 --count 8
python "$SKILL/scripts/render.py" lesson.py Direction --quality final --out finished --duration 4
```

Use `--format wide`, `--format tall`, or the default `--format both`. Drafts use 480 pixels on the short side and 15 fps. HD uses 720 and 30 fps. Smooth uses 720 and 60 fps. Final uses 1080 and 60 fps. Use `--quality smooth` to check motion before a full-resolution render. Use `--quality hd` for lighter exports. For a narrated scene, add `--audio narration.wav --cues cues.json`. Use a fresh output directory per version. Use `--replace` only for an intended replacement. Regenerate accompanying files together.

The review script produces a timestamped PNG for inspection. When the video has an embedded subtitle track, also run a second pass with captions enabled. For example, to check all 15 cues in the sample walk, run the following commands from its output folder.

```bash
python "$SKILL/scripts/review.py" Walk-tall.mp4 --captions --count 15
python "$SKILL/scripts/review.py" Walk-wide.mp4 --captions --count 15
```

This mode uses FFmpeg's libass subtitle filter. It previews the first embedded track on a separate sheet and leaves the MP4 unchanged. It samples up to `--count` cue midpoints or uses the times in `--at`. A yellow warning means the caption area contains a bright part of the original image. Check the picture, then move the label, reflow the comparison, or split the cue at a natural pause. The check can miss dim elements and movement between samples. Players vary in caption size and placement. If libass is unavailable, use a player with subtitles enabled for this check.

For long videos sample each chapter and individual transitions. Look at early, middle and late motion, then inspect the actual movie at normal speed. Confirm all of the following.

- [ ] The opening poses a specific question or shows a meaningful object. The last frame answers it.
- [ ] A viewer can identify the one current action and tell what stayed fixed.
- [ ] Units, signs, labels, geometry, count, charge, and approximations agree with the lesson.
- [ ] Black remains black. Every word earns its place. No clipping, stray glyphs, accidental color changes, crossed labels, or tiny subscripts.
- [ ] Neither layout distorts the diagram. Motion never hides the evidence. Check a phone-sized view with captions on and off.
- [ ] Speech matches the action. No abrupt voice changes, clipped final syllables, unexplained silence, or drifting cues.
- [ ] Decode each final file. Check streams, dimensions, runtime, and names. Supply the source and the exact command needed to reproduce the result.
