# Blender science run 3: one film with Physika (2026-12-17)

Matthew, 2026-12-17: when the Physika trial is done, "make an original video using our same skills we have been using for the script
voice music etc and style. Pick the topic". As before, nobody approves steps: fresh judge agents stand in and each decision is logged.

**Film:** `sci-stone-arch`: how a stone arch stands up with no glue, and why pulling out one stone brings it down. The planning session
picked it because it needs what Physika claims to do well: loose stones that stay still under load, then a real collapse with
chips and dust. The topic line is a starting point, not a fact. Research decides what the film may say; if it breaks the premise, change the angle and log why.

**Read in this order:** this page; `run2.md` ("Matthew's changes" and "Script and hook" apply in full, except the parts about other films);
`README.md` ("Common to all three", with run2's changes); `PARALLEL.md`; `results.md`, both runs; the Physika README and its verdict.

## Same as the earlier films
- Script and hook from the `video-script` skill's Explainer Playbook pages, each read in full before its step, in run2's order. A
  12-year-old must be able to follow it: the retelling check comes before any voice work.
- Voice Kokoro `am_michael`, directed line by line. Music "Floating Cities" (CC BY 4.0, credit in the caption). Effects CC0 `sfx-29`-`sfx-61` or synthesized.
- The 3D science shorts look: toy-like models, an object opened up, gold stress words in the captions. 1080x1920, 30 fps, 55-62 s.
- At least three showpiece shots, named before the build and judged at full size.

## Physika
- Use it for the shots that fall, break or stack. Animate the rest as usual. If the trial's verdict is against it, or it fails on a shot, use our normal method and say so.
- The stones must really stand by themselves in the simulation before one is pulled. If they only stand when pinned or bonded, log that, because it is the film's whole claim.
- Bake once, seeded, before rendering. Log for each simulated shot: bake time, number of pieces, tries needed, and what it gave that our usual method wouldn't. That is the real test of whether we keep it.
- Cue the collapse from the voice: change the shot's start time, not the bake, when the words move.

## Lessons to apply
- Outside models: CC0 or CC BY only. Run 2's gecko is non-commercial, which limits the film.
- Keep it under 62 s. Two of run 2's films ran over.
- The last line and the last picture must agree, and the film must not stop mid-action.
- Judge with the sound off again after any reshoot.
- No deletions in commands; they can wait for hours on a permission prompt. Render in batches well under two hours, with the GPU lock.

## Deliver
Own worktree `~/Matt-Studio/video-editor-sci-stone-arch`, own branch `claude/sci-stone-arch` from `origin/claude/brave-fermat-iqadwk`. As `README.md` says:
the MP4 in `projects/sci-stone-arch/renders/`, cover, contact sheet, `brief.md`, sources, caption. Commit and push, no renders. Free tools only, nothing
posted, no pull request, nothing to `main`. `SendUserFile` doesn't work here: give paths, and the planning session makes the viewing page.
