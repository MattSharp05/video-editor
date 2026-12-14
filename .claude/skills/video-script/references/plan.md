# The fact plan: `plan.json`, before any line is written

From The Explainer Playbook ch 3 (3.10 the four-step tool, 3.11, 3.15.3 the explanation architect, the analogy
mapping card); notes in `lab/playbook/notes-B.md`. Adopted with Matthew 2026-12-13, with two changes: **no on-screen
labels** ("Simplified", "Illustrative data"; a simplification must pass the expert test instead), and the plan feeds
the post caption. The plan and the sentences come from the same session: a plan written elsewhere gets ignored.

## Steps

1. **Objective:** "After watching, the viewer can explain …" in one sentence.
2. **Misconception** in the viewer's own words, as they would say it ("They just block sound, like a good earplug"),
   or `"none"` when the structure allows it ([order](order.md)). From `research.json → misconceptions`; a belief nobody
   holds is not a misconception.
3. **Structure:** one id from [structures.json](structures.json), chosen by what the viewer brings (a wrong belief, a
   question, nothing). On a routine the planner picked it; keep it unless the facts can't carry it.
4. **Cause chain:** 3–6 links, A → B → C, each tied to approved claim ids. Each link becomes one mechanism line and
   one visible beat. Add the **counterfactual** chain when the mechanism prevents something (what happens without it).
   A link with no claim behind it is a hole: research it or change the chain.
5. **Word budget:** words = seconds × 160 ÷ 60 (40 s → 107). Stop and rethink the scope if the SAY facts can't fit:
   cut facts, never speed the voice.
6. **Sort every candidate fact** (every approved claim) with the five questions: necessary for the objective? on the
   chain or refuting the myth? checked? can the picture carry it? would leaving it out make anything misleading?

   | Outcome | When | Where it goes |
   |---|---|---|
   | `SAY` | necessary, on the chain, checked | a spoken line that cites it |
   | `SHOW` | on the chain, checked, the picture can carry it | the picture (animated-video), no card needed |
   | `LABEL` | needed for honesty, not on the chain | **say it or show it** (`"via": "say"` or `"show"`); we put no labels on screen |
   | `POST CAPTION` | true and interesting, not needed | the post caption (`post_caption`) |
   | `CUT` | unchecked, or no to everything | nowhere; add it to `research.json → excluded` with the reason |

   **A qualification is SAY, never CUT** (`"qualification": true`): when leaving a fact out would make a line
   misleading (the video would imply total silence without "voices still get through"), the fact is said.
7. **Simplify the level, not the logic.** Every simplification must pass the expert test: an expert would call it
   incomplete, never wrong. Dropping a condition or a quantity can pass; adding a mechanism fails ("the app raises
   prices because it knows you're desperate" adds intent). "Only", "never", "all" are where simplifications turn false
   (`script.absolutes` warns on them in a line that cites no claim).
8. **Analogies:** animating the real mechanism stays the default. An analogy gets a **mapping card** before it enters
   the script: one row per relationship (familiar part → real thing), at least one row where it breaks, and a decision:
   `narration`, `on screen only`, `post caption only` or `drop`. It must map relationships, not looks, and cost fewer
   words than the plain explanation. Test: answer the check question from the analogy alone; if the answer is wrong,
   drop it. The script reviewer and the fact-check pass read the card.
9. **Check question:** one question a viewer can answer from the script alone (it also tests the script).

## Format

```json
{
  "structure": "misconception-correction-demo",
  "objective": "After watching, the viewer can explain why noise-cancelling headphones add sound.",
  "misconception": "They just block sound, like a really good earplug.",
  "chain": [
    {"id": "L1", "link": "the microphone hears the hum", "claims": ["F01"]},
    {"id": "L2", "link": "the speaker plays the same wave flipped", "claims": ["F01"]},
    {"id": "L3", "link": "peak meets trough, the two cancel", "claims": ["F03"]}
  ],
  "counterfactual": [],
  "budget": {"seconds": 40, "wpm": 160, "words": 107},
  "facts": [
    {"claim": "F01", "outcome": "SAY", "reason": "the correction, links one and two"},
    {"claim": "F02", "outcome": "SAY", "qualification": true, "reason": "without it the video implies silence"},
    {"claim": "F05", "outcome": "POST CAPTION", "reason": "true, off the chain"}
  ],
  "analogies": [
    {"name": "two people pushing a swing from opposite sides",
     "card": [
       {"part": "one pusher", "real": "the outside hum", "maps": true},
       {"part": "the other pusher", "real": "the flipped copy", "maps": true},
       {"part": "pushers plan ahead", "real": "headphones react to sound already arriving", "maps": false,
        "breaks": "headphones react, they don't plan"}],
     "decision": "post caption only", "why": "animating the real waves is clearer"}
  ],
  "post_caption": ["F05"],
  "check_question": "Why is a plane engine easier to cancel than a friend's voice?"
}
```

Counterfactual links use their own ids (`C1`, `C2`…). `qa.py --stage script` checks the plan (`plan.schema`,
`plan.facts`, `plan.analogies`, `plan.budget`) and that the mechanism lines walk the chain (`order.links`).
