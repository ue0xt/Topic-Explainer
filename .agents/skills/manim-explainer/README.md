# Manim Explainer

Give Codex a topic and what you want the learner to understand. The skill plans the explanation, writes an original Manim scene, renders two layouts, and checks the result. Its default look is a pure black canvas with diagrams, essential words, and clear motion.

## Install in Codex

1. Extract the ZIP. Keep the folder named `manim-explainer` intact.
2. Place it in `.agents/skills/` inside a project, or in `~/.agents/skills/` for your own projects. The project path should end in `.agents/skills/manim-explainer/SKILL.md`.
3. Open the project in Codex. If the skill list has not refreshed, restart Codex. Type `$manim-explainer` and describe the video.

The skill runs in a coding environment with Python, Manim Community, FFmpeg, and ffprobe. Codex can set these up when installation is permitted. The skill includes a setup guide and a renderer. It does not include the Manim software or a speech engine. New spoken lessons require a voice tool or recording. The sample walk includes its own original narration.

## Try a request

> $manim-explainer Why do heavier and lighter objects fall together in a vacuum? Explain it to a 12-year-old in 40 seconds.

> $manim-explainer I'm teaching derivatives. Show a secant becoming a tangent. Pause before the slope appears. Make a 90-second landscape lesson.

> $manim-explainer Show why balancing an equation changes the numbers in front of formulas. For beginners, vertical only, no voice.

> $manim-explainer Use my notes on eclipses. Let the Moon move through the diagram. Give me both sizes and choose the length.

A topic alone works. Add a grade, duration, voice preference, or screen shape when it matters. The default is both landscape and vertical. The learner's level and the topic determine how much detail fits.

## Narration and motion

Connect your preferred Voice Studio MCP server to your agent and enable its speech tools. The skill discovers the available tools, selects one narrator and reuses the same voice settings for each section. See [Voice Studio setup and review](references/voice-studio.md). The skill installer does not install a speech service. Without one, the agent can use your recording or create a silent draft with a timed script. The bundled walk uses a previously recorded example.

Use `--quality smooth` for 720p at 60 fps or `--quality final` for 1080p at 60 fps. Both render motion directly in Manim. The agent times reveals to the narration and leaves room for learners to predict the answer.

## Explore the examples

| Lesson | Length | Teaching technique |
| --- | --- | --- |
| Walk | 38 seconds | Spoken explanation of distance and displacement, with optional captions |
| OddSquares | 34 seconds | Silent proof using new rows and columns |
| Water | 22 seconds | Silent atom-counting model for a chemical equation |

To render from a terminal, follow [setup](references/production.md) first. From the installed skill directory, choose a fresh output folder outside the skill.

```bash
python scripts/render.py examples/walk.py Walk --audio examples/walk.wav --cues examples/walk.json --duration 38 --quality final --out "$HOME/lessons/walk"
python scripts/render.py examples/odd_squares.py OddSquares --duration 34 --quality hd --out "$HOME/lessons/squares"
python scripts/render.py examples/water.py Water --duration 22 --quality hd --out "$HOME/lessons/water"
```

Each command writes a wide MP4 and a tall MP4. The walk also includes a selectable English subtitle track and matching SRT files. The [review guide](references/production.md) shows how to preview captions and spot covered labels. The walk's speech was made with Sound, edited at the pause before the arrow appears, and levelled for playback. No reference audio or footage is included.

See [visual observations](references/visual-study.md), [lesson design](references/lesson-design.md), and [rendering and review](references/production.md).
