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
- VO pace: lines 2 (170 wpm), 8 (180), 11 (175) still above the 168 ceiling after regeneration; listen to them.
- Length 48.3 s (aim ≲ 45 s; target_s 42).
- Look: Hans and the people are stylised primitives (read as carved/toy figures, not photoreal); no rigged sourced horse.
- Headlines sit over brick and windows with no panel; contrast not yet measured (`npm run visual`).
- Motion readout, determinism and visual checks not run yet (render stage).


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
