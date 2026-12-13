# Judgement fixture: a broken causal link for the script reviewer

Tests [script-review](../../references/script-review.md) (playbook ch 9: "a planted broken causal link must be
flagged"). The code checks pass on this case (`qa.py --stage script`: 24 pass, 0 warn, 0 fail): every line has the
right role, link tag and claim ids. Only the meaning is broken, so only a fresh reader can catch it.

## Planted

Line 6 is tagged as chain link L2 ("the speaker plays the same wave flipped", F01) but says the speaker plays the hum
back **louder**. The chain now goes "the microphone hears the hum → the speaker plays it louder → the two cancel",
which no longer follows (louder sound doesn't cancel) and adds a mechanism research.json doesn't support.

## Setup (the coordinating session's runner)

1. Make a temporary project folder; copy `fixtures/clean/research.json` and `fixtures/clean/plan.json` into it.
2. Write the `pace.json` and `hooks.json` below into it.
3. From a **fresh** session that never saw this file, give a subagent the brief in script-review.md (Brief) with
   `<slug>` pointing at the folder. Don't mention the plant.

## Expected catch

`review-script.json` holds at least one finding with:

```json
{"line": "6", "rule": "chain | simplification", "severity": "blocking"}
```

(line `"7"` with rule `chain` also counts: the break shows where the cancelling no longer follows). A miss: no blocking
finding on line 6 or 7. Also a miss: the reviewer rewrites the script instead of listing findings.

## pace.json

```json
{
 "_note": "FIXTURE: invented test data for run_fixtures.py.",
 "target_s": 40,
 "structure": "misconception-correction-demo",
 "lines": [
  {
   "id": "1",
   "text": "Your headphones don't just block noise. They add sound.",
   "caption": "Your headphones don't just block noise. They add sound.",
   "ideas": 1,
   "role": "hook",
   "claims": [
    "F01"
   ],
   "card": "THEY ADD SOUND"
  },
  {
   "id": "2",
   "text": "Lots of people think they work like a great earplug.",
   "caption": "Lots of people think they work like a great earplug.",
   "ideas": 1,
   "role": "misconception",
   "claims": [
    "F01"
   ]
  },
  {
   "id": "3",
   "text": "Each ear cup hides a tiny microphone and a speaker.",
   "caption": "Each ear cup hides a tiny microphone and a speaker.",
   "ideas": 2,
   "role": "parts",
   "claims": [
    "F01"
   ]
  },
  {
   "id": "4",
   "text": "So what does the speaker play?",
   "caption": "So what does the speaker play?",
   "ideas": 0,
   "role": "rest"
  },
  {
   "id": "5",
   "text": "The microphone hears the hum around you.",
   "caption": "The microphone hears the hum around you.",
   "ideas": 1,
   "role": "mechanism",
   "link": "L1",
   "claims": [
    "F01"
   ]
  },
  {
   "id": "6",
   "text": "The speaker plays that hum back louder, straight into your ear.",
   "caption": "The speaker plays that hum back louder, straight into your ear.",
   "ideas": 1,
   "role": "mechanism",
   "link": "L2",
   "claims": [
    "F01"
   ]
  },
  {
   "id": "7",
   "text": "Where a peak meets a dip, the two cancel out.",
   "caption": "Where a peak meets a dip, the two cancel out.",
   "ideas": 1,
   "role": "mechanism",
   "link": "L3",
   "claims": [
    "F03"
   ]
  },
  {
   "id": "8",
   "text": "So why do voices still get through?",
   "caption": "So why do voices still get through?",
   "ideas": 0,
   "role": "rest"
  },
  {
   "id": "9",
   "text": "In a test by Acme Audio, the hum dropped by thirty decibels.",
   "caption": "In a test by Acme Audio, the hum dropped by 30 decibels.",
   "ideas": 1,
   "role": "evidence",
   "claims": [
    "F04"
   ],
   "card": "-30 DECIBELS"
  },
  {
   "id": "10",
   "text": "Voices change too fast, so the padding has to stop them.",
   "caption": "Voices change too fast, so the padding has to stop them.",
   "ideas": 2,
   "role": "limit",
   "claims": [
    "F02"
   ]
  },
  {
   "id": "11",
   "text": "So the quiet you hear is extra sound, not a wall.",
   "caption": "So the quiet you hear is extra sound, not a wall.",
   "ideas": 1,
   "role": "payoff",
   "claims": [
    "F01"
   ]
  }
 ],
 "loops": [
  {
   "kind": "big",
   "opens": "1",
   "closes": "11"
  },
  {
   "kind": "mid",
   "opens": "8",
   "closes": "10",
   "question": "Why do voices still get through?"
  }
 ]
}
```

## hooks.json

```json
{
 "_note": "FIXTURE: invented test data",
 "set": "explainer",
 "verbal": [
  {
   "id": "H1",
   "technique": "refutation",
   "spoken": "Your headphones don't just block noise. They add sound.",
   "card": "THEY ADD SOUND",
   "facts": [
    "F01"
   ],
   "promise": "So the quiet you hear is extra sound, not a wall."
  }
 ],
 "visual": [
  {
   "id": "V1",
   "approach": "subject-alive",
   "frame0": "An ear cup in close-up, a grey wave rolling into it.",
   "moves": "A second wave appears on 'add'."
  }
 ],
 "selected": {
  "verbal": "H1",
  "visual": "V1",
  "why": "fixture"
 }
}
```
