# Rule audit: where each rule should live

Explainer Playbook Ch 7 decision (2026-12-13): "full rule audit: every rule in our skills listed with its most
reliable home; what can be computed moves into checks; written first to `lab/playbook/rule-audit.md` for Matthew to
skim." Read-only on the skills: nothing here is applied yet. Read against the working tree at `cec0b15`
(2026-12-13, after the factory-skill reports / 2–5 hashtags commit).

## Method

The book's placement ladder (notes-D §7.7), adapted to us. Start at the top and stop at the first "yes":

1. Can Broadcast refuse it before anything posts? → **Broadcast check** (ready-to-post, plan issues, API 4xx)
2. Does it have one computable answer? → **script or schema** (`check_script.py`, `qa.py` script/render stage,
   visual checks, the film's `spec.json` zod schema, kit code)
3. Is it a design value (colour, size, timing)? → **design token** (brand kit in Broadcast / template token file)
4. Is it a visual pattern used in several videos? → **component / scene family**
5. Does it belong to one video only? → **project file** (`projects/<slug>/`)
6. Is it a stage procedure that needs judgement? → **skill prose** (+ reference page)
7. Does it need a fresh reviewer, or would it flood the session? → **subagent**
8. Is it short and true for every session? → **CLAUDE.md**
9. Is it Matthew's taste? → **profile** (`profiles/*.md`)

**Hooks (hard locks) were declined** (Ch 7, confirmed in the Ch 8 round: "none, keep as rules"). The book's rung 1
("never broken and checkable as it happens → hook or permission rule") is replaced here by rung 1–2: a never-break
rule goes to a Broadcast check, a script exit code or a schema refusal, never to a Claude Code hook.

**Type** (book §7.17): value · constraint · procedure · judgement · non-negotiable (NN) · per-video fact · preference.
**Action:** `keep` · `move→check` (names the tool) · `move→token` · `move→family` · `move→Broadcast` ·
`del-dup` (said better elsewhere; keep one home) · `del-unev` (no evidence behind it) · `rewrite` (contradicts a
2026-12 decision). **Check?** `yes` = code already enforces it, `part` = partly, `build` = covered by the in-progress
playbook build (marked so it isn't built twice), `no`.

Paths are relative to `.claude/skills/`. VS = video-script, AV = animated-video, BF = broadcast-factory,
AC = avatar-cutins, HA = hero-assets, RS = real-sfx, VE = video-edit, prof = `profiles/`.

---

## video-script

| # | Rule (file:line) | Type | Current home | Best home | Action | Check? |
|---|---|---|---|---|---|---|
| 1 | First sentence finished by 3 s, a warning (VS/SKILL.md:51; pacing.md:134; hook-types.md:23) | constraint | prose ×3 + 2 scripts | `check_script.py` + `qa.py hook.firstSentence` | keep check; del-dup the prose to one line | yes |
| 2 | Second sentence finished by 10 s (SKILL.md:56) | constraint | prose + check_script | check_script | keep | yes |
| 3 | Draft pace 3 words/s default (SKILL.md:53) vs profile 2.7 (prof/video-script.md:90) vs `qa.py` default 2.7 vs `check_script.py:179` default 3.0 | value | prose + 2 scripts | profile only; scripts share one fallback | del-dup (one default, read from profile) | part |
| 4 | Card ≤ 6 words (SKILL.md:67, 90; hook-types.md:41) | constraint | prose ×3 + check_script | check_script now, spec schema later | keep check; del-dup prose | yes |
| 5 | Card never repeats the line word for word (SKILL.md:67) | constraint | check_script | check_script | keep | yes |
| 6 | Spoken number on screen exactly as said; voice/caption/screen agree (SKILL.md:68, 89; direct.md:192) | constraint | check_script (script table) | + `qa.py` render stage (qa-facts `numbers` vs words) | move→check (render stage) | part |
| 7 | Safe area: top ~220, bottom ~420, right rail (SKILL.md:69; remotion-pipeline.md:66; picture-first.md:181 caption band y 250–470, lead band y 520–1500) | value | prose ×3 | token (safe-area constants) + visual check | move→token | build (safe area) |
| 8 | Every name and number spoken in a row is visible in it (SKILL.md:73) | constraint | check_script | check_script | keep | yes |
| 9 | Picture changes at least every ~4 s (SKILL.md:74) | value | check_script `MAX_HOLD` | script stage + `motion_check.py` on render | keep | yes |
| 10 | One idea, statable in one sentence (SKILL.md:44, 87) | judgement | skill | skill + fresh script reviewer | keep | — |
| 11 | 3 verbal × 3 visual hooks, matrix, promise each, rubric ≥ 9/12 no 0 (hook-types.md:40–55) | constraint | check_script `--hooks` | check_script | keep | yes |
| 12 | Hook ≤ 25 words (hook-types.md:23, 40) vs planner hook "under 12 words" (BF/SKILL.md:381) | value | prose + check_script | one number in hook-types.json; Broadcast planIssues uses it | rewrite (pick one) | part |
| 13 | A number in a hook must be in its facts (hook-types.md:28) | NN | check_script | check_script; later claim ids | keep | yes |
| 14 | A fresh judge picks the hook pair (hook-types.md:53) | judgement | skill | subagent | keep | — |
| 15 | Technique rotation: never twice in a row per account, ≤ ⅓ of a plan (hook-types.md:68; BF:385) | constraint | prose ×2 | Broadcast `planIssues` | del-dup prose to a pointer | yes |
| 16 | Density ~3, never > 5 idea units / 10 s (pacing.md:130) | constraint | qa.py | qa.py | keep | yes |
| 17 | A rest at least every 15 s (pacing.md:131) | constraint | qa.py (warn) | qa.py | keep | yes |
| 18 | Payoff starts after 60 % (pacing.md:132) vs "deliver it before the halfway mark" (hooks.json:11) | constraint | qa.py + hooks.json rule text | qa.py | rewrite hooks.json:11 | yes |
| 19 | Mid loop opens in middle third, closes before payoff (pacing.md:133) | constraint | qa.py (warn) | qa.py | keep | yes |
| 20 | Last word ≥ 0.3 s before the end (pacing.md:135) | constraint | qa.py | qa.py | keep | yes |
| 21 | Word budget = seconds × 160 ÷ 60 (pacing.md:129) | value | prose | qa.py script stage (print per line, warn over) | move→check | no |
| 22 | 150–165 wpm overall, ≤ 170 a line, fail 180 / 175 overall (pacing.md:128; review.md:34) | value | qa.py | qa.py | keep | yes |
| 23 | Reading level grade 3, ~10-word sentences (prof/video-script.md:108; BF:71) | value | profile + `projects/moon-tides-01/readability.py` | qa.py script stage (FK grade, sentence length) | move→check; reconcile with the 12/20 ear rule | build (sentence length) |
| 24 | Explainer chain: each part answers the last part's problem; recap test (explainers.md:186–191) | judgement | skill | skill + checker for order | keep | build (explanation order) |
| 25 | Simplifications turn false on "only / never / all" (explainers.md:205) | constraint | prose | qa.py script stage: flag absolutes for the fact-checker | move→check | no |
| 26 | "Most people think…" needs a poll, else "lots of people" (picture-first.md:222) vs Matthew's favourite "Most people think…" (prof/video-script.md:110; hook-types.md:34) | NN | prose ×3 | claim-id check: "most" needs a cited claim | move→check | build (claims) |
| 27 | No source or caveat line on screen; caveats to the caption (hook-types.md:63; prof/video-script.md:114) | constraint | prose ×2 | spec schema (card text can't match `source:`/`via`/a citation) | move→check | no |
| 28 | Every sentence says who does what to what (SKILL.md:95) | judgement | skill | fresh script reviewer | keep | — |
| 29 | A fresh agent fact-checks every claim as worded (SKILL.md:79; picture-first.md:218; AV/SKILL.md:156; review.md:185) | procedure | prose ×4 | review.md fact-check (one home) + subagent | del-dup (3 of 4) | — |
| 30 | A finding changes status only when ≥ 2 videos agree (SKILL.md:103); same "2 instances" rule in motion-principles.md:134, HA/SKILL.md:122 | constraint | prose ×3 | CLAUDE.md, one line (also Ch 10 learning loop) | del-dup → CLAUDE.md | — |
| 31 | Trial pairs / Trial Reels testing (SKILL.md:32; insights.md:257–266) | procedure | prose | parked | rewrite (no A/B decision) | — |
| 32 | Library index fields (library.md:220) | value | prose | Broadcast Insights tab (Ch 10) | move→Broadcast | build (Insights) |
| 33 | Retention curve read with `retention_curve.py`, checked against the app's average (SKILL.md:101) | procedure | script | script | keep | yes |
| 34 | Frame maths: subject fits, small things ≥ 30 px, compared lengths at one depth (picture-first.md:176–198) | constraint | prose | `frame.mjs` asserts (subject box in frame, min px) | move→check | part (solver only) |
| 35 | Each beat's end frame is the next beat's start: one continuous shot unless a cut is chosen (picture-first.md:203) | constraint | prose | wipe scene family | rewrite (brand wipe) | — |
| 36 | Every new device named on screen once, everyday noun (picture-first.md:208) | judgement | prose | visual rubric / mute test | keep | — |
| 37 | Colour meanings, one per role, kept all film (picture-first.md:158) | value | prose | brand token palette roles | move→token | build (tokens) |
| 38 | Scout time-box ~10 min per need (picture-first.md:140; sourcing.md:119) | value | prose ×2 | sourcing.md | del-dup | — |

## animated-video (SKILL.md, references/, styles/)

| # | Rule (file:line) | Type | Current home | Best home | Action | Check? |
|---|---|---|---|---|---|---|
| 1 | Read each step's pages in full, log `Guidance read` (SKILL.md:18–48; CLAUDE.md:34–42) | procedure | skill + CLAUDE.md | CLAUDE.md (rule) + skill table (pages) | keep; del-dup wording | no |
| 2 | Template first; improve the template, not a project copy (SKILL.md:42) | procedure | skill | skill | keep | — |
| 3 | Brainstorm in a fresh agent with no rules; a second agent picks (SKILL.md:109; direct.md:159–176) | procedure | skill | subagent | keep | — |
| 4 | Concept approval before building; judges approve in unattended runs (SKILL.md:115; prof/animated-video.md:22, 26, 29) | procedure | skill + profile ×3 | skill (one line) + profile (unattended) | del-dup | — |
| 5 | Unverified facts stay out of the film (SKILL.md:155; review.md:190) | NN | prose ×2 | claim ids: uncited number fails | move→check | build (claims) |
| 6 | Mute test twice: stills, then the full cut (SKILL.md:196; review.md:196–233) | procedure | prose ×2 | review.md + subagent | keep | — |
| 7 | Final: −14 LUFS, < −1.5 dBTP, < 50 MB (SKILL.md:201; remotion-pipeline.md:69–71; prof/animated-video.md:28) | NN | prose ×3 + `render.sh` | `render.sh` + Broadcast ready-to-post | del-dup prose | yes |
| 8 | Every 3D film gets the look pass, measured per upgrade (SKILL.md:171; prof/animated-video.md:39) | procedure | prose ×2 | 3D style packs | del-dup | — |
| 9 | Search free sources before modelling (SKILL.md:168, 176; sourcing.md; HA/SKILL.md:20; prof/animated-video.md:32) | procedure | prose ×5 | sourcing.md | del-dup | — |
| 10 | Joint list first; joint check passes; QA turntable sheet (assembly.md:21–53; review.md:147) | NN | prose + `useJointCheck`, `check_joints.py` | scripts | keep | yes |
| 11 | Sink a child ≥ ½ its radius + 10–15 % (assembly.md:27) | value | prose | `joints.ts` default tolerance | move→token | no |
| 12 | One lead at a time, brightest thing in frame (motion-principles.md:10; AV/SKILL.md:63) | judgement | prose ×2 | visual rubric "one highlighted element" | keep (rubric) | build (rubric) |
| 13 | Scene born from the lead by a named move: transform, travel, open, pass through, pull back (motion-principles.md:12–17) | constraint | prose | wipe scene family | rewrite (brand wipe) | — |
| 14 | Every hand-off names a carrier; a transition without one is a cut (motion-principles.md:16; review.md:63–67) | constraint | prose ×2 | — | rewrite (brand wipe) | — |
| 15 | Cut hygiene: states switch on the cut frame, no finite differences across a cut, reset what grew (motion-principles.md:26–38) | constraint | prose | wipe component + `shots()` | move→family | part |
| 16 | The camera never parks: orbit, dolly or crane through every explanation (motion-principles.md:53) | constraint | prose | camera token: push 1.05→1.10 or pan | rewrite (Ch 4) | — |
| 17 | Several things move at once at different scales (motion-principles.md:55) | constraint | prose | `motion_check.py` movers/s | keep check; recalibrate the bars, which were measured on free-camera films | yes |
| 18 | ≤ ~3 s where only overlays change (motion-principles.md:57) vs a change every ~4 s (VS/SKILL.md:74) | value | prose ×2 + motion_check | `motion_check.py` | keep; pick one number | yes |
| 19 | `motion_check` on a quarter-scale preview before every full render (motion-principles.md:61; review.md:7, 50; prof/animated-video.md:58) | NN | prose ×4 | render script refuses without a fresh readout | move→check | part |
| 20 | Emphasis without boxes (motion-principles.md:80; prof/animated-video.md:48) vs key word on a filled box (VE/SKILL.md:138) | preference | prose ×3 | caption component (AV) / text_overlay (VE) | keep, each scoped to its skill | part |
| 21 | Pane gap > thickness + ½ width × sin(tilt) (motion-principles.md:94) | value | prose | kit assertion | move→check | no |
| 22 | Background at ~⅕ of the foreground's speed (motion-principles.md:105) | value | prose | token, or drop | del-unev (no measurement cited) | — |
| 23 | Whoosh peaks on the cut (start 0.55 s early) (motion-principles.md:115) vs wipe whoosh 4 frames early (`qa.py WHOOSH_LEAD`) | value | prose + qa.py | brand audio token + qa.py | rewrite | build (wipe) |
| 24 | ~7 weighted sound events / 10 s (motion-principles.md:118) | value | prose | one density number in qa.py | del-unev (one lab reel; superseded) | — |
| 25 | `qa-facts.json` written from the timeline (review.md:18) | procedure | prose | template writes it; missing = warning (Ch 9) | move→check | build |
| 26 | Stills at every key word and at ¼, ½, ¾ of each camera move (review.md:165–170) | procedure | prose | camera path vs prop bounding spheres in code | move→check | no |
| 27 | Luma steps only at CUT times (review.md:92; `flicker.sh`) | constraint | prose + script | qa.py render stage reads cuts from qa-facts | move→check | part |
| 28 | Determinism: render frames twice, compare framemd5 (review.md:97; realistic-3d/README.md:95) | constraint | prose + `examples/realistic-3d/check.sh` | template check | move→check | part |
| 29 | Labels 1.5–2 s on screen (review.md:227) vs number hold 1.0 / 1.5 s (`qa.py timing.hold`) | value | prose + qa.py | qa.py, one number | del-dup (unify) | yes |
| 30 | A count of discrete objects must be literally true (review.md:190) | judgement | prose | fact-checker | keep | — |
| 31 | Simulation numbers come from the film's own seeded generator (review.md:192) | constraint | prose | keep | keep | — |
| 32 | Captions: top y 250–470, one line, fade in 0.12 s before the first word, words brighten as spoken (remotion-pipeline.md:55–57) | value | prose + `captions.tsx` | token + component; `qa.py sync.captions` | move→token | part |
| 33 | Caption key-word colour as a literal hex `[burned.\|#FF5A3C]` (remotion-pipeline.md:61) | value | prose | token reference | move→token | build (token lint) |
| 34 | Frame 0 is the cover: legible and already moving (remotion-pipeline.md:68; hook-types.md:61; BF:302) | constraint | prose ×3 | render-stage check (frame 0 not black/uniform, differs from frame 6) + rubric | move→check | build (rubric) |
| 35 | Setup `npm i remotion …` unpinned (remotion-pipeline.md:21; three.md:6; template has no `package.json`) | NN | prose | pinned `package.json` + version check | rewrite | build (pins) |
| 36 | Frames from `useCurrentFrame()` and `random(seed)`, never `Math.random()` or a clock (remotion-pipeline.md:29) | NN | prose | lint over `src/` | move→check | no |
| 37 | Never define a component inside another's body (remotion-pipeline.md:153) | constraint | prose | ESLint `react/no-unstable-nested-components` | move→check | no |
| 38 | Reap orphan `chrome-headless-shell` before renders (remotion-pipeline.md:132) | procedure | prose + `partial.sh`, `render_chunks.sh` | render scripts | del-dup prose | yes |
| 39 | Never rewrite a file a running render reads (remotion-pipeline.md:135) | procedure | prose | skill | keep | — |
| 40 | Never run TTS beside a render; one CPU job at a time (ai-voiceover.md:22–26; remotion-pipeline.md:141) | procedure | prose ×2 | one home (pipeline gotchas) | del-dup | — |
| 41 | Heaviest frame a few s; instances in the low 100ks (three.md:17); ≤ 200k triangles per object (sourcing.md:131) vs HeroModel warns at 300k (HA/SKILL.md:92) | value | prose ×3 + HeroModel | one budget script and token | move→check; reconcile 200k/300k | part |
| 42 | Tone map exactly once (three.md:50; look-pass.md:14; realistic-3d/README.md:127) | constraint | prose ×3 | three.md | del-dup | — |
| 43 | Never fly the camera through a solid; cut (three.md:69; motion-principles.md:22; picture-first.md:204) | constraint | prose ×3 | one home; mostly moot under push/pan | del-dup | — |
| 44 | Long axis tilted diagonally in 9:16 (three.md:109) | procedure | prose | keep | keep | — |
| 45 | Accent: one hot colour means one thing (luminous-3d:14; editorial-collage:20; motion-graphics:13; AV/SKILL.md:63) | value | prose ×4 | brand palette roles | move→token | build (tokens) |
| 46 | Camera travels macro→micro (luminous-3d:4); dolly, crane or drone with limited acceleration (realistic-3d:165); big zooms aim early (look-pass.md:21) | constraint | style packs | camera token: push/pan | rewrite (Ch 4) | — |
| 47 | Editorial collage on twos (12 fps), slow drift and small push-ins (editorial-collage:15); line boil held 2–3 frames (handmade-2d:12) | value | style packs | style tokens | move→token | no |
| 48 | Outgoing text leaves before incoming arrives (motion-graphics:10) | constraint | style pack | text scene family | move→family | build (families) |
| 49 | Water defaults: Matthew's 5/5 looks (water.md:29; prof/animated-video.md:55) | preference | ref + profile | water.md (data in the kit presets) | del-dup profile line | — |
| 50 | Watcher agent reads render chunks; big reviews go to fresh agents (production-analytics.md:28–37; SKILL.md:86) | procedure | prose ×2 | skill | keep | — |
| 51 | Design the voice once, clone every line (ai-voiceover.md:30; BF:97; prof/video-script.md:105) | NN | prose ×3 + `say.py` | `say.py` (clones only) | del-dup prose | yes |
| 52 | Pace lines: slow above 168 wpm toward 162, ≤ 15 % (ai-voiceover.md:50) | value | `fit_pace.py` | script | keep | yes |
| 53 | Silence trim −42 dB, pauses 0.25–0.55 s (ai-voiceover.md:54) | value | prose + a project's `assemble.py` | template script | move→check (template) | part |
| 54 | ASR transcript must match the script word for word (ai-voiceover.md:59) | constraint | prose | qa.py render stage `sync.transcript` | move→check | no |
| 55 | A lesson enters the skill only with a recorded failure that generalises (reflection.md:10) | procedure | prose | reflect skill | del-dup | — |

## broadcast-factory

| # | Rule (file:line) | Type | Current home | Best home | Action | Check? |
|---|---|---|---|---|---|---|
| 1 | Never print, log, commit or write the token (BF:35; also kept out of subagents, BF:296) | NN | prose | prose; token scoped to one video, 24 h expiry | keep | part |
| 2 | `intent` ≤ 160 characters (BF:52) | constraint | prose; Broadcast cuts | Broadcast | keep | yes |
| 3 | Do only `STEP`; a NOTE is a redo (BF:62) | procedure | skill | skill | keep | — |
| 4 | Script lines at grade-3 reading level (BF:71) | value | prose | qa.py script stage | del-dup (see VS 23) | build |
| 5 | Render 9:16, 1080×1920, ≤ 50 MB (BF:123, 154) | NN | prose | Broadcast aspect/size checks | del-dup prose | yes |
| 6 | Proxy ≤ 15 MB (BF:156) | constraint | prose | Broadcast at upload | move→Broadcast | no (not found) |
| 7 | `git_sha` required with every version (BF:127) | NN | Broadcast 422 | Broadcast | keep | yes |
| 8 | `qa`, `visual_score`, stills, `revisions` sent with each version (BF:130–147) | procedure | prose | Broadcast stores and shows them | keep | build (reports) |
| 9 | Never queue or post (BF:149, 225, 259, 338) | NN | prose ×4 | factory token can't reach `/api/content` | del-dup (3 of 4) | yes (scope) |
| 10 | −16…−12 LUFS, true peak ≤ −1 dBTP (BF:171, 337) | NN | Broadcast check | Broadcast | keep | yes |
| 11 | Answer every note; no partial version (BF:175, 270) | NN | Broadcast 422 `answers_incomplete` | Broadcast | keep | yes |
| 12 | Kept avatar clips reused; only a reworked slot regenerates (BF:114) | NN | Broadcast proxy `slot_kept` | Broadcast | keep | yes |
| 13 | 402 budget: stop, never a cheaper model on your own (BF:119) | NN | Broadcast 402 | Broadcast | keep | yes |
| 14 | One subagent per stage; judges see only the output (BF:293) | procedure | skill | skill | keep | — |
| 15 | Self-check: contact sheet every 2 s; black or frozen frames, silence, text cut off (BF:299–302) | constraint | prose | qa.py render stage (blackdetect / freezedetect / silencedetect) + rubric | move→check | no |
| 16 | Length 3–90 s (BF:302, 336) | NN | Broadcast | Broadcast | keep | yes |
| 17 | At most two fix passes, then the slot is skipped (BF:310) | NN | prose | Broadcast skip rule | move→Broadcast | build (skip rule) |
| 18 | Visual score passes at ≥ 12/14 with no 0 (BF:138) | constraint | prose | Broadcast refuses `passed` that disagrees with the scores | move→Broadcast | build |
| 19 | Cover required (BF:315) | NN | Broadcast | Broadcast | keep | yes |
| 20 | Caption ≤ 2200 characters, every credit line, AI disclosure (BF:324–326) | NN | Broadcast caption_length / credits / ai_flag | Broadcast | keep | yes |
| 21 | Hashtags 2–5 (BF:327) | NN | prose (`HASHTAGS_MAX = 30` in Broadcast today) | Broadcast ≤ 5 | keep | build |
| 22 | No hashtag repeating a word of the caption (BF:327) | constraint | prose | Broadcast hashtags check | move→Broadcast | no |
| 23 | Planner: no repeated idea (BF:368) | NN | Broadcast `planIssues` | Broadcast | keep | yes |
| 24 | Planner: hook under 12 words (BF:381) | value | prose | Broadcast `planIssues`, number shared with VS 12 | rewrite | no |
| 25 | Planner: technique rotation (BF:385); structure rotation (BF:388) | constraint | prose | Broadcast `planIssues` | keep | yes / build |
| 26 | Planner: style, voice, music from `allowed` only (BF:392) | NN | Broadcast `planIssues` | Broadcast | keep | yes |
| 27 | Routine experiments "A/B a length", arms in `notes` (BF:393) | procedure | prose | — | rewrite (no A/B decision) | — |
| 28 | Routine videos never propose hero assets (BF:281) | NN | prose + brief flag | `gen_mesh.py` refuses without a decision | keep | yes |
| 29 | Avatar master ref under ~2 MB (BF:112) | constraint | prose | `gen_face.py` / Broadcast Avatar studio upload | move→check | no |
| 30 | Insights: ≤ 6 observed / 6 hypotheses, ≤ 300 chars, no causal verbs (BF:437–442) | constraint | prose | Broadcast refuses | keep | build (Insights) |
| 31 | Example reply "music sits 18 dB under the voice" (BF:215) vs house mix 10–12 dB under (studio-sound.md:63) | per-video fact | example text | change the example | rewrite | — |

## avatar-cutins

| # | Rule (file:line) | Type | Current home | Best home | Action | Check? |
|---|---|---|---|---|---|---|
| 1 | Disclose: AI profile label, "AI creator" bio, per-post AI flag, C2PA kept (AC/SKILL.md:25; disclosure.md; CLAUDE.md:79) | NN | prose ×3 | Broadcast: per-post `ai_flag` (exists) + account label/bio check before any avatar post | move→Broadcast (account part) | part |
| 2 | Avatar never real, never claims to be human or to have used a product (AC/SKILL.md:29; disclosure.md:120–122; BF:121; CLAUDE.md:80) | NN | prose ×4 | qa.py script stage: FACE lines can't hold first-person use claims ("I tried / I use") + reviewer | move→check; del-dup | no |
| 3 | One video never through several personas (CLAUDE.md:81; disclosure.md:123) | NN | prose ×2 | Broadcast: same render on two avatar accounts refused (the Ch 10 "same render" warning was not chosen, but this is compliance) | move→Broadcast (ask Matthew) | no |
| 4 | Quote before spending; stay under the cap (AC/SKILL.md:31; CLAUDE.md:82) | NN | prose + `gen_face.py` + Broadcast caps | scripts / Broadcast | del-dup prose | yes |
| 5 | Idempotency key; never pay twice (AC/SKILL.md:33) | NN | `gen_face.py` | script | keep | yes |
| 6 | Bursts 2–5 s (warn > 5, refuse > 7), 20–30 % of runtime, first by 3 s, ≥ 3 s apart (AC/SKILL.md:55) | constraint | `face_slots.py` | script | keep | yes |
| 7 | Face share "about 15 s of 60 s… found by A/B tests" (prof/animated-video.md:10); test 15/25/35 % as A/B Trial Reels (AC/SKILL.md:91) | value | profile + skill | `face_slots.py` (20–30 %) | rewrite (no A/B; one range) | — |
| 8 | FACE lines under ~12 words (AC/SKILL.md:46; prof/video-script.md:119) | value | prose ×2 | `face_slots.py` or check_script | move→check | no |
| 9 | Face clips cut from the clean VO stem, never the mix (AC/SKILL.md:50) | constraint | prose | `face_slots.py` slices from `vo/vo.wav` | keep | yes |
| 10 | Two failures on one slot: change the line or model, not the seed (AC/SKILL.md:69; same in HA/SKILL.md:76) | procedure | prose ×2 | skill | keep | — |
| 11 | "static camera" written twice in the prompt (face-checks.md:145) | value | prose | `face_models.json` default prompt | move→token (model data) | part |

## hero-assets

| # | Rule (file:line) | Type | Current home | Best home | Action | Check? |
|---|---|---|---|---|---|---|
| 1 | Free first; build the three.js version before proposing (HA/SKILL.md:20) | NN | prose (+ 4 copies, AV 9) | skill | keep; del-dup the copies | — |
| 2 | Nothing paid without his pick and a budget ≥ the quote (HA/SKILL.md:25) | NN | `gen_mesh.py` | script + Broadcast proxy | keep | yes |
| 3 | Never call fal or hold a key (HA/SKILL.md:27) | NN | Broadcast proxy | Broadcast | keep | yes |
| 4 | Log every decision with his words (HA/SKILL.md:30) | NN | `gen_mesh.py decide --reason` | script | keep | yes |
| 5 | Propose only when focal, ≥ 2–3 s or close-up, real/recognisable, ≥ 10 % of frame (HA/SKILL.md:33–43) | judgement | skill | skill (scored rubric) | keep | — |
| 6 | Fit: metallic 1 → 0, roughness ≥ 0.35, triangle warning (HA/SKILL.md:89–92) | value | `HeroModel.tsx` | component | keep (see AV 41 for the budget) | yes |
| 7 | A rule needs ≥ 2 decisions behind it (HA/SKILL.md:122) | constraint | prose | CLAUDE.md (VS 30) | del-dup | — |

## real-sfx (incl. studio-sound.md)

| # | Rule (file:line) | Type | Current home | Best home | Action | Check? |
|---|---|---|---|---|---|---|
| 1 | Sound is never synthesized (RS/SKILL.md:10) vs filtered-noise layer allowed, labelled (studio-sound.md:55), synthesized allowed for publishing (CLAUDE.md:76), `designed.py` | NN | prose ×3 | CLAUDE.md wins; record the local override in RS `UPSTREAM.md` | rewrite | — |
| 2 | ≤ 4 one-shots in any second, none in a sensitive scene (studio-sound.md:51; review.md:42) | NN | prose ×2 + qa.py | qa.py | del-dup prose | yes |
| 3 | A sound keyed to a word lands within ±3 frames (studio-sound.md:52) | constraint | qa.py | qa.py | keep | yes |
| 4 | Density: 2.7 / 10 s under a voice (studio-sound.md:50) vs qa warn > 5 / 10 s vs RS 3–9 weighted (RS/SKILL.md:429) vs ~7 (motion-principles.md:118) | value | prose ×3 + qa.py | one number per film kind in qa.py | del-dup (unify) | part |
| 5 | Music 10–12 dB under the voice, ~6 dB up in pauses (studio-sound.md:63; prof/video-edit.md:82; VE/SKILL.md:146) | NN (Matthew) | prose ×3 + per-project `measure.py` | qa.py render stage `mix.musicGap` from stems | move→check | no |
| 6 | Music fade in 1.5 s, out 2.5 s; duck threshold 0.06, ratio 3 (studio-sound.md:64–68) | value | prose | mix script defaults (template) | move→token | no |
| 7 | Effects −16…−30 dB, low-passed 1.5–3 kHz (studio-sound.md:69) | value | prose | mix script defaults | move→token | no |
| 8 | Effects off key spoken words (studio-sound.md:70; remotion-pipeline.md:117; talking-head/README.md sound) | constraint | prose ×3 | qa.py render stage: no one-shot onset inside a key word | move→check | no |
| 9 | Master −14 LUFS / −1.5 dBTP on the MP4 (studio-sound.md:71) vs RS ceiling −1.0 (RS/SKILL.md:300) vs Broadcast ≤ −1 | value | prose ×2 + render.sh + Broadcast | render.sh + Broadcast | del-dup | yes |
| 10 | "One-shot films have no cuts: ignore cut-sync warnings" (studio-sound.md:41; motion-principles.md:113) | constraint | prose ×2 | — | rewrite (every scene change is a wipe) | — |
| 11 | Picker level-matching: −6 dBFS, beds −26 LUFS, music −18 LUFS (studio-sound.md:16) | value | prose + `build.py` | script | keep | yes |
| 12 | Swipes silent; send and camera moves quiet until a round fills them (studio-sound.md:34; prof/video-edit.md:79) | preference | prose ×2 | `sound-palette.json` (data) | del-dup | part |
| 13 | SFX-only films: bed at −54 dBFS, steady (RS/SKILL.md:227) | value | `bed.py` | script | keep | yes |
| 14 | Self-critique before showing; mono loss > 6 dB fails (RS/SKILL.md:323, 342) | constraint | `critique.py` | script | keep | yes |
| 15 | sfx-01…28 drafts only (CLAUDE.md:75; studio-sound.md:79; prof/video-edit.md:69; video-edit `assets/sfx/README.md`) | NN | prose ×4 | render-stage check on `cues.json` vs the catalog's `rights_status`; Broadcast refuses an unverified-rights render | move→check | no |

## video-edit

| # | Rule (file:line) | Type | Current home | Best home | Action | Check? |
|---|---|---|---|---|---|---|
| 1 | Preflight on a new machine (VE/SKILL.md:20) | procedure | `preflight.py` | script | keep | yes |
| 2 | Transcribe once, cache word timestamps (VE/SKILL.md:79) | procedure | `transcribe.py` | script | keep | yes |
| 3 | `restart_scan.py` before the first render (VE/SKILL.md:94) | constraint | prose + script | render script refuses without a scan | move→check | part |
| 4 | Never freeze a face or fabricate delivery (VE/SKILL.md:92) | NN | prose | skill | keep | — |
| 5 | Normal-speed cutlist is the timing authority (VE/SKILL.md:99) | procedure | prose | skill | keep | — |
| 6 | Key word on a filled colour box, chosen against the scene (VE/SKILL.md:138) | preference | prose + `text_overlay.py` | script | keep (scoped; see AV 20) | yes |
| 7 | Prove music and effects audible in an export (VE/SKILL.md:146) | constraint | prose | qa.py `mix.musicGap` (RS 5) | del-dup once built | no |
| 8 | Count uses per file before rendering (VE/SKILL.md:148) | constraint | prose | cue-sheet script prints counts | move→check | no |
| 9 | Re-transcribe the final mix after any change; check joins (VE/SKILL.md:181) | constraint | prose + scripts | script | keep | part |
| 10 | Publish or schedule through the browser when asked (publish.md:3–15) | procedure | prose | Broadcast (sessions never post; Broadcast CLAUDE.md) | rewrite (route via Broadcast) | — |
| 11 | Skit 6–16 s, list items 2.5–3.5 s, dip 0.25 s (skit/README.md:23, 34, 103) | value | pack | pack (measured on references) | keep | — |
| 12 | Render with FFmpeg, say so (prof/video-edit.md:67; CLAUDE.md:69) | per-machine fact | profile + CLAUDE.md | CLAUDE.md | del-dup profile line | — |

## reflect

| # | Rule (file:line) | Type | Current home | Best home | Action | Check? |
|---|---|---|---|---|---|---|
| 1 | No durable edit without approval (reflect/SKILL.md:8, 15; AV reflection.md:4) | NN | prose ×2 | reflect skill | del-dup AV copy to a pointer | — |
| 2 | Prefer a deterministic check for a mechanical mistake (reflect/SKILL.md:45) | procedure | prose | skill; point at this audit's ladder | keep | — |
| 3 | One mechanism per proposal, with a verification plan (reflect/SKILL.md §7) | procedure | prose | skill | keep | — |

## asset-library

| # | Rule (file:line) | Type | Current home | Best home | Action | Check? |
|---|---|---|---|---|---|---|
| 1 | Search the library before sourcing (asset-library/SKILL.md §1; AV/SKILL.md:166; VE/SKILL.md:106) | procedure | prose ×3 | asset-library skill | del-dup | — |
| 2 | Register only when a second project reuses (asset-library §3; CLAUDE.md; prof/asset-library.md:5) | procedure | prose ×3 | CLAUDE.md | del-dup | — |
| 3 | Record uses from the final cue sheet; `LIB check` (asset-library §4–5) | constraint | `library.py` | script | keep | yes |
| 4 | Change the DB only through commands (asset-library Notes) | NN | prose | script | keep | — |

## CLAUDE.md and profiles (rules not already listed)

| # | Rule (file:line) | Type | Current home | Best home | Action | Check? |
|---|---|---|---|---|---|---|
| 1 | Product videos follow the product's design rules (CLAUDE.md:77) | NN | CLAUDE.md | brand kit tokens in Broadcast (Ch 4) | move→token | build (brand kit) |
| 2 | Nothing posted without Matthew asking (CLAUDE.md:78) | NN | CLAUDE.md | Broadcast (approval / routine "post automatically") | keep | yes |
| 3 | Don't commit renders, node_modules, raw footage (CLAUDE.md:84) | NN | CLAUDE.md + `.gitignore` | `.gitignore` | keep | yes |
| 4 | "One shot: no cuts; each frame grows from the old" (prof/animated-video.md:44) | preference | profile | — | rewrite (Ch 4) | — |
| 5 | "Movie, not presentation… with the camera moving" (prof/animated-video.md:57) | preference | profile | keep "mechanism acting"; camera → push/pan | rewrite (Ch 4) | — |
| 6 | 3D series: voice m5, music Floating Cities, unsupervised (prof/animated-video.md:23) | per-series fact | profile | Broadcast routine / brand (voice, music) | move→Broadcast | part |
| 7 | CC BY-NC allowed while accounts are non-commercial, logged (prof/animated-video.md:32; sourcing.md:144) | NN | prose ×2 | Broadcast: NC credits flagged when an account is tagged commercial | move→Broadcast | no |
| 8 | Remake, don't repost; share via Collab (prof/animated-video.md:17) | preference | profile | profile | keep | — |
| 9 | Voices picked (Voice Picker rounds) (prof/video-script.md:96–107) | preference | profile | Broadcast voice library (already mirrored) | del-dup | part |
| 10 | Matthew records Trip VO (prof/video-script.md:86, 97; prof/animated-video.md:4) | preference | profile ×3 | one profile line | del-dup | — |

---

## Move list (computable rules worth turning into checks)

`[build]` = already in the in-progress playbook build; don't build twice.

### qa.py, script stage
- `[build]` Claim ids: a number on screen or in a factual line without a `research.json` id fails; company sources named aloud.
- `[build]` Explanation order: hook → misconception → parts → mechanism → evidence → limit → payoff.
- `[build]` Ear rules: sentence > 20 words fails, > 12 warns; digits or symbols in the spoken form fail.
- `[build]` Spoken vs caption form per line; lexicon.
- Reading level: Flesch-Kincaid grade ≤ 3 warns above (lift `projects/moon-tides-01/readability.py`); settle the
  ~10-word profile target against the 12/20 ear rule.
- Word budget: each line ≤ seconds × 160 ÷ 60 words (+10 % warn).
- Absolutes: "only / never / all / always / every / most" in a spoken line or card is flagged unless the line cites a
  claim id; "most people think" without one fails.
- No source line on screen: a card matching `source:`, `via `, or a parenthetical year/citation fails.
- Avatar FACE lines: ≤ 12 words (warn), and no first-person use claim ("I tried", "I use", "I've been using") (fail).
- One pace fallback: `check_script.py` (3.0) and `qa.py` (2.7) both read the profile and share one default.

### qa.py, render stage
- `sync.transcript`: ASR `words.json` vs the spoken lines, 0 word differences (the Ch 6 read-back, by hand today).
- `mix.musicGap`: music stem 10–12 dB under the voice while speaking (warn outside 8–14 dB, fail beyond 20 dB, the Moon
  tides case).
- `sound.keyWords`: no one-shot onset inside a key spoken word (±2 frames).
- `render.dead`: `blackdetect` / `freezedetect` ≥ 0.5 s outside planned holds; `silencedetect` ≥ 1 s (the STEP=all
  self-check list).
- `frame0.alive`: frame 0 not black or near-uniform, and differs from frame 6 (cheap pre-check before the rubric).
- `render.flicker`: a luma step above threshold not within ±1 frame of a `qa-facts.cuts` time fails.
- `rights.sfx`: a cue using `sfx-01`…`sfx-28` fails unless the render is marked draft.
- Unify: label/number hold one value (1.5 s); one-shot density one value per film kind (today 2.7 / 5 / 3–9 / 7).
- `[build]` `sync.transitionWhoosh` at 4 frames for the brand wipe; `qa-facts.json` and `cues.json` written by the
  template.

### Visual and code checks (film template)
- `[build]` Token lint (no hex or px outside the token file), contrast ≥ 4.5:1 text / 3:1 graphics, flashing ≤ 3/s,
  text in the safe area and ≤ 60 characters.
- `[build]` Scored visual rubric (7 criteria, ≥ 12/14, no 0).
- Lint `src/`: no `Math.random`, `Date.now`, `performance.now`; ESLint `react/no-unstable-nested-components`.
- Camera path vs prop bounding spheres: distance > radius + near plane at every sampled frame (review.md:170).
- Scene budget: ≤ 200k triangles per object (one number; HeroModel says 300k), heaviest still ≤ a few seconds.
- Pane gap > thickness + ½ width × sin(tilt).
- Determinism: three frames rendered twice match by framemd5 (move from `examples/realistic-3d/check.sh`).
- `motion_check.py` readout required before a full render; recalibrate its bars for push/pan-only camera.
- Joint sink default ½ radius + 15 % as the `joints.ts` default.

### Spec schema (`spec.json`, zod)
- `[build]` Text ≤ 60 characters, scenes ≥ 1 s, known scene families, claim ids.
- `[build]` Transitions: the brand wipe only (15 frames); camera: push 1.05→1.10 or pan only.
- `[build]` Exact pinned Remotion / `@remotion/*` / zod (the template has no `package.json` today).
- Cards ≤ 6 words (carry check_script's rule into the spec).
- Scene 1 has its hook card at t = 0.
- Caption band (y 250–470) and lead band (y 520–1500) as tokens; positions validated against them.
- Cut hygiene in the wipe component: states switch on the cut frame; no neighbour-time sampling across it.

### Broadcast ready-to-post and plan checks
- `[build]` QA results per version; skip after two failed fix passes; hashtags ≤ 5 (today `HASHTAGS_MAX = 30`).
- `[build]` Structure rotation in `planIssues`; Insights readings refused with causal verbs.
- Exists: 9:16, ≤ 50 MB, 3–90 s, caption ≤ 2200, credits in caption, AI flag, −16…−12 LUFS, ≤ −1 dBTP, cover,
  repeats, technique rotation, allowed keys, `git_sha`, all notes answered, kept clips, budget 402.
- No hashtag that repeats a caption word (or drop the rule from BF:327).
- Proxy ≤ 15 MB at upload.
- Avatar accounts: the AI-generated profile label and "AI creator" bio confirmed before an avatar post is ready.
- Same render on two avatar accounts refused (compliance; ask Matthew, since the general warning wasn't chosen).
- CC BY-NC credits flagged when the account is tagged commercial.
- Planner hook length (one number shared with hook-types: 12 or 25).
- `visual_score.passed` must agree with its scores (≥ 12, no 0).
- Avatar master reference ≤ 2 MB at upload (or in `gen_face.py`).

---

## Contradictions and duplicates

**Against the 2026-12 decisions**
1. One-shot motion vs the brand wipe (Ch 4): motion-principles.md:8–17 (named moves, carriers), review.md:63–67,
   picture-first.md:203 ("one continuous shot unless a cut"), hook-types.md:44 ("most of ours are 3D, one shot"),
   prof/animated-video.md:44 ("One shot: no cuts"), studio-sound.md:41 and motion-principles.md:113 ("one-shot films
   have no cuts: ignore cut-sync warnings").
2. Free camera vs the 1.05→1.10 push/pan (Ch 4): motion-principles.md:53 ("never parks… orbits, dollies or
   cranes"), luminous-3d:4 (macro→micro), realistic-3d:165 (dolly, crane, drone), look-pass.md:21 (big zooms),
   the motion kit's orbit/whip/shake, remotion-pipeline.md:9 (`camera.tsx` shake, handheld drift),
   prof/animated-video.md:57 ("with the camera moving"). `motion_check.py`'s bars were measured on these films and
   count camera motion, so they need recalibrating.
3. Whoosh timing: "peaks on the cut" (start 0.55 s early, motion-principles.md:115) vs the wipe's whoosh 4 frames
   early (`qa.py WHOOSH_LEAD`, Ch 4).
4. Hashtags: BF:327 is now 2–5, but Broadcast still has `HASHTAGS_MAX = 30` (`src/lib/domain/factory/delivery.ts:10`)
   until the build lands.
5. No A/B testing vs: insights.md:257 (Trial Reels), VS/SKILL.md:32 (trial pairs), AC/SKILL.md:91 (face share as A/B
   Trial Reels), prof/animated-video.md:10 ("found by A/B tests"), BF:393 (routine experiments "A/B a length").
6. Unpinned setup (remotion-pipeline.md:21, three.md:6, parts/README.md:21) vs pinned versions (Ch 8).
7. First sentence past 3 s is a warning: consistent everywhere (check_script, qa.py, pacing.md, hook-types.md). No
   conflict found.

**Between skills**
8. Payoff timing: pacing.md:132 "after 60 %" vs hooks.json:11 "before the halfway mark".
9. Hook length: hook-types.md "up to 25 words" vs the planner's "under 12 words" (BF:381).
10. Sentence length: profile ~10 words / grade 3 (prof/video-script.md:108, BF:71) vs Ch 5 ear rules (12 soft, 20 hard).
11. "Most people think…" is Matthew's favourite (prof/video-script.md:110, hook-types.md:34) but picture-first.md:222
    requires a poll for "most".
12. Synthesized sound: RS/SKILL.md:10 "never synthesized" vs CLAUDE.md:76 and studio-sound.md:55 (allowed, labelled).
    The local override isn't recorded in RS `UPSTREAM.md`.
13. Emphasis: "never a box" (motion-principles.md:80) vs "key word on a filled colour box" (VE/SKILL.md:138). Both are
    fine if each stays scoped to its own skill.
14. Music level: the BF:215 example reply says "18 dB under the voice"; the house rule is 10–12 dB (studio-sound.md:63)
    and 17 dB was the setting Matthew couldn't hear (Moon tides).
15. Triangle budget: ≤ 200k per object (sourcing.md:131) vs HeroModel's warning at 300k (HA/SKILL.md:92).
16. True-peak ceiling: −1.5 dBTP (studio-sound.md:71, render.sh) vs −1.0 (RS/SKILL.md:300, Broadcast ≤ −1). Broadcast
    is the gate; the house target can stay −1.5.
17. Sound density has four numbers: 2.7 / 10 s under a voice (studio-sound.md:50), qa warn > 5 / 10 s, RS 3–9
    weighted, ~7 (motion-principles.md:118).
18. Hold times: labels 1.5–2 s (review.md:227) vs qa `timing.hold` 1.0 s / 1.5 s for the key number.
19. Picture change: every ~4 s (VS/SKILL.md:74) vs ≤ ~3 s of overlay-only change (motion-principles.md:57).
20. Draft pace fallback: 3.0 (check_script.py:179, VS/SKILL.md:53) vs 2.7 (qa.py, profile).
21. Face share: 20–30 % (AC/SKILL.md:55, face_slots.py) vs "15 s of 60 s" (prof/animated-video.md:10).
22. Posting: video-edit publish.md describes browser posting on request; Broadcast's rule is that sessions never post
    (only the scheduler and the dashboard do).

**Most-repeated rules** (one home each, the rest become pointers): fact-check by a fresh agent (4 places),
sfx-01…28 drafts only (4), never queue or post (4 in BF), free sources first (5), avatar disclosure and no human
claims (4), clone every line from one voice (3), `motion_check` before a full render (4), loudness and 50 MB (3),
tone map once (3), never fly through a solid (3), "a rule needs two instances" (3).
