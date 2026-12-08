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
- Render step (2026-12-08): `broadcast-factory/SKILL.md` (full), `animated-video/SKILL.md`, `references/ai-voiceover.md`,
  `references/remotion-pipeline.md`, `real-sfx/references/studio-sound.md`, `references/review.md`.

## Render v1 (2026-12-08)
- VO: `r3-m02` via `lab/voice-picker/library/say.py` (seed from the library), 11 lines, joined by `vo/assemble.py`
  (42.7 s). Whisper transcript matched the script on every line (only "9 .58" and "one hundred" spelt differently);
  words are timed onto the script's own tokens in `film/src/words.json`.
- Mix: `film/sound/mix.py` (Floating Cities +4 dB: measured 11.3 dB under the voice in 1–4 kHz; at +12 it was only
  3 dB under), 11 CC0 cues (2.6 per 10 s, `sound/cues.json`). Delivered −14.2 LUFS, −1.9 dBTP, 44 MB, 1281 frames.
- Picture: full chunked render (~17 min per 300 frames at CONC=3; the probe's 0.2 s/frame badly underestimated it).
  Fix after it: race "9.58 s" clock and "100 ÷ 56 = 1.8×" sat on the lane strips (blue on blue) → dark plates,
  partial re-render 910–1055.
- Checks: stills at every act before the render (Bolt "done" tag clipped at the left edge → hidden off frame);
  2 s contact sheet of the cut; `mc_readout.py`: median 3.5 movers/s (accepted films 11–24) — the film is one
  tracked runner per shot; slowest seconds 20–22 (Bolt set in the blocks), 30–33 (the race freeze, on purpose), 40.
  **Skipped before the render**: quarter-scale motion preview and the captionless stills mute pass (CPU time);
  both run on the full cut instead. No narration captions in this film (titles only, as on the approved board).
- Mute test on the full cut (fresh judge, frames only, 2026-12-08): every claim recovered. Flagged and still open:
  Bolt cropped at the left edge as the camera passes him (~40 s); tags "1.45 s" and "5 m" overlap at 28 s; tag
  subtitles small at phone size; the board counter restarts (hook 1→422, then 1→6, then 2→422); the finish shot
  (11–12.5 s) reads as a dark empty plain, runner cut at the right edge at 12.5 s; "2:00:00" struck-through and the
  blue "9.58 s" title are faint. ("9 58" behind the strip: fixed in the splice.) First judge run saw only black:
  `mute_sheets.py --band 0:0` bug, fixed in the template.
- Still open from the board: track→road join (s2), blocks pose approximate (s6), feet not contact-locked.
