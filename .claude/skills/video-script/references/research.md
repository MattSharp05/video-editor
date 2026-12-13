# Research and claim ids: `research.json`

From The Explainer Playbook ch 5 (5.3, 5.11) and ch 3 (3.15.1–3.15.2, 3.15.6); notes in `lab/playbook/notes-C.md` and
`notes-B.md`. Adopted with Matthew 2026-12-13: every video keeps a `research.json`; factual lines and on-screen numbers
cite its ids; `qa.py` fails an uncited number; a company's own study is named aloud.

Why first: a wrong fact costs one edited line here, a new voice take after the script, a re-render after the film, a
public correction after posting. A plausible wrong fact is harder to spot once it is beautifully animated.

## Procedure

1. **Questions before searching.** Write 4–8 research questions the video must answer: what triggers it, who or what
   does it, the evidence, what happens without it, what the viewer sees today, which popular beliefs are false. One
   question exists to block a known error (the book's "what do riders see today?" blocked an out-of-date "2.1×").
2. **Delegate the search** to a fresh researcher subagent (brief below). Web pages are long and noisy; only claim rows
   come back into the main session.
3. **Check every claim as worded against its quote** (the fact-check pass, in the main session): open the sources
   behind the numbers yourself. Set `confidence`, `caveat` and `approved`. If the quote doesn't support your wording,
   **change the wording, not the quote**.
   - `high` only when a primary source's quote supports the claim exactly as worded; `low` is never approved.
   - A company's own study (`company-authored`) is usable, but its caveat travels into the script: the line that uses
     it names the company aloud (`org`), and the mechanism is paired with independent work where there is any.
   - Seen only in a report or an aggregator: `verification: "secondary"`, and say so in the caveat.
   - Trace a popular story to its origin; one that doesn't survive goes to `excluded` with the reason.
4. **Exclude with reasons**: what was dropped and why (unsupported, out of date, needs a caveat longer than the
   video, off the chain, unsafe to explain). The exclusions are where the myths the researcher found go.
5. Every later file cites only approved ids: the hooks' `facts` (the claim's wording with its id, "… 30 decibels
   (F04)", so `check_script.py` can trace the hook's numbers), `plan.json`, `pace.json` lines (`claims`), the film's
   on-screen numbers. A number added later is a new claim: back through step 3.

## Format

```json
{
  "topic": "How noise-cancelling headphones work",
  "researched": "researcher subagent + fact-check, 2026-12-13",
  "questions": [
    {"id": "Q1", "question": "How do they remove sound?", "answer": ["F01", "F03"]},
    {"id": "Q5", "question": "Do they damage hearing?", "answer": "not found"}
  ],
  "claims": [
    {"id": "F04", "claim": "In Acme Audio's own test, low hum dropped by 30 decibels.",
     "quote": "In our lab test, low-frequency hum was reduced by 30 decibels",
     "source": "Acme Audio white paper, https://…", "source_type": "company-authored", "org": "Acme Audio",
     "accessed": "2026-12-13", "confidence": "medium",
     "caveat": "the maker's own test, one model; name Acme aloud", "verification": "primary", "approved": true}
  ],
  "misconceptions": [{"belief": "They just block sound, like a good earplug.", "where_seen": "…", "verdict": "false"}],
  "excluded": [{"item": "Noise cancelling damages hearing", "reason": "no source found; a health claim"}]
}
```

| Field | Rule |
|---|---|
| `id` | `F01`, `F02`… unique; never renumber once a script cites them |
| `claim` | one sentence, the wording the script may use; its numbers must appear in `quote` |
| `quote` | verbatim from the source, numbers exactly as printed (never rounded) |
| `source` | title, publisher or author, URL |
| `source_type` | `academic`, `company-authored` (a company's own study or data), `company page` (help or product page stating what it does), `press`, `other` |
| `org` | for `company-authored`: the name said aloud |
| `accessed` | the date the quote was read |
| `confidence` | `high` / `medium` / `low` (above) |
| `caveat` | what the script must honour ("one event", "US only", "a model, not a measurement"); "none" when none |
| `verification` | `primary` (the source itself was read) or `secondary` (only a report of it) |
| `approved` | set by the fact-check pass; a line citing an unapproved or low-confidence claim fails |

`qa.py --stage script` checks the file (`facts.research`) and every citation (`facts.claims`, `facts.cited`,
`facts.company`): see [order](order.md#what-qapy-checks).

## Researcher subagent brief

Give a fresh subagent only this brief, the topic and the questions (no script, no hooks, no opinion on the answer):

> You are the researcher for a short explainer video. Read `.claude/skills/video-script/references/research.md`
> (Format) first. Topic: <topic>. Audience: <who>. Draft learning objective: <after watching, the viewer can
> explain…>. Today: <date>. Questions: <Q1…Qn>.
> For each question, find the original source (primary over secondary; the paper or the company's own page, not an
> article about it) and return one claim row per answer, or "not found". Quote the source's wording exactly,
> numbers as printed. Mark a company's own study `company-authored` with its `org`. Mark anything you saw only in a
> report `secondary`. List popular beliefs about the topic and, for each, whether a source supports it; one that no
> source supports goes to `excluded` with the reason, never into `claims`.
> Return only JSON in the research.json format (questions with answers, claims without `approved`, misconceptions,
> excluded). No summary, no script ideas.

The main session then runs the fact-check pass (step 3) and writes `projects/<slug>/research.json`. The judgement
fixture `fixtures/judgement/researcher-planted-myth.md` tests this brief: a popular false statistic must land in
`excluded`.
