# Upstream

Copied from https://github.com/goodnight000/cstack at commit
`72c4a9be18c1a7d455ecc3f5a4d4547725970a10` (2026-10-17), MIT licensed (`LICENSE-cstack`).

Skills taken: `video-script`, `animated-video`, `video-edit`, `asset-library`, `reflect`.
Left out: `rsi` (skill-experiment harness; add it if we start A/B-testing skill changes).

## Local changes

List each change here (file, what, why) so an upstream sync keeps it.

- 2026-11-06 `animated-video`: added `references/look-pass.md` (ten measured look upgrades for three.js films),
  `templates/parts/src/kit/terrain/` + `templates/parts/terrain-data/` (real terrain, imagery, baked light, water,
  rock; from projects/grand-canyon-01), lines in `references/three.md`, `templates/parts/README.md` and `SKILL.md`
  (step 5) pointing to them. Why: Matthew asked that every future film get these graphics upgrades. Techniques
  borrowed (MIT) from CloudAI-X/threejs-skills, MiniMax-AI/skills shader-dev, gokayfem/shader-skills,
  Moh4696/open-3d-skills, artemnovitckii/claude-animation-skills; see lab/3d-skills-research.md.
- 2026-11-06 `animated-video`: added `references/motion-principles.md` (one thread with carriers, one visual language,
  emphasis without boxes, glass, panes never intersect, background is the film's world, sound follows the language),
  `references/ai-voiceover.md` (free Qwen3-TTS pipeline: design once, clone every line; assembly, word timings,
  transcript check, voice picker), `references/production-analytics.md`, `templates/remotion-film/beats.py`
  (beats.json timing spine) and `templates/remotion-film/analytics.py` (time/tokens per phase from the transcript),
  `templates/parts/src/kit/captions.tsx` (VO captions part, README row); sections in `references/remotion-pipeline.md`
  (timing spine, captions, a line under sound events, template file list) and `references/review.md` (stills before
  renders, partial re-render, fact-check); added lines in `SKILL.md` (principles, step 3 voice/beats/sound, step 4
  fact-check, step 6 stills and partial re-render, analytics). Why: fold the proven lab and project workflow
  (lab/PRINCIPLES.md, lab/voice-picker, projects/trip-social-01, projects/grand-canyon-01) into the skill so every
  future video uses it.
- 2026-11-06 `video-edit/SKILL.md`: one sentence in the Sound bullet pointing to real-sfx's `studio-sound.md`. Why: the
  studio's picks, palette and mix levels apply to camera edits too.
- 2026-11-06 `real-sfx` (vendored from Clipwing, not cstack; its own `UPSTREAM.md` has the same note): added
  `references/studio-sound.md` (Sound Picker round, palette layers, events from beats.json, mix rules, rights) and
  `scripts/palette.py` (from lab/sound-picker; palette path via `SOUND_PALETTE`, prints pack/file fragments); two
  pointers in `SKILL.md`. Why: Matthew's ear picks, Claude places; the picks must shape every future film.
- 2026-11-06 `animated-video`: added `templates/parts/src/kit/water/` (rivers, ocean, waterfall, underwater, flood;
  presets) and `references/water.md`, rows/lines in `templates/parts/README.md` and `SKILL.md` step 5. Bench:
  `lab/water/`. Why: Matthew is building reusable 3D graphics skills, water first (incl. ocean waves, waterfalls).

- 2026-11-07 `animated-video`: added `references/assembly.md` (joint list first; one surface or sink parts at least
  half a radius; anchor on real surfaces, never a bounding box; automatic joint check; colour-per-part turntable QA
  sheet with joint close-ups before the board), `templates/remotion-film/src/kit/joints.ts` (`anchorFromEnd`,
  `jointGap`, `useJointCheck`, `checkJoints`; needs three-mesh-bvh@0.8.3), `templates/remotion-film/src/kit/qa.tsx` +
  `qa_sheet.sh` (QA turntable composition and contact sheet), `templates/remotion-film/check_joints.py` (GLB joint
  check, trimesh); `sheet.py` keeps the stills' aspect; a section in `references/review.md`, a line in `SKILL.md`
  step 5 and in `references/remotion-pipeline.md`. Why: Matthew caught a floating neck and a spinal cord off the
  brainstem in Dream brain 01 v1 ("How do we avoid this in the future?"). Techniques borrowed (MIT) from
  willy92wins/DayZ-Modding-Knowledge-Pack, ifBars/blender-agent-studio, EL4CTEO/blender-skills, vinhhien112/img2obj,
  matthewbcool/Monterey-Bay-Cozy; research_notes/Part connection QA/.
- 2026-11-07 `animated-video`: the mute test (sound-off test) runs twice: on a still per second with captions off before
  the first full render, and on the first full cut; `templates/remotion-film/mute_sheets.py` makes the judge's
  timestamped sheets from a cut (caption band painted black, no re-render) or a stills folder; the judge prompt is in
  `references/review.md`; lines in `SKILL.md` step 6 and `references/remotion-pipeline.md`. Why: Matthew asked to add the
  sound-off test to the skills after Black hole 01, whose test on the first full cut found misses that stills would
  have shown, costing a second 68-minute full render.
- 2026-11-07 `animated-video`: rules from Octopus 01's analytics (`projects/octopus-01/analytics.md`), none duplicating
  the mute-test-on-stills change (main) or Volcano 01's chunk-strip / renderOrder / stop_render rules (volcano branch):
  `references/review.md` stills at every claim's key word and camera checks between keys (in-between stills or a
  prop-clearance test), a motion readout without a bar film (recorded medians); `references/three.md` custom-geometry
  winding check, prefixed uniforms in chained `onBeforeCompile` patches, scene-wide state only in the shell each frame,
  procedural coverage checked numerically; `references/remotion-pipeline.md` gotchas: copy the film folder whole then
  `tsc` + one still, check render logs after a container restart. Why: Matthew asked to add the rules from Octopus
  01's mistakes that other agents hadn't already added.
- 2026-11-07 `animated-video`: token budget (`references/production-analytics.md`, a line in `SKILL.md`): a watcher
  agent reads render chunks and reports only real bugs, one-off big reviews go to fresh agents, stills fix rounds stay
  in the main session; `templates/remotion-film/mc_readout.py` (motion readout without a bar film). Why: Matthew
  asked, after Octopus 01 used 176 k output tokens against 63 M cache reads, to cut tokens without losing time.
- 2026-11-06 `video-script`: three hooks from different formulas (`references/hooks.json`, 26 formulas with traps and
  match regexes, copied from Jakeschincariol/instagram-agent-skill `skills/ig-reel/hooks.json` at d03c56b, MIT,
  licence in `references/hooks.LICENSE`); an On-screen text column (hook card at frame 0, six words a card, safe
  area, clear of the app's UI) and picture rules (literal, every spoken name and number visible, a change every ~4 s
  as a default the findings override); `scripts/check_script.py` (times each line at the profile's pace against its
  slot, flags late hook or second sentence, cards, unshown numbers and names; `--hooks` names formulas and flags
  dealbreakers, never ranks), its timing checks adapted from that repo's `beats.py`; a measured-pace line and two
  checklist items in `SKILL.md`. Why: Matthew asked for items 1–4 of the GitHub scriptwriting research
  (`/home/user/reports/Viral reel scriptwriting on GitHub.md`, not committed). Check on old scripts: at 2.7 words/s
  it predicted trip-social-01's VO at 32.6 s (recorded 32.7 s) and grand-canyon-01's at 77.4 s (recorded ~77 s,
  script planned 63 s).
- 2026-11-12 new local skill `avatar-cutins` (not from cstack): SKILL.md, references (avatar-profile, face-models,
  face-checks, disclosure), scripts (`face_slots.py`, `gen_face.py`, `face_models.json`), `templates/AvatarSlot.tsx`.
  Ideas adapted (all MIT) from heygen-com/skills (one identity file per avatar, resolve asset IDs fresh, frame check),
  0xAnni/ugc-creator (identity card as data, face pack built from one validated portrait, restrained motion prompts),
  synchronicity-labs/skills (quote the whole run once, pilot row, idempotency keys and resumable state, clean audio
  input), higgsfield-ai/skills (soul-id: identity trained once, referenced by id). `animated-video/SKILL.md`: the
  description no longer points at non-existent `higgsfield-*` skills (none exist upstream on any branch; checked
  2026-11-11) and step 3 points to avatar-cutins. Why: Matthew wants avatar cut-ins as a standard technique.
- 2026-11-12 new local skill `hero-assets` (not from cstack): SKILL.md, `references/broadcast-contract.md`,
  `scripts/gen_mesh.py` + `scripts/mesh_models.json` (fal image/text-to-3D models, prices and licences checked
  2026-11-12, all `untested`), `templates/HeroModel.tsx` (load, normalise scale/origin/up, neutralise baked light,
  look-pass materials). Patterns copied from our `avatar-cutins` (registry with status, quote → approval → pilot → run,
  idempotent jobs through Broadcast's proxy, cost manifest). Bench: `lab/hero-assets/bench/`; log:
  `lab/hero-assets/decisions.md`. `animated-video`: a paragraph in `SKILL.md` step 5 and a line in `references/three.md`
  pointing to it. Why: Matthew wants AI-generated 3D models for focal objects, on his approval, with the rules learned
  from his decisions.
- 2026-11-13: `animated-video/references/ai-voiceover.md` step 3 of "The voice can't drift": picked voices live in
  `lab/voice-picker/library/` (reference clip + text per voice) and `library/say.py --voice <key>` renders lines in
  one. Why: Broadcast's voice library (round 3 picks) needs every video to sound like the voice Matthew picked.

- 2026-11-16 reflection on projects/code-history-01 (approved by Matthew). `animated-video/SKILL.md`: "Read before each
  step" (a step → pages map, read in full and only for that step), "Template first" and a `Guidance read` log in the
  brief; repo `CLAUDE.md` "Using the skills" applies the same to every skill and subagent brief. Why: the film
  rediscovered six documented fixes (textures outside the canvas, partial re-render and splicing, music swap by
  `-c:v copy`, `snap.sh`, `chunk()`/captions, `render.sh`) and skipped the mute test, motion check and one-shot rule,
  because only 4 of 13 references were opened. Expected: future reflections find no bug a page already covered.
  `references/review.md`: stills at each beat's first, middle and last frame; every change of scene listed with its
  carrier (a dissolve is a cut). `references/three.md`: hands (use the part; chained joints; sleeve leaves the frame),
  camera solver, render cost without a GPU. `references/remotion-pipeline.md`: 50 MB delivery, `frame.mjs` in the
  template list. `references/ai-voiceover.md`: lock the voice before timing (56.5–69.0 s across ten voices).
  `templates/parts/src/kit/hand.tsx` + `public/models/hand-*.glb` (WebXR generic hand, MIT, Amazon) and a README row;
  `templates/remotion-film/frame.mjs` (camera solver); `render.sh` caps video at 6 Mbit/s and fails above 50 MB.

- 2026-11-16 sourcing (approved by Matthew): new `animated-video/references/sourcing.md` (when to search vs build,
  static vs controllable meshes, free sources only with two source tables, how to search / download / test-render,
  judging, licence tiers incl. logged NC while accounts are tests, recording in the asset library); tools in
  `templates/sourcing/` (`find_asset.py` one search across ours, Sketchfab, Poly Haven, Smithsonian 3D, NASA,
  Kenney, Quaternius, ambientCG, Openverse, with `--controllable` and `--get`; `render_glb.mjs` same-light test
  renders incl. animated poses; `sheet_compare.py`; offline indexes); a row in SKILL.md's reading table and a
  line in step 5; the Sketchfab token is a network secret on the environment, never in the repo. Why: until now
  every object was modelled in code; the test found realistic animals and props in seconds (lab/sourcing/previews).
  Expected: 3D builds search before modelling, and pick controllable models when the beat needs motion.

- 2026-11-16 hero-assets branch brought up to date with the main branch's skills (reading table, template first,
  sourcing). Matthew: keep this branch's work off main for now; it must follow today's skills. `animated-video/SKILL.md`
  step 5: free sourcing first, fit found models with `HeroModel.tsx`, three.js when nothing fits, paid generation only
  when Matthew asks (a row in the reading table). `hero-assets/SKILL.md`: "three.js first" became "free first" (sourcing
  + three.js before any proposal; paid only on request while the free-only rule stands); fitting applies to free
  downloads too. `references/sourcing.md`: specialist sources from this branch's open_meshes research.
- 2026-11-17 `video-script`: new **Plan** task and `references/picture-first.md` (plan → asset scout → script with a
  look sheet and start/action/camera/lead/end shot notes with numbers → fact-check → reference frames rendered from the
  real scene → "what the board changed" table; frame maths for sizes and distances); the picture-column sentence in
  Script points to it. `animated-video/SKILL.md`: step 1 starts from a picture-first script, and its read table lists
  the page. Why: Matthew (2026-11-17) asked to plan visuals and scout assets before writing, describe what the viewer
  sees as precisely as what they hear, and render reference frames from that; proven on projects/turbulence-seat-01.

- 2026-11-18: video-script `references/picture-first.md` checklist: camera passes through solids are written as cuts
  (turbulence-seat-01 v3).
- 2026-11-19 (Matthew: "add these fixes to the skills. We can change it to have cuts"): animated-video
  `references/motion-principles.md` "Hard cuts are allowed" (cut between worlds instead of flying through solids; cuts on
  the words; states switch on the cut frame; whooshes peak on the cut, beds start/stop on it); `references/review.md`
  (flicker scan expects steps only at CUT times); `references/three.md` (no fly-through into a different interior;
  glass shells don't write depth); motion kit `camera.ts` `shots()` (rigs joined by hard cuts); template scripts
  `render_chunks.sh`, `partial.sh`, `mux.sh` (resumable chunks, CONC, splice, re-encode under 50 MB) listed in
  `references/remotion-pipeline.md`.
- 2026-11-19 (Matthew, after the s3 machines session: "what went wrong ... please add to the skills"), from
  projects/s3-taipei-damper and projects/s3-jet-engine:
  - video-script `references/picture-first.md` checklist: name each new device on screen the first time; compare
    timings on one flat axis. Hypothesis: the first mute test stops losing unnamed devices.
  - animated-video `references/motion-principles.md` cut list: reset grown state on a loop cut; no value computed
    across a cut. Expected: no off-model loop frame or one-frame flash after a cut in the flicker scan.
  - `references/ai-voiceover.md`: never generate VO beside a render (lines went from ~20 s to 30–450 s).
  - `references/sourcing.md`: Sketchfab glTF nests a 0.01 scale; measure the world box.
  - `references/review.md`: the motion check is blocked in cloud sessions without a bar film; say so, lean on the mute
    test and flicker scan; then (Matthew: "commit low-res bars to library/bars") bar films live in `library/bars/`
    (README there) and review.md points to them. Expected: the preview + motion_check runs in the next cloud session.
  - `templates/parts/src/kit/captions.tsx` + `remotion-pipeline.md`: per-word key colour `[word|#hex]`.
  - `templates/remotion-film/mux.sh`: `apad` so `-shortest` keeps the picture's last frame.
- 2026-11-19 `animated-video` + `video-script` (Matthew asked for the lessons of the s1 heart and knuckle films to go
  into the skills): `references/three.md` (bake sourced node transforms before local-space shaders; additive-glow alpha
  and `pow` of negatives; section views with clipping planes; `khand.tsx` pointer), `references/review.md` (judges
  check real-world procedures shown in the picture; `flicker.sh`; `mute_frames.sh`; labels 1.5-2 s, one at a time),
  `references/ai-voiceover.md` (ASR writes numbers as digits), `references/remotion-pipeline.md` (template list),
  `templates/remotion-film/flicker.sh`, `mute_frames.sh` (new), `render_chunks.sh` (header: start after the board
  verdict, no TTS beside it), `templates/parts/src/kit/khand.tsx` (new) + README row; `video-script/references/
  picture-first.md` (planes read by angle; low-angle contact points; "Most people think" hooks need a source).
  Hypotheses to check in later reflections: no hidden-axis shader bug on sourced meshes, no renders killed by a late
  board verdict, myth-buster hooks pass the fact check first time.

- 2026-11-19 reflection on s2-coin-rotation / s2-monty-hall (Matthew: "add to the skills", go-ahead relayed by his
  coordinating session). animated-video `templates/remotion-film/motion_check.py`: runs via `uv run --with numpy --with
  scipy`, a `readout` command saves an accepted film's numbers as committable JSON, `--bar` takes that JSON, and with no
  bar it still flags holds (≥ 2 s with ≤ 1 mover and little change). Why: the required check was skipped on both films
  (no bar MP4 in a fresh container, no scipy) and Monty Hall's key picture held still 30–32 s until the mute test.
  Tested: v1 flags 31–32 s, the fixed v1b passes; the JSON bar path runs. Expected: the check runs before every full
  render, and a skip is logged in the brief (`references/review.md`). `templates/remotion-film/mux.sh`: pads the mix
  to the picture's length instead of `-shortest` and prints both frame counts. Why: Monty Hall shipped 1,249 of 1,250
  frames. Tested: 1,250 / 1,250 on the Monty master, loudness unchanged. `references/ai-voiceover.md`: one CPU job at a
  time, renders included (TTS went from ~25 s to 140–500 s a line under a render). `references/three.md`: env
  background colour shows in mirror metal. video-script `references/picture-first.md` frame maths: the usable 9:16
  band (y 520–1500) and props fitting the set. Expected: judges stop catching layout overflow and undersized sets.

- 2026-11-19 reflection on projects/s4-seasons-tilt and s4-sinkhole (approved by Matthew via the coordinating session:
  "make sure all sessions deploy and push their notes and fixes to the skills"). Hypotheses and expected effects:
  `templates/remotion-film/render_chunks.sh`: refuses to start while a render/TTS runs (FORCE=1) and requires
  PROBE=a-b, timing the heaviest frames and printing the projected total. Why: the frame-budget rule (three.md) and the
  CPU-to-itself rule (ai-voiceover.md) were read and skipped, costing ~2 h (21 s/frame grass found an hour in; TTS and
  render both ~10x slower). Expected: no overrun is found after the first chunk. Tested on s4-sinkhole (guards exit 1;
  probe 1.3 s/frame; 6-frame run ok). `mux.sh`: two-pass linear loudnorm + limiter like render.sh. Why: a single-pass
  mix delivered -14.4 LUFS. Tested: same mix -> -14.1 LUFS, -2.3 dBTP. `references/review.md`: mute test on
  caption-band-masked frames of the real render (a 3D captionless render passed 56 min and was abandoned); a still of
  the busiest frame before a partial re-render (an enlarged label collided: a second pass); discrete on-screen counts
  literally true or labelled as a quantity. `references/direct.md` + video-script `picture-first.md`: check analogies
  before the brainstorm (one case: the picked hourglass showed the wrong sinkhole type). `references/three.md`:
  cut-away worlds (clip at the face, voids only grow, shapes stay physical) and quantities as normal-blended opacity,
  not additive glow. `templates/parts/README.md`: the globe day texture is northern winter (`melt` in s4-seasons-tilt).
  `styles/realistic-3d/README.md`: sunColor() intensity is physical (exposure ~0.1-0.12), `leaf()` square cards under
  r187, grass ~95 % of frame cost and an `off` prop from the start. Check next reflection: no hour-long render overrun,
  no TTS-during-render, mute tests run in minutes.

- 2026-11-19 lessons from projects/s4-iss-gravity (Matthew via the coordinating session: "fold them into the skill
  files and push them to your branch"). `templates/parts/src/kit/globe.tsx`: logdepthbuf chunks in the surface and
  air shaders, 512x384 / 256x192 spheres. Why: from orbit (near plane 0.1 m) the surface z-fought the air shell:
  white shards on the horizon. Expected: the globe kit works in close-orbit shots. `references/three.md`: custom
  shaders need logdepthbuf in log-depth scenes; size glows and lines from the camera distance on scale-crossing
  shots and anchor a pull-back on its subject (three white frames on one pull-back); skinned models far from the
  origin shred (bake on the CPU or keep them near the origin). video-script `references/picture-first.md`: name a
  device by its everyday noun beside it ("scale: 0.0" read as a debug value). `templates/remotion-film/mute_frames.sh`
  writes t<sec>.png, the names mute_sheets.py reads (was fNNNN.png: renamed by hand). Check next reflection: no
  hand-renaming before mute sheets; no white frames on scale-crossing pull-backs.
- 2026-11-19 s2-buffon-matches (Matthew via the coordinating session: "fold [lessons] into the skill files").
  animated-video `references/review.md`: a "before every full render, in order" checklist at the top (stills + board
  judge, mute stills pass, quarter-scale motion check, render probe; after: flicker, cut frames, mute test on the
  render, motion check again on the full cut). Why: the checks live in four sections and the mute stills pass was
  missed after a merge; the full-cut motion check caught a hold (39-40 s) the preview passed. Expected: briefs log all
  four before a full render. Fact-check: simulation numbers come from the film's committed generator (the checker
  couldn't reproduce numbers from a throwaway snippet). video-script `references/picture-first.md` frame maths: two
  things compared by length sit at the same depth (perspective made the π wire read shorter than the matches).
- 2026-11-24 (Broadcast BC-35, Matthew approved the Studio epic in chat: "go ahead and build everything"): the
  `hero-assets` and `broadcast-factory` branches merged into main (main merged into them, no rebase; this file's
  entries from both kept in date order). The 2026-11-16 "keep this branch's work off main" note no longer applies.
  Why: Content Factory sessions start from main and need both skills.
- 2026-12-13 `video-script`: added `references/hook-types.md` and `references/hook-types.json` (13 verbal techniques,
  14 visual approaches, frame-0 rules, banned phrases, rubric; adapted from The Explainer Playbook Ch 1), a
  `hooks.json` mode, `--script` and `--list-hooks` in `scripts/check_script.py` (the text mode is unchanged), and the
  Script section and checklist in `SKILL.md` routing to them; `references/hooks.json` (creator formulas) is now the
  avatar-account set. One line in `animated-video/references/review.md` (Story judge scores frame 0 against the
  frame-0 rules and checks the promise). Why: Matthew's playbook upgrade, chapter 1 (`lab/playbook/`).
- 2026-12-13 `video-script` (Explainer Playbook Ch 3, 5, 6, 9; `lab/playbook/README.md` decisions): new references
  `research.md` (research.json, claim ids, researcher subagent brief), `plan.md` (plan.json: objective,
  misconception, cause chain, word budget, fact outcomes, analogy mapping cards), `order.md` (the strict explanation
  order, line roles, how each structure maps onto it, every qa.py script check), `ear-rules.md` (the eight rules,
  spoken vs caption text, the pronunciation lexicon) and `script-review.md` (fresh reviewer rubric, brief,
  `review-script.json`, two rounds); `structures.json` gains `explanation_order` and an `order` per structure;
  `pacing.md` and `explainers.md` route to them. `scripts/script_checks.py` (imported by `qa.py --stage script`;
  qa.py gains `--plan`, `--research`, `--lexicon` and a `pace.loopRole` warning), `scripts/run_fixtures.py` and
  `fixtures/` (15 planted-error cases + 2 judgement cases). The Script section and checklist in `SKILL.md` give the
  file order. Outside the skill: `lab/voice-picker/library/say.py --lexicon` (and pace.json input) and a lexicon
  section in `animated-video/references/ai-voiceover.md`. Why: Matthew's playbook upgrade, chapters 3, 5, 6 and 9.
- 2026-12-13 `animated-video` film foundation (Explainer Playbook upgrade, chapters 2, 4, 8, 9; `lab/playbook/`).
  `templates/remotion-film/`: a video is data (`src/spec.json` + zod schema `src/spec/schema.ts`, checks/retime/facts/
  stills plan `src/spec/check.ts`, `scripts/*.mts` build, tokens, retime, validate, facts, stills, versions, test-spec
  with broken fixtures in `scripts/fixtures/`; `calculateMetadata` refuses an invalid spec); scene families
  (`src/families/`, 2D and a shared three.js stage; `place` specified only) with a picture slot (`src/pictures/`);
  the one brand wipe (`src/kit/wipe.tsx`) and push/pan-only camera (`src/kit/move.ts`); tokens generated from the
  Broadcast brand kit over the pack's new `styles/<pack>/tokens.json`; `qa-facts.json` and `sound/cues.json` written
  on build; `visual_check.py` (token lint, contrast, flashing, safe area, text length: category `visual`),
  `contact_sheet.py`, `standin_words.py`; exact version pins (`versions.json`, `VERSIONS.md` upgrade log). Docs:
  new `references/families.md`; spec sections in `references/remotion-pipeline.md`; review stills, visual checks and
  the scored visual reviewer in `references/review.md`; the wipe and camera rules in `references/motion-principles.md`
  and the style pack READMEs; `SKILL.md` steps 2, 4, 6 and the read table. `video-script/scripts/qa.py`: a missing
  `qa-facts.json` or `cues.json` is a `warn` record (`inputs.qaFacts`, `inputs.cues`). `lab/playbook/contracts.md`:
  the visual record ids. Why: Matthew's playbook upgrade (consistent, checkable films from data). Existing project
  films are not migrated.
- 2026-12-13 rule-audit fixes (`lab/playbook/rule-audit.md` contradictions; `lab/playbook/README.md` decisions win).
  Brand wipe and push/pan for every new film and style, 3D included (was scoped to spec films): `animated-video`
  `references/motion-principles.md` ("One shot, one thread" becomes "Inside a scene: one lead"; hand-offs, carriers,
  hard cuts and free camera dropped; wipe whoosh starts 4 frames before the cut, was "peaks on the cut"; motion_check
  bars flagged for recalibration on push/pan films), `review.md`, `three.md`, `look-pass.md`, `compositing.md`,
  `SKILL.md` motion line, the five style packs, `templates/parts/README.md` and the motion kit README (camera rig kept
  for older films); `video-script` `references/picture-first.md` (thread without carriers, no continuous shot) and
  `hook-types.md` ("3D, one shot"). Hooks: `hook-types.md` and `.json` say "most people" needs a poll (picture-first
  points there), a hook is ≤ 25 words in sentences ≤ 12, its first sentence the planner's `hook` (< 12).
  `references/hooks.json` payoff rule now matches pacing (after 60 %), noted in its `source`. No A/B tests:
  `references/insights.md#testing` is the one home; `video-script/SKILL.md` and `avatar-cutins/SKILL.md` point there.
  `broadcast-factory/SKILL.md` §3 script line (plain words inside the ear rules, was "grade-3") and §5 example (music
  11 dB under, was 18). `video-edit` never posts: `references/publish.md` hands off to Broadcast, `SKILL.md`
  description and pointer. Setup lines in `three.md`, `templates/parts/README.md` and the water kit README use the
  template's pinned `package.json`. Duplicates removed: `ai-voiceover.md` (one CPU job, once), `picture-first.md`
  scout time-box (points to sourcing), `reflection.md` approval (points to reflect). Profiles (`profiles/`):
  `animated-video.md` (wipe for every film, face share 20–30 %, no A/B), `video-script.md` (reading level is an aim
  inside the ear rules; "most" needs a poll; one voiceover line). real-sfx: its own `UPSTREAM.md`. Why: the Ch 7 rule
  audit.
- 2026-12-14 `video-script`: script_checks.py adds script.readingLevel, script.wordBudget, script.absolutes, script.sourceOnScreen, avatar.faceLine (rule audit move list); DEFAULT_WPS 2.7 shared by qa.py and check_script.py; five planted-error fixtures; documented in ear-rules, pacing, hook-types, plan, order; avatar-cutins SKILL + disclosure mention avatar.faceLine. Why: Matthew, 2026-12-14: every computable rule becomes a check. Keep on sync.
- 2026-12-14 (rule audit, render stage): video-script `scripts/render_checks.py` + `test_render_checks.py`; `qa.py --stage render` adds sync.transcript, mix.musicGap, sound.keyWords, render.dead, frame0.alive, render.flicker, rights.sfx, flags `--draft --kind --stem-voice --stem-music --catalog`; one hold (1.5 s) and one density per film kind. animated-video review.md Measured checks + motion-principles.md density pointer; real-sfx studio-sound.md sound items. Why: Matthew, 2026-12-14: every computable rule becomes a check. Keep on sync.
- 2026-12-14 animated-video template: automatic checks from the rule audit: oxlint code lint (no Math.random, clocks, nested components), spec cards ≤ 6 words, hook first, caption/lead bands, camera clearance, 300k triangles read from the .glb, cut-hygiene test (fixed an off-by-one on twos packs), determinism, motion-readout gate with push/pan-compensated motion_check, pane/sink helpers, qa-facts labels/key_words/holds/kind/draft, mix.py stems; fonts committed. Why: Matthew, 2026-12-14. Ours; keep on sync.
- 2026-12-14 (the-horse-that-did-math render): animated-video template `src/kit/captions.tsx` caption scrim darker
  (ink 0.86 -> 0.8 over the band, was 0.72 -> 0.45: red brick showed through), lines swap hard instead of fading, unspoken
  words at 0.86 (was 0.62), and glass (3D) packs set the line on a dark plate; `src/families/parts.tsx` `Headline`
  sits on a dark glass panel in glass-surface (3D) packs, sized to its words and arriving with the first word (bare
  paper text over a lit set failed contrast). `textIn` starts the hook's card nearly settled at frame 0 (lf + 20, was + 8: a half-arrived card on the cover; + 40 failed frame0.alive). video-script `qa.py` `sync.captions` matches a caption line's first
  three words, not its first word (a common first word said just before the line read as late). Why: the render's
  contrast and false-fail findings.
  Also: template `visual_check.py --merge` replaces only its own check ids (it dropped qa.py's render.dead,
  frame0.alive and render.flicker records); `partial.sh` strips ffprobe's trailing comma from frame counts.
- 2026-12-14 (boston-s-wave-of-molasses script): video-script `scripts/check_script.py` `numbers()` reads spoken years
  ("nineteen nineteen" -> 1919, "twenty fourteen" -> 2014), as script_checks.py already did; it summed them (38), so a
  dated-number hook with a year false-flagged "the number isn't in this hook's facts". Still open: the hook check strips
  a bare "one" before parsing, so "twenty-one" reads as 20. Why: a false flag on the slot's dated-number hook.
- 2026-12-14 (boston-s-wave-of-molasses visuals + render): animated-video template captions take a `{shown=spoken}`
  token (`{1919=nineteen_nineteen},`, `{21=Twenty-one}`): `src/spec/words.ts` `capTokens`/`spokenLine`/`shownLine`,
  `captionSpans` matches the spoken words, `src/kit/captions.tsx` shows the digits, `check.ts` writes the spoken line to
  qa-facts; documented in references/remotion-pipeline.md (Captions). Why: the burned-in captions showed "nineteen
  nineteen" because the caption check matched words only. Film-local edits (in this film's `film/` only, not yet in
  the template): the hook card starts arriving at ~0.5 s (frame 0 carries the picture and caption only); spec cues
  with `cut: true` (in-picture hard cuts) are added to qa-facts `cuts` (`check.ts`); `headline` optional on scenes; the
  `number` family takes a `picture` behind the number. Why: frame-0 rules, render.flicker false fails on in-picture
  cuts, and pictures behind numbers.
