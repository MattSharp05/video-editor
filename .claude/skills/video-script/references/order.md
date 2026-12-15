# The explanation order, line roles and what qa.py checks

From The Explainer Playbook ch 3 (3.12, the default explanation order) and ch 5 (5.5 structures, 5.6 ear rules);
notes in `lab/playbook/notes-B.md` and `notes-C.md`. Matthew, 2026-12-13: **strict order for explainers, enforced by
the checker**. Muddled explainers usually have a step out of order: parts used before they are named, evidence before
its claim, the payoff before the mechanism.

## The order

**hook → misconception (named once) → name the parts → mechanism, one link per line → evidence → limit or objection
→ payoff** (→ an optional sign-off).

| Role | The line | Notes |
|---|---|---|
| `hook` | the chosen verbal hook ([hook-types](hook-types.md)) | a refutation hook that names the myth carries `"myth": true` and then is the one naming |
| `misconception` | the wrong belief, once, plainly, as the viewer says it, rejected in the same or the next sentence | in the first third; never repeated for effect |
| `parts` | names the two or three things the viewer must track, each with its picture | before they interact |
| `mechanism` | one chain link (`"link": "L2"` from plan.json), shown while spoken | the links in chain order; counterfactual links (`C1`…) in their own order |
| `evidence` | one sourced number or case, with its limitation | after the mechanism it supports |
| `limit` | what it doesn't do, or the strongest objection in one line | where fairness goes (money, harm, blame); no sound effect on that beat |
| `payoff` | the general rule that answers the hook's implied question | the big loop closes here; after 60% of the length |
| `signoff` | brand line or one short call to action | optional |
| `rest` | a turn or a held picture (pacing) | allowed anywhere; doesn't count for the order |
| `candidate` | a wrong answer ruled out (question structure only) | at most two |

## Structures

Each structure in [structures.json](structures.json) maps onto the order (`order.parts`). The order is the default;
these relaxations are the only exceptions:

| Structure | Its parts hold | Myth line | Relaxed |
|---|---|---|---|
| Mystery → explanation → payoff | mystery = hook (+ myth); explanation = parts → mechanism → evidence → limit; payoff | optional | nothing |
| Misconception → correction → demonstration | misconception = hook + myth; correction = parts + first links; demonstration = remaining links → evidence → limit → payoff | **required** | nothing |
| Question → investigation → mechanism | question = hook; investigation = up to two `candidate` answers ruled out (+ myth) → parts; mechanism → evidence → limit → payoff | optional | `candidates`: up to two candidate lines in the myth's place |
| Unexpected fact → cause → implication | fact = hook (it cites the fact's claim); cause = myth → parts → mechanism with evidence; implication = limit → payoff | optional | `evidence-in-mechanism`: evidence may sit between links (never before the first) |
| Before → mechanism → after | before = hook (+ myth) → parts; mechanism → evidence; after = limit → payoff | optional | nothing |
| Comparison → insight → conclusion | comparison = hook (+ myth) → parts (**required**: both things on one shared axis); insight = mechanism → evidence; conclusion = limit → payoff | optional | nothing |

"Optional" means plan.json may say `"misconception": "none"`; when the plan names one, a line must name it once.
Videos that aren't explainers (a talking-head story, a screen-recording tip) set `"explainer": false` in pace.json and
skip the order checks; every other video made in code is an explainer.

## pace.json lines

```json
{"id": "9", "text": "In a test by Acme Audio, the hum dropped by thirty decibels.",
 "caption": "In a test by Acme Audio, the hum dropped by 30 decibels.",
 "ideas": 1, "role": "evidence", "claims": ["F04"], "card": "-30 DECIBELS"}
```

`text` is the spoken form exactly as the voice will say it; `caption` the burned-in caption (digits allowed, same
words); `claims` the research ids the line relies on; `card` the on-screen text, if any; `link` for mechanism lines.
pace.json also records `"structure"` (and `"brand"` for the brand lexicon). Full file: [pacing](pacing.md#pacejson).

## What qa.py checks

`python3 SKILL_DIR/scripts/qa.py --project projects/<slug> --stage script` (pacing checks first, then these):

| Check | Fails | Warns |
|---|---|---|
| `order.structure` | unknown id; pace.json and plan.json disagree | none recorded (the default order is checked) |
| `order.roles` | a line without a role, an unknown role, a role out of order | |
| `order.required` | no hook, mechanism or payoff (or parts, for comparison) | no parts, evidence or limit |
| `order.myth` | named more than once; never named when the plan or structure has one; over two candidates | named after the first third; a line that seems to restate it |
| `order.links` | a link out of chain order, an unknown link, a chain link no line explains | a mechanism line with no link or two links |
| `spoken.form` | digits, %, symbols, abbreviations in `text` (a lexicon word is allowed) | |
| `caption.match` | a caption that says other words than the voice (number formatting aside) | lines without a caption |
| `ear.sentences` | a sentence over 20 spoken words | over 12 |
| `ear.pronouns` | | a line opening on a pronoun ([ear rules](ear-rules.md)) |
| `facts.research` | a claim missing a field, a bad enum, a claim number not in its quote, an exclusion without a reason, a question without an answer | no questions; a company-authored claim without `org`; no research.json |
| `facts.claims` | a spoken, caption or card number with no claim or not in the cited claims; a cited id missing or unapproved | |
| `facts.cited` | | a misconception, mechanism or evidence line citing nothing |
| `facts.company` | | a line citing a company-authored claim without naming the company aloud |
| `plan.schema` | no objective or misconception, a chain outside 3–6, a link without claims, a miscomputed budget | objective wording; no plan.json |
| `plan.facts` | an unknown outcome; a qualification not SAY; a SAY fact no line cites; a CUT fact a line cites; LABEL without `via` | an unsorted claim; a POST CAPTION fact a line cites |
| `plan.analogies` | a card with under two rows, no row where it breaks, or no decision | |
| `plan.budget` | spoken words over 130% of the budget | over 110% |
| `script.wordBudget` | a line over its seconds × 160 ÷ 60 words by more than 10% (seconds from the line or `budget.lines`; [pacing](pacing.md)) | a line up to 10% over |
| `script.readingLevel` | | spoken text above Flesch-Kincaid grade 3 ([ear rules](ear-rules.md)) |
| `script.absolutes` | "most people think/believe" on a line with no claim id | an uncited only / never / all / always / every / most in a spoken line or card ([hook-types](hook-types.md)) |
| `script.sourceOnScreen` | a card or caption with `source:`, `via` + a name, a URL, or a parenthetical year or citation ([hook-types](hook-types.md#the-frame-0-rules)) | |
| `avatar.faceLine` | a first-person use claim ("I tried", "I use", "I've been using", "I bought") in an avatar video | a FACE line (`slot`) over 12 words ([disclosure](../../avatar-cutins/references/disclosure.md)) |

A lone "one" spelled as a word is an article ("one test"), not a quantity; "one in four" is a ratio and is traced to
"25%" in a claim as well as to "one in four". Planted-error tests for every check: `fixtures/`, run with
`python3 SKILL_DIR/scripts/run_fixtures.py` after any change to a check or this page.
