# How GPS knows where you are

Broadcast video e3f2d12b-f7ff-47ce-bf5a-9354d6c25c47, routine "Routine Test Dec2nd - Dec5th" (slot 9,
post_at 2026-12-03 08:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: explainer. Length target 30-40 s (planner: 20-45 s).
- Idea: GPS satellites only broadcast the time and their position. A phone hears at least four of them and works
  out its spot from how late each signal arrives. Their clocks run about 38 microseconds a day fast (relativity);
  uncorrected, positions would drift about 10 km a day. Engineers set the clocks slightly slow before launch.
- Hook (planner): "Your phone finds you by listening to clocks in space."
- Audience: curious scrollers, general public; grade-3 reading level.
- Style: luminous-3d (three.js in Remotion). Hero assets: off (routine, nobody to approve).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Inspired" by Kevin MacLeod, credit: Music: "Inspired" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": glow/lift on the key word instead, as in earlier films of this routine).
- Lean on what worked: one surprising claim with a concrete number, payoff shown on screen.

## Guidance read
- 2026-12-03 step 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, references/look-pass.md, styles/luminous-3d/README.md; ~/.animated-video/profile.md,
  ~/.video-script/profile.md. Precedent scaffold: factory/fold-paper-to-the-moon-bdd894 (same routine, luminous-3d).
- Skipped for time (slot at 08:00 UTC, session started 05:00): the fresh brainstorm + picker agents of direct.md.
- Fact-check (fresh agent, 2026-12-03): l03 "just two" -> "mainly two"; l09 "faster than ours" (needs a reference clock);
  l11 10 km -> 11 km (38 us x c = 11.4 km, Ashby). Table in script.md.
- 2026-12-03 step 3-5: references/ai-voiceover.md, references/three.md, templates/parts/README.md (globe kit used),
  globe.tsx header; remotion-pipeline.md via the precedent scaffold only.
- 2026-12-03 step 6: references/review.md read in full, but only after the first full render had started: the stills
  board was checked by me (4 rounds), not a fresh judge, and the stills mute pass and the quarter-scale motion check
  were skipped before the first full render. Mute test and motion readout run on the full cut instead.

## Film (2026-12-03, one session)
- VO: r3-m02 cloned per line (`vo/l01..l14.wav`, `vo/assemble.py` -> `vo/vo.wav`, 38.4 s), aligned to
  `film/src/words.json` (whisper "Here" -> "Hear"; "11" kept as digits in captions).
- Worlds (`film/src/world.ts`): space in Earth radii, YOU (New York) turned to the top; city at night in km. Hard cuts
  just before line starts (9 shots: hook, wide, say, race, fix, clocks, drift, setslow, home). Earth: globe kit
  (NASA Blue Marble / Black Marble). Satellite: modelled in three.js (gold foil bus, antenna cups, two 3-panel wings,
  an amber clock ring). Close-shot and drift cameras solved numerically (`/tmp` scripts: sat at y~700, Earth below).
- Visual language: amber = signal / time / YOU (the lead); coral = error (the drifting fix, +38 us); ice blue = ground
  clock and relativity. Signals = fresnel shells expanding from the satellites, slowed 160x, with real delays printed.
- Sound: `film/sound/mix.py` (CC0 cstack library + VO + Inspired), 26 cues, whooshes peak on cuts.
