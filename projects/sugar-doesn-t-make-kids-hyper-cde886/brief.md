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

## Guidance read (render, 2026-12-14)
animated-video references/review.md (in full), references/remotion-pipeline.md (a video is data, platform facts, sound
events, audio mechanics, gotchas, checking without watching), references/handoffs.md; real-sfx
references/studio-sound.md; lab/playbook/factory-notes-film.md; broadcast-factory SKILL.md §4 (render, deliver a version)
and §8 (3: self-check, 4: cover); video-script references/hook-types.md#the-frame-0-rules.

## Steps (render)
- 2026-12-14 render: music bed -> `sound/half-mystery-48s.mp3` (Kevin MacLeod "Half Mystery", CC BY 4.0); every cue
  resolves to library/sfx/cstack-cc0 (sfx-40 card-riffle, 41 glass-ting, 44 relay-click, 46 whoosh-fast, 53 tile-clicks,
  54 pop-soft: all CC0). spec `draft: false`, title without "(stand-in words)".
- Frame 0: whole hook card readable at frame 0 — this film's `src/families/hook.tsx` starts scene 1's headline
  `HOOK_LEAD` = 26 frames into its stagger (no prop could do it; local template change, small): every word opaque at
  f0, the highlight still landing. The parent moved inside the frame (`trial.tsx` HyperKid: x stage.left+80, kid at
  0.6 of the stage); kid bouncing at f0.
- Fix (visual.contrastText 3.0:1 at 17.77 s, a caption caught in its 0.12 s fade-in): this film's `src/kit/captions.tsx`
  switches caption lines hard (no fade in/out). Visual checks 6/6 pass.
- Fix (motion sparse/hold s24-28, the `told` scene between the tags and the tip): boys fidget on their own phase, mums
  sway, the "told" bubbles bob, the teal cubes float after the tip (`study.tsx`). Motion readout PASS (median 7 movers).
- Render 1 (1339 f, 44.6 s), qa.py: 4 fails. Fix pass 1:
  - pace.segmentWpm (lines 2/4/11 at 182/184/204; measuring the ASR boundaries also showed line 9 at 220): new
    `film/pace_vo.py` paces the delivered voice (raw kept: vo/vo.raw.wav, src/words.raw.json, vo/line_starts.raw.json)
    with measured pauses/rubberband stretches and maps word times through the same edits (no re-alignment, no word
    changed): +0.2 s pause before "Nobody"; line 4 0.95x; line 9 0.90x + 0.35 s beat after "closer"; line 11 0.93x +
    0.5 s beat at "party,". All lines now <= 178 wpm (warn band). Seams measured click-free.
  - sound.keyWords (wipe whoosh 32.49 s on "hyper"): ASR folded the pause into "and"; measured boundaries (hyper.e
    32.75, and.s 33.16, plus Still/kids/So/once/Nobody/party/and) in pace_vo.py; the cut now sits in the pause.
  - mix.musicGap 25.4 dB (music inaudible): spec bed gain -20 -> -6 (from the measurement); now 11.3 dB.
  - render.dead frozen 12.37-13.13 (the "23 studies" number holding on "no difference showed up"): scene
    `no-difference` marked `hold: true` (a still number on purpose; frames differ only by the slow push).
- Render 2 (1390 f, 46.33 s, 30 fps): qa 18 pass / 6 warn / 0 fail (warns: hook.firstSentence 3.9 s, overallWpm 146,
  segmentWpm <= 178, timing.total 46.3 s vs 40 ±15%, boundaries 28.9 s mid-clause, timing.hold 4 labels 1.16-1.30 s);
  visual_check 6/6 pass (merged into qa-render.json). Final -14.2 LUFS, -2.3 dBTP, 24.8 MB; proxy 9.7 MB.
  Cover 3.0 s (blindfold on, full hook card). Contact sheet film/out/final-sheet.jpg read: order, text, no black or
  frozen frames. Mute sheets in film/out/mute/ (fresh judge not run here). Fact-check: 23 studies = F01, 35 boys = F04.
- Fix pass 2 (fresh visual scorer 8/14, film/visual-score.json):
  - F04 count-up through 3/34: `value` dropped from both numbers (23 studies, 35 boys): each shows its final value
    from its first frame. Scene `told` now starts on "son" (cue `told` keyed to "son"): belief 20.81-23.41 (2.6 s),
    "35 boys / called sugar-sensitive" holds through "Some mums were told their"; no stale headline under the told
    caption. (timing.boundaries now warns 23.4 s mid-clause: expected.)
  - Frame 0, two text blocks: caption line 1 written "~Parents swear sugar makes kids hyper." = spoken under the hook
    card, not drawn. Local change in this film's copy: `kit/captions.tsx` skips "~" lines, `spec/check.ts` validates
    a "~" line only inside scene 1 and leaves it out of qa-facts captions (sync.captions stays honest). Frame 0 = the
    hook card only.
  - "same kids, both days" -> "each kid had both" (F01: within-subject; nothing about days).
  - Labels on a dark ink plate (this film's `families/mechanism.tsx`); "Mum's rating" moved to the top centre
    (y 0.12), clear of the dashed sight lines.
  - Calendar pages centred on the frame (x 195-885, pageW 320) and labels re-placed; caveat row centred (x 540 ±
    277, boxes 164 wide).
  - "Told sugar-free" vs bubble: bubbles 30 px lower; told headline shortened to "Same cup, two labels" (one line).
  - Caption keyword colours removed (one accent per scene: the picture's/headline's).
- Render 3 (1390 f, 46.33 s): qa 18 pass / 6 warn / 0 fail; visual_check 6/6; -14.2 LUFS, -2.2 dBTP, 24.4 MB; proxy
  9.7 MB (-14.2 LUFS, -1.7 dBTP). Cover 3.0 s. Stills, final-sheet, mute sheets remade.
- 2026-12-14 delivered: render checkpoint posted (v1, git 49cabf2, 46.3 s, -14.2 LUFS / -2.2 dBTP, qa-render 21 pass
  6 warn 0 fail, visual score 12/14 after r1 8/14), cover at 3.0 s, caption.md, hashtags mythbusting, parenting,
  psychology, sciencefacts. Scorer r2 said the cup-tip reveal (line 7) is never seen: checked frames 27.0-28.5 s,
  both cups show the teal cube; it is there. Not queued or posted (Broadcast decides).
- 2026-12-14 render redo (NOTE: "#psychology repeats a word of the caption"): film unchanged (v1, git 49cabf2);
  hashtags now mythbusting, sciencefacts, momlife, nutrition. Dropped psychology (in "Child Psychology") and
  parenting ("parent" is in the caption). Rule for next time: no hashtag that contains a caption word, stems included.
  Reposting v1's upload/proxy paths got a 500 twice; re-rendered the same film (render_chunks + mix + mux, 1390 f,
  -14.2 LUFS / -2.2 dBTP, PSNR 49 dB vs v1 proxy), uploaded fresh, checkpoint 200 approved. Not queued or posted.
