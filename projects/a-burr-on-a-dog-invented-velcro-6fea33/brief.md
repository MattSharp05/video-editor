# A burr on a dog invented Velcro

Broadcast video 6fea3302-db75-444d-9df4-0fc2283c0f3c, routine "Routine Test Dec2nd - Dec5th" (slot 18, post_at
2026-12-03 20:00 UTC, approval auto, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: story. Length target 20-45 s (VO ~37 s, film ~38.3 s).
- Idea: 1941, Swiss engineer George de Mestral comes home from a walk with burrs all over his dog; under a microscope
  the burr is covered in tiny hooks that catch on loops (fur, cloth). He copies it, hooks on one tape, loops on the
  other; cotton wore out, nylon worked after years; US patent 1955; name from velours + crochet.
- Hook (planner): "A walk with a dog gave us Velcro."
- Audience: general scrollers who like true origin stories; grade-3 reading level.
- Style: realistic-3d (three.js in Remotion): glossy figurines on a dark stage, amber-gold highlights. Hero assets: off
  (routine). Everything procedural (dog, George, burrs, microscope, tapes, sneaker, jacket, astronaut).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Inspired" by Kevin MacLeod, credit: Music: "Inspired" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References: three Instagram reels (style, graphics, animations, colours); planner notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": lift/glow on the key word instead, as the sibling films did).

## Guidance read
- 2026-12-03 steps 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, styles/realistic-3d/README.md, references/look-pass.md.
- 2026-12-03 steps 3-6: references/ai-voiceover.md, references/review.md (full). Not read: remotion-pipeline.md,
  templates/parts/README.md, three.md, characters.md, sourcing.md, real-sfx studio-sound.md (film started from the
  sibling routine film factory/the-dog-who-waited-10-years-cf88b6: kit, dog figurine, render scripts, captions, mix.py).

## Pictures (brainstorm by a fresh agent; picker skipped for time, picks made in session)
- Thread: the one gold burr. It leaps onto the dog, is the one not pulled off, floats to the microscope, becomes the
  giant macro burr whose hooks fly onto the tape, and is back on the dog's shoulder at the end.
- Visual language: gold = hooks (the thing to follow); cream = loops / fur; matte grey-beige = cotton (fails);
  brass = the microscope.
- Beats: (B) hook tape rips off a loop tape -> CUT (A) 1941 mountain stage: George and his dog walk past burr plants;
  burrs leap onto the dog; they pop off and drop, except one that floats to the microscope -> CUT (B) macro: giant burr,
  every spine a hook; loops of fur snag on them; hooks fly off into rows on a tape; the loop tape rises, they clap shut;
  cotton: matte, limp, pops open; years tick 1941->1951; nylon: gold, claps and holds; U.S. PATENT 1955; VELours +
  CROchet -> VELCRO -> CUT (C) today: sneaker strap swings shut, jacket cuff tab closes, a pen floats and sticks to an
  astronaut's patch -> CUT (A) the dog sits with the one gold burr, camera pulls back to the mountains.

## Steps (2026-12-03, one session)
- idea, script v1 (fact-checked lines), style, visuals posted (all auto-approved).
- VO: r3-m02 cloned per line (vo/l01..l09.wav, vo/assemble.py -> vo/vo.wav). Whole-file ASR skipped l07-l08, so words
  come from vo/align_lines.py (per-line slices); "moor" -> "wore" fixed by hand (the line alone transcribed "wore").
- Sound: film/sound/mix.py, CC0 cstack library + a synthesized velcro rip (sound/rip.py, no CC0 rip on disk) + VO +
  Inspired at -7 dB (music stem -25.8 LUFS vs voice -12.9), 22 cues.
