# The horse that did math

Broadcast Content Factory video `e802f6ec-71fe-4e43-be1a-6a798a26afce`, routine "MonDec14" slot 6
(post at 2026-12-14 14:35 UTC, approval: auto). One session (`STEP=all`), branch `factory/the-horse-that-did-math-e802f6`.

- **Account:** @storytimescroll.ai (no avatar, no brand kit).
- **Genre:** story. **Structure:** mystery-explanation-payoff. **Hook technique:** contradiction.
- **Platform / format:** Instagram Reels, 9:16, 1080×1920, aim 30–40 s.
- **Style:** realistic-3d.
- **Voice:** r3-m02 (Man: curious explainer). Credit: "Voice: AI (Qwen3-TTS)".
- **Music:** "Dreamer" by Kevin MacLeod. Credit: `Music: "Dreamer" by Kevin MacLeod (incompetech.com), CC BY 4.0`.
- **References (routine):** three Instagram reels for style, graphics, animations, colours (not downloadable here).

## Idea
In early-1900s Berlin a horse called Clever Hans seemed to answer arithmetic by tapping his hoof. In 1907
psychologist Oskar Pfungst showed Hans failed whenever the questioner didn't know the answer or was out of sight:
he was reading tiny, unconscious changes in posture and face when he reached the right number. That "Clever Hans
effect" is one reason experiments today are run blind.

- **Audience:** curious scrollers who like odd true stories about animals and science; no background needed.
- **Hook (slot draft, H1, contradiction):** "A horse kept getting the math right without knowing any math."
- **Mystery → explanation → payoff:** a horse taps out sums in front of crowds → the test where the questioner
  doesn't know the answer, and Hans fails → he was reading the questioner's tiny unconscious cues (lean, head lift)
  → why scientists now run experiments blind.
- **Planner note (keep):** Owner was Wilhelm von Osten. Don't claim the owner was a fraud: he believed it.

## Script (2026-12-14)
- **Hook:** H1 kept, verbatim from the slot (contradiction): "A horse kept getting the math right without knowing any
  math." It survives the facts (F10: 90–100% right when the questioner knew; F08: "he can neither count, nor read,
  nor solve problems in arithmetic"). Others: H2 hidden-mechanism, H3 dated-number. Visual V1 subject-alive (hoof
  mid-tap under a 3 + 2 chalkboard in a Berlin courtyard), card "RIGHT ANSWERS. NO MATH."
- **Judge (fresh `claude -p` agent, saw only hook-types + hooks.json + approved facts):** H1 × V1 (H1 11/12, H2 9/12,
  H3 rejected 7/12 for dropping the commission's caveat). Its catch also fixed line 3 ("found no cheating", not "no
  trick"). Promise / payoff: line 10 "Hans wasn't doing math. He was reading people."
- **Structure:** `mystery-explanation-payoff` (the slot's), 11 lines, 116 spoken words, ~41 s of speech at 2.8 w/s
  (qa estimate with pauses ~46 s).
- **Facts:** the researcher was a fresh `claude -p` agent (the Agent tool wasn't available in this subagent; the CLI
  gave an equally fresh context). Every Pfungst/Stumpf quote checked verbatim in Gutenberg #33936; APA Dictionary
  and Samhita & Gross 2013 added. Dating fix: the decisive finding is Stumpf's report of 9 Dec 1904; 1907 is
  Pfungst's German book, so the voice gives no year. Von Osten is never called a fraud (line 3 "no cheating", line 8
  "without knowing it"; his belief goes in the caption).
- **qa.py --stage script:** 22 pass / 4 warn / 0 fail. Warns kept: hook first sentence 4.1 s (the slot's hook,
  both halves of the contradiction needed); length est. 46.5 s with pauses (41 s of words); no `limit` line
  (round 1 found the owner line repeated the myth, so fairness moved into lines 3 and 8 and the caption); one line
  within 10% of its word budget.
- **Reviewer rounds:** r1 (fresh agent): 0 blocking, 4 major (L1 half said, "run blind" overclaimed, owner
  introduced late, myth rejected twice), 4 minor: all fixed. r2 (new fresh agent): 0 blocking, 0 major, 7 minor;
  the cheap ones fixed after it (wording of lines 4, 7, 8, 9, 11; F25 added for "to watch the hoof"). No blocker left.
- Lexicon: Pfungst → "Pfoongst", Hans → "Hahns" (German, as English documentaries say it), von Osten → "fon OSS-ten",
  Wilhelm → "VIL-helm" (name not spoken now; kept for the caption VO if ever needed).
- Files: research.json, plan.json, hooks.json, pace.json, lexicon.json, qa-script.json, review-script.r1.json,
  review-script.r2.json, script.md.

## Corrections outstanding
v1 (render 2026-12-14): see "Render" below for what was fixed. Still open:
- Frame 0 carries two text blocks (caption line 1 above the hook card); both reviewers scored `frame0` 1. Holding the
  caption breaks `sync.captions`, so it needs a design call (fold the card into the caption, or no card on frame 0).
- Script picture gaps (visual review `script` 1): line 10 "He was reading people" has no eye close-up (wide two-shot);
  blinders read small and Hans doesn't strain to see; line 2 has no fraction board (dropped: it was cut off); the
  film ends in the lab, not on Hans. Every scene carries a headline card (the family requires one), not only lines 1, 5, 10.
- Length 48.6 s (target 42 s, `timing.total` warn). VO pace: line 9 180 wpm, lines 5/6/8/10/11 170-179 (warn).
- Motion readout: the quarter-scale preview (`npm run motion`) ran 21 min without finishing and was stopped to make
  the deadline; the render used the chunk loop without the gate. `motion-readout.json` not written (see Render).
- Look: stylised wooden-toy figures (accepted for this video).

## Style + visuals (2026-12-14)
- realistic-3d (three.js), no brand kit (pack tokens). 11 scenes, one per line: `hook` + 10 `mechanism`, each with its own
  picture in `film/src/pictures/hans/` (`world.tsx`: courtyard, Hans, people, chalkboard, crowd, lab; `scenes.tsx`: the
  eleven shots). Every scene is push; the brand wipe joins them. `npm ci && npm run build && npm run versions`: ✓ (one
  warning: length 48.3 s vs target 42 s).
- World: a 1904 Berlin courtyard (cobbles with a bump map, three brick tenement walls with 4 floors of windows, a plaster
  plinth, barrels and a cart wheel), warm low sun + sky fill over the stage's white key with shadows; a modern lab
  (pale walls, desk, monitor, binder shelf) for the payoff. Frame 0 mean luma 60.6 (≥ 20).
- Colours, one meaning each: amber (signal) = the thing to follow (the hoof's strike ring, then the questioner's gaze
  dots, lift trace and the cue line to Hans's eye); red (problem) = taps past the answer (line 5 after the 4th tap,
  blinders); blue (second) = the hidden answer (the turned card, the sealed envelope's glow); paper dots = eye level.
- Hans: built in three.js (body, neck with mane strands, head with jaw, ears, eyes, bridle, four two-part legs, tail;
  coat texture with sheen). The near forefoot is hinged at shoulder and knee: `tapping()` paws up and strikes, with a dust
  puff and a strike ring. Free sources searched first (`find_asset.py "horse" --controllable`: 37 Sketchfab models, e.g.
  #20 "Horse (downloadable)" rigged 16k tris); downloads returned 401 (no Sketchfab token in this environment), so built.
  No hero/AI assets (routine).
- People built from parts (coat, hat type, beard, spectacles, notebook, card); `lean` pivots at the hip, `lift` at the
  neck; `eyeOf()` gives the eye for gaze lines. Cast: von Osten (white beard, homburg), Pfungst (spectacles, bowler,
  notebook), the commission (officer cap, professors), a period crowd. Period types only.
- Hook: headline "Right answers. No math." with no highlight (a highlight is held back past frame 0); at frame 0 Hans is
  mid-tap under a chalkboard reading 3 + 2, crowd still; the card is fully in by ~0.9 s.
- Cards: the families require a headline on every mechanism scene, so each has a short one (≤ 4 words); the three script
  cards are lines 1, 5, 10.
- Flicker precaution: every floor 2 cm above the stage ground with a polygon offset (never coplanar); textures drawn
  once in useMemo with seeded random.
- Stills: `stills/style-hook.jpg` (frame 38, 1.27 s) and `stills/s1.jpg`…`s11.jpg` (frames 38, 194, 381, 489, 668, 800,
  935, 993, 1135, 1239, 1418), 1080×1920 JPEG via `node scripts/stills.mts --scale 1`.

## VO (2026-12-14)
- r3-m02 via `say.py --lines pace.json --lexicon lexicon.json`, then `fit_pace.py` (floor 0.85). Too fast at the floor
  after take 1: lines 1, 2, 5, 8, 11. Regenerated: line 1 with a comma after "right" (pace.json text + caption) → 164 wpm
  ✓; line 5 seed 31 → 166 ✓; lines 2, 8, 11 tried with seeds 23, 31, 101, 202 and line 8 as two sentences: every take was
  faster, so take 1 is kept. **Still above the 168 ceiling: line 2 170 wpm, line 8 180 wpm, line 11 175 wpm.**
- `vo/vo.wav` 47.9 s (`vo/assemble.py`, pauses 0.3–0.45 s); film 48.3 s (last word + 1 s). Over the ≲ 45 s aim: 116 words
  at ~162 wpm is ~43 s of speech before pauses; shortening would need a script change.
- Aligned (`align.py`) to `film/src/words.json`: the transcript matches the script word for word. Unbiased ASR (no name
  prompt) of line 4: "Then a scientist, Oskar Pfungst, tested Hans." ✓; "Hans" reads as Hans ✓.
- Takes: `vo/take1/` (first takes, raw), `take2`–`take5`, `take_s101`, `take_s202` (regeneration attempts).

## Render (2026-12-14, v1)
- Delivered: `renders/final.mp4` 1080×1920 H.264, 48.63 s, 30 fps, 1459 frames, 33.3 MB, −14.0 LUFS, true peak −2.2 dBTP;
  `renders/proxy.mp4` 720×1280, 9.6 MB; `renders/cover.jpg` = frame 60 (`cover_t_s` 2.0: Hans mid-tap under 3 + 2, card
  and caption with "right" in amber); `renders/contact_2s.jpg` (copy `stills/contact-2s.jpg`), read: scenes in order, no
  black/frozen frames, text inside the bands. Caption + hashtags: `caption.txt`, `caption.json`.
- Contrast fix (the brick): captions on a darker scrim plus a dark plate per line, lines swap hard (no ghost fade),
  unspoken words at 0.86; headlines on a dark glass panel sized to the words (template fixed too, `UPSTREAM.md`).
- Pace: line 11 failed `pace.segmentWpm` at 185 wpm (> 180). Fix without re-voicing: 0.3 s more silence at its sentence
  break (`vo/assemble.py` `INSERT`), `words.json` shifted by the same 0.3 s after 45.39 s (kept-script fix; faster-whisper
  isn't installed here, so no new ASR run), `vo_env.json` regenerated. Now 175 wpm (warn). No wording change.
- Music: "Dreamer" (incompetech, first 60 s in `film/sound/music/dreamer.mp3`), spec `beds` gain −12 → `mix.musicGap` 11.1 dB.
  SFX: 10 wipe whooshes `whoosh-fast.flac` (sfx-46, CC0); `rights.sfx` pass; spec `draft: false`.
- qa.py `sync.captions` false fail fixed in the script (it matched an earlier "the"/"Hans"; now the first three words).
- `qa-render.json` (merged with visual checks): 29 records, 24 pass / 5 warn / 0 fail. Warns: hook.firstSentence 4.2 s,
  pace.overallWpm 147, pace.segmentWpm (line 9 180, 5/6/8/10/11 170–179), timing.total 48.6 s vs 42, visual.tokenLint
  (3 rgb() in world.tsx). frame0.alive Δ 1.36 (first render 0.95 failed after the hook card was made fully settled:
  card start set to lf + 20 and frames 0–89 re-rendered with `partial.sh`). Flicker: 32 steps > 3, all inside wipes.
- Visual score (fresh `claude -p` reviewers, the Agent tool isn't available here): r1 10/14 (frame0 1, contrast 1,
  highlight 1, script 1) → fixes (one caption accent per scene; board cut off at 6 s dropped; caption plate; one-line hook
  card h2; owner card "Was it a trick?" so it doesn't answer before the voice) → r2 11/14 (contrast 1) → r3 12/14 passed
  (frame0 1, script 1). `film/visual-score.r1.json`, `.r2.json`, `visual-score.json`.
- Motion: `npm run motion` (quarter-scale preview) ran 21 min without finishing (one software-GL core) and was stopped;
  the full render ran the chunk loop without the readout gate. Readout on the full cut afterwards
  (`mc_readout.py`, camera-compensated): median 3 movers/s, p25 1.5, 42 of 47 s under 6 movers, 0 movers 42–47 s (lab)
  and at 14–15 s, 23–24 s. Accepted bars: 19–54. The film reads close to stills with a tapping hoof: the top open issue.
- Not run: mute test (no time), determinism. Renders: 3 full starts (2 stopped for fixes before finishing), 1 partial.

## Guidance read
- 2026-12-14 idea: broadcast-factory SKILL.md (from main), lab/playbook/factory-notes-script.md,
  lab/playbook/factory-notes-film.md.
- 2026-12-14 script: broadcast-factory SKILL.md §3 (script row) and §8 step 2; lab/playbook/factory-notes-script.md;
  video-script SKILL.md (Script); references/research.md, plan.md, structures.json, hook-types.md, hook-types.json,
  order.md, ear-rules.md, pacing.md, script-review.md, explainers.md, picture-first.md (§1–2, skimmed); profiles/video-script.md.
- 2026-12-14 style + visuals + VO: broadcast-factory SKILL.md §3 (style, visuals rows), §4 (The film is data, Voice),
  §8; lab/playbook/factory-notes-film.md; animated-video SKILL.md and references direct.md, motion-principles.md,
  look-pass.md, remotion-pipeline.md, families.md, three.md, sourcing.md, ai-voiceover.md; styles/README.md,
  styles/realistic-3d/README.md + tokens.json; templates/parts/README.md; profiles/animated-video.md; precedent brief
  (headphones-…-0384ff).
- 2026-12-14 render: broadcast-factory SKILL.md §4 (The render, Reports, Deliver a version) and §8 steps 3–6;
  lab/playbook/factory-notes-film.md; animated-video SKILL.md (read-before table, step 6) and references
  ai-voiceover.md, remotion-pipeline.md (template, timing spine, captions, sound events, audio, gotchas), review.md (in
  full); real-sfx references/studio-sound.md; video-script references/hook-types.md (frame-0 rules); precedent
  headphones-…-0384ff brief and scripts (mix.py, mux.sh, render_chunks.sh, flicker.sh identical here).

## Render checkpoint (2026-12-14 13:37 UTC)
Posted v1 (git f122b7b) with review.passed=false: motion low (median 3 movers/s, nearly every scene the same wide
courtyard shot), frame 0 two text blocks, no eye close-up at 40 s, small blinders at 36 s, static lab ending, 48.6 s
vs 42 s. qa 24 pass / 5 warn / 0 fail; visual 12/14. Broadcast redoes the render once with these notes as NOTE.

## Render redo (2026-12-14, attempt 2, v2)
NOTE (from the v1 review): motion median 3 movers/s, nearly every scene the same wide courtyard shot; frame 0 two text
blocks; no eye close-up at 40 s; small blinders at 36 s. What changed (`scenes.tsx`, `world.tsx`, `parts.tsx`, spec cues):
- Shots by distance: `frameOn(P, D, v, u)` moves the world to the fixed push camera (raised for the hoof: floors stay
  above the stage ground). Hook: low medium on the forefoot and the 3 + 2 board with a slow dolly; Berlin stays the one
  wide; owner and Pfungst medium (the frame travels with Pfungst's walk); "nobody" cuts medium → hoof close-up on
  "failed" (red) → the people on "So"; lean dollies from the pair to the questioner; lift is a head close-up, cut to the
  hoof on "Hans … stopped"; cues travels questioner to questioner; blinders a head close-up (leather flaps, strain), cut
  to the red hoof on "failed"; reading: the two faces, then on "reading" an extreme close-up of Hans's eye with the amber
  dots arriving and the cue lit in the eye; the lab dollies in on the envelope, the tester writes, the subject fidgets.
  New spec cues: nobody `failed`, `so`; lift `hans`.
- Motion in the world: crowd idle (weight shifts, head turns, every third gestures), horse tail swish, ear flicks, neck
  bob, pigeons that peck/hop (hook, Pfungst) and take off (Berlin on "hoof").
- Frame 0: the hook card starts arriving at 0.5 s (`textIn` lf - 15), so frame 0 carries the caption alone.
- Unchanged: VO, music, mix, captions, length (48.6 s; shortening needs a script change).
- Render: chunks of 150 at concurrency 4 (`out/run_v2.sh`, render_chunks.sh without the motion gate); the motion readout
  is taken on the full render (`mc_readout.py`), as for v1: the quarter-scale preview did not finish in 21 min last time.

### Guidance read (render redo)
broadcast-factory SKILL.md (§1–4, §8 steps 3–6); the v1 notes above; scenes.tsx / world.tsx / kit/move.ts,
motion_check.py and mc_readout.py headers; families/hook.tsx and parts.tsx (`textIn`).

### v2 result (2026-12-14 ~15:00 UTC)
- Renders: v2 full (chunks, ~22 min), v3 full after a second motion pass (crowd shift, Berlin medium-wide, Pfungst
  writes, lab gestures), then two partial fixes for `render.flicker` (in-picture hard cuts now flagged `cut: true` on
  spec cues and listed in qa-facts `cuts`; wider hoof close-ups D 3.6 and a strike-ring fade-in). Muxed at CRF 21
  (CRF 19 was 50.07 MB, over the cap): 32.6 MB, -14.0 LUFS, -2.2 dBTP, 48.63 s.
- qa-render: 18 pass / 5 warn / 0 fail (+ visual 5 pass / 1 warn). Warns: hook first sentence 4.2 s, pace, length 48.6 s,
  timing.boundaries (40.7 s eye cut mid-clause), tokenLint.
- Motion readout (full render, camera-compensated): median 10.5 movers/s (v1 3), p25 7; still under the accepted 19–54.
  Low seconds: 14–15, 22–24, 29–30, 33, 41, 46.
- Visual score (fresh agent): 11/14, not passed (safe_area 1, highlight 1, script 1). Its notes: head-lift beat crops the
  questioner at the right edge; cards in every scene; stray amber (owner's trace arc, a window); horse head intersects
  the owner; blinders read as boxes. It did not see the eye close-up: the review stills plan stops at 40.1 s and the eye
  shot starts at 40.7 s (a stillsPlan gap: in-picture cuts get no still).
- review.passed false (motion under the bar, visual 11/14). Second false: Broadcast fails the slot.
