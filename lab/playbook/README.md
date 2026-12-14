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
- **Ch 6 (2026-12-13), answers kept for the build:**
  - **Spoken and caption text per line, plus a lexicon:** each line carries a spoken form (numbers spelled out, "one
    in four" not "25%", no abbreviations or symbols) and a caption form with digits; a pronunciation lexicon per brand
    and per video; a check fails digits or symbols in spoken text. The ASR read-back stays.
  - **Licences: keep current** (CREDITS.md files and `imagery_credits`); no per-asset ledger or render block.
  - **Revision log, recorded and viewable:** every video records its voice takes, draft renders, sessions, fix passes,
    QA fails and Matthew's redo notes with reasons, and **the reports open from the video in Broadcast** (click a video
    on the Factory or Posts page to see its reports: QA, judges, revisions).
  - **Subagent per stage** in routine videos: `STEP=all` stays one session, but each heavy stage (research, script,
    build, review) runs in a fresh subagent that reads only its input files and returns a short result.
- **Ch 7 (2026-12-13), answers kept for the build:**
  - **Full rule audit:** every rule in our skills listed with its most reliable home (hook, script/schema, token,
    component, project file, skill, subagent); what can be computed moves into checks; written first to
    `lab/playbook/rule-audit.md` for Matthew to skim.
  - **No hooks (hard locks):** Matthew skipped them, then chose "none, keep as rules" (Ch 8 round). The written rules
    stand.
  - **Reference stills per brand, auto-updated:** each brand keeps reference stills per style in Broadcast; the first
    approved video sets them, Matthew can replace them; the visual judge compares every new video against them.
  - **Scene families everywhere,** every style including 3D: films build from a fixed set of reviewed scene families;
    a new family is a reviewed studio change, never a one-off.
- **Ch 8 (2026-12-13), answers kept for the build:**
  - **A video is data:** every film is driven by a `spec.json` checked by a zod schema in the template (text ≤ 60
    characters, scenes ≥ 1 s, known families, claim ids); the render refuses an invalid spec; broken example specs
    are kept as tests.
  - **Pin + check versions:** exact Remotion, `@remotion/*` and zod versions in the template, a check that fails a
    film whose packages don't match, upgrades as deliberate logged changes.
  - **Review stills in the video reports:** the stills and contact sheet are uploaded with each version and shown on
    the video's reports page with the QA, judges and revision log.
- **Ch 9–12 (2026-12-13), answers kept for the build** (Matthew: "take the book with a grain of salt, we have
  Broadcast"):
  - **Ch 9 skill shape: keep ours.** video-script, animated-video and broadcast-factory stay; the new stages
    (research + claims, fact plan, reviewer, QA) become sections and references inside them; Broadcast stays the router.
  - **Missing check inputs fixed at the source:** the film template writes `cues.json` and `qa-facts.json`
    automatically from its timeline; a file still missing is a **warning** (not a fail).
  - **Scored visual rubric:** a fresh reviewer scores the review stills 0–2 on 7 criteria (frame 0, safe area,
    contrast, brand tokens, one highlighted element, matches the script, matches the facts); pass ≥ 12/14 with no 0;
    saved with the version's reports; a fail goes through the same two fix passes.
  - **Planted-error tests on skill changes:** a fixtures folder of planted errors per stage (a myth in research, a
    broken causal link, an uncited number…), run whenever a skill or check changes; a missed catch blocks the change.
  - **Ch 10 snapshots + rates, in a new "Insights" tab** (a seventh tab; Tracking stays the overall studio view):
    each post's stats frozen at 24 h / 72 h / 7 d / 28 d; rates computed from raw counts with the denominator named
    (watch % = avg watch ÷ length, skip rate, sends per reach, likes per reach, follows per 1,000 views, views per
    viewer); compare videos at the same age; medians by hook technique, structure, style and routine; the readings.
    Each video's own numbers also appear on its reports page.
  - **Learning loop feeds the planner:** at each snapshot age a session writes a reading per video (Observed /
    Hypothesis, no causal claims), shown in its reports; the routine planner reads recent readings and the
    technique/structure/style stats before planning; a house rule changes only on repeated evidence, logged with the date.
  - **Hashtags 2–5:** the factory writes 2–5 descriptive hashtags; Broadcast's ready-to-post check refuses more
    than 5 for Instagram. (Caption first-line rule and same-render-on-two-accounts warnings: not chosen.)
  - **Ch 11 monetisation: nothing yet.**
  - **Ch 12 cost metrics in Tracking:** cost per published video (tokens + paid generation), revision share and
    render attempts per video and per routine, from the revision log; a warning when revision share stays above 30%
    for three videos running.
  - **No draft mode** (no model switching or cheap draft pass); stills-first stays as it is.
- Where the book conflicts with an established rule of ours (music bed, auto-posting, 3D), ours stands unless Matthew
  changes it. One-shot motion was changed in Ch 4.

### After the build (Matthew, 2026-12-14)

- **3D series:** leave the old projects as they are; the brand wipe and push/pan rules apply to new films.
- **Script reviewer still blocking after two rounds:** start a new script (once); a second failed script is reported.
- **3D triangle budget:** 300k per object (sourcing.md and `HeroModel.tsx` agree).
- **Fonts:** committed with each project film (`public/fonts/`).
- **The rule audit's move list:** every computable rule becomes an automatic check.

## Progress

| Chapter | Status | Where it landed |
|---|---|---|
| 1 Hooks | built 2026-12-13; first hand-run video pending | video-script `references/hook-types.{md,json}`, `check_script.py --hooks hooks.json`; broadcast-factory script step, planner rotation, STEP=all frame-0 check; Broadcast `hook_technique` (planner, script checkpoint, recipe, Posts) |
| 2 Retention & pacing | built 2026-12-13; Broadcast check results per version + skip rule (BC-54, #57) | video-script `references/pacing.md`, `scripts/qa.py` (script and render stages); `lab/voice-picker/library/fit_pace.py`; animated-video review "Measured checks" + retention judge; broadcast-factory pace/qa/skip steps |
| 3 Explaining | built 2026-12-13 | video-script `references/{plan,order,research}.md`, `scripts/script_checks.py` (via `qa.py --stage script`), structures.json order mapping; fixtures `scripts/run_fixtures.py` |
| 4 Visual & brand | built 2026-12-13; brand kit itself is the brand epic (BC-47..53) | animated-video template: brand tokens over the pack, one brand wipe, push/pan camera, `visual_check.py` (tokens, contrast, flashing, safe area, text length) |
| 5 Script | built 2026-12-13; Broadcast structures (BC-58, #56) | `references/{structures.json,ear-rules.md,script-review.md,research.md}`; claim check in `script_checks.py`; factory script step + planner structure rotation |
| 6 Production workflow | built 2026-12-13; revision log on the reports page (BC-55, #57) | `say.py --lexicon`, pace.json `caption`; broadcast-factory section 8 subagents, "Reports" `revisions` |
| 7 Studio anatomy | rule audit done and contradictions fixed 2026-12-13; `move→check` items to build | [rule-audit](rule-audit.md) |
| 8 Building the studio | built 2026-12-13 | template `spec.json` + zod (render refuses an invalid spec), `versions.json` pins + `VERSIONS.md`, review stills on the reports page (BC-55) |
| 9 Skills, agents, automation | built 2026-12-13 | auto-written `cues.json`/`qa-facts.json` (missing = warn), scored visual reviewer (7×0–2, pass ≥12 no 0), planted-error fixtures (`run_fixtures.py`, `fixtures/judgement/`, template `test-spec`) |
| 10 Growth & platforms | built 2026-12-13 | Broadcast Insights tab, snapshots, readings session, planner insights (BC-59/60, #56); hashtags 2–5 (BC-57) |
| 11 Monetisation | decided 2026-12-13: nothing yet | |
| 12 Costs | built 2026-12-13 | Broadcast Tracking: cost per published video, revision share warning, render attempts (BC-56, #57) |
