# Topic-Explainer

**Manim Explainer** is an AI skill for making educational videos with original animations inspired by 3Blue1Brown's visual teaching style. Give it a topic, a problem, or your class notes. It uses a black canvas, simple English, and just enough text to follow the diagram.

## Install with npx

With [Node.js](https://nodejs.org/) and Git installed, run this command in your project and choose your agent when prompted.

```sh
npx skills add https://github.com/ue0xt/Topic-Explainer --skill manim-explainer
```

To use the skill across projects in Codex, install it globally for your user account.

```sh
npx skills add https://github.com/ue0xt/Topic-Explainer --skill manim-explainer -a codex -g
```

To preview the available skill without installing it, run

```sh
npx skills add https://github.com/ue0xt/Topic-Explainer --list
```

## Make your first lesson

Reopen your agent if the skill list has not refreshed. In Codex, try

> $manim-explainer Show why distance and displacement can differ. Explain it to a 12-year-old in 40 seconds, with narration.

> $manim-explainer Explain why the first n odd numbers add up to a square. Make it vertical and silent.

The skill adapts to the learner and requested length. By default it composes separate landscape and vertical layouts. Captions are optional.

**Rendering requirements** — The npx command installs the skill. Rendering MP4s requires Python, [Manim Community](https://github.com/ManimCommunity/manim), FFmpeg and ffprobe. New narration needs a voice tool or a supplied recording. Follow the [setup and rendering guide](.agents/skills/manim-explainer/references/production.md) for local use.

## Narration and motion

Connect your preferred Voice Studio MCP server to your agent and enable its speech tools. The skill discovers the available tools, selects one narrator and reuses the same voice settings for each section. See [Voice Studio setup and review](.agents/skills/manim-explainer/references/voice-studio.md). The skill installer does not install a speech service. Without one, the agent can use your recording or create a silent draft with a timed script. The bundled walk uses a previously recorded example.

Use `--quality smooth` for 720p at 60 fps or `--quality final` for 1080p at 60 fps. Both render motion directly in Manim. The agent times reveals to the narration and leaves room for learners to predict the answer.

## Examples and other ways to use it

- [Three editable lessons](.agents/skills/manim-explainer/examples) cover physics, mathematics and chemistry. The walk includes a timed script and narration.
- [Example render commands](.agents/skills/manim-explainer/README.md) show how to make both video sizes.
- [Plain text prompt](portable/ANY-CHAT.txt) works in chat apps without skill support.
- [Portable installer guide](portable/START-HERE.txt) covers Windows, macOS and Linux. From a clone, run `python package_skill.py` and extract `build/Manim-Explainer-Portable.zip` before running the installer.

## Development

The skill lives in [`.agents/skills/manim-explainer`](.agents/skills/manim-explainer/SKILL.md). Run `python package_skill.py` to build both ZIPs. For package and layout tests, install PyYAML alongside Manim, use FFmpeg with the libass subtitle filter, and run `python -m unittest discover -s tests`.
