# Blender science run 2: three more films, led by the Explainer Playbook script pages (2026-12-16)

Matthew, 2026-12-16: use "the script writing and hook writing skills from the book" and make "3 more videos in the same
3D style", one session per film. As in run 1, nobody approves steps: fresh judge agents stand in, and each decision is logged.

Read in this order: this page, `README.md` ("Common to all three" applies in full), `PARALLEL.md` (lock, tools, lessons),
`results.md` (what worked, what didn't). Where they differ, this page wins.

## The films

| Slug | Topic | Blender technique it pushes |
|---|---|---|
| `sci-gecko-grip` | How a gecko walks up glass without glue or suction | Scale dive from foot to toe ridges to hairs to their split tips: geometry-nodes hair by the thousand, shallow focus, contact through glass |
| `sci-bluetooth-keyboard` | How a Bluetooth keyboard sends a letter through the air to a computer | Hard-surface detail: sculpted keys with a backlight, a dive through the key and switch into the circuit board, the radio signal crossing to the computer |
| `sci-thunder-boom` | Why lightning makes thunder: the bolt heats air so fast that it blasts outward | Light as the subject: a branching bolt that lights cloud and land, an expanding shock you can see |

The topic line is a starting point, not an approved fact. Research decides what the film may say. If research breaks
the premise, change the angle and log why.

## Matthew's changes (2026-12-16, 23:10): these win over anything else here or in `README.md`

1. **The flytrap film is dropped.** The keyboard film replaces it.
2. **Audience: a 12-year-old must be able to follow every script.** This replaces the third-grade aim. Keep short, everyday words and
   one idea at a time, and explain each science word with a picture the first time, but don't talk down. Before any voice work, a fresh agent
   that sees only the script retells it as a 12-year-old would and names each line it couldn't follow; fix those lines.
3. **Really push Blender, on all three films.** Each film needs at least three showpiece shots that go past run 1 in detail,
   light or camera, named in `brief.md` before the build and judged at full size by a fresh agent. Spend the 3 h render
   budget on those. Detail must still read at phone size.
4. **Same voice:** Kokoro `am_michael`, directed line by line.
5. **Use the skills**, as set out above.

### The keyboard film
- Look reference: `projects/sci-bluetooth-keyboard/refs/keyboard-look.png`, Matthew's screenshot of someone else's reel. Match its level of finish
  (sculpted keys, soft bevels, crisp printed letters, close low camera, shallow focus). Don't copy its colours, layout or shots.
- **Not blue.** Pick another keyboard colour, with a backlight glowing between the keys and through the letters.
- He asked for: a really detailed keyboard and keys; zooming in; going into the circuit board; the Bluetooth signal crossing to the computer.
- Follow one key press from finger to letter on screen. Give the signal one colour from the board to the computer, distinct from the backlight.
- Radio waves can't be seen: make clear that the picture is a stand-in. Research how the keyboard finds the pressed key, what is
  really sent, and how the computer picks out its own keyboard; don't assume.
- No real brand names, logos or the Bluetooth logo on the models.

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
