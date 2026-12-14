# Chameleons aren't hiding

Broadcast Content Factory video `4fc8341b-c8ad-4d83-aeea-dfd2f43462c7`, routine **MonDec14** (slot 10, auto approval,
post at 2026-12-15 00:10 UTC), account **@storytimescroll.ai**. Genre: myth-buster. No avatar. Hero assets off.

## Idea
Chameleons mostly change colour to signal to other chameleons and to manage temperature, not to match what they sit
on; their resting colours already blend in. A 2015 study of panther chameleons (Teyssier et al., Nature
Communications) found they shift colour by changing the spacing of tiny guanine crystals in skin cells called
iridophores, which changes which light colours reflect. Show a calm green chameleon flaring bright when a rival
appears.

Facts to check in research: Teyssier et al. 2015 (Nat Commun 6:6368), panther chameleon *Furcifer pardalis*, mostly
adult males, the lattice of guanine nanocrystals tunes reflected wavelength (excited: spacing grows, reflects longer
wavelengths); Stuart-Fox & Moussalli 2008 (PLoS Biology, dwarf chameleons: colour-change ability tracks social
signalling, not background matching); thermoregulation (darker when cold). Don't overclaim "never camouflage".

## Audience
Scrollers who "know" chameleons blend into their background. No biology background. They should feel the myth
break, see the rival-display moment, and leave with one clean picture of the crystal mechanism.

## Hook (slot H1, technique `refutation`)
"Chameleons don't change color to match what they're sitting on."

## Structure
`misconception-correction-demo`. Planner notes: refutation arm (3 of 10); source Teyssier et al. 2015; avoid any
repeat of the octopus-camouflage film's angle.

## Style, voice, music
- Style pack: `realistic-3d`. No brand kit in the brief (pack tokens).
- References (style, graphics, animations, colours): three Instagram reels in the routine (not downloadable here).
- Voice: `r3-m02` (curious explainer). Credit: Voice: AI (Qwen3-TTS)
- Music: "Immersed", Kevin MacLeod. Credit: Music: "Immersed" by Kevin MacLeod (incompetech.com), CC BY 4.0

## Rules
Never queue or post. Hero assets off. Published SFX: CC0 sfx-29–61 or synthesized only. Length aim 20–45 s.

## Guidance read
- Idea step (2026-12-14, main session): `.claude/skills/broadcast-factory/SKILL.md` (all, from main); sibling
  routine project `factory/two-trains-and-a-fly-cf7f82` brief (process notes, known checker quirks).
- Script step (2026-12-14, script subagent): `.claude/skills/broadcast-factory/SKILL.md` (s3 `script` row, s8 item 2),
  `lab/playbook/factory-notes-script.md`, `lab/playbook/contracts.md`, `profiles/video-script.md`,
  `.claude/skills/video-script/SKILL.md` (Script) and its references `ear-rules.md`, `hook-types.md`,
  `hook-types.json`, `research.md`, `plan.md`, `order.md`, `structures.json`, `pacing.md`, `script-review.md`,
  `picture-first.md`, `explainers.md`; `animated-video/styles/realistic-3d/README.md` (first part, for the visual
  hooks); worked example `factory/two-trains-and-a-fly-cf7f82` (script-step files). No Agent tool in this subagent:
  research (quote-checked at PMC and National Geographic), hook judge and the script review were done in the same
  session, not by fresh subagents (`review-script.selfcheck.json`).

## Outstanding corrections
None yet.
- Script v2 (main session, 2026-12-14): fresh hook judge + reviewer r1 (`review-script.r1.fresh.json`, 0 blocker,
  3 major, 3 minor). Applied: slot hook kept word for word (fallback condition: L2 "Mostly" follows with no pause
  > 0.3 s, L9 keeps "or hide"); length cuts L3/L4/L7/L8/L10 (95 words); L4 drops "iridophores" (post caption only);
  L6 "so"; L8 "dwarf chameleon species, the biggest changers". qa script 23 pass · 3 warn · 0 fail.

## Guidance read (style + visuals, 2026-12-14, film subagent)
`.claude/skills/broadcast-factory/SKILL.md` (s3 `style`/`visuals` rows, s4 "The film is data"); `lab/playbook/factory-notes-film.md`,
`lab/playbook/contracts.md`; `animated-video/SKILL.md`, `references/direct.md`, `motion-principles.md`, `remotion-pipeline.md`,
`families.md`, `three.md`; `styles/README.md`, `styles/realistic-3d/README.md` + `tokens.json`; `templates/parts/README.md`
(realism kit not used: hand-built canopy without grass scatter); `video-script/references/picture-first.md`, `hook-types.md`
(frame-0 rules); this project's brief/script.json/script.md/hooks.json (`selected` + conditions)/plan/pace/research/lexicon;
worked examples `factory/the-horse-that-did-math-e802f6` (film copied from it) and `factory/two-trains-and-a-fly-cf7f82`
(mux.sh, caption scrim fix, settled hook card) incl. their brief notes.

## Style + visuals notes (2026-12-14)
- Film: `film/` copied from `factory/the-horse-that-did-math-e802f6` (it carries the newest template fixes: headline on
  dark glass, caption plate + darker scrim, hard caption swaps, `cut` cues in qa-facts, h2 hook card, visual_check merge
  that keeps qa.py's visual records), plus two-trains' `mux.sh` (CRF/MAXRATE) and two-trains' caption scrim from frame
  0 (ported into `src/kit/captions.tsx`). Hook card `textIn` back to settled at frame 0 (`families/parts.tsx`): the
  judge's condition wants the card at frame 0; the first caption fades in at 0.08 s (stand-in first word 0.2 s), so
  frame 0 carries the card alone. Render step: if the real voice starts before ~0.15 s, frame 0 will show card +
  caption (the horse's v1 review note); pad the VO start to >= 0.2 s.
- Spec: `film/src/spec.json`, 10 scenes (hook spans lines 1-2: no wipe between them, judge's honesty condition), one
  picture each from `src/pictures/cham/` (`world.tsx`: canopy, branch, procedural chameleon with a uniform-driven skin
  shader, dwarf variant, skin cutaway; `scenes.tsx`: the ten pictures). Stand-in words at 2.8 w/s from
  `film/standin-lines.txt` (39.0 s, 1171 frames); the real voice re-times it (`align.py` -> `src/words.json`, `npm run build`).
- Cards are sentence case ("Not matching the branch", "A message, not a disguise"): in caps the hook card wrapped to
  two lines at h2 (judge: one line). Mechanism headlines are required by the schema; kept to 2-5 words.
- Colour language: amber (`signal`, also the wipe) = the display (flare, redder reflected light); leaf green = calm;
  blue-green = the rival; the dwarfs use their own grey-green -> pink-orange.
- No numbers on screen (0 in qa-facts). Lexicon unchanged. Hero assets not used.
- Render notes: realistic-3d stage with a camera-space `Rig` (world.tsx): backdrop at 5.6 m writes depth so the stage
  floor never shows; no shadows/grass, so expect well under 1 s/frame on 4 cores (stills ~1.5 s each incl. masks).
- Stills: `stills/style-hook.jpg` (1.5 s, hook beat) and `stills/s1.jpg`..`s10.jpg` (one per scene, 1080x1920, frames
  200, 297, 404, 476, 552, 667, 728, 874, 975, 1159 on the stand-in timing); `stills/review-sheet.jpg` = the review
  sheet from `node scripts/stills.mts --masks` (21 stills in `film/out/review/`, git-ignored). `visual_check.py` on the
  stills: contrast worst 10.5:1, safe area 0 outside, text <= 34 chars/scene, token lint 0 (flashing needs a render).
- Not done here: motion preview (`npm run motion`), determinism, mute test, fresh visual score: render step.
