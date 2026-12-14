# Remotion pipeline

## Template (`templates/remotion-film/`): style-neutral infrastructure

Usage lines live in each script's header. Since 2026-12-13 a new film is **data**: `src/spec.json` (scenes from the
[families](families.md)) plus the voice's `src/words.json`; the film components read the spec, and `npm run build`
checks and times it ([a video is data](#a-video-is-data-specjson)). The older hand-built route (`ACTS`, acts per
film) stays for existing films and is not migrated.
- Spec route: `src/spec/` (schema, checks, retime, facts, stills plan; `layout.ts`: the bands, object placement,
  camera clearance and triangle budget), `src/families/` (one component per family, a 2D layout, the three.js stage,
  `shapes.ts`), `src/pictures/` (the film's own pictures), `src/Film.tsx` (scenes, wipe, camera, captions),
  `src/kit/move.ts` (the only camera moves, the stage camera, `screenOf`, `assertCameraClear`), `src/kit/wipe.tsx`
  (the brand wipe), `src/kit/cut.ts` (which scenes are drawn at a frame: cut hygiene), `src/kit/panes.ts` (pane gaps),
  `src/kit/captions.tsx`, `src/brand/` (generated tokens, fonts), `scripts/*.mts` (build, lint, tokens, retime,
  validate, facts, stills, versions, glb, motion, determinism, test-spec, test-cuts, test-checks; run with plain
  `node`), `visual_check.py`, `contact_sheet.py`, `mix.py` (the mix and its stems), `standin_words.py`,
  `versions.json` + `VERSIONS.md` (pinned versions and the upgrade log).
- `src/lib.ts`: `cue()`/`cueEnd()` (phrase to seconds; a phrase said twice needs `nth`), `f()`
  (seconds to frames), `prog()` (eased 0→1), `pop()` (spring), `voLevel(fr)` (VO loudness),
  `chunk()` (hand-authored caption lines checked against the transcript), and an `ACTS` table.
- `src/kit/camera.tsx`: keyframed pan, zoom and rotate, shake, handheld drift, parallax layers (hand-built route only; spec films move the camera only with `src/kit/move.ts`: a 1.05→1.10 push or a slow pan).
- `src/kit/three-canvas.tsx`, `src/kit/finish.tsx`: see [three.js](three.md).
- `audio/dsp.py`: numpy/scipy synthesis and mixing helpers, plus a `cue()` that reads the same
  `src/words.json`, so sound is timed from the words too.
- `align.py` (word timestamps and VO envelope), `beats.py` ([timing spine](#timing-spine-beatsjson)),
  `snap.sh` (stills from one bundle plus a contact sheet), `frame.mjs` (camera solver: world points to screen spots), `../sourcing/` (search, download and test-render free models: [sourcing](sourcing.md)), `render.sh` (full MP4, two-pass linear loudnorm to -14 LUFS with a peak limiter), `render_chunks.sh` + `mux.sh` (3D films: resumable 300-frame chunks in the background, then the mix muxed on with a picture re-encode that keeps the file under 50 MB), `partial.sh` (re-render only the frames a fix touches and splice them in), `flicker.sh` (luma steps per frame, to compare with the CUT times), `mute_frames.sh` (captionless stills every 0.5 s for the mute test),
  `sheet.py`, `board.py` (key-frame board with each beat's time and line), `motion_check.py`,
  `analytics.py` ([production analytics](production-analytics.md)), `mute_sheets.py` ([mute test](review.md#mute-test)), `check_joints.py`, `qa_sheet.sh`, `src/kit/joints.ts`
  and `src/kit/qa.tsx` ([assembly](assembly.md)).
- Optional parts with a look of their own: [templates/parts/](../templates/parts/README.md).
- Written per project: `src/index.ts`, `src/Root.tsx`, a film shell that switches acts and draws
  captions and audio, the scenes, and every visual asset.
- Setup: copy the template and `npm ci` (exact versions are pinned in `package.json`; never `npm i <pkg>@latest`
  into a film: upgrades follow `templates/remotion-film/VERSIONS.md`), a Python venv with `faster-whisper` for
  `align.py`, and `git init`.

## A video is data (spec.json)

The spec says what the film shows; the template decides how it looks. Steps, in the film folder:

1. **Words.** `src/words.json` from the voice (`align.py`), or stand-in timings before it exists
   (`python3 standin_words.py --script ../script.md --wps 2.7`, labelled stand-in).
2. **Spec.** Write `src/spec.json`: `style` (a pack), `brand` (the account's brand, see tokens), `target_s`,
   `captions` (hand-written sense units, `[word]` marks the accent), and `scenes`: each a [family](families.md) with
   its props, `from` {word} where it starts (scene 2 onward), `camera`, and anchored fields (`word`, `nth` within the
   scene). Numbers only as `{text, value, claim, word}` with a claim id from `../research.json`. Never write times:
   retime does.
3. **Build.** `npm run build` = lint → tokens → retime → validate → facts:
   - `lint` (also `npm run lint`) fails on `Math.random`, `Date.now`, `performance.now`, crypto random or
     `new Date()` anywhere in `src/`, and on a component defined inside another (`react/no-unstable-nested-components`).
     The linter is oxlint (pinned; ESLint's rules in one binary: typescript-eslint and eslint-plugin-react don't
     support the pinned TypeScript 7 and ESLint 10). A line that must break a rule carries
     `// eslint-disable-next-line <rule> -- <reason>` (the template's two: the r3f render tick);
   - `tokens` writes `src/brand/tokens.ts` and fetches the two typefaces into `public/fonts/` (below), which are **committed** with the film (Matthew, 2026-12-14) so an old film renders the same later;
   - `retime` writes every scene `window` and anchor `at` from the words: a scene starts in the pause before its
     `from` word (never inside a word), the last ends `tail_s` (default 1 s) after the last word, so the film's
     length comes from the voice and never cuts it;
   - `validate` (also `npm run validate`) prints readable problems and exits 1: unknown or unbuilt family, unknown
     field, more than 60 characters of text in a scene, a digit outside a number, a claim id not in research (or
     excluded), a word not said inside its scene, windows that don't touch or are under 1 s, stale times, a caption
     that isn't what was said, the voice cut; since 2026-12-14 also a card over 6 words, a first scene that isn't a
     `hook` (its headline is the hook card at t = 0), anything outside its band (tokens `bands`: captions y 250–470;
     the lead, labels and cards x 60–1020, y 520–1500; object labels and the object's bounding sphere are projected
     through the camera at 21 points of the scene's move), a camera within a prop's bounding radius + near plane, a
     `.glb` without its `triangles` or over 300k per object (the real count is read from `public/models/*.glb` by
     `scripts/glb.mts` and must match; procedural shapes are measured in `layout.ts`). `calculateMetadata` runs the
     same checks (minus reading files), so the studio and the renderer refuse an invalid spec with the same message;
   - `facts` writes `qa-facts.json` and `sound/cues.json` (below).
   `npm run test` runs the checks' own tests: `test:spec` (the validator against the broken fixtures in
   `scripts/fixtures/`, each must be refused), `test:cuts` (cut hygiene evaluated frame by frame around every cut,
   twos on and off) and `test:checks` (planted lint errors, shape tables, projection, glb counts, panes, sink).
4. **Look.** `npm run stills` (review stills + contact sheet), then `npm run visual` (visual checks), then
   `npm run motion` (quarter-scale preview + `motion_check.py` → `motion-readout.json`, commit it), then
   `npm run render` (rebuilds, checks versions, refuses without a fresh passed or accepted motion readout, renders
   `out/film.mp4`). `npm run determinism` renders three frames twice and compares them by framemd5: run it once per
   film and after any change to the kit or a picture that draws procedurally.
5. **Sound.** `python3 mix.py --vo ../vo/vo.wav` mixes `sound/cues.json` under the voice (the spec bed with
   `music: true` is the music, ducked by phrase) and writes `sound/work/stem_voice.wav`, `stem_music.wav`,
   `stem_sfx.wav` and `mix.wav`; `qa.py --stage render` measures the voice-over-music gap on the two stems.

**Tokens from the brand.** `scripts/tokens.mts` reads the style pack's `styles/<pack>/tokens.json` (palette by role,
two typefaces, technique) and, when present, `src/brand.json`: the account's `video.brand` kit from Broadcast (ADR
0011: roles ink, paper, muted, signal, second, problem; a headline and a body typeface from the allowlist;
treatments; signature; never-list; kit version). Brand wins on colours, typefaces, signature and never-list; the pack
keeps the technique (2D/3D, ground, surface, twos, finish). A missing brand role falls back to the pack's. Contrast of
each text role on paper is printed. Components import only from `src/brand/tokens.ts`.

**The wipe.** Scenes join with one brand wipe: the incoming scene is revealed by a `signal`-coloured bar crossing
the frame over 15 frames (`motion.wipe`) starting on the scene's first frame, the outgoing scene keeps playing under
it. Its whoosh (`audio.whoosh`) starts 4 frames before the cut and is written into `sound/cues.json` with
`gen: "wipe"`. No other transitions.

**QA facts and cues, written on build.** `qa-facts.json` = {fps, total_s, cuts, numbers {text, in, next, key},
labels {text, in, next} (every other anchored text), keyed {at, word, after, what}, key_words {word, after} (the
word every number, label and cue lands on), captions {in, out, text}, sensitive, holds [[from, to]] (scenes marked
`hold: true`: still on purpose), kind (spec `kind`: explainer | app-reel), draft (spec `draft`, true until the
published render), scenes, wipes, text}: what `qa.py --stage render` needs, from the same timeline the film renders. `sound/cues.json` = {beds, cues: wipe whooshes and every scene's
`sfx` with its word}. Never edit either by hand; change the spec and build.

**Versions.** `npm run versions` checks that every Remotion package, zod, React and three are installed at the
exact pinned versions in the skill's `templates/remotion-film/versions.json` (all `@remotion/*` equal to `remotion`).
`npm run render` runs it first.

## Structural conventions

- Scene logic uses absolute frames (`fr`), with no nested `<Sequence>` offsets, so a cue means the
  same frame everywhere. Every time comes from `cue()`, so re-aligning a new VO re-times the film.
- Draw every frame from `useCurrentFrame()` and Remotion's `random(seed)`, never `Math.random()`
  or a clock, so every render matches its stills (`npm run lint` enforces it; `npm run determinism` checks the
  picture). A `<canvas>` inside a component suits
  procedural art (grain, boil, particles).
- Captions come from hand-authored sense-unit lines, verified against the transcript at load.
  Their look is a per-project choice. Give the film shell a `captions` prop (on by default) so the
  [mute test](review.md#mute-test) can render without them.
- If the film will be sped up for delivery, lock the speed before final renders, and derive every
  on-screen number that depends on runtime (a video length, an elapsed-time chip) from one
  delivery-speed constant: the platform shows the sped-up length.

## Timing spine: beats.json

One file times picture, captions and sound (Trip clip 01 v2, Grand Canyon 01).
- `words.json` (from `align.py`, or [ai-voiceover](ai-voiceover.md)) → `beats.py` (template) →
  `src/beats.json`: named beats in seconds, each from a spoken phrase (`at("phrase")`,
  `after=` for a phrase said twice, `end=True` for its last word), plus `total`.
- The film imports `beats.json` and times every event as `beat + offset`; the sound script
  (`events.py` or `mix.py`) reads the same file. Moving a beat moves its picture and its sound.
- A re-recorded VO: re-align, re-run `beats.py`; a phrase no longer said stops it by name.
- Name beats for what happens (`pushed`, `rockfall`, `smart_add`), not for times.

## Captions

The look-agnostic `chunk()` is in `lib.ts`; a ready look is `templates/parts/src/kit/captions.tsx`.
- Hand-written sense units, checked word for word against `words.json` at load; captions follow
  what the voice said, not the script.
- At the top, inside the caption band (y 250–470 in 9:16, tokens `bands.caption`; nothing else goes there), over a dark top scrim so the picture never
  fights them; one line at a time, fading in 0.12 s before its first word.
- The whole line is readable muted; each word brightens as it is spoken.
- Key words take the film's accent (the visual language's "found" look: colour, weight, lift,
  glow, never a box), one idea per line.
- A `captions` prop turns them off for the mute test.
- The voice reads numbers as words, the caption shows the caption form: write `{1919=nineteen_nineteen},`, `{21=Twenty-one}`
  or `{3=three}` (`_` joins spoken words; trailing punctuation outside the braces). The check matches the spoken words; the
  caption shows the digits, lit on the first spoken word (boston-s-wave-of-molasses, 2026-12-14).
- A key word that means something other than the accent takes its own colour: `[burned.|#FF5A3C]`
  (the colour the picture uses for that thing), so captions and picture keep one colour language.

## Platform facts (Instagram Reels 9:16, as of 2026-09; recheck)

- The top ~220 px and bottom ~420 px are covered by UI, and so is a right rail (x > 930 at
  y > 1100). Keep faces, key props and on-screen text inside the rest.
- Frame 0 is the cover: legible at phone size and already moving.
- Deliver around -14 LUFS integrated and under -1.5 dBTP.
- File under 50 MB (Matthew's rule for every Reel): `render.sh` caps video at 6 Mbit/s (about 40 MB
  for 60 s) and fails above 50 MB. A music swap muxes onto the delivered picture with `-c:v copy`.

## Before the VO exists

Generate `words.json` from the script at the speaker's measured pace (words per second of an
earlier recording) and build every beat from `cue()` as usual; label it a stand-in. After
recording, align the real VO and re-render: a cue phrase the speaker changed throws by name, and
so does the caption check at load. Update the caption lines with the words, then run a script that
loads each act's cue module on its own and lists every phrase that no longer resolves, with the
nearest phrase in the new transcript, so each act owner fixes only their own.

## Sound events

Sound stays on the picture when both come from the same numbers.
- The template's convention: each act has a pure events module (no React, three or DOM imports)
  exporting `EVENTS: SoundEvent[]` (`{id, fr, dur?, what, x?}` from `lib.ts`): `fr` is the frame
  the thing visibly happens (contact, not the approach), `dur` for anything that lasts, `x` from -1
  to 1 for its place on screen. The scene imports its timing constants from it. To hand them to a
  Python mixer:
  `npx esbuild dump-events.mts --bundle --platform=node --format=esm | node --input-type=module > out/events.json`
  (a two-line script that prints `JSON.stringify(EVENTS)`).
- List what visibly happens (appearances, hits, landings, travel and camera moves, transitions)
  and each place change with its span, for an ambience bed; many repeats can be first, last and a
  count.
- One cue sheet maps event ids to sounds, levels and treatments: each place one ambience, each
  recurring thing one recognisable sound, the rest varied so no sample repeats until it's noticed.
- Drop effects under any stretch replaced by other footage (a talking-head insert).
- Simpler, for a film timed by [beats.json](#timing-spine-beatsjson): a Python events or mix
  script reads the same file and writes cues as `beat + offset` (rules and examples:
  [studio sound](../../real-sfx/references/studio-sound.md)).
- Exported events are candidates, not cues: sound the ones that carry meaning. Acts that export
  everything they draw can hand the mixer several events a second.

## Audio mechanics

- Keep the narrator's voice close to the raw recording: a high-pass, one static gain, a linear
  loudness pass, no compressor unless the raw needs it. The level changes between lines are the
  performance: give a take its own gain only when its level is clearly off (another mic distance
  or session), not to match the others. The master limiter shaves transients only (lookahead,
  short release); when it holds speech down, master quieter instead. Measure it: the narration
  stem's loudness range (`ebur128` LRA) in the mix stays close to the selected raw takes joined
  without gain (matched takes plus a busy limiter measured 2.6 LU against 4.5 raw, and the
  narrator heard his voice as flattened). Choose the speed-up stretcher by a round trip on the actual voice
  ([video-edit's audio notes](../../video-edit/references/technical.md)).
- Before the VO exists, mix music and effects at the level they will sit under the voice.
- Duck music by phrase, merging close words; per-word ducking pumps.
- Keep effects off key spoken words.
- Real footage brings its own sound (crowd, engines); duck it under speech like music, or it
  reads as a random burst over the voice.
- Measure instead of guessing: `ffmpeg -af ebur128` for loudness and true peak; render a stem
  without the VO for the VO-to-bed ratio in the 1–4 kHz band.

## Gotchas

- Starting a film from a past project or the template: copy the whole film folder (`src/index.ts`, `public/fonts/`,
  configs) except `node_modules` and `out/`, then run `npx tsc -p .` and one still before writing scene code. Octopus
  01 lost two failed still runs to a missing `src/index.ts` and missing fonts, and the parts kit's `.ts` import
  suffixes failed `tsc` (strip them when copying).
- Cloud containers can restart mid-render and kill background jobs without a log line. On every resume, check the
  render log and the chunks on disk; the chunk loop's skip-existing resume saved ~50 min on Octopus 01.

- A killed `remotion still` or `render` can orphan its `chrome-headless-shell` (parent pid 1); in
  one long multi-agent session they reached about 175 processes and 3 GB. Reap before each render:
  `ps -A -o pid=,ppid=,command= | awk '$2==1 && /chrome-headless-shell/ {print $1}' | xargs kill`.
- Never rewrite a file a running render reads (a matte, texture, image sequence or audio): build
  replacements in a staging folder, swap them in between renders, re-render only the chunks that
  use them.
- zsh (the macOS default) doesn't word-split unquoted variables: in `for r in "0 300" "600 900";
  do set -- $r`, `$1` stays `"0 300"`, so a chunk loop can render nothing and exit 0. Call each
  range explicitly or use arrays.
- Agents rendering on one machine starve each other: a full render can be killed (exit 137), and a
  3,500-frame 3D render beside another job crashed a machine. Before fanning out, check memory,
  swap and load (`memory_pressure`, `sysctl vm.swapusage`, `uptime`): with swap 95% full and load
  20 on 12 cores every agent crawled, and stopping an idle VM halved the load. Route every heavy process
  (renders, encoders, compositing scripts, your own jobs) through one queue, render finals in
  chunks one at a time (300 frames worked), skip chunks already on disk so a rerun resumes, join
  with FFmpeg's concat demuxer (`-c copy`), mux the mix, and check the frame count against
  `TOTAL`.
- Parallel `remotion still` calls on the entry file race on the webpack cache. Bundle once, then
  render stills from the bundle (`snap.sh` does). Keep the bundle between batches and rebuild it
  only after source changes; deleting it per batch cost about 2 minutes each under load. Layout
  and motion checks can run at `--scale=0.5`; judge finish at full size.
- A React component defined inside another component's body is a new type on every render, so it
  remounts each frame: geometry rebuilds and state it set resets. It shows as one-frame pops and
  brightness differences between a sequence and a single still. Define components at module level (`npm run lint`
  fails a nested one).
- `rsync --exclude src` also strips `node_modules/*/src`. Copy projects without node_modules and
  reinstall.
- To extract an exact frame from a render, use `-vf "select=eq(n\,N)"`; `-ss` before `-i` on a
  concatenated file was off by one frame. The last renderable frame is `TOTAL - 1`.
- To re-cut a finished composition from source-frame segments, offset with nested sequences
  (`<Sequence from={outStart} durationInFrames={len}><Sequence from={-sourceIn}>…`).
  `<Freeze frame={n}>` clamps n to the host composition's last frame, so it silently shows the
  wrong frame for any source frame past the output length.
- Browser console output may not reach the CLI log during renders; print debug values into the
  frame instead.
- Whisper merges and splits words and hyphenations. Fix `words.json` with a kept script.
- TTS job JSON can hold a voice-preview URL as well as the output. Take the job's result URL.

## Checking without watching

- Stills: `./snap.sh out/check 0 1.5 3 …`, then read the sheet.
- From a render: `ffmpeg -vf fps=2,scale=360:-1` for the whole piece, or fps=10 around cuts.
  Frame N at fps=2 is t=(N-1)/2.
