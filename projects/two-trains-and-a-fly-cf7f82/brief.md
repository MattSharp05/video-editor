# Two trains and a fly

Broadcast factory video `cf7f82c4-1cbf-42d9-94f6-468ac3dbff26`, routine **MonDec14** (slot 8, auto approval,
post at 2026-12-14 19:25 UTC), account **@storytimescroll.ai**. Genre: brainteaser. No avatar.

## Idea
Two trains 100 km apart head toward each other at 50 km/h each. A fly zips back and forth between them at 75 km/h
until they meet. Summing every zig-zag looks impossible (an infinite series), but the gap closes at 100 km/h, so the
trains meet after exactly one hour, and the fly, flying the whole hour at 75 km/h, covers 75 km. Show the zig-zags
shrinking, then the one-line shortcut.

Checked numbers: closing speed 50 + 50 = 100 km/h; time to meet 100 km ÷ 100 km/h = 1 h; fly 75 km/h × 1 h = 75 km.
First leg: fly vs oncoming train close at 75 + 50 = 125 km/h → 100/125 = 0.8 h, fly covers 60 km; gap then
100 − 0.8×100 = 20 km. Each leg is 1/5 of the one before (ratio 0.2): 60 + 12 + 2.4 + … = 60 / (1 − 0.2) = 75 km.
The classic puzzle is usually told of John von Neumann (anecdote, not verified: don't state it as fact).

## Audience
Scrollers who like a quick puzzle: no maths background assumed. They should guess, feel the zig-zag sum look
hopeless, then get the shortcut in one clean picture.

## Hook (slot H1, technique `predict-first`)
"Two trains, one fly. Guess how far the fly travels."

## Structure
`question-investigation-mechanism`. Planner notes: pause for a guess. Rule out only the zig-zag sum before the
shortcut.

## Style, voice, music
- Style pack: `realistic-3d`. No brand kit in the brief (pack tokens).
- References (style, graphics, animations, colours): three Instagram reels in the routine (see Broadcast).
- Voice: `r3-m02` (curious explainer). Credit: Voice: AI (Qwen3-TTS)
- Music: "Envision", Kevin MacLeod. Credit: Music: "Envision" by Kevin MacLeod (incompetech.com), CC BY 4.0

## Rules
Never queue or post. Hero assets off. Published SFX: CC0 sfx-29–61 or synthesized only. Length aim 20–45 s.

## Guidance read
- `.claude/skills/broadcast-factory/SKILL.md` (from main), `lab/playbook/factory-notes-film.md`,
  `animated-video/styles/realistic-3d/README.md` (first part)
- Script step (2026-12-14, script subagent): `.claude/skills/broadcast-factory/SKILL.md` (s3 `script` row, s8 item 2),
  `lab/playbook/factory-notes-script.md`, `lab/playbook/contracts.md`, `profiles/video-script.md`,
  `.claude/skills/video-script/SKILL.md` (Script) and its references `ear-rules.md`, `hook-types.md`,
  `hook-types.json`, `research.md`, `plan.md`, `order.md`, `structures.json`, `pacing.md`, `script-review.md`,
  `picture-first.md`, `explainers.md`; `animated-video/styles/realistic-3d/README.md` (first part, for the visual
  hooks); worked example `factory/the-missing-dollar-8a7624` (script-step files). No Agent tool in this subagent:
  research, hook judge and both review rounds were done in the same session, not by fresh subagents.

## Outstanding corrections
None yet.
- Style + visuals steps (2026-12-14, film subagent): `.claude/skills/broadcast-factory/SKILL.md` (s3 `style`/`visuals`
  rows, s4 "The film is data"), `lab/playbook/factory-notes-film.md`, `lab/playbook/contracts.md`,
  `animated-video/SKILL.md`, `references/direct.md`, `motion-principles.md`, `remotion-pipeline.md`, `families.md`,
  `styles/README.md`, `styles/realistic-3d/README.md` + `tokens.json`, `templates/parts/README.md` (realism kit not
  used: a procedural set without grass scatter keeps the render ~0.8 s/frame on 4 cores);
  `video-script/references/picture-first.md`, `hook-types.md` (frame-0 rules); the project's script/hooks/plan/research/
  pace/lexicon; worked example `factory/the-horse-that-did-math-e802f6` (spec, pictures, its reviewer's notes).

## Style + visuals notes (2026-12-14)
- Film: `film/src/spec.json` (11 scenes: hook + 10 mechanism, one picture each from `src/pictures/trains/`), stand-in
  words at 2.8 w/s (46.4 s; the real voice re-times it). Stills: `stills/style-hook.jpg`, `stills/s1..s11.jpg`.
- Hook card changed from "HOW FAR DOES THE FLY GO?" to "How far does it go?": the hook family's h1 wrapped the original
  to two lines (judge's condition: one line).
- On-screen numbers (50 km/h, 100 km, 75 km/h, 60/12 km, 50 + 50 = 100 km/h, 1 HOUR, 50 km, the running sum, 75 KM)
  are tags drawn in the pictures, each traced to a claim in `scenes.tsx` and in the spec cues' `what`; the mechanism
  family has no `num` slot, so `qa-facts.json` lists 0 numbers.
