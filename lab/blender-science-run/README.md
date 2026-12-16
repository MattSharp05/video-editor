# Blender science run: three 60 s 3D science shorts (2026-12-16)

Matthew, 2026-12-16: "make a 60s reel using the voice Kokoro Michael ... needs to be directed ... style is 3D science
shorts. Pick any creative topic, interesting, engaging, 3rd grade reading level. Make the graphics interesting, really
push the techniques with Blender, see what we can accomplish, and do 3 videos." He wants the full videos made
**without approving any steps**. A fresh judge agent stands in for each approval (as in s4-sinkhole), and every
decision he would have made is logged in the film's `brief.md` with its reason.

Machine: the Mac mini (macOS user `jdai2`, shared with Matthew's dad), repo at `~/Matt-Studio/video-editor`, Blender at
`/Applications/Blender.app/Contents/MacOS/Blender` (call the binary, not a symlink). Stay inside `~/Matt-Studio`.

## The three films

| Slug | Topic | Blender technique it pushes |
|---|---|---|
| `projects/sci-popcorn-pop` | Why popcorn pops: every kernel is a tiny pressure cooker | Cutaway with subsurface and steam inside; rigid-body fracture (the hull bursts) and a growing starch foam; slow motion |
| `projects/sci-lake-freeze` | Why a lake freezes from the top, and how that saves the fish | Light: ice and water refraction, caustics, underwater volumetric light; geometry-nodes ice crystal growth |
| `projects/sci-geyser-blast` | How a geyser blasts: water hotter than boiling, held down by pressure | Simulation: liquid and steam (Mantaflow or geometry-nodes particles), volumetric steam, a cutaway of the underground pipe |

Make them one after another, in this order, each to delivery before the next starts. Use subagents for the
brainstorm, the fact check, the script review, the board judge and the mute test (fresh eyes each), and brief them
with the pages they must read.

## Common to all three

**Read first (CLAUDE.md: load the skill, read its pages in full, log them in `Guidance read`).**
- video-script: `SKILL.md` (Script task for explainers), `references/research.md`, `plan.md`, `structures.json`,
  `hook-types.md` + `hook-types.json`, `order.md`, `ear-rules.md`, `pacing.md`, `explainers.md`, `picture-first.md`,
  `script-review.md`.
- The style: `lab/kits/3d-science-shorts-kit/3d-science-shorts/SKILL.md` and its `reference/look.md`,
  `story_format.md`, `moves.md`, `procedural.md`; the worked example `projects/sci-giraffe-drinks/brief.md` (and its
  open corrections: they are this style's known faults, don't repeat them).
- animated-video: `SKILL.md` and the pages its "Read before each step" table lists per step, including
  `styles/realistic-3d/README.md` (the Blender route, "Handing Blender frames to Remotion"), `look-pass.md`,
  `ai-voiceover.md`, `remotion-pipeline.md`, `sourcing.md`, `review.md`; `lab/blender-test/scene.py` for the headless
  Blender pattern.
- Voice direction: `lab/voice-picker/library/tones.json` and `sample-script.json` (the five tones), the am_michael
  entry in `lab/voice-picker/library/voices.json`.

**Style: 3D science shorts.** Toy-like 3D models; a clean section through the subject opened in place while the
outside edge stays visible; the same view returns at the end to show what changed; warm key, cool fill, narrow rim, a
moving highlight on the part being named; a new view every 1.3–2 s (wide → working distance → one tight detail → wide
result; whip, match and push transitions); bold white sentence-case captions, 1–3 words, outline and shadow, centred
near 78 % height. 1080×1920, 30 fps. Keep the kit's look; **render the pictures in Blender**, not the kit's three.js
renderer. That is the test.

**Push Blender, within a budget.** Each film names the technique it tests. Block the motion first as a real-time
animatic (EEVEE or Workbench) timed to the voice, then measure seconds per frame on the three heaviest shots before
committing. Budget: about 3 h of final rendering per film on this Mac (EEVEE by default; Cycles on the Metal GPU only
for the shots that need real light transport, with denoising). Bake every simulation once, seeded, before rendering.
Render each shot as a numbered PNG sequence (AgX view transform, composited as is), then assemble with the
animated-video Remotion template (captions, timing from `beats.json`) or the kit's `edit.py` with `clips/sNN.mp4`,
whichever proves simpler on the first film; log the choice. Scripts that build the `.blend` scenes are committed
(`film/`); the `.blend` files, frames and renders are not.

**Audience and words.** Third-grade reading level: short everyday words, one idea per sentence, no sentence over 14
words, every science word explained the first time with a picture. Goal: reach. About 60 s (55–62 s), about 150–160
spoken words.

**Voice: Kokoro Michael (`am_michael`), directed line by line** (like the Voices tab in Broadcast):
- Every line in `pace.json` carries `tone` (hook, explain, question, payoff, signoff from `tones.json`), its `role`,
  `stress` (the words the line leans on) and a one-line `direction` written for that line on top of its tone.
- Kokoro takes no emotion control, only speed and the text. So direct it with: (1) Kokoro's `speed` per line, set so
  the line lands at its tone's `target_wpm` (hook 165, explain 160, question 140, payoff 135, sign-off 150; the kit's
  default 0.96 is the starting point); (2) the tone's pauses before and after when joining lines; (3) punctuation in
  the spoken text (a comma or full stop before a stressed word, a question mark that really lifts). Generate each line
  separately; re-take a line that drops or changes words (check with tiny.en).
- Write `vo/direction.json` in the Voices tab's line format: `id, tone, role, text, stress, direction, speed,
  pauseBeforeS, pauseAfterS, wpm, seconds, heard, wordsOk`, measured on the takes, and put the same table in
  `brief.md` ("Direction, line by line"). Stressed words show in gold in the captions.
- Final mix: narration plus CC0 sounds (`sfx-29`–`sfx-61`) or synthesized sound only; music only from the profile's
  allowed list. -14 LUFS, true peak ≤ -1.5 dBTP, measured on the MP4.

**No approvals; checks instead.**
- The fresh judge replaces Matthew at the concept/board step; the fact check (two sources per claim, `sources.md` and
  `research.json`) runs before the brainstorm (s4-sinkhole lesson); the mute test and `qa.py --stage script` /
  `check_script.py` run as the skills say. Fix what they find, log what you leave and why.
- Free only: no paid generation (no fal, no AI video, no paid 3D models). Free sourced models only with their licence
  logged (CC0 / CC BY with credit), per `sourcing.md`.
- Never post or queue anything. Don't push to `main`.

**Deliver each film.**
- `projects/<slug>/renders/<slug>_v1.mp4` (git-ignored), a cover still, a contact sheet in `stills/`, `brief.md` with
  decisions, Guidance read, Direction line by line, render times per shot (EEVEE vs Cycles, s/frame), sim bake times,
  what was measured vs never listened to, and **Blender lessons** (what Blender gave that three.js couldn't, what it
  cost, what to keep).
- Commit and push on branch `claude/brave-fermat-iqadwk` after each film (source, briefs, stills; no renders).
- When all three are done, write `lab/blender-science-run/results.md`: the three films side by side (length, render
  time, technique, what worked, what didn't) and a recommendation for which Blender techniques become part of the
  animated-video skill.
