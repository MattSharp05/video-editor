# Sugar doesn't make kids hyper

Broadcast video cde886c2-1917-4f41-8ea2-c12282934349, routine "MonDec14" (slot 4, post_at 2026-12-14 09:50 UTC,
approval auto, autonomous, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: myth-buster. Structure: `misconception-correction-demo`. Hook technique: `refutation` (refutation arm).
  Length target 20-45 s.
- Idea: a 1995 JAMA meta-analysis of 16 double-blind trials (Wolraich, Wilson & White) found sugar did not change
  children's behaviour or thinking. In a 1994 study (Hoover & Milich), mothers told their sons had sugar (they had a
  placebo) rated them as more hyperactive and watched them more critically. The effect is in the expectation, plus
  the parties and excitement where sugar usually shows up.
- Hook (planner, H1): "Parents swear sugar makes kids hyper. Blind trials say no."
- Planner's note: don't make health claims beyond behaviour (no "sugar is fine/healthy").
- Audience: general scrollers, parents; grade-3 reading level.
- Style: motion-graphics (flat infographic / kinetic type, SVG in Remotion). Hero assets: off (routine).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Half Mystery" by Kevin MacLeod. Credit: Music: "Half Mystery" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels (DeW3kuNM2v5, DeZ-ddqMWFE, DgVWaOBBxmv).
- Budget: $5 cap, nothing paid planned (no avatar).

## Guidance read
- idea: broadcast-factory SKILL.md (origin/main), lab/playbook/factory-notes-script.md, factory-notes-film.md,
  styles/motion-graphics/README.md.
- script: video-script SKILL.md (Script, Checklist), references/plan.md, structures.json
  (misconception-correction-demo), order.md, ear-rules.md, pacing.md, hook-types.md, hook-types.json (in full),
  research.md, picture-first.md; lab/playbook/factory-notes-script.md; profiles/video-script.md; fixtures/clean
  (file shapes).
- style/visuals (2026-12-14): animated-video SKILL.md (Read before each step), references/direct.md,
  motion-principles.md, remotion-pipeline.md (a video is data), families.md, templates/parts/README.md,
  styles/README.md, styles/motion-graphics/README.md + tokens.json; lab/playbook/factory-notes-film.md;
  video-script references/hook-types.md (frame-0 rules); script.md, pace.json, hooks.json, research.json, plan.json.

## Steps
- 2026-12-14 idea: brief written from the slot.
- 2026-12-14 script: plan.json, hooks.json (H1 refutation x V1 subject-alive, provisional; fresh judge pending),
  lexicon.json, pace.json, script.md. qa.py --stage script 26 pass / 0 warn / 0 fail; check_script.py clean.
  research.json: F01/F04 claim wordings lost their years (not in the quotes; qa facts.research), F11 added to
  excluded (CUT in plan.json).
- 2026-12-14 script review round 1 (review-script.r1.json): fixed 2 blocking (lines 2-3 now within-subject: each kid
  had sugar one day, a fake another; "Kids acted the same on both days"), 2 major (line 6 names both groups, told
  sugar / told sugar-free, never "half"; payoff hedged "likely"), minors (line 9 "closer than the other mums"; hook
  card "BLIND TESTS FOUND NO SUGAR HIGH"; "sugar-sensitive" on the line 6 card). Fresh judge's pick H1 x V1 kept;
  H2 rewritten ("rated", not "turn hyper"). 103 words, ~38 s speech. qa.py 26 pass / 0 warn / 0 fail;
  check_script.py hooks + script 0 flags.
- 2026-12-14 style/visuals: film/src/spec.json (11 scenes: hook, trial, no-difference [23 F01], why, party, belief
  [35 F04], told, rating, closer, caveat, payoff; 21 caption sense units), 9 film pictures in film/src/pictures/
  (draw.tsx kit, trial.tsx, study.tsx; example `flow` removed). Pack tokens (no brand kit): coral `problem` = sugar,
  teal `second` = sugar-free, ink band = blindfold, amber `signal` = the answer; dark ink ground per the pack (script's
  cream ground not used). Built on the real aligned voice (44.6 s). npm run build ✓, typecheck clean. Stills: two fix
  rounds (calendar/adult overlap, empty number frames -> 23 lands on "sugar", scribbles into the headline, mums
  scaled up, payoff balloons under the headline, told labels vs bubbles, closer overlap, sight cone). Exports:
  stills/style.jpg (hook, 1.5 s), stills/s1-s11.jpg.
