# Headphones that cancel sound with sound

Broadcast Content Factory video `0384ff08-e0b5-483c-87f7-1d020769238d`, routine "MonDec14" slot 3
(post at 2026-12-14 09:50 UTC, approval: auto). One session (`STEP=all`), branch `factory/headphones-that-cancel-sound-with-sound-0384ff`.

- **Account:** @storytime_scroll (no avatar, no brand kit).
- **Genre:** explainer. **Structure:** unexpected-fact-cause-implication. **Hook technique:** counter-intuitive.
- **Platform / format:** Instagram Reels, 9:16, 1080×1920, aim 25–40 s.
- **Style:** luminous-3d.
- **Voice:** r3-m02 (Man: curious explainer). Credit: "Voice: AI (Qwen3-TTS)".
- **Music:** "Envision" by Kevin MacLeod. Credit: `Music: "Envision" by Kevin MacLeod (incompetech.com), CC BY 4.0`.

## Idea
Noise-cancelling headphones use small microphones to measure incoming sound and play the same wave flipped upside
down, so peaks meet troughs and cancel (destructive interference). It works best on steady low sounds like engine hum
and less well on sudden or high-pitched sounds, which is why voices still get through. Show two waves sliding together
into a flat line.

- **Audience:** curious scrollers who wear earbuds or headphones daily, no physics background.
- **Hook (slot draft, H1):** "Your headphones make silence by playing more sound."
- **Payoff:** two waves slide together into a flat line; why the plane hum vanishes but voices don't.
- **Caption caveat (planner):** passive padding also blocks some high-frequency noise.

## Corrections outstanding
v1 (render checkpoint 2026-12-14, review.passed false; measured fails left after 0 fix passes, out of time):
- qa `frame0.alive`: frame 0 mean luma 17.7 (needs ≥ 20). Brighten the opening.
- qa `render.flicker`: dark diagonal slab for 2–3 frames at 13.23, 17.77, ~21.2, 21.87, 29.70, 34.43 s (deterministic; suspect `film/src/pictures/hp/world.tsx`).
- Visual review 12/14: hum colour red → orange after ~18 s; "speaker" label on the lit disc at 6.67 s.
- Mute test not run. Line 8 spoken text changed after the script checkpoint ("Voices often change too fast. The flipped copy can't keep up.").

## Guidance read
- 2026-12-14 idea: broadcast-factory SKILL.md, lab/playbook/factory-notes-script.md, factory-notes-film.md,
  animated-video SKILL.md, profiles/video-script.md.
- 2026-12-14 script: video-script SKILL.md (Script) and references research.md, plan.md, structures.json,
  hook-types.md + hook-types.json, explainers.md, order.md, ear-rules.md, pacing.md, script-review.md;
  lab/playbook/factory-notes-script.md; broadcast-factory SKILL.md §3 (script row) and §8 step 2; profiles/video-script.md.
- 2026-12-14 style + visuals: broadcast-factory SKILL.md §3 (style, visuals rows) and §4 (the film is data); animated-video SKILL.md and references direct.md, motion-principles.md, look-pass.md, remotion-pipeline.md, families.md, three.md, sourcing.md, ai-voiceover.md (assemble, time, check); styles/README.md, styles/luminous-3d/README.md + tokens.json; templates/parts/README.md; lab/playbook/factory-notes-film.md.
- 2026-12-14 render: broadcast-factory SKILL.md §4 (The render, Deliver a version) and §8 step 3; animated-video SKILL.md steps 3 and 6 and references ai-voiceover.md, remotion-pipeline.md (timing spine, captions, sound events), review.md (measured checks, review stills, visual checks, partial re-render, temporal checks, mute test); real-sfx references/studio-sound.md; lab/playbook/factory-notes-film.md; video-script references/hook-types.md (frame-0 rules).

## Script (2026-12-14)
- H1 kept as the slot's counter-intuitive hook, reworded "make silence" → "cut noise" (Sony: noise "is not completely
  canceled", F17). Fresh judge picked H1 × V1 (subject-alive). Structure kept: unexpected-fact-cause-implication.
- qa.py --stage script: 26 pass · 1 warn (hook first sentence ~3.2 s at 2.7 w/s, ~3.0 s at r3-m02's 2.8) · 0 fail.
- Fresh reviewers: r1 0 blocking / 2 major / 3 minor; r2 0 blocking / 2 major / 4 minor; all majors and minors fixed.
- Subagents (researcher, judge, reviewers) ran as separate `claude -p` sessions: this run had no subagent tool.

## Style + visuals (2026-12-14)
- luminous-3d, no brand kit (pack tokens). World: a dark airliner cabin at night (rows of seats with dim seat-back
  screens, windows, satin aisle runner and guide strips into the fog) with a giant cut-away headphone in the aisle.
  Colours, one meaning each: red-coral (problem) = the hum/noise, cyan (second) = the flipped copy, amber (signal) =
  the flat line left after cancelling (first appears on "cancel"), violet (own literal, lint-ok) = a voice, paper white
  = a headphone part being shown. Hook: no highlight (a highlighted first word is held back past frame 0 by the hook
  family) plus a kicker, so frame 0 shows the card arriving over the moving hum.
- Headphone built in three.js (half-lathe shell with section faces, cushion, speaker, two mics, headband): free
  sources searched first (find_asset "headphones": Sketchfab CC BY static models, e.g. "Headphones" 8k tris), not used
  because the cup must open into a cutaway with glowing mics and speaker.
- VO: fit_pace.py slowed every line to the 0.85 floor; lines 1, 3, 4, 6, 8, 9 are still above 168 wpm (173-202):
  shorten or regenerate before the render. Assembled vo/vo.wav 36.17 s (vo/assemble.py), aligned to src/words.json
  (transcript matches the script word for word).
