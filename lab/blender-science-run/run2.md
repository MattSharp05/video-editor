# Blender science run 2: three more films, led by the Explainer Playbook script pages (2026-12-16)

Matthew, 2026-12-16: use "the script writing and hook writing skills from the book" and make "3 more videos in the same
3D style", one session per film. As in run 1, nobody approves steps: fresh judge agents stand in, and each decision is logged.

Read in this order: this page, `README.md` ("Common to all three" applies in full), `PARALLEL.md` (lock, tools, lessons),
`results.md` (what worked, what didn't). Where they differ, this page wins.

## The films

| Slug | Topic | Blender technique it pushes |
|---|---|---|
| `sci-gecko-grip` | How a gecko walks up glass without glue or suction | Scale dive from foot to toe ridges to hairs to their split tips: geometry-nodes hair by the thousand, shallow focus, contact through glass |
| `sci-flytrap-snap` | How a Venus flytrap knows when to snap: it counts touches | A living surface: leaf lobes that flip from one curve to the other, light passing through the leaf, trigger hairs |
| `sci-thunder-boom` | Why lightning makes thunder: the bolt heats air so fast that it blasts outward | Light as the subject: a branching bolt that lights cloud and land, an expanding shock you can see |

The topic line is a starting point, not an approved fact. Research decides what the film may say. If research breaks
the premise, change the angle and log why.

## Script and hook: the book's pages, in full

Load the `video-script` skill and run its Script task for explainers. Read every page below in full before its step (all
under `.claude/skills/video-script/references/`); don't work from memory or copy the run 1 scripts or hooks.

| Step | File made | Read first |
|---|---|---|
| 1 Research | `research.json` | `research.md` (ch 3, 5) |
| 2 Plan | `plan.json` | `plan.md`, `structures.json` (ch 3, 5), `explainers.md`, `picture-first.md` |
| 3 Hooks | `hooks.json` | `hook-types.md` and `hook-types.json` (ch 1) |
| 4 Lines | `script.md` | `order.md`, `ear-rules.md` (ch 3, 5, 6) |
| 5 Pace | `pace.json` | `pacing.md` (ch 2) |
| 6 Checks | `qa.py --stage script`, `check_script.py --hooks ... --script ...` | none |
| 7 Review | `review-script.json` | `script-review.md` (ch 3, 5) |

- Hooks: three spoken hooks on three different techniques, three opening pictures on three different approaches, the 3x3
  matrix, scores, and for each the quoted script line that pays it off. A fresh judge picks the pair.
- Log the three hooks, their technique ids, the winner and the judge's reason in `brief.md`, and the structure chosen with its reason.
- No voice or picture work before the fresh script reviewer has no blocking finding (two rounds at most).

## Working side by side

- Stay inside `~/Matt-Studio`: the Mac user is shared. Work only in your own worktree:
  `git -C ~/Matt-Studio/video-editor fetch origin` then
  `git -C ~/Matt-Studio/video-editor worktree add ~/Matt-Studio/video-editor-<slug> -b claude/<slug> origin/claude/brave-fermat-iqadwk`,
  and link `.venv` as `PARALLEL.md` says. Never commit that link, and never touch another session's folder or branch.
- Three films share one GPU. Wrap every draft and full render in the lock, one shot or a few per lock, so nobody waits hours.
- Free tools only. Never post or queue anything, don't push to `main`, open no pull request.

## Faults from run 1 to avoid

- Shots fixed after the sound-off test were checked on stills only: leave time to run it again on the changed cut.
- Objects hovering, a label too small and pale to read on a phone, a shape that reads as something else (a drop as a
  flame, streams as tubes, ice as roots), an ending that stops mid-action. Ask the judge "what does this look like?" for each new object.
- Look at the first shot at full size before the full render.

## Deliver

As in `README.md`, on your own branch `claude/<slug>`: the 1080p MP4 in `projects/<slug>/renders/<slug>_v1.mp4`, cover, contact
sheet, `brief.md`, sources, caption with the music credit. Commit and push (no renders). Say plainly what was never listened to.
Don't write `results.md`, and don't publish a viewing page: the planning session does both.
