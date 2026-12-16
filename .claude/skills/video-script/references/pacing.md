# Pacing

From The Explainer Playbook ch 2 (notes: `lab/playbook/notes-A.md` §3), adapted 2026-12-13. A video has two
rates, and most pacing mistakes come from confusing them: **new information** (what the voice adds) and **new visual
events** (what the picture adds). Fast cutting doesn't make a video faster to follow; too much information per second
does. The numbers below are the book's house values, untested on short-form. They are starting points, measured by
`scripts/qa.py`; the hand-run videos and Tracking tune them.

## Terms

- **Idea unit:** one claim, quantity or causal link the viewer hasn't heard yet. "Rain soaks up carbon dioxide and
  turns into a weak acid" is 2 (the soaking, the acid). A name heard for the first time with nothing said about it is
  not a unit; a number is one; "because", "so", "which means" usually start one. A repeat, a recap or a question
  adds 0.
- **Segment:** one script line, one picture idea, normally 2–8 s.
- **Rest:** a line of at most one unit (a turn, "So what does surge do?", a picture left to play), or a 0.3–0.5 s
  pause with nothing new on screen, right after a key number or before the payoff. Two or three per 45 s, no more.
- **Open loop:** a question raised now and answered later. The hook opens the big loop; a smaller loop opens in the
  middle third and closes before the payoff, so the middle has its own reason to keep watching.

## Rules

| What | Rule | Check |
|---|---|---|
| Speaking rate | 150–165 wpm overall; slower for a question, the payoff, the sign-off (≥ 120); never above ~170 in a line. Our cloned voices read 180–245 inside a line, so the voice step slows them (`fit_pace.py`, ai-voiceover). | `pace.overallWpm`, `pace.segmentWpm` (render; fail above 180 per line until calibrated) |
| Word budget | Words for a segment = seconds × 160 ÷ 60 (7.4 s → 20 words). Write to the budget before writing the words. | `script.wordBudget` per line where a line has seconds (warn up to +10 %, fail beyond); `plan.budget` for the whole script |
| Density | Aim for about 3 idea units per 10 s, never more than 5. When a stretch is over, split the line, move a unit into the picture, or cut it. The densest stretch gets the simplest, most familiar picture. | `pace.density` (fail > 5) |
| Rest | After the hook, a rest at least every 15 s; put one just before the heaviest stretch. | `pace.rest` (warn) |
| Big loop | Opens in the hook, before any explanation; the payoff starts after 60% of the length, ideally in the final 30%, and is one idea. Answering at 0:12 leaves the rest without a reason; never answering cheats. | `pace.loop` (fail < 60%) |
| Smaller loop | One opens in the middle third and closes before the payoff. | `pace.midLoop` (warn) |
| First sentence | Finished by about 3 s. | `hook.firstSentence` (warn) |
| Ending | The last word ends at least 0.3 s before the video does. | `timing.lastWord` (fail) |

The picture and sound rules (keyed events, holds, cuts, captions, sound density) are measured on the render:
animated-video [review](../../animated-video/references/review.md#measured-checks-qapy).

## pace.json

Written with the script, next to `hooks.json` (`projects/<slug>/pace.json`), from the final lines exactly as the voice
will say them. Tag every line's units honestly: the code adds them up, the judgement is yours.

```json
{
  "target_s": 40,
  "structure": "misconception-correction-demo",
  "brand": "coding-journey",
  "lines": [
    {"id": "1", "text": "Your headphones don't just block noise. They add sound.",
     "caption": "Your headphones don't just block noise. They add sound.",
     "ideas": 1, "role": "hook", "claims": ["F01"], "card": "THEY ADD SOUND"},
    {"id": "4", "text": "So what does the speaker play?", "caption": "So what does the speaker play?",
     "ideas": 0, "role": "rest"},
    {"id": "9", "text": "In a test by Acme Audio, the hum dropped by thirty decibels.",
     "caption": "In a test by Acme Audio, the hum dropped by 30 decibels.",
     "ideas": 1, "role": "evidence", "claims": ["F04"]},
    {"id": "11", "text": "So the quiet you hear is extra sound, not a wall.",
     "caption": "So the quiet you hear is extra sound, not a wall.", "ideas": 1, "role": "payoff", "claims": ["F01"]}
  ],
  "loops": [
    {"kind": "big", "opens": "1", "closes": "11"},
    {"kind": "mid", "opens": "8", "closes": "10", "question": "Why do voices still get through?"}
  ]
}
```

Each line: `text` (the spoken form, [ear rules](ear-rules.md)), `caption` (the same words, digits allowed), `ideas`,
`role`, `claims` (research ids, [research](research.md)), `card` (on-screen text, if any) and, for mechanism lines,
`link` (a plan.json chain link), and optionally `seconds` (the line's planned slot, or `start`/`end`; plan.json may
instead carry the split as `budget.lines`, `{"9": 7.4}`), which `script.wordBudget` holds to seconds × 160 ÷ 60 words;
without either, only the total is checked. FACE lines on avatar accounts carry `slot` ([avatar-cutins](../../avatar-cutins/SKILL.md)).
Roles follow the explanation order: `hook`, `misconception`, `parts`, `mechanism`,
`evidence`, `limit`, `payoff`, `signoff`, with `rest` anywhere ([order](order.md)); a rest, payoff or sign-off may
be slower. `structure` is the structures.json id; `brand` loads the brand lexicon. The big loop's `closes` line is
the payoff and must deliver the chosen hook's `promise` (hooks.json). A video that isn't an explainer sets
`"explainer": false`.

## Run it

```bash
python3 .claude/skills/video-script/scripts/qa.py --project projects/<slug> --stage script
```

It estimates every line at the profile's pace and writes `projects/<slug>/qa-script.json`. Fix every `fail` before the
script is delivered; a `warn` stays only with a reason in the delivery. The same run also checks the order, the
spoken and caption text, the claim ids and the fact plan ([order](order.md#what-qapy-checks)). After the render the same script runs with
`--stage render` on the real word timings.

## Where viewers leave (for the reviewer and, later, Tracking)

The retention graph has five common shapes, each a hypothesis to check, not a diagnosis: an **opening cliff** (frame
0, first words, a cover or caption promising what the opening doesn't show), a **mid ledge** (a density spike, a
term not yet earned, a scene that doesn't advance the chain), a **steady leak** (no smaller loop, flat rate, no rests),
an **exit before the payoff** (the answer came early, or the payoff is two ideas), and a **rewatch bump** (a dense
moment worth a second look, or a number on screen too briefly).
