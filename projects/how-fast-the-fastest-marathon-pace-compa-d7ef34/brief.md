# Marathon pace vs 100 m pace (Broadcast factory)

- Broadcast video: d7ef3430-ebfc-403f-8526-f332753f1fb6 (per-step run, no routine, no account yet)
- Genre: explainer. Style pack: `realistic-3d`. 9:16, 1080×1920, aim 30–40 s.
- Goal: reach (assumed; the brief names none).
- Voice: `r3-m02`, curious explainer (bright, late-20s male). Credit: "Voice: AI (Qwen3-TTS)".
- Music: "Floating Cities", Kevin MacLeod. Credit: `Music: "Floating Cities" by Kevin MacLeod (incompetech.com), CC BY 4.0`.
- Avatar: none.

## Idea
How fast is the fastest marathon pace compared with the fastest 100 m? The men's marathon world
record runs every 100 m in about 17 seconds, 422 times in a row. A sprint most fit adults can just
about manage once is held for two hours. Line it up against Bolt's 9.58 s: when Bolt finishes, the
marathon pace is at 56 m. Bolt is only about 1.8× faster, and he holds it for under ten seconds.

## Audience
Casual runners and gym-goers, plus anyone who has watched the Olympics 100 m. The stake is
personal: "could I run one 100 m at that pace?"

## Hook
"Can you run 100 metres in 17 seconds? Now do it 422 times."

## Facts (checked 2026-12-08)
- Men's marathon WR: Sabastian Sawe (KEN), 1:59:30, London, 26 Apr 2026, first sub-2 in a race;
  ratified by World Athletics Jul 2026 (beat Kiptum's 2:00:35, Chicago 2023).
  Sources: worldathletics.org press release "Ratified world records: Sawe, Ehammer, …" (23 Jul 2026);
  nbcsports.com/olympics/news/sabastian-sawe-marathon-world-record-london-two-hours.
- 42,195 m / 7,170 s = 5.885 m/s = 21.2 km/h = 2:49.9 per km = 16.99 s per 100 m.
  42,195 m = 421.95 × 100 m → "422 times".
- Men's 100 m WR: Usain Bolt 9.58 s, Berlin 2009 → 10.44 m/s average (37.6 km/h).
  Ratio 1.77×. In 9.58 s at marathon pace: 56.4 m.
- To verify at script stage: that 9.58 still stands (no newer 100 m WR in the Jul 2026 ratification list).

## Corrections outstanding
None yet.

## Guidance read
- `.claude/skills/broadcast-factory/SKILL.md` (full)
- `.claude/skills/video-script/SKILL.md` (Ideas, Script sections)
- Script step (2026-12-08): `.claude/skills/video-script/SKILL.md` (Script, checklist),
  `references/explainers.md`, `references/picture-first.md`, `references/hooks.json`; profile
  `profiles/video-script.md`. Bolt 9.58 confirmed still the WR (World Athletics, Sep 2026 preview).
- Visuals step (2026-12-08): `broadcast-factory/SKILL.md` (full), `animated-video/SKILL.md`,
  `styles/realistic-3d/README.md`, `references/three.md`, `characters.md`, `assembly.md`, `sourcing.md`,
  `remotion-pipeline.md`, `look-pass.md`, `templates/parts/README.md`, `review.md` (stills, motion).

## Visuals (key stills s1–s11, 2026-12-08)
- Built in the real film: `film/src/Film.tsx` (acts from `cue()`, shots, HTML layer), `film/src/Runner.tsx`
  (jointed mannequin rig: run/stand/blocks poses, grounded every frame), `film/src/Scene.tsx` (road, "your lane",
  distance strips, marks). Timing is a **stand-in** (`film/standin_words.py`, 2.7 words/s from `lines.json`):
  the render step replaces `src/words.json` with the aligned voice.
- Colours: green = marathon-record pace / Sawe (pace light, kit, counter) all film; blue = Bolt; white = clocks,
  distances, "your lane" and the ghost "you".
- Sourcing: searched Sketchfab for a rigged runner/mannequin ("664230002 Mannequin Running", CC BY, was the best
  candidate) but downloads return 401 here (no Sketchfab token in this environment), so the runners are built.
- The race (s8–s9) is a sped-up replay: Bolt's 9.58 s plays between "Race" and "only at 56", labelled
  "replay, sped up" on screen.
- Known weak spots for the render step: track→road join in s2 is abrupt (track just ends into asphalt), the far
  horizon is a flat band; the blocks pose (s6) is approximate; mannequins have no contact-locked feet yet.
