# The Explainer Playbook: upgrade programme

Matthew bought *The Explainer Playbook, Complete Edition* (Spare Thought Studio, November 2026, 641 pages) on 2026-12-09.
We upgrade our pipeline with it chapter by chapter. It is inspiration, not gospel: each rule is kept, adapted or rejected
with Matthew, then built into the skills (video-editor) and Broadcast.

The book itself is not in the repo. These notes are distilled from it, with page references, so later sessions can work
without the PDF. Labels in the notes follow the book: REAL DATA / ILLUSTRATIVE / TESTED / UNTESTED. Almost all of the
book's studio files (skills, schemas, qa.ts) are UNTESTED in the book itself.

| Notes | Book part |
|---|---|
| [notes-A](notes-A.md) | Front matter, Introduction, Ch 1 Hooks, Ch 2 Retention & pacing |
| [notes-B](notes-B.md) | Ch 3 Explaining anything, Ch 4 Visual storytelling, motion & brand identity |
| [notes-C](notes-C.md) | Ch 5 Scriptwriting & creative direction, Ch 6 Production workflow (audio) |
| [notes-D](notes-D.md) | Ch 7 Anatomy of a studio, Ch 8 Building the studio (spec, validation, render) |
| [notes-E](notes-E.md) | Ch 9 Skills, agents, components & automation |
| [notes-F](notes-F.md) | Ch 10 Growth & platforms, Ch 11 Monetisation, Ch 12 Studio costs, Conclusion, resources |

## Decisions (Matthew, 2026-12-09)

- **Scope:** every account, not only one series.
- **Brand identity per account / per brand,** set in Broadcast (a brand can own several accounts). Comes up in Ch 4.
- **Order:** the book's own order, chapter by chapter.
- **Fully automated is the goal.** Matthew and Claude run the new process by hand on a few videos first to iron out
  kinks; the book's human gates become automated checks and judges, not permanent manual steps.
- **No A/B testing** for now (the book's Trial Reel / experiment material in Ch 1 and Ch 10 is parked).
- **Ch 1 (2026-12-13):** no source or caveat line on screen; 3+3 hooks, matrix and judge in the script step; creator
  formulas kept for avatar accounts only; Broadcast records the hook technique.
- **Ch 2 (2026-12-13):** the writer tags idea units per line, code adds them up and enforces the limits; measured
  checks get at most two fix passes, then a routine video that still fails is **skipped** (never posted, not redone)
  and the routine moves on; Broadcast shows each version's check results and keeps them per video; a first sentence
  past 3 s is a warning, not a flag. Found while building: our cloned voices read 180–245 wpm inside a line (15 films),
  so lines are slowed per line (`fit_pace.py`, ≤ 15%) and the line-rate fail sits at 180 until hand-runs calibrate it.
- **Ch 3 (2026-12-13), answers kept for the build:**
  - Full fact plan before the lines (`plan.json`): learning objective, the viewer's misconception in their words, a
    3–6-link cause chain, the word budget, and every candidate fact sorted SAY / SHOW / LABEL / POST CAPTION / CUT
    (POST CAPTION facts feed the post caption).
  - **No on-screen labels** ("Simplified", "Illustrative data"): simplifications must pass the "an expert would say
    incomplete, not wrong" test instead.
  - **Analogy mapping card required** for any analogy (part → real thing → where it breaks), checked by the
    fact-checker; animating the real mechanism stays the default.
  - **Strict explanation order** for explainers, enforced by the checker: hook → misconception (named once) → name the
    parts → mechanism, one link per scene → evidence → a limit or objection → payoff.
- **Ch 4 (2026-12-13), answers kept for the build:**
  - **Full brand kit per brand in Broadcast** (Accounts tab; accounts inherit it; sent to every factory session as
    tokens): name, mark/logo with the profile-picture crop, palette with a role per colour, two typefaces, treatments
    for titles, backgrounds, icons, graphs, animation, transitions and audio, a signature, and a never-list.
  - **Brand over style:** the style pack sets the rendering technique; the brand's colours, fonts, signature and
    never-list override the pack's.
  - **All four visual checks:** token lint (hex or pixel values typed outside the brand token file), contrast measured
    on frames (≥ 4.5:1 text, 3:1 graphics), flashing ≤ 3/s, text inside the safe area and ≤ 60 characters.
  - **The book's transition rules, for all videos and all styles (3D included):** one brand wipe for every scene change
    (15 frames, led by the accent, whoosh 4 frames early) and camera moves limited to a slow 1.05→1.10 push or pan.
    This **replaces our one-shot continuous motion and free camera moves** (Matthew changed the standing rule).
- **Ch 5 (2026-12-13), answers kept for the build:**
  - **Claim ids with a check:** `research.json` per video (id, claim, quote, source type, access date, confidence,
    plus an excluded list with reasons); factual lines and on-screen numbers cite ids; `qa.py` fails an uncited
    number; company-authored sources are named aloud.
  - **Structures tracked and rotated** like hook techniques: the planner picks one of the six per slot (no repeat back
    to back), recorded per video and filterable in Posts.
  - **Ear rules + checker + fresh reviewer:** the 8 rules in the skill; code checks sentences (20 words hard, 12 soft)
    and digits in spoken text; a fresh reviewer that sees only research, hooks and script lists blocking findings
    before the script checkpoint (two rounds at most).
- Where the book conflicts with an established rule of ours (music bed, auto-posting, 3D), ours stands unless Matthew
  changes it. One-shot motion was changed in Ch 4.

## Progress

| Chapter | Status | Where it landed |
|---|---|---|
| 1 Hooks | built 2026-12-13; first hand-run video pending | video-script `references/hook-types.{md,json}`, `check_script.py --hooks hooks.json`; broadcast-factory script step, planner rotation, STEP=all frame-0 check; Broadcast `hook_technique` (planner, script checkpoint, recipe, Posts) |
| 2 Retention & pacing | video-editor side built 2026-12-13 (branch); Broadcast QA chips + skip rule to build | video-script `references/pacing.md`, `scripts/qa.py` (script and render stages); `lab/voice-picker/library/fit_pace.py`; animated-video review "Measured checks" + retention judge; broadcast-factory pace/qa/skip steps |
| 3 Explaining | decided 2026-12-13; to build | |
| 4 Visual & brand | decided 2026-12-13; to build | |
| 5 Script | decided 2026-12-13; to build | |
| 6 Production workflow | | |
| 7 Studio anatomy | | |
| 8 Building the studio | | |
| 9 Skills, agents, automation | | |
| 10 Growth & platforms | | |
| 11 Monetisation | | |
| 12 Costs | | |
