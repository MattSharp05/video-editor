# Boston's wave of molasses

Broadcast Content Factory video `89dd0b5d-8c0d-4586-89e3-9029ecbc828a`, routine "MonDec14" slot 7
(post at 2026-12-14 19:25 UTC, approval: auto). One session (`STEP=all`), branch `factory/boston-s-wave-of-molasses-89dd0b`.

- **Account:** @storytime_scroll (no avatar, no brand kit).
- **Genre:** story. **Structure:** unexpected-fact-cause-implication. **Hook technique:** dated-number.
- **Platform / format:** Instagram Reels, 9:16, 1080×1920, aim 30–40 s.
- **Style:** realistic-3d.
- **Voice:** r3-m02 (Man: curious explainer). Credit: "Voice: AI (Qwen3-TTS)".
- **Music:** "Stay the Course" by Kevin MacLeod. Credit: `Music: "Stay the Course" by Kevin MacLeod (incompetech.com), CC BY 4.0`.
- **References (routine):** three Instagram reels for style, graphics, animations, colours (not downloadable here).
- **Hero assets:** off (routine).

## Idea
On 15 January 1919 a storage tank holding about 2.3 million gallons of molasses burst in Boston's North End, sending a
wave reported up to 25 feet high through the streets at around 35 mph; 21 people died and about 150 were hurt. The tank
had been built too thin and leaked from the start. As the evening cooled, the molasses grew thicker and trapped people,
which made rescue so hard.

- **Audience:** curious scrollers who like strange true stories from history; no background needed.
- **Hook (slot draft, H1, dated-number):** "In 1919, a wave of molasses swept through Boston."
- **Unexpected fact → cause → implication:** a wave of syrup kills people in a city street → the tank was too thin
  and leaked from day one → cold made the molasses thicken and trap people, so rescue was slow (2016 Harvard
  scale-model study).
- **Planner notes (keep):** Respectful tone: people died. Wave height and speed are contemporary reports: word them as
  "reported". Cooling-viscosity point: 2016 Harvard scale-model study.

## Script (2026-12-14)
- **Hook:** H1 kept, verbatim from the slot (dated-number): "In 1919, a wave of molasses swept through Boston." It
  survives the facts (F01 date and place, F47 the wave rushed through the North End). Others: H2 counter-intuitive
  ("Slow as molasses? … thirty-five miles an hour"), H3 gap-question ("How could a wave of molasses kill twenty-one
  people…"). Visual V1 subject-alive: street level on Commercial Street, the brown wave already surging at camera under
  the elevated railway's girders, a horse-drawn wagon in its path. Card "MOLASSES FLOOD, BOSTON 1919" (changed after the
  judge from "A WAVE OF MOLASSES": check_script.py flagged it as repeating the line).
- **Judge (fresh `claude -p` agent, saw only hook-types + hooks.json + approved facts):** H1 × V1 (H1 12/12, H2 10/12,
  H3 rejected for tone: it turns 21 deaths into a riddle). Promise / payoff: line 10 "A weak tank let the molasses out.
  The cold made it a trap."
- **Structure:** `unexpected-fact-cause-implication` (the slot's), 10 lines, 101 spoken words: ~36 s of speech at
  2.8 w/s (qa estimate with pauses ~42 s at 2.7). Chain: too-thin tank bursts on a mild January day → the wave crushes
  buildings, people, horses → after dark the air drops below freezing and the molasses thickens → people held fast, some
  rescues take hours.
- **Facts:** researcher = fresh `claude -p` agent (no Agent tool in this subagent); 46 rows, fact-check pass checked
  every approved quote verbatim in the page text fetched with curl (boston.gov, Mass Moments, AP/Insurance Journal, AIP
  release/ScienceDaily, Live Science via Fox reprint, Popular Science, History.com, Boston.com); F47–F50 added; 41 of 50
  approved. Notes: (1) wave height: 1919 papers said 30 and 50 ft, others 15 ft; 25 ft is the 2016 study's/AP's figure,
  so after review r2 the height left the voice (caption, with the range, "reported"); 35 mph is reported only (caption).
  (2) The 2016 Harvard work (Sharp, Kennedy, Rubinstein) is an APS fluid-dynamics talk, not a paper; the AIP release
  says cooling from 10 to 0 °C triples viscosity and that the spill "would have" cooled fast after sunset, "complicating
  attempts to rescue victims"; Sharp: "Temperatures dipped just below freezing the night following". Voice: "Harvard lab
  tests found chilled molasses can get three times thicker." The release's "about 11 miles per hour" is a conversion
  error (excluded). (3) "On a mild January day" heads off the false belief that the cold burst the tank. (4) "Engineers
  later found its walls too thin" attributes the cause aloud; the owners' bomb claim and Ogden's 1925 finding are in the
  caption. Settlement amount conflicts ($628,000 vs $1,000,000): not used.
- **qa.py --stage script:** 24 pass / 2 warn / 0 fail. Warns kept: hook first sentence 3.9 s (the slot's hook, verbatim);
  no `limit` line (the bomb/inquiry line was cut for length after r1; fairness is the spoken attribution "Engineers later
  found" plus the caption). check_script.py: script 0 flags; hooks 1 flag on the rejected H3 (checker quirk:
  "twenty-one" read as 20). Fixed in the checker: spoken years were summed ("nineteen nineteen" → 38); see UPSTREAM.md.
- **Reviewer rounds:** r1 (fresh agent): 0 blocking, 2 major (tank not named before its faults; "three times" without
  its condition), 8 minor: fixed (and the script cut from 123 to 101 words). r2 (new fresh agent): 0 blocking, 5 major
  (25 ft credited to "accounts"; "3×" without "can"; card "TOO THIN. TOO COLD." read as two causes; "the cold" not set up
  as night/freezing; the cause not attributed), 6 minor: all majors fixed after it (height to caption, "can get", card
  "A WEAK TANK. A COLD TRAP.", "After dark, the air dropped below freezing", "Engineers later found"), and the cheap
  minors (walls, "the rescue", January, claims on line 1). No blocker left; no third round.
- Lexicon: molasses → "muh-LASS-iz"; "nineteen nineteen" (never "one thousand…"); North End, Purity Distilling, Harvard
  (caption/picture only or plain).
- Files: research.json, plan.json, hooks.json, pace.json, lexicon.json, qa-script.json, review-script.r1.json,
  review-script.r2.json, script.md.

## VO (2026-12-14)
- r3-m02 via `say.py --voice r3-m02 --lines pace.json --lexicon lexicon.json` (take 1, all 10 lines, `vo/take1/`), then
  `fit_pace.py` (floor 0.85): slowed 3, 4, 5, 6, 10; still above 168 at the floor: 4 (173–177), 5 (195: three words, below
  qa's 4-word minimum so not measured), 10 (176). Regenerated 4, 5, 10 with seed 101 (`vo/take_s101/`; seed 31 failed on
  a Hugging Face 429): 5 and 10 came out faster (222, 211), so take 1 kept for them; line 4's seed-101 take kept because
  take 1 reads "people **in** horses" in unbiased ASR (both raw and paced) and seed 101 reads "people and horses" ✓.
  Note: `say.py --only` takes 0-based line indexes, not ids (`--only 3,4,9` = lines 4, 5, 10).
- Molasses ("muh-LASS-iz"): unbiased ASR per line heard "muh-lasses", "moolasses", "moulases", "molasses": the stress
  lands on the second syllable, as intended; not listened to (frames and measures only).
- `vo/vo.wav` 42.64 s (`vo/assemble.py`, pauses 0.3–0.5 s, longer before 5, 6, 7, 10); film 43.0 s (last word + 1 s),
  target 40 (within 15%).
- Aligned (`film/align.py`, faster-whisper small.en via `uv run --with faster-whisper`) to `film/src/words.json`: the
  transcript matches the spoken script word for word after `film/fix_words.py` (kept-script fix: ASR "1919" → two timed
  words "nineteen nineteen", "21" → "Twenty-one"). `npm run build` ✓ (10 scenes, 1289 frames).
- Captions show the caption form: template captions now take `{shown=spoken}` tokens (`{1919=nineteen_nineteen},`,
  `{21=Twenty-one}`, `{3=three}`); the check matches the spoken words, the screen shows the digits (UPSTREAM.md).

## Render (2026-12-14, v1)
- Delivered: `renders/final.mp4` 1080×1920 H.264, 43.27 s, 30 fps, 1298 frames, 37.4 MB, −14.2 LUFS, true peak −2.3 dBTP
  (mux.sh at CRF 21, as the precedent); `renders/proxy.mp4` 720×1280; `renders/cover.jpg` = frame 9 (`cover_t_s` 0.3:
  the wave already breaking over the street, caption "In 1919, a wave of molasses", before the hook card arrives);
  `renders/contact_2s.jpg` (copy `stills/contact-2s.jpg`, `stills/cover.jpg`). Caption + hashtags: `caption.txt`, `caption.json`.
- Render: chunks of 150 at concurrency 4 (`film/out/run_v1.sh` = render_chunks.sh without the motion gate, as the
  precedent), 23 min for 1289 frames; then two partial passes (`partial.sh`).
- Spec `draft: false`; SFX only `whoosh-fast.flac` (sfx-46, CC0) for 7 wipes; `rights.sfx` pass. Music "Stay the Course",
  spec bed gain −12, mix `--music-db 2` (musicGap 13.1 dB on v1).
- Before the render: captions show digits (`{shown=spoken}`, see VO); night lights blend to a blue moonlight key and fill
  (`DayLight`), the night sky tints blue (`Sky`); the chilled beaker's frost 0.45 → 0.2 so its fill shows. Still: the night
  reads as a grey dusk on the street floor, and the beakers read as dark/grey cylinders (open).
- qa v1: 14 pass / 6 warn / 4 fail. Fix pass 1: `pace.segmentWpm` line 10 181 wpm → 0.3 s more pause after "out."
  (`vo/assemble.py` `INSERT`, `film/fix_words.py` shifts later words, kept-script fix, no new ASR) → 178 max (line 4, warn);
  `timing.sfxDensity` (wipe whoosh into rescue at 19.6 s inside the sensitive toll scene) and `sound.keyWords` (whoosh into
  lab on "thicker", 27.97 s) → spec `whoosh: false` on rescue and lab (new optional scene field, film-local);
  `render.flicker` 24.4 s (my DayLight colour switched at cold 0.5 → now lerped) and 31.7 s (the 3× panel popped in one
  frame → fades in). Partial re-render 530-600, 700-760, 940-1000, 1120-1297. Fix pass 2: the 6-frame fade still
  stepped 3.1/frame at 31.8 s → 15 frames; partial 530-600, 940-1000.
- qa-render.json (merged with visual checks): 30 records, 23 pass / 7 warn / 0 fail. Warns: hook.firstSentence 4.3 s
  (slot hook verbatim), pace.overallWpm 143, pace.segmentWpm (line 4 178, line 9 173), timing.boundaries (in-picture cuts at
  9.0, 12.9, 16.1 s mid-clause), timing.minScene (0.34 s burst cuts), timing.hold (3× 1.44 s), visual.tokenLint (rgb() in
  world.tsx). frame0.alive pass (Δ 16.2).
- Motion readout (full render, `mc_readout.py`, camera-compensated): median 8.25 movers/s, p25 3.5, ≤2 movers 17 %;
  seconds under 6: 4–10 (the tank shot: one still tank under a push), 17–18 (toll, a hold on purpose), 26–28, 31, 41.
  Accepted bars 19–54: under the bar, the top open issue. `npm run motion` preview not run (time; precedent: > 21 min).
- Self-check (contact sheet every 2 s): scenes in order, no black/frozen frames, captions inside the band, digits shown.
  Frame 0: the wave already moving, one caption line, no card (it arrives at 0.5 s): passes the frame-0 rules. Open: the
  hook card covers the wave crest at 0.5–4.8 s; tank shot static 4–10 s; payoff card repeats the caption 38–43 s.
- Not run: mute test (time), determinism.
- Visual score (fresh `claude -p` reviewer; no Agent tool here): 10/14, not passed (frame0 2, safe_area 1, contrast 2,
  tokens 1, highlight 1, script 1, facts 2). Its notes: headline cards flush-left at x≈48 and close to the caption (1.5–2.4,
  39–42 s); payoff card wraps "A COLD / TRAP."; three text-box styles; two accents at 32.5 s (caption "thicker." and 3×);
  "people and horses" stills (15.5–15.9 s) show no people before the 16.1 s cut; snowbanks under "mild" (11.9 s); night
  sky still grey (25–35 s); held figures side-on with faces (35 s); tank reads as wood staves. Not fixed: both fix passes
  were spent on qa fails (broadcast-factory §8.3), so review.passed = false with these notes.
- Revisions: voice line generations 17 (10 take 1; seed 101 lines 4, 5, 10; 4 wasted on a 0-based `--only` mistake;
  seed 31 failed on HF 429), renders 1 full + 2 partial passes, fix passes 2.

## Render redo (2026-12-14, v2; STEP=render attempt 2, NOTE = v1 review notes)
Fixes (film source only; VO, words, music, cues unchanged):
- Cards: `Headline` (families/parts.tsx) centred, set low in the lead band (y ~1080, `HEADLINE_LOW`; tokens.ts is
  regenerated by the build, so the offset lives in parts.tsx), same glass card as `Panel` (one card style), and a
  two-sentence headline breaks between its sentences ("A WEAK TANK. / A COLD TRAP."). The hook card now sits under the
  wave crest; payoff shot framed higher (v 0.62 → 0.5) so the card sits under the tank.
- 32.5 s: caption "can get 3 times thicker." without the accent; the 3× panel is the only accent.
- 15.5 s: four people and a horse wagon flee ahead of the wave in the pre-cut shot.
- Snow banks only at night (`Street snow`; Set passes `cold > 0`), none under "mild".
- Night: key 0.38× and fill 0.45× at cold 1, fill ground colour to night blue, sky tint deeper (#0f1830 at 0.93),
  wharf apron darkens with cold.
- Tank: steel (metalness 0.55, roughness 0.42), smoother shell (12 segments a plate), strong horizontal lap seams with
  two rivet rows, vertical seams a faint rivet line only (the dark plate-edge lines read as wooden staves).
- Beakers: clearer glass with a rim and base, amber-lit fill with a dark surface, frost 0.1.
- Motion: tank shot 9 walkers both ways + 2 wagons; thermometer close-up breath clouds + a lantern crossing behind;
  payoff 10 lanterns moving along the street.
- Render: `film/run_v2.sh` (= render_chunks.sh, motion gate off, 150-frame chunks, CONC 4), mix.py --music-db 2, mux.sh.
- Result v2 (git eb77db5): 43.27 s, 1298 frames, 37.1 MB, −14.2 LUFS, −2.3 dBTP; qa 18 pass / 6 warn / 0 fail (fix pass 1:
  render.flicker 26.77 s, breath clouds popping in the thermometer close-up → removed). Motion median 12.25 movers/s (v1
  8.25); tank shot after a partial re-render (dolly + gull flock) 14-31 movers/s; still under 6: 8-11, 17-18, 26-28, 31 s.
- Fresh visual reviewer (subagent): 9/14, not passed (frame0 1, safe_area 1, contrast 2, tokens 2, highlight 1, script 1,
  facts 1). Open: thermometer above the freezing tick at 25.8 s; black hoops floating in the toll sky 18.7-19.3 s; hook card
  over the horse and wagon and not on at frame 0; splash drops read as beads; no chilled cue on the beakers; "3×" card
  without "can get"; uneven caption accents. Checkpoint posted 2026-12-14 ~19:00 UTC with review.passed=false (second false:
  Broadcast fails the slot). Broadcast answered approved, next_step null.
- Guidance read (v2): broadcast-factory SKILL.md (factory branch copy, full); v1 brief sections above; visual score notes.

## Corrections outstanding
(none yet)

## Guidance read
- 2026-12-14 idea: broadcast-factory SKILL.md (from main, full); precedent brief
  projects/the-horse-that-did-math-e802f6/brief.md (factory branch).
- 2026-12-14 script: broadcast-factory SKILL.md §2, §3 (script row) and §8 step 2; lab/playbook/factory-notes-script.md;
  video-script SKILL.md (Script); references/research.md, plan.md, structures.json, hook-types.md, hook-types.json,
  order.md, ear-rules.md, pacing.md, script-review.md, explainers.md, picture-first.md (§1–4); profiles/video-script.md;
  precedent files (the-horse-that-did-math-e802f6: brief, research, plan, hooks, pace, lexicon, script, qa-script,
  review r1).
- 2026-12-14 style + visuals (visuals agent): phase 1+2 read lab/playbook/factory-notes-film.md, broadcast-factory
  SKILL.md §4 and §8, animated-video SKILL.md + references direct.md, motion-principles.md, look-pass.md,
  remotion-pipeline.md, families.md, three.md, sourcing.md; styles/README.md, styles/realistic-3d/README.md + tokens.json;
  templates/parts/README.md; profiles/animated-video.md; the precedent's world/scenes/spec/brief (the-horse-that-did-math).
- 2026-12-14 VO + render: broadcast-factory SKILL.md §4 (all: Voice, Music, The film is data, Measured checks, Reports,
  Deliver a version) and §8 steps 3–6; lab/playbook/factory-notes-film.md; animated-video SKILL.md (read-before table,
  step 6) and references ai-voiceover.md, remotion-pipeline.md, review.md (in full); video-script
  references/hook-types.md (frame-0 rules); precedent the-horse-that-did-math-e802f6 brief (VO, Render, Render redo, v2
  result) and vo/assemble.py, mix.py, mux.sh, render_chunks.sh.

## Render checkpoint (2026-12-14 17:55 UTC)
Posted v1 (git 7fb3ac0) with review.passed=false: motion median 8.25 movers/s (bar 19–54; tank shot 4–10 s nearly
still), visual score 10/14 (cards flush-left near captions, payoff card wraps, two accents at 32.5 s, "people and
horses" over no people at 15.5 s, snow under "mild", night reads as dusk, hook card over the crest, tank reads as wood
staves, beakers hard to read). qa 23 pass / 7 warn / 0 fail; 43.3 s, −14.2 LUFS, −2.3 dBTP; cover t 0.3 s; caption +
4 hashtags in caption.json. Broadcast answered `approved, next_step null`; per §8.3 a false review makes it redo the
render once with these notes as NOTE.
- Guidance read (orchestrator): broadcast-factory SKILL.md (main, full); lab/playbook/factory-notes-film.md;
  video-script references/hook-types.md (frame-0 rules); precedent brief (the-horse-that-did-math-e802f6).
