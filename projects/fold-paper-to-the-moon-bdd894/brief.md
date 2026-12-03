# Fold paper to the Moon

Broadcast video bdd894aa-07c2-4198-9c09-1ed970174755, routine "Routine Test Dec2nd - Dec5th" (slot 8,
post_at 2026-12-03 05:00 UTC, approval auto, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: brainteaser. Length target 25-35 s (planner: 20-45 s).
- Idea: a sheet of paper is about 0.1 mm thick; each fold doubles it, so 42 folds is about 440,000 km, past the
  Moon (384,400 km). In real life the record is far lower.
- Hook (planner): "Fold paper 42 times and it reaches the Moon." The hook gives away 42, so the pause-and-guess beat
  asks a second question: how many folds pass the tallest building (Burj Khalifa, 828 m)? Answer 23 (839 m).
- Planner's idea said "nobody has folded paper more than 12 times"; the record is 13 (St Mark's School, 2012,
  toilet paper), pending the fact-check.
- Audience: curious scrollers, general public; grade-3 reading level.
- Style: luminous-3d (three.js in Remotion). Hero assets: off (routine, nobody to approve).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Inspired" by Kevin MacLeod, credit: Music: "Inspired" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": glow/lift on the key word instead, as in the 10%-brain film).
- Lean on what worked: one surprising claim with a concrete number, payoff shown on screen.

## Guidance read
- 2026-12-03 step 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, references/look-pass.md, styles/luminous-3d/README.md; ~/.animated-video/profile.md.
  Precedent scaffold: factory/you-use-way-more-than-10-of-your-brain-655abc (same routine, luminous-3d).
- Skipped for time (slot at 05:00 UTC, session started 02:00): the fresh brainstorm + picker agents of direct.md.
- Fact-check (fresh agent, 2026-12-03): hook -> "If you could fold paper 42 times, it would reach the Moon."; record ->
  12 folds (Guinness, Britney Gallivan 2002; the 13 of 2011 is unofficial).
- 2026-12-03 step 3-5: references/ai-voiceover.md (setup, assemble), real-sfx/references/studio-sound.md, references/three.md;
  remotion-pipeline.md and parts README skimmed via the precedent scaffold only.

## Steps (2026-12-03, one session)
- idea, script v1 (fact-checked), style (hook frame), visuals (8 stills) posted.
- VO: r3-m02 cloned per line (`vo/l01..l11.wav`, `vo/assemble.py` -> `vo/vo.wav`, 30.3 s; 1.7 s pause after l06 is the
  guess beat), aligned to `film/src/words.json` (`fix_words.py` merges "400" ",000").
- Picture: one scaled world (`film/src/plan.ts`: metres / S around a view centre, so 0.1 mm to 440,000 km in one
  stack). Worlds: space (hook, 30-42 folds), desk (sheet, folds 1-3 animated, 10 folds by a mug; the 12-fold record),
  city at night (stepped 828 m tower; guess; 23 folds). Cuts on line starts: l02, l05, l10.
- Visual language: amber = the paper stack (the lead, a glowing line once thinner than ~6 px); grey dashed = the
  folds nobody can do; coral = the real record.
- Earth textures: templates/parts/public/earth_day.jpg, earth_night.jpg (NASA Blue Marble / Black Marble, public domain).
  Moon: procedural texture. Real-size Earth and Moon get a glow sprite when they'd be under ~10 px.
- Sound: `film/sound/mix.py` (CC0 cstack library + VO + Inspired at -5 dB, measured 11 dB under the voice), 21 cues.
- 2026-12-03 step 6: review.md (motion, temporal checks, mute test) read; mute tests run by fresh judges.

## Checks (2026-12-03)
- Fact-check: fresh agent; hook reworded, record 12 (see above). All on-screen numbers = 0.1 mm x 2^n.
- Mute test, stills pass (fresh judge): hook had no stack in frame, city stack hidden under the counter, record card
  over the mug, SPACE unlabelled -> camera rides up with the tip in the hook, city framed higher with a base marker,
  cards moved to y 720, SPACE label held longer.
- Motion check (quarter-scale preview, mc_readout, no bar film on disk): median 4 movers/s -> lens motes in every
  world, a live re-fold 0->12 on the record beat, wider camera orbits. Full cut still reads median ~5 (flagged seconds:
  hook 0-2 s, desk 5-10 s, far space 20-22 s, record 24-28 s); the thin-line film undercounts in this tool, but it is
  below the 11-24 of accepted films: reported as an open note.
- Flicker: v1 had a lighting/sky jump at 17.3-17.5 s (city -> space hand-over) and the SPACE label sliding through the
  caption -> light, sky and fog now follow log(scale) continuously; label gated on-screen. v3 steps only at the 23.5 s
  cut and the re-fold.
- Mute test, full cut (fresh judge, caption band blacked): main idea lands muted; FAIL on EARTH label over the counter,
  MOON label clipped at the top, no on-screen guess question, empty gap between the end cards, no counter at frame 0
  -> all five fixed in v3 and checked on frames.
- Delivered v3: 30.17 s, 1080x1920 30 fps, 17.0 MB, -14.2 LUFS, -2.4 dBTP (measured on the MP4). Cover t=3.2 s.
