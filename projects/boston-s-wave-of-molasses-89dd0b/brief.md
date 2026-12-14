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
