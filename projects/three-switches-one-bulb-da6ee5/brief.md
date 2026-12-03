# Three switches, one bulb

Broadcast video da6ee569-b50b-4dc6-955d-4854178cbba7, routine "Routine Test Dec2nd - Dec5th" (slot 13,
post_at 2026-12-03 14:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: brainteaser. Length target 30-38 s (planner: 20-45 s), with a pause-and-guess beat before the answer.
- Idea: three switches outside a closed room; one lights the old-style bulb inside; you may open the door once.
  Answer: switch 1 on for five minutes, then off; switch 2 on; walk in. Lit = 2, dark but warm = 1, dark and cold = 3.
- Hook (planner): "Three switches, one bulb, one look. Can you solve it?"
- Concrete number: five minutes (timer on screen). Payoff shown on screen: three outcome rooms side by side.
- Audience: curious scrollers, general public; grade-3 reading level.
- Style: realistic-3d (three.js in Remotion): glossy brass switches and a glass bulb on a dark stage, amber-gold light.
  Hero assets: off (routine, nobody to approve).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Envision" by Kevin MacLeod, credit: Music: "Envision" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": glow/lift on the key word instead, as the sibling films did).

## Guidance read
- 2026-12-03 steps 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, styles/realistic-3d/README.md, references/look-pass.md; ~/.animated-video/profile.md.
- 2026-12-03 step 3: references/ai-voiceover.md.
- 2026-12-03 steps 4-6: references/review.md (full). Not read: references/remotion-pipeline.md, templates/parts/README.md,
  references/three.md, references/sourcing.md (film started from the sibling routine film's kit and render scripts,
  factory/glass-is-not-a-slow-liquid-b8ab62; nothing sourced: wall, door, switches, bulb and house are procedural).

## Steps (2026-12-03, one session)
- idea, script v1 (fact-checked by a fresh agent before the VO: "not an LED" and "It was never on" added), style,
  visuals posted (auto-approved). Pictures: no separate brainstorm/picker agents (routine slot); concept by this session:
  a wall with a brass three-switch plate and a door, the bulb in the room behind; the answer as a three-floor cutaway
  house (top lit = 2, middle warm with rising heat = 1, bottom cold blue = 3).
- VO: r3-m02 cloned per line (`vo/l01..l11.wav`, `vo/assemble.py` -> `vo/vo.wav`, 41.1 s incl. a 2.2 s pause-and-guess
  gap before l05), aligned to `film/src/words.json` (whisper split "old-style": merged; otherwise word for word).
- Sound: `film/sound/mix.py` (CC0 cstack library + VO + Envision ducked), 22 cues (5.4 per 10 s).

## Checks (2026-12-03)
- Stills: 4 rounds of contact sheets at beat key words (levers pointed into the wall; crane did not clear the wall;
  tags cropped or in the caption band; framing on the pause and on switch two).
- Mute test, stills pass (fresh judge, captions off): recovered the whole puzzle. Fixed: answer tags clipping into the
  caption band during cranes, no sign that the floors are possible outcomes (card added), cold bulb read as lit, dark
  scene (exposure 1.25), cropped hook bulb, timer label.
- Quarter-scale preview + motion_check.py (no bar): PASS, no holds flagged. Preview took 20 min (per-frame overhead).
- Full render v1 at CONC=4 in 5 chunks (11:40-12:05 UTC, probe 0.1 s/frame), mux -> out/v1.mp4.
- Flicker scan: steps only at 25.50 s (CUT1), 32.9 s (cold bulb ramps in) and the end fade.
- motion_check.py on the full cut (no bar): PASS.
- Mute test on the full cut (fresh judge): whole argument recovered. Fixed by partial re-render (frames 764-915):
  "3 ROOMS YOU MIGHT FIND" -> "3 POSSIBLE RESULTS" -> out/v2.mp4. Left open (camera moves, would need a wider re-render):
  plate leaves the frame during the crane at 6-8.5 s and 11.5 s; from the high hook angle the bulb seems on the
  switch side of the wall; the lower floor's bulb peeks in at the bottom edge of the room close-ups (25.5-33 s);
  timer sub-labels are small.
- Delivered v2: 40.87 s, 1226/1226 frames, 34.1 MB, -14.1 LUFS, -2.3 dBTP. Cover t=2.2 s (hook: 3 SWITCHES, 1 BULB).
- Render checkpoint posted 2026-12-03 ~12:20 UTC: review passed with 4 notes, cover t=2.2 s, caption in caption.md, 6 hashtags. Broadcast answered approved, next_step null.
