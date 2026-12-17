# Blender science run 4: four bright "look inside" films (2026-12-18)

Matthew, 2026-12-17: "spin up 4 more sessions to make 4 more videos. Same style, voice and music. For the script, please make sure we use
complete sentences. Try avoid using rhetorical questions unless needed in the hook. 3rd grade reading level. Use our skills for hooks,
scripting, pacing. Make sure to direct the voice in our script too. [...] I really liked the one with the keyboard and going into the
components etc. [...] Really push the blender like we've been doing. Bright engaging colors. Keep trying to reduce as many open flaws or errors
as possible." Nobody approves steps: fresh judge agents stand in, and each decision is logged.

**Read in this order:** this page; `run2.md` ("Script and hook" table and "Working side by side"); `README.md` ("Common to all three"); `PARALLEL.md`;
`results.md`; then `projects/sci-bluetooth-keyboard/brief.md` on `origin/claude/sci-bluetooth-keyboard`, the film he liked, with its
`film/parts.py`, `world.py` and `scenes.py` as a worked example. **This page wins wherever they differ.**

## The films

| Slug | Topic | What to open up |
|---|---|---|
| `sci-iphone-camera` | How an iPhone camera catches a picture | Dive through the lens stack, the tiny motor that moves the lens, the colour filters, down to the light buckets on the sensor, and back out as a photo |
| `sci-door-lock` | How a door lock knows its own key | A cutaway lock: springs and coloured pins riding the key's teeth to one line, then the plug turns and the bolt slides |
| `sci-watch-tick` | How a wind-up watch keeps time | The spring, the train of gears, the ticking fork and the swinging wheel, with jewels and brass; follow the push from spring to hands |
| `sci-game-controller` | How a game controller feels your thumb and shakes back | Under the stick and buttons, across the board, and into the off-centre weights that make it rumble |

Topics are starting points, not facts. Research decides what the film may say (for the iPhone, Apple's own pages and teardowns; say "iPhone" only
for what is true of it). The lock film explains how a lock works; it gives no advice on opening one without its key.

## The script: his rules
1. **Complete sentences only.** Every sentence has a subject and a verb and makes sense alone. No fragments ("Not glue.", "One catch.") and no chopped lists.
2. **No rhetorical questions after the hook.** The hook may have one if the judge finds it clearly stronger than a statement. Everywhere else, open a loop
   with a statement ("The lens still has one problem."). Where a skill page or tone asks for a question line, write it as a statement; don't use the `question` tone.
3. **3rd-grade reading level.** Replaces the 12-year-old aim. `script.readingLevel` at 3 or under, with any science word it counts explained the first
   time. About 10 words a sentence, 14 at most. Short must not mean choppy: join thoughts with "so", "because" and "then" so it flows aloud.
4. **The book's pages as before:** research, plan, hooks (3 spoken x 3 pictures, fresh judge), order, ear rules, pacing, fresh script review. Read each in full before its step.
5. **Before any voice work,** a fresh agent given only the script and rules 1-3 marks every fragment, every question after the hook and every line a
   3rd grader couldn't follow, then retells it. Fix and repeat until it finds none.
6. **Direct the voice line by line** in `script.md` itself as well as `pace.json`: tone, stressed words, pauses, speed and a short acting note. Kokoro
   `am_michael`. No line over 170 words a minute, short ones included. If speech recognition mishears a word, reword or retake the line; don't just report it.
7. 55-62 s in all. Over 62 s, cut words, not pauses.

## The picture
- **Bright, engaging colours.** Run 2 went dark. Use light or richly coloured sets, full light on the subject, saturated part colours and no black
  backgrounds. Go dark only where the light itself is the subject, and briefly. Each film has its own palette. Give each part one colour and keep it all film.
- **Go inside.** Follow one thing (the light, the key's push, the spring's push, the thumb's signal) from outside to the smallest part and back.
- At least four showpiece shots, named before the build, judged at full size. Aim past the keyboard film: real mechanisms that mesh, bevels, fine surface detail, believable contact.
- Same style as before (3D science shorts look, caption style) and same music ("Floating Cities", CC BY 4.0, credit in the caption).
- No brand names or logos on the models. Outside models: CC0 or CC BY only, checked before building on them.

## Getting rid of flaws
Keep `flaws.json` in the project from the first draft: `{id, time_s, what, found_by, severity, status: open|fixed|left, checked_by, why_left}`. Every flaw anyone finds goes in.
- **Draft:** whole film at a third size, sound-off test and art judge. For each new object, ask the judge "what does this look like?" before saying what it is.
- **Motion:** look at strips of consecutive frames at full size wherever parts touch, mesh, spin or appear. Measure contact; don't judge it by eye.
- **After the full render,** a fresh viewer gets the exact final MP4's frames. Fix must-fix and should-fix points, then show the changed shots and their
  neighbours to another fresh viewer. Do this up to three times. Nothing ships on your own look at a still.
- **Sound:** run speech recognition on the final mix, not only the dry takes. Measure loudness, peak, and voice against music and effects.
- `qa.py`: fix real fails. For a false one, show why.
- Run 1 and 2 faults to avoid: floating or sinking objects, parts cutting through each other, pale or tiny labels, shapes that read as something else, a last line the
  last picture contradicts, an ending that stops mid-action, cause shown after effect, hard-edged colour patches from see-through waves.
- Leave a flaw only when fixing it would make the film worse or needs more than about 3 h of rendering in total. Say why.

## Measurement: he wants exact numbers
He asked for time taken ("do not guess or estimate this, track it exactly"), tokens and cost, and what it cost the Mac. Tools are in
`~/Matt-Studio/video-editor/lab/blender-science-run/metrics/`; call them by that full path. The planning session reads the logs and writes the report.
- **Every phase:** `python3 .../mark.py <slug> <phase>` the moment it starts: `start research plan hooks lines review voice build draft fixes render mix checks deliver done`.
  A phase may repeat. `start` is your first action and `done` your last.
- **Every Blender run longer than a few seconds,** stills included: `python3 .../gpu.py <slug> <label> -- <Blender command>`. It replaces `lockf` and logs waiting and running
  time. Label it `test`, `draft`, `final` or `refix`, plus the shot. Never call Blender's renderer outside it.
- One shot, or at most about 15 minutes, per call, so four films can take turns. A background job stops after 2 hours, waiting included: use a resumable loop over shots.
- In your own report, give a time or count only if a log or file shows it.

## Working side by side
- Own worktree: `git -C ~/Matt-Studio/video-editor worktree add ~/Matt-Studio/video-editor-<slug> -b claude/<slug> origin/claude/brave-fermat-iqadwk`; link `.venv` as `PARALLEL.md` says and never commit the link.
- Stay inside `~/Matt-Studio` (shared Mac user). Don't touch any open Blender window, other folders or other branches.
- Nobody is there to answer prompts: no deletions in commands, no `SendUserFile`, no questions to the user.
- Free tools only, nothing posted or queued, no pull request, nothing to `main`.

## Deliver
`projects/<slug>/renders/<slug>_v1.mp4` (1080x1920, 30 fps, under 50 MB), cover, contact sheet, `brief.md`, `flaws.json`, sources, `caption.md`. Commit and push without renders.
Final message: path, length, hook and its technique, showpieces, flaws found / fixed / left with times, and what to listen for.
