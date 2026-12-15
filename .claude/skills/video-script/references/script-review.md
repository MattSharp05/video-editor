# The fresh script reviewer

From The Explainer Playbook ch 5 (5.9 step 17, 5.11 rubric and prompt) and ch 3 (3.15.5, the illusion of explanatory
depth); notes in `lab/playbook/notes-C.md` and `notes-B.md`. Adopted with Matthew 2026-12-13: a fresh reviewer that
sees only the research, the hooks and the script lists blocking findings before the script checkpoint; two rounds at
most. The writer (and any model that wrote it) overrates how clear the script is; only a reader without the writer's
reasoning catches the missing link.

## When

After `qa.py --stage script` has no fail. The reviewer is a **fresh subagent** (never the session that wrote the
script, never with the conversation): it gets the brief below and reads the files itself.

## Brief

> You are the script reviewer for a short explainer. Read `.claude/skills/video-script/references/script-review.md`
> (Rubric, Output) first. Then read only these files in `projects/<slug>/`: `research.json`, `plan.json`,
> `hooks.json`, `pace.json`. Do not ask why anything was written. Review the script (the `text` of every line in
> pace.json, in order, with its role, claims and caption) against the rubric. List findings only: line id, rule,
> severity (blocking, major, minor) and a suggested fix. Do not rewrite the script. Write the findings to
> `projects/<slug>/review-script.json` and reply with the counts per severity.
> Before you finish, quote the line that answers the hook's implied question; if you can't, that is your first
> finding (rule `promise`, blocking).

If it rewrites, repeat "findings only". If it praises everything, ask it to quote the promise line and the line that
explains each chain link.

## Rubric

| Rule id | Pass when | Usually |
|---|---|---|
| `myth-once` | the misconception is named once, plainly, early, rejected in the same or the next sentence, and replaced by the mechanism | blocking if it's never contradicted or repeated for effect |
| `chain` | the causes run unbroken from trigger to payoff: every link of plan.json's chain is explained, in order, each by the line before it; no link used before it is introduced | blocking for a missing or reversed link |
| `promise` | the payoff answers the hook's implied question (write the question, quote the answer line) | blocking |
| `numbers` | every number cites an approved claim and honours its caveat ("one event", "US only", "the maker's own test"); a company's own study is named aloud | blocking for an untraced number or a dropped caveat |
| `simplification` | an expert would call each simplification incomplete, never wrong; none adds a mechanism research.json doesn't support | blocking when it adds a mechanism |
| `picture-first` | no term before its picture; each part named before it interacts | major |
| `fairness` | where the topic touches money, harm or blame, the strongest objection is acknowledged in one line | major (blocking when it is absent and the script takes a side) |
| `ear` | no sentence over 20 spoken words; numbers as people say them; no orphan pronoun ([ear rules](ear-rules.md)) | major over 20, minor otherwise |
| `analogy` | every analogy in the script has a valid mapping card in plan.json (relationships, a row where it breaks, a decision) and is used as decided | major |
| `order` | the roles follow the structure's explanation order ([order](order.md)) | major |
| `check-question` | plan.json's check question can be answered from the script alone | blocking when it can't |

Severity: **blocking** = the script teaches something false, breaks the chain or misses the promise; it doesn't go to
the checkpoint. **major** = a viewer is likely to lose the thread; fix it. **minor** = polish; fix it when cheap.

## Output: `projects/<slug>/review-script.json`

```json
[
  {"line": "7", "rule": "chain", "severity": "blocking",
   "fix": "nothing says the speaker flips the wave before 'they cancel': add the flip as its own line (L2)"},
  {"line": "9", "rule": "numbers", "severity": "major",
   "fix": "F04 is Acme's own test: say 'a test by Acme Audio'"}
]
```

An empty list means no findings. `line` is a pace.json line id, or `"script"` for a finding about the whole.

## Rounds

1. Round 1: the reviewer writes `review-script.json`. The writer fixes every blocking and major finding (minor when
   cheap), reruns `qa.py --stage script` until it has no fail, and keeps round 1 as `review-script.r1.json`.
2. Round 2: a **new** fresh reviewer (not the first one resumed) reviews the fixed files the same way.
3. After round 2, stop. No third round: endless writer–reviewer loops burn usage without improving the judgement.
   Anything still blocking means the script failed (Matthew, 2026-12-14: "just start on a new video script"): throw
   it away and write a **new script** from the research and the plan, from the hooks on, with a different structure
   or angle where the blocker came from it, then two fresh review rounds again. Keep the old one as `script.v1.md`
   and say why in the checkpoint's `intent` (factory). If the new script also has a blocker after its two rounds,
   report it (by hand: in the delivery; factory: in `intent`) and go on; there is no third script.
