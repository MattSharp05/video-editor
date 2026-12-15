# Review: measured checks, visual checks, motion, judges, stills, fact-check, mute test, restart

**Before every full render, in order** (each links its section; s2-buffon-matches missed one of these after a merge
because they live in four places):
1. [stills](#stills-before-renders) at every beat's start, key word and end; the board judged by a fresh agent;
2. the [mute test's stills pass](#mute-test) on captionless stills;
3. a quarter-scale preview through `motion_check.py` ([motion](#motion));
4. `render_chunks.sh` with `PROBE=` on the heaviest shot (it refuses to start without one).
Spec films (template since 2026-12-13) replace step 1 with [review stills](#review-stills-spec-films) and add the
[visual checks](#visual-checks) and the [scored visual review](#scored-visual-review) before the render goes out.
After it: [flicker scan](#temporal-checks), frames either side of each cut, the mute test on the real render,
`motion_check.py` again on the full cut (s2-buffon-matches: the preview passed an ending the full cut flagged as a 2 s hold),
and the [measured checks](#measured-checks-qapy) (`qa.py --stage render`).

## Measured checks (qa.py)

"Measure with code, judge with Claude" (Explainer Playbook ch 2). What a number can settle, `qa.py` measures; the
judges below take the rest. Rates and density rules: [pacing](../../video-script/references/pacing.md).

1. Spec films: `npm run build` writes `film/qa-facts.json` and `film/sound/cues.json` from the spec's timeline; skip
   to 2 (a missing file is a `warn` record, `inputs.qaFacts` / `inputs.cues`). Hand-built films: write `film/qa-facts.json` from the timeline (the same beats the film uses, so it can't drift): `fps`, `cuts`
   (every hard cut and scene-family transition, in seconds), `numbers` (`{text, in, next, key}`: when each on-screen
   number appears and when the next element arrives; `key` for the hook's or payoff's number), `keyed` (`{at, word,
   after, what}`: each animation start that answers a word), `captions` (`{in, out, text}` per caption line) and
   `sensitive` (`[[from, to]]`: a scene with no sound effects: injury, grief, a medical moment). Mark sounds keyed
   to a word in `sound/cues.json` with `"word"` (and `"after"` for a word said twice), and beds with `"bed": true`.
   Optional keys the render checks read (both kinds of film): `labels` (`{text, in, next}`, held like numbers),
   `holds` (`[[from, to]]`: a still picture on purpose, exempt from `render.dead`), `key_words` (`[{word, after}]`),
   `kind` (`explainer` | `app-reel`, the density row below) and `draft: true`. A pace.json line may list its key
   words as `"key": ["tides"]`. For `mix.musicGap`, write the stems before the final mix: voice and ducked music
   as `film/sound/work/stem_voice.wav` and `stem_music.wav` (`projects/moon-tides-01/film/sound/mix.py … stem`).
2. Run it on the final render:
   ```bash
   python3 .claude/skills/video-script/scripts/qa.py --project projects/<slug> --stage render [--draft] [--kind app-reel]
   ```
   It writes `projects/<slug>/qa-render.json`: one record per check, `{id, category, status, measured, threshold,
   note}`. Without `cuts` it finds them by scene detection. `--draft` marks a draft render (sfx-01…28 then warn);
   `--stem-voice` / `--stem-music` point at stems elsewhere. A missing input is a `warn` under the check's own id.
3. Fix every `fail` and render again. Factory videos send the records with the render (broadcast-factory).

| Check | Rule | Status |
|---|---|---|
| `pace.overallWpm`, `pace.segmentWpm` | 150–165 overall; a line ≤ 170 (questions, payoff, sign-off ≥ 120) | warn; fail above 175 overall / 180 a line |
| `pace.density`, `pace.rest`, `pace.loop`, `pace.midLoop` | as at the script stage, on the real times | as there |
| `timing.lastWord` | the last word ends ≥ 0.3 s before the end | fail |
| `timing.boundaries` | a cut on a sentence boundary or a pause, never inside a word | fail inside a word; warn mid-clause |
| `timing.minScene` | ≥ 1 s between cuts | warn |
| `timing.hold` | every on-screen number or label stays ≥ 1.5 s before the next element (one value, 2026-12-14) | warn |
| `sync.keyedEvents` | a keyed picture or sound within ±3 frames of its word | warn; fail beyond 6 or a word never said |
| `sync.captions` | a caption line on screen no later than its first word | fail |
| `timing.sfxDensity` | ≤ 4 one-shots in any second, none in a sensitive scene; per 10 s at most the film kind's number below | fail; warn |
| `sync.transitionWhoosh` | a cut's whoosh starts 4 frames before it | warn |
| `timing.total` | within 15% of the target | warn |
| `sync.transcript` | ASR `words.json` says the spoken lines (pace.json `text`) word for word: 0 differences after normalising case, punctuation, hyphens, apostrophes, digits ("20%" = "twenty percent", "2014" = "twenty fourteen" when the script says it so) and lexicon words (the key, its `say`, or a `"heard": [...]` form) | fail, listing each difference |
| `mix.musicGap` | voice stem minus music stem in the 50 ms windows inside spoken words: 10–12 dB | pass with a note at 8–10 / 12–14; warn outside 8–14; fail beyond 20 dB (inaudible: Moon tides v1 measured 46) or below 0 (music over the voice) |
| `sound.keyWords` | no one-shot (beds excluded) starts inside a key spoken word ± 2 frames. Key words: the words qa-facts `keyed` events land on, qa-facts `key_words`, pace lines' `key`. A sound keyed to that same word (`cues.json` `word`) is its answer and exempt | fail |
| `render.dead` | `blackdetect` (pix_th 0.10) / `freezedetect` (−60 dB) runs ≥ 0.5 s outside qa-facts `holds`; `silencedetect` (−50 dB) runs ≥ 1 s | fail; warn with no audio stream |
| `frame0.alive` | frame 0 not black (mean luma ≥ 20) or near-uniform (luma std ≥ 5), and frame 6 differs (mean \|Δ\| ≥ 1.0 at 270 px wide; the accepted bars measure 3.3 and 7.0) | fail |
| `render.flicker` | a frame-to-frame step in mean luma > 3.0 only within ± 1 frame of a qa-facts cut, or inside its wipe (cut … cut + `wipes.frames`). Calibrated on `library/bars/`: every step > 3 there was a cut, the largest other 2.6 | fail |
| `rights.sfx` | no cue uses sfx-01…sfx-28 (unverified rights in video-edit's `catalog.json`), matched by id in `src`/`note` or by file name (a same-named file with another sha256 is not it) | fail; warn on a draft (`--draft`, qa-facts `draft: true`) |

**One value each** (`render_checks.py` `HOLD_S`, `SFX_PER_S`, `SFX_DENSITY`; the rule audit found four density
numbers and two holds). Labels and numbers: **1.5 s** on screen before the next element. One-shots, beds excluded:

| Film kind (`kind`) | Any 1 s | Per 10 s, warn above |
|---|---|---|
| `explainer` (voice-led, music bed; the default) | 4 | 5 (Grand Canyon 01 ran 2.7) |
| `app-reel` (UI or screen reel, the sound carries the taps) | 4 | 7 |

real-sfx's critique scores weighted gestures (3–9 per 10 s) on its own scale; the table above is the studio's gate.
Run `python3 .claude/skills/video-script/scripts/test_render_checks.py` after changing a render check (synthetic
ffmpeg clips; no network).

## Motion

Stills can't show the difference between a second where one thing drifts and a second where many
things transform, so check motion moving, or as strips of consecutive frames.
- **Required before every full render** (bar films: quarter-scale accepted films in `library/bars/`, committed
  because renders are git-ignored and cloud sessions had none; turbulence-seat-01 and both s3 films skipped this check
  for that reason): a quarter-scale preview (`npx remotion render ... --scale=0.25`) checked
  with `motion_check.py` against an accepted film; redesign flagged seconds ([a movie, not a presentation](motion-principles.md)).
  Moon tides 01 skipped this and shipped 14 slide-like seconds the tool would have flagged; s2-monty-hall skipped it
  (no bar MP4 in the container, no scipy) and its key picture held still for 3 s until the mute test, after the full
  render. With no accepted film at hand it still runs and flags holds. If it can't run, write "motion check skipped"
  and why in the brief's checks before starting the full render.
- **Look for holds:** stretches where the voice explains and the picture only drifts or pans. In
  two rejected explainers the composition stayed nearly unchanged three to four times as often as
  in the film they were measured against.
- **Each beat has an event.** Secondary action it causes and the place's own life make it physical; the camera
  stays on its push or pan.
- **Scenes change only at the brand wipe** ([motion principles](motion-principles.md)). A dissolve, fade, dip,
  fly-through or hard cut between scenes is a bug; code-history-01 shipped six dissolves as "stand-ins" that were
  never replaced.
- **Effects are punctuation:** tied to an event, brief, the hero kept in view.
- No bar film on disk (cloud sessions: renders are git-ignored)? Read the cut's own readout
  (`templates/remotion-film/mc_readout.py CUT.mp4`) against recorded medians of accepted films: Grand Canyon 01 11
  movers/s, Lightsaber 01 20, Octopus 01 24.5; redesign any second under ~6 unless it is still on purpose.
- `uv run --with numpy --with scipy python templates/remotion-film/motion_check.py film CUT.mp4 [--bar BAR.mp4|BAR.json]`
  counts separately moving things second by second against a film the user accepted and writes frame strips of the
  stillest seconds; without a bar it flags holds only. Renders aren't committed, so save an accepted film's numbers
  with `motion_check.py readout FILM.mp4 BAR.json` and commit the JSON. Read it as a diagnosis, then fix with better
  pictures.
- When a film reads flat beside its anchor, put matched beats side by side at the same size and
  measure what differs: near-flat and near-black area, edge density, chroma, repeated frames
  (perceptual hash), camera movement versus objects moving.

## Temporal checks

On each shot's fastest second, and on every 3D shot. When a tool can play the shot, watch it at
full speed first. Then:
1. **Consecutive frames.** Tile one second around the fastest motion: one second is `fps` frames
   from frame `start_s × fps`; at 24 fps, seconds 2–3:
   `ffmpeg -i shot.mp4 -vf "select='between(n\,48\,71)',scale=480:-1,tile=6x4" -frames:v 1 -fps_mode vfr sheet.png`
   (at 30 fps, `between(n\,60\,89)` and `tile=6x5`). Look for popping detail, sliding contacts,
   crawling shadow edges and textures swimming across surfaces.
2. **Flicker.** Mean brightness per frame:
   `ffprobe -v error -f lavfi -i "movie=shot.mp4,signalstats" -show_entries frame_tags=lavfi.signalstats.YAVG -of csv=p=0`.
   A one- or two-frame jump that the camera, objects and light don't explain is worth finding in
   the frames. In a film with cuts the expected steps are at the CUT times; any other jump, and a
   one-frame bounce anywhere, is a bug (a state switching a frame early, the camera clipping a
   surface). Common causes: a shadow camera that moves with the view, noise that changes every
   frame, per-frame denoising.
3. **Determinism.** Render a few frames twice and compare `ffmpeg -i a/%04d.png -f framemd5 -`
   with the same for `b/`. A difference points at an unseeded random value, a clock or a late
   texture (GPU path tracing and denoisers can also differ slightly); look before calling it a bug.

`templates/remotion-film/flicker.sh VIDEO [threshold]` prints every step in mean luma with its time (the one-liner's
CSV has trailing commas); compare the steps with the film's CUT times and look at a strip of frames around any other.
A camera turning from a dark side to a lit wall also steps over 3-5 frames: check before patching.

These are screening, not pass marks.

## Judges

Independent fresh agents judge a render against the current brief and platform, extracting frames
themselves and relating them to `words.json`. Useful output: issues with time ranges and fixes,
plus what to keep, so fixes don't break what works. Between them, cover:
- **Motion:** on-model consistency, acting, continuity across cuts, broken frames, a presenter's
  eyeline at every cut.
- **Story and ideas:** does frame 0 stop the scroll, scored against the
  [frame-0 rules](../../video-script/references/hook-types.md#the-frame-0-rules) (subject already moving, one point of
  change, one card read in under a second, words and picture on the same thing) and does the film pay off the hook's
  promise (`hooks.json`); can a newcomer retell what physically
  happens in each line with the sound off; which pictures would a viewer share, and which are the
  literal default a better idea would beat; dead stretches.
- **Retention:** with `qa-render.json`, `pace.json` and the frames, name the second a viewer is most likely to
  swipe away and why, using the five shapes in [pacing](../../video-script/references/pacing.md#where-viewers-leave-for-the-reviewer-and-later-tracking)
  (opening cliff, mid ledge, steady leak, exit before payoff, rewatch bump); check that each line advances the chain
  or a loop, that no term is used before it is earned, and that the payoff is one idea.
- **Real-world procedures and facts in the picture:** when the film shows how to do something (CPR hand position,
  a safety step, a dose), ask the judge to check the picture against the real procedure, not only the words. On
  s1-heart-middle the board judge caught hands flat, crossed and splayed over the ribs in a film meant to be saved;
  the stills review before it had passed them.
- **Design and sound:** the bar against each shot's anchor frame, whether the accent is where the
  eye should go, safe zones, caption legibility, and the audio measured with ffmpeg (VO-to-bed
  ratio, masking, loudness, true peak, effects on their events).

Scores plateau fast and recalibrate between rounds (one film's judges stuck at 6–7 out of 10
across rework): track open issues, not the number. The top issue after a couple of rounds is
usually one only the user can decide.

**Real footage:** each real clip must show what the words over it claim. A fresh agent checking
frames it extracts itself, through the crop actually used, catches what descriptions hide: on one
film a crop centred on the wrong rocket stage, misspelled creator handles, and a borrowed clip's
trailing frames.

Breakages to look for on every contact sheet: limbs lost when a shot is cropped, ghosting from
opacity fades, recurring entities changing scale, an empty first frame after a canvas mounts, and
a blurred or unstable final frame.

## Assembled assets

Every assembled asset: the joint check passes (no declared joint gap over tolerance, the contact graph is one
piece) and its colour-per-part turntable sheet plus a close-up of every joint were read before boarding: no
floating, cut-off or offset part from any angle. How: [assembly](assembly.md). A frame review that asks only
whether a shot reads misses this (Dream brain 01 v1: a floating neck and a spinal cord off the brainstem).

## Stills before renders

A full render costs tens of minutes (Grand Canyon 01: 36 min for 77 s of 3D); a still costs
seconds. Before each full render, render stills from one bundle (`snap.sh`, at 0.4–0.5 scale for
layout) and read them as a contact sheet: each beat's first frame, middle and last frame, not only
the approved key frame. A camera that moves between keys reframes the shot on the way; on
code-history-01 every key frame was approved, yet all three problems in the first cut (an arm's
open sleeve end, two captions over screen text) sat in beat openings nobody had looked at.
On Grand Canyon 01 about 20 problems were caught this way (a reversed river, labels off screen,
an invisible flash flood, a caption wrapping, a camera inside the ground), before and after the
first full render. Check finish at full size on the beats that carry the look.

Two blind spots of stills taken at round seconds (Octopus 01, ~45 min of re-render):
- **Take a still at every claim's key word** (its time in `beats.json`), not every N seconds: a line-up of three
  colour sacs read as nothing at its key word, but no round-second still fell inside the 2 s it was on screen.
- **Check the camera between its keys.** A key still shows where the camera is, not what it flies through to get to
  the next key: Octopus 01's move to a dish passed through a brain coral, then a branching coral, and no key still
  showed either. For every camera segment, render stills at 1/4, 1/2 and 3/4 of the way, or test the sampled path
  against each prop's bounding sphere in code (distance > radius + near plane) and move the key or the prop.

## Review stills (spec films)

`npm run stills` renders the fixed points from one bundle (`stillsPlan` in `src/spec/check.ts`): frame 0, each scene's
text 45 frames after its wipe, each scene's midpoint, every anchored element 24 frames after its word (it has landed),
and 30 frames before the end (at most 40). It writes `out/review/sNN.jpg`, `stills.json` ([{file, frame, t_s,
caption}]) and `sheet.jpg`, the `stills` and `contact_sheet` a factory version uploads (contracts.md). `--masks` also
renders each still with text hidden and with key graphics hidden, for the visual checks. Read the sheet before any
full render: every still, not only the first.

## Visual checks

`npm run visual` (`python3 visual_check.py [--video out/film.mp4] [--merge ../qa-render.json]`) measures what a number
can settle on the stills (with masks), the render and the source, and writes `<project>/qa-visual.json` in the check
record format (category `visual`); `--merge` puts them into `qa-render.json` so one report goes with the version.

| Check | Rule | Status |
|---|---|---|
| `visual.tokenLint` | no hex colours, `rgb()` or px sizes typed in scene code outside `src/brand/` (a `lint-ok` comment with the reason exempts a line) | warn |
| `visual.contrastText` | text ≥ 4.5:1 against what is behind it, on every still | fail |
| `visual.contrastGraphics` | key graphics (`qa-graphic`) ≥ 3:1 | fail |
| `visual.safeArea` | every text pixel inside the Reels safe area | fail |
| `visual.textLength` | ≤ 60 characters of on-screen text per scene | fail |
| `visual.flashing` | ≤ 3 flashes in any second (WCAG 2.3.1), on the render | fail |

A missing input (no masks, no render, no qa-facts.json) is a `warn`. A contrast fail mid-wipe is real: the reader
sees that frame too; fix the colour, not the still.

**Code and spec checks before any still** (since 2026-12-14; every computable rule of the rule audit is a check). They
run in `npm run build` (so `npm run stills` and `npm run render` refuse a film that fails) or as their own scripts;
details in the [pipeline](remotion-pipeline.md#a-video-is-data-specjson):

| Check | Rule | Where |
|---|---|---|
| lint | no `Math.random`, `Date.now`, `performance.now`, crypto random or `new Date()` in `src/`; no component defined inside another (`react/no-unstable-nested-components`) | `npm run lint`, build step 0 |
| cards | every on-screen text ≤ 6 words | validate |
| hook card | scene 1 is a `hook`: its headline is on screen at t = 0 | validate |
| bands | captions only in y 250–470; the lead, labels and every card inside x 60–1020, y 520–1500 (tokens `bands`), at every sampled point of the camera move | validate (`src/spec/layout.ts`) |
| 3D | camera distance > prop bounding radius + near plane at 21 points of every move; ≤ 300k triangles per object (a `.glb` declares its count; the real count is read from the file) | validate |
| cut hygiene | at every wipe the incoming scene appears on the cut frame and never samples a frame before it (twos included); the outgoing scene and the bar leave exactly 15 frames later | `npm run test:cuts` |
| determinism | three frames rendered twice in two browsers match by framemd5 | `npm run determinism` |
| motion readout | a fresh quarter-scale readout (camera-compensated `motion_check.py`), passed or accepted with a reason | `npm run motion`; `npm run render`, `render.sh` and `render_chunks.sh` refuse without one |

## Scored visual review

After the visual checks pass, a **fresh** agent that did not build the film scores the review stills (the sheet and
the full-size stills), the spec and the script, 0-2 on each item, and writes `film/visual-score.json`:

| Item | 2 | 1 | 0 |
|---|---|---|---|
| `frame0` | frame 0 shows the subject already moving and the claim readable | readable but static or slow | blank, a title card, or unreadable |
| `safe_area` | nothing that matters under the Reels UI or the caption band | a label grazes an edge | text or the lead hidden |
| `contrast` | every word easy to read at phone size | one hard spot | text lost on its background |
| `tokens` | colours, type and spacing look like one system (the brand's) | one stray colour or size | looks hand-styled per scene |
| `highlight` | one accent per scene, on the thing that matters | two accents, or on the wrong word | no accent or accents everywhere |
| `script` | each still shows what its line says, in order | one still off its line | pictures don't follow the script |
| `facts` | every number on screen matches its claim and the voice | a rounding or label mismatch | a number with no claim, or wrong |

```json
{"scores": {"frame0": 2, "safe_area": 2, "contrast": 2, "tokens": 2, "highlight": 1, "script": 2, "facts": 2},
 "total": 13, "passed": true, "notes": ["s07: two accents in the comparison"]}
```

`passed` = total ≥ 12 of 14 and no 0 (the `visual_score` shape in `lab/playbook/contracts.md`). When the account has
a brand kit with **reference stills** (Broadcast `video.brand`), the reviewer also puts each reference still beside the
closest review still and notes in `notes` where the film's palette, type, signature or treatment drifts from it
(drift lowers `tokens`). A version that does not pass is fixed and re-scored by a new fresh agent, not by the builder.

## Fix by partial re-render

After the first full render, fix a problem by re-rendering only its frame range
(`npx remotion render … --muted --frames=A-B`), splicing it into the silent master over exactly
those frames, checking the total frame count, and muxing the mix back on with `-c:v copy`. Grand
Canyon 01 fixed three problems in 2–10 min each instead of a 36 min re-render. Check the frames
either side of each seam. Check the fix on one `npx remotion still` of its busiest frame first: a
label enlarged for a mute-test fix collided with its neighbour and cost a second pass (s4-sinkhole).
The full method is in
[splicing](handoffs.md#splicing-new-parts-into-a-finished-film).

## Fact-check

Before the board, a fresh agent checks every claim the film makes, spoken and on screen (labels,
numbers, captions), as worded against its sources: research that is right is often overstated in
the wording. On Grand Canyon 01 nothing was wrong but five lines were reworded ("with sand" →
"with grit", "only cuts down" → "mostly cuts down"). For a product, the source is the product's
code and screens (Trip clip 01: every toast checked against the code). Keep the table of claims
and sources in `script.md`; unverified facts stay out of the film. A count of discrete objects on
screen (marbles per tile) must be literally true; where it can't be, label the quantity ("46 %") instead.
Numbers from a simulation (a seeded random run) come from the generator the film draws with, committed and printed by
a script, before they enter the script: s2-buffon-matches' first draft quoted numbers from a throwaway snippet, the
fact-checker couldn't reproduce them, and the film's own generator gave different ones.

## Mute test

Does the picture tell the story without the voice? A fresh judge, who has never seen the script, describes the film
from frames with the narration hidden. Run it twice, and on each act as it lands when acts are built separately:

1. **On the stills, before the first full render** (the cheap pass). Render one still per second across the film with
   captions off (`--props='{"captions":false}'`; `snap.sh` or a `stills.mjs`, 0.4 scale is enough). A full render costs
   an hour on the CPU; this pass costs ~5 minutes of stills and ~1 minute of judging. Black hole 01 ran the test only on
   the first full cut: every miss it found (the flashback, the swirling gas, the stretch zone, a camera through a prop)
   was visible in stills, and the fixes forced a second 68-minute full render.
2. **On the first full cut**, before it goes to the user: motion, crops and pops between stills only show here. No
   re-render: paint the caption band black on the cut's frames.

How:
1. Make the sheets: `python3 templates/remotion-film/mute_sheets.py CUT.mp4 OUTDIR` (frames at 2 fps, caption band
   blacked out) or `python3 mute_sheets.py STILLS_DIR OUTDIR` (stills named by their second). It writes timestamped
   contact sheets of 24 tiles plus single frames for close looks. On-screen cards stay: they are part of the picture;
   captions would hand the judge the narration. A film whose captions sit elsewhere passes `--band TOP:HEIGHT`.
   For a 3D film, `templates/remotion-film/mute_frames.sh` renders stills every 0.5 s from one bundle with
   `captions: false` at half scale, for the stills pass.
   On the full cut, mask the caption band on the real render's frames (`mute_sheets.py`) rather than rendering a
   captionless cut: a captionless 3D render ran past 56 min on the CPU in s4 and was abandoned.
2. Spawn a fresh judge with only the sheet paths (no script, no plans, no notes, no other project files) and this
   prompt:
   > You are judging a short silent vertical video from still frames only. You have never seen its script. Read these
   > contact sheets in order (each tile is labelled with its timestamp; the top band where narration captions would be
   > has been blacked out on purpose, but on-screen cards in the picture are part of the film). Single frames are at
   > OUTDIR/f_NNN.jpg for a closer look. Describe what happens and what it explains, second by second (group into
   > short spans). Say where you can't tell. Be concrete about what physically happens to what. Then list (a) the
   > moments that were confusing or that you could not interpret, and (b) anything that looked broken (glitches,
   > cropped subjects, objects popping, unreadable cards). Under 700 words. Do not read any other files in the project.
   Labels are part of the picture for this viewer: each needs 1.5 s on screen before the next element (the one hold,
   qa.py `timing.hold`) and one place to itself. On
   s1-knuckle-crack a "no pop" label crossfading under a clock read as a glitch, and labels held 0.5-1 s were missed.
3. List the script's claims, one per sentence. A claim is recovered when the judge's account states it or shows its
   mechanism. Each missed claim goes back to its shot with the judge's words; fix it in the picture first (show the
   mechanism acting), and add a card only where the picture can't carry it (Black hole 01: "LONG AGO: A GIANT STAR"
   for a flashback). Fix everything in list (b) too.
4. After fixes, re-run the stills pass on the changed seconds; record what the judge recovered and missed in the brief.

## Restart after a rejected cut

When the user rejects a whole cut ("low quality", "not immersive", "start over"), the problem is
the pictures or the concept, not the shots. Stop all builds and renders. A fresh agent judges the
finished film (and any reference film) before reading the plans; give it the films and the
script, not your own diagnosis, and ask for ranked problems, what to keep and different
directions. Take the user's notes on it, record what they lock (often the script, the voice and
any camera footage), and restart at step 1 of the skill. A new agent carrying the lessons avoids
inheriting the old plan's assumptions.
