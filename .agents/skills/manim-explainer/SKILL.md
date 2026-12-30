---
name: manim-explainer
description: Create, animate, render, or revise self-explanatory educational videos from a topic, lesson brief, problem, notes, or reference. Use for Manim Community animations, visual proofs, science demonstrations, concept explainers, classroom lessons, and short educational videos in mathematics, physics, chemistry, and other subjects. Use simple English, a pure black background, sparse labels, and original diagrams in landscape and vertical formats.
---

# Manim Explainer

Make a finished lesson that a learner can follow without another explanation. Open on something worth looking at. Let a visible change do the explaining. Name the idea once the viewer has seen it.

## 1. Understand the request

Accept a sentence. Students and teachers should only need to describe what they want. Read supplied notes, examples, target level, required result, length, format, language, and audio preferences. Respect these choices. Ask one concise question only if a missing detail would substantially change the lesson and cannot be inferred. Never require a questionnaire, code, or storyboard.

- With only a topic, choose one useful beginner question, state your scope briefly, and proceed. For a broad topic, cover the first complete idea or build coherent chapters if the requested time permits.
- Match the learner's knowledge. Start with an object or measurement for beginners. For advanced learners, spend the saved time on reasoning, assumptions, or an edge case. For a teacher, include a natural pause to predict the answer. Keep teaching notes off the canvas.
- Default to simple spoken English, a single natural narrator through the connected Voice Studio MCP, and both **16:9 and 9:16**. Make either alone if requested. For a silent lesson, replace indispensable speech with a short prompt, a visible comparison, or a local label.
- Honor explicit duration and distinguish a limit from a target. Otherwise choose duration from the explanation. For a short limit, reduce scope before increasing speed. For a longer lesson, add another example, a misconception, or a derivation. Never stretch a title to fill time.

## 2. Design the explanation before animating

Read [the visual study](references/visual-study.md) and [lesson design](references/lesson-design.md). Identify one observable learning goal, the likely mistake, and what the viewer should be able to predict at the end. Verify the subject matter before scripting. Record assumptions, units, and sources in working notes. Use the relevant subject checks.

Write a short internal plan with columns for time, question or spoken line, visible action, what stays fixed, and essential on-screen words. For example, hold the endpoints fixed while tracing a route, then connect those same endpoints with an arrow. Each transition should answer a question or reveal a relationship.

1. Show a concrete case. Let the viewer anticipate an outcome.
2. Move one thing while keeping a useful reference still. Give the viewer time to notice the consequence.
3. Repeat with one change, or contrast two interpretations of the same picture.
4. Connect the visible result to its name, units, or equation. Introduce each symbol where its meaning is visible.
5. Leave the answer on screen long enough to check. For a longer lesson, test the rule on a new case.

Treat these as reasoning steps, not title slides. Skip redundant steps. Keep causal order even in a 15-second video.

## 3. Enforce the visual constraints

**Pure black background (#000000) from first frame to last. Essential text only.** These are defaults for every subject and every example. Preserve them unless the user explicitly requests a change.

- Delete a word if removing it leaves the diagram equally clear. Default to no prose. Where needed, use one short phrase, normally 2–6 words, or one active equation. Keep only the labels the viewer needs right now. Remove an old label before adding its replacement. A necessary condition or unit deserves space.
- Never paste narration, a paragraph, a list, or a slide of definitions into the frame. Keep captions optional and switchable unless the user wants them burned in. Do not use cards, badges, controls, borders around the scene, decorative icons, glow, gradients, generic stock imagery, watermarks, or a permanent title.
- Draw original objects in Manim. Use off-white type, a thin quiet grid only where scale matters, and one or two meaningful accents. Preserve each color's meaning. Pair color with position, a shape, or a short label. Keep labels adjacent to their objects. Use legible serif labels and properly typeset mathematics.
- Animate continuity. Preserve the identity of a point, atom, or algebraic term. Guide the eye with a trace or change in emphasis. Avoid arbitrary morphs, looping camera motion, flashy reveals, and decorative bounces. Use real time laws for physical motion.
- Recompose for each format. In wide scenes place a derivation beside its diagram. In tall scenes place it below or above. Keep genuine geometry and shared cue times. Never crop a landscape movie into a portrait one. Leave room for the player and captions.
- Borrow teaching techniques from references. Create original diagrams, scripts, and audio. Do not reuse a creator's character, exact sequence, branding, voice, music, or recorded footage.

## 4. Make each movement explain something

- Start with a visible puzzle in the first few seconds. For example, show a moving point and ask which part of its path matters. Skip the logo and preamble. Give viewers a moment to predict before you reveal the answer.
- Plan around the accepted narration. Mark the words that name an object, change a value or resolve a question. Draw attention just before the phrase and settle the relevant change on the key word. Hold the finished state for inspection. Let one action finish before another unrelated action starts.
- For a diagram reveal, use `self.reveal(..., end=seconds)` with a measured absolute speech cue. For translation, preserve the object's shape and track its anchor. Use a shared clock with linear time for physical simulations. Never apply decorative easing to data or physical time. Keep the camera fixed when comparing quantities.
- Render motion at native 60 fps with the smooth or final profile. Check a moving section at playback speed and step through its start, middle and end. Look for teleports, one-frame flashes, lags between a dot and its line, abrupt stops and changes to the scale. Fix the trajectory or timing before adding detail. Keep the final insight readable after the voice finishes.

## 5. Build and deliver

Read [production instructions](references/production.md). Resolve paths relative to this SKILL.md. Work in a new project folder and keep the installed skill unchanged.

1. For new narration follow [Voice Studio MCP](references/voice-studio.md). Use the connected Voice Studio tools, one stable speaker and one approved audio master throughout the lesson and across layouts. Verify the voice by ear. For multiple takes check matching profiles and obtain section offsets with [narration.py](scripts/narration.py). Honor supplied recordings or silence. If Voice Studio is unavailable, disclose it and deliver the timed script with a silent draft. Default to no music.
2. Write a custom Manim Community scene using [lessonkit.py](scripts/lessonkit.py) and the subject examples below. The examples demonstrate techniques. Choose the right representation for the new topic. Do not just relabel a template.
3. Render with [render.py](scripts/render.py). Start with drafts. Run [review.py](scripts/review.py) and **look at** the images for both layouts. Check simultaneous labels with `self.safe(*labels, gap=0.16)`. For a captioned movie, also run the review with `--captions` and inspect any flagged times. Keep important measurements above the subtitle area. Watch motion around every critical transition, with and without sound. Correct defects at the source and rerender. A successful encode alone does not establish quality.
4. Export requested MP4s, editable source, and any narration script and caption sidecars. Include assets and reproduction instructions. Check duration, orientation, audio, and final frame. Link the finished files first. State material assumptions, limitations, or unverified details briefly. If rendering genuinely fails, deliver the runnable project and the exact blocker. Never pass a script off as a rendered video.

## Examples to read selectively

- [Physics](examples/walk.py) and [timed narration](examples/walk.json) show two measurements of one walk.
- [Maths](examples/odd_squares.py) builds a visual proof from a growing border of tiles.
- [Chemistry](examples/water.py) tracks six atom tokens through a balanced equation. This is a counting model.
- [Quick start and sample requests](README.md) covers installation and use.
