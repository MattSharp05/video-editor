# Factory notes: the film foundation (2026-12-13)

For whoever updates `.claude/skills/broadcast-factory/SKILL.md` and Broadcast's `docs/factory-api.md` (this build did
not touch either). What the factory's style, stills, render and revise steps must do with the new template, and what
they send. Shapes: [contracts](contracts.md). Details: animated-video `references/remotion-pipeline.md` (a video is
data), `references/families.md`, `references/review.md` (review stills, visual checks, scored visual review).

## Before the film exists (style / stills steps)

- Save the account's brand kit from the brief (`video.brand`, ADR 0011) as `film/src/brand.json` unchanged; set
  `spec.brand` to its name and `spec.style` to the chosen pack. No kit: the pack's tokens are used.
- Write `film/src/spec.json` from the script: one family per beat, numbers only as `{text, value, claim, word}` with
  claim ids from `research.json`. A beat no family fits gets a picture in `src/pictures/`, never a new layout.
- Before the voice: `python3 standin_words.py --script ../script.md` (stand-in timings, labelled). After it:
  `align.py` writes `src/words.json`; `npm run build` re-times everything.
- `npm run build` must print ✓. A ✗ is fixed in the spec (never by loosening the schema); its messages go in the
  revision log note if the step had to retry.

## Render step

Run, in `film/`:
1. `npm ci` (exact pins), `npm run build`, `npm run versions`.
2. `node scripts/stills.mts --masks` → `out/review/sNN.jpg`, `sheet.jpg`, `stills.json`.
3. `npm run render` (or chunked for heavy 3D), then the project's loudness/mux step to `renders/final.mp4`.
4. `python3 ../../.claude/skills/video-script/scripts/qa.py --project .. --stage render`.
5. `python3 visual_check.py --video ../renders/final.mp4 --merge ../qa-render.json`.
6. A fresh agent scores the stills (`review.md`, scored visual review) → `film/visual-score.json`.
Fix every `fail` and every visual score under 12/14 or with a 0 before posting the checkpoint (routine videos: a fail
that survives two fix passes is reported, and Broadcast skips the slot per the skip rule).

Send with the render checkpoint / `POST /versions`:
- `qa`: the `checks` of the merged `qa-render.json` (≤ 80 records; categories include `visual`);
- `visual_score`: `visual-score.json` as written;
- `stills`: upload each of `out/review/stills.json`'s files (≤ 40) and send `{url, t_s, caption}`;
- `contact_sheet`: the uploaded `out/review/sheet.jpg`;
- `revisions`: renders, fix passes and the reason of each (a validator or check id).

## Revise step

Change `spec.json` (text, family, words) or the picture, never times; `npm run build` re-times. Re-render only what
changed when the timeline did not move; re-run 2–6 and send the new version's records and stills.

## Sound

`film/sound/cues.json` is written by the build: a wipe whoosh 4 frames before each cut (`gen: "wipe"`, source from
`tokens.audio.whoosh`) and each scene's `sfx`. The mix step reads it; a published video uses CC0 sounds (sfx-29 to
sfx-61), Matthew's own, or synthesized ones, and `whoosh-fast.flac` is sfx-46 (CC0, qubodup on Freesound), so it may be published.
