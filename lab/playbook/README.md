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
- Where the book conflicts with an established rule of ours (one-shot motion, music bed, auto-posting, 3D), ours stands
  unless Matthew changes it.

## Progress

| Chapter | Status | Where it landed |
|---|---|---|
| 1 Hooks | built 2026-12-13; first hand-run video pending | video-script `references/hook-types.{md,json}`, `check_script.py --hooks hooks.json`; broadcast-factory script step, planner rotation, STEP=all frame-0 check; Broadcast `hook_technique` (planner, script checkpoint, recipe, Posts) |
| 2 Retention & pacing | | |
| 3 Explaining | | |
| 4 Visual & brand | | |
| 5 Script | | |
| 6 Production workflow | | |
| 7 Studio anatomy | | |
| 8 Building the studio | | |
| 9 Skills, agents, automation | | |
| 10 Growth & platforms | | |
| 11 Monetisation | | |
| 12 Costs | | |
