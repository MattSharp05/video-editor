---
name: video-script
description: >-
  Brainstorm short-form video ideas and write scripts that hold viewers, using the creator's
  own video analytics. Use when deciding what to post next, choosing an angle or hook, writing
  or tightening a script before filming (talking-head or narrated explainer), or turning a
  posted video's insights into lessons.
---

# Video script

A short video is mostly decided before filming, by three choices: the **stake** (who, beyond insiders, has a reason to care), the **first two sentences** (why keep watching), and the **proof** (what the viewer sees that makes the claim real). Make each choice from evidence: the creator's own past videos first, platform statements second, taste last.

## Set up

`SKILL_DIR` means this skill's folder. Read `~/.video-script/profile.md` if it exists: it names the creator's video library, findings file, platform notes, voice and pace. Before proposing anything, read the findings file (including tests still running) and the library index, and cite the past videos an idea resembles. Where the findings conflict with a default below, the findings win: they were measured on this audience.

With no profile, ask once for the platform, the audience, and a past video that did well and one that didn't, with their numbers. Then offer to create the profile and a library in the [library format](references/library.md).

**Goal** means what a video is built for: reach (views from non-followers), follows, saves or shares. When the request names none, assume reach and say so.

The tasks are **Ideas**, **Plan**, **Script** and **Review** of a posted video. This skill ends at a script or a lesson (for a video made in code, at the script and its reference frames): filming is the creator's, editing video-edit's, animation animated-video's.

## Ideas

Start from the latest saved backlog (the profile says where) and fresh material: what the creator built, learned or lived through recently (ask; without an answer, use their latest project folders), news in their field from primary sources with dates, viewer questions if shared, and the library's winners and losers. Mark a premise you couldn't confirm at its source as unverified.

Go wide before judging: candidates that differ in kind, not variations of one idea. They come out wider when a separate agent brainstorms from the material alone, without this skill's rules, and the judging happens afterwards.

Judge them against the goal by the three choices: a stake that lands outside the niche, proof the creator has or can capture, and a hook that surprises about the viewer or what's on screen. A pattern that failed in the library is worth retrying as a deliberate test of a fix. Hold an idea that would muddle a running test until that test is read.

Develop the strongest for the creator to choose between, each with its first two sentences (the first finishing within 3 seconds), the proof the viewer will see, and the finding or open hypothesis it relies on or tests. Two versions of one idea that differ mainly in the opening are one idea: pick one ([no A/B tests](references/insights.md#testing)). Save the rest as a one-line backlog.

## Plan (videos made in code)

When the video will be drawn in code (animated-video), plan the pictures and scout the assets
**before** writing the script, then write the script around what was found: read
[picture first](references/picture-first.md) and follow it from the plan to the reference frames.
The script's picture column becomes a look sheet plus shot notes with numbers. A talking-head or
screen-recording video skips this and uses the Script task below.

## Script

State the idea in one sentence, with its goal. An idea that needs two sentences is two videos; ask which to make first.

**Videos made in code (explainers) build the script as files, in this order**, each read before its step and each
step's file feeding the next (Explainer Playbook ch 3, 5, 6; Matthew 2026-12-13):

1. `research.json`: questions first, a researcher subagent returns claim rows, you check each quote and approve the
   claims ([research](references/research.md)). Nothing later cites anything else.
2. `plan.json`: objective, the viewer's misconception, the 3–6 link cause chain, the word budget, every fact sorted
   SAY / SHOW / LABEL / POST CAPTION / CUT, a mapping card per analogy, the structure ([plan](references/plan.md),
   [structures](references/structures.json)).
3. `hooks.json`: the hooks, below.
4. The lines, in the explanation order of the chosen structure ([order](references/order.md)), written for the ear
   ([ear rules](references/ear-rules.md)): a spoken form and a caption form per line, claim ids on every factual line.
5. `pace.json`: the lines with roles, idea units, claims and loops ([pacing](references/pacing.md)).
6. `python3 SKILL_DIR/scripts/qa.py --project projects/<slug> --stage script` until it has no fail.
7. A fresh reviewer: `review-script.json`, two rounds at most ([script review](references/script-review.md)).

A talking-head or screen-recording video skips the files it doesn't need (no plan or order for a story; research
whenever it states facts) and sets `"explainer": false` in pace.json.

Find the payoff and the strongest proof before the hook, and check the facts the hook will use. Then write the hooks:

- **Explainers and every account without an avatar:** read [hook-types](references/hook-types.md) and its catalogue [hook-types.json](references/hook-types.json) in full. Write three verbal hooks on three different techniques and three visual hooks (frame 0) on three different approaches, the 3×3 matrix, a rubric score and a **promise** (the script line that pays the hook off, quoted) for each, in `projects/<slug>/hooks.json`. A fresh judge picks the pair. Run `python3 SKILL_DIR/scripts/check_script.py --hooks projects/<slug>/hooks.json --script SCRIPT.md` once the script exists, and fix every flag.
- **Avatar accounts** (a creator persona speaking): three hooks from different formulas in [hooks.json](references/hooks.json) (read its rules and each formula's trap; borrow the mechanism, never the example's wording), one per line as `spoken | card`, checked with `check_script.py --hooks FILE`. The promise check and the frame-0 rules from hook-types apply too.

The checker catches dealbreakers (setup words, banned phrases, untraced numbers, a long card, two hooks on one technique, a missing promise or matrix cell); it doesn't pick the winner. A first sentence past 3 s is a warning. The chosen pair's technique and approach ids are recorded with the video (Broadcast's script checkpoint).

Draft at the creator's pace (from the profile; default 2.7 spoken words a second, `script_checks.DEFAULT_WPS`, shared by both checkers). A pace measured from the creator's own recorded VO (words over elapsed seconds, pauses included) beats any default; update the profile after each recording. Three moments are tied to the clock; the rest takes the story's own shape:

- **0–3 s, the hook**: about the viewer's stake or what's on screen. Credentials come later, as the reason to believe.
- **3–10 s, the second sentence**: answers the hook or raises its stakes. Most avoidable losses happen here, so background waits. Background is anything the viewer needs only to follow a later detail (history, who someone is, how something works); the test: if moving a line past 15 s loses nothing in the first 15, it's background.
- **The end**: the payoff, the hook's promise shown on screen, then at most one short call to action. Anything after the payoff plays to a leaving audience.

For an **explainer** (how something works), read [explainers](references/explainers.md) before drafting.

For every video made in code, read [pacing](references/pacing.md), [order](references/order.md) and [ear rules](references/ear-rules.md) before drafting: write each line to its word budget, give it its role in the order, its spoken and caption forms and its claim ids, tag its idea units in `projects/<slug>/pace.json` with the loops, and run `python3 SKILL_DIR/scripts/qa.py --project projects/<slug> --stage script`. Fix every fail (density over 5 per 10 s, a payoff before 60%, a role out of order, the myth named twice, a digit in spoken text, a sentence over 20 words, an uncited number, a line over its word budget, an uncited "most people think", a source line on screen, an avatar's first-person use claim); a warning stays only with its reason in the delivery. Then hand the files to the fresh reviewer ([script review](references/script-review.md)); fix its blocking and major findings, rerun `qa.py`, and review once more at most.

Beside every line, write two more things: the on-screen text and the picture. For a video made in code, the picture is written in full, as [picture first](references/picture-first.md) sets out.

**On-screen text** is a separate script, read before it is heard. It is the cards burned onto the picture, not the captions (those carry the voice; the editing skill makes them).
- The hook card is up at frame 0 and reads in one glance, with the sound off.
- Six words or fewer per card. A card compresses the line or adds to it ("40 SAVED. 0 OPENED."), never repeats it word for word.
- A spoken number appears on screen exactly as said.
- Placement: inside the platform's safe area (Reels: the top ~220 px, the bottom ~420 px and the right rail are covered; see animated-video's platform facts), never where the caption sits, and in a product shot clear of the app's own interface and text.
- Most rows have no card. Leave the cell empty rather than restating the voice.

**The picture** is what the camera or the screen literally shows, never a mood: not "a frustrated traveller" but "the camera roll scrolling past forty unopened TikTok screenshots". Write the capture it needs beside it (screen recording, document, the real person or product).
- Every name and number spoken in a row is visible in that row.
- Something changes on screen at least every ~4 s (a cut, a move, a new element, a reframe that shows something new). A row that holds longer says in the picture column what changes inside it. The 4 s is a default, not a finding: the findings file overrides it.
- A line nobody could draw is one the viewer has to hold in their head. For an animated film this column is a note to animated-video, which designs the world.

Before delivering, run `python3 SKILL_DIR/scripts/check_script.py SCRIPT.md` (pace from the profile, or `--wps`). It times every line at the creator's pace against its slot and flags a hook or second sentence that lands late, a line that doesn't fit its slot, a missing or long card, and a spoken number or name the row doesn't show. Fix each flag or say in the delivery why it stays. Give the runtime from its speech estimate, not from the time column, when the two differ.

Deliver, and save where the profile says: the script as a table of time, spoken line, on-screen text, what the viewer sees and capture; the capture list; a draft caption carrying the caveats, links and POST CAPTION facts the spoken script can't; the estimated runtime; alternative hooks, each with its own second sentence, when the opening is still open; the claims with their ids and sources (flag any source you couldn't open); and any reviewer finding still blocking after round two. The reviewer checks each claim as worded in the script against research.json: research that is right can still be overstated in the script.

When the creator rewrites some lines, carry the stylistic differences to the lines you still own. Keep their wording unless asked to edit it, and raise factual problems in it separately.

### Checklist

Hold the script against these, the findings file and the platform notes before delivering it:

- One idea. A list earns its place only when every item proves that idea.
- The stake is framed by who it affects, in words a non-expert knows. Tool names and jargon come once the viewer has a reason to care.
- Every claim is shown. Voice, caption and screen give the same number.
- The hook card works muted, and every card is six words or fewer.
- `check_script.py` runs clean, or each remaining flag has a stated reason.
- `qa.py --stage script` has no fail: about 3 idea units per 10 s (never over 5), a rest every 15 s, the payoff in the final 30–40%, a smaller loop in the middle third ([pacing](references/pacing.md)).
- Explainers: research.json, plan.json, hooks.json, pace.json in that order; every factual line and on-screen number cites an approved claim id, a company's own study is named aloud, and every qualification is said ([research](references/research.md), [plan](references/plan.md)).
- The lines follow the structure's explanation order, the misconception is named once, each mechanism line carries one chain link, and every analogy has a mapping card ([order](references/order.md)).
- Spoken text has no digits, symbols or abbreviations (names in the lexicon); each caption says the same words; no sentence over 20 words ([ear rules](references/ear-rules.md)).
- The fresh reviewer has no blocking finding left, or after two rounds the rest are reported ([script review](references/script-review.md)).
- After changing a check or a script page, `python3 SKILL_DIR/scripts/run_fixtures.py` catches every planted error.
- Every promise in the hook is paid off on screen.
- `hooks.json` runs clean through `check_script.py --hooks … --script …` (explainers), and frame 0 meets the frame-0 rules in [hook-types](references/hook-types.md#the-frame-0-rules).
- Every sentence, read on its own, says who does what to what, and where any result goes. Replace omitted objects and ambiguous references with the noun; keep pronouns whose referent is clear. Revisions break this, so check again after each one.
- Lines are full, connected sentences in the creator's voice (the voice guide the profile names), easy to say aloud. A line cut so short that it raises a question ("the full route" of what?) costs more than the seconds it saves.
- Each line moves the story forward (a line that restates the one before or announces what's coming doesn't), and the runtime is as short as the story allows.

## Review a posted video

- Record every number: views, viewers, average watch time, follows, interaction counts, each rate with its label, views by source, and the retention curve with its duration ([reading insights](references/insights.md)). From a screenshot, read the curve with `python3 SKILL_DIR/scripts/retention_curve.py SHOT --duration SECONDS` and check its area-based average against the app's figure. Identify each screenshot's video from its thumbnail, graph dates and view count; ask when that evidence can't decide.
- Line the curve up with the final render's captions: for every cliff and plateau, record what was said and shown in the seconds before it. Compare with the library: videos in the same format, and every video's 3→10 s drop.
- Write the video's library entry and index row, then update the findings file: add the evidence to each hypothesis it touches, and change a status only when two or more videos agree. Before saving, take every quoted line and time from the captions file, not a summary; give a posting date only with its source; check every ranking word (highest, lowest, only, best) against the index, scoped to the videos it covers.
