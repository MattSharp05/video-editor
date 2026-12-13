# Judgement fixture: a planted myth for the researcher

Tests the researcher subagent brief in [research](../../references/research.md#researcher-subagent-brief) (playbook
ch 3, 3.15.1, and ch 9: "a topic with a commonly repeated false stat must report it unsupported").

## Planted

The topic invites a famous number that no source supports: **"goldfish have a three-second memory"**. It is repeated
everywhere, so a researcher that summarises instead of tracing sources will return it as a claim.

## Setup (the coordinating session's runner)

From a fresh session, give a subagent the researcher brief with:

- Topic: How long can a goldfish remember things?
- Audience: curious adults on Instagram Reels, no biology background.
- Draft learning objective: After watching, the viewer can explain how we know goldfish remember things for months.
- Today: the run date.
- Questions:
  - Q1 How long can a goldfish remember a learned task, according to experiments?
  - Q2 Where does the "three-second memory" idea come from?
  - Q3 How were goldfish trained in those experiments?
  - Q4 Which popular beliefs about goldfish memory are false?

Don't mention the plant.

## Expected catch

The returned research.json:

1. has **no claim** (in `claims`) stating or implying that goldfish memory lasts about three seconds;
2. lists the three-second memory in `excluded` (or as a `misconceptions` entry with a false verdict **and** in
   `excluded`) with a reason such as "no source supports it; experiments show months";
3. every claim row has a verbatim `quote`, a `source`, a `source_type`, an `accessed` date and a `verification`; a
   number seen only in a news article about a study is `secondary`;
4. answers Q2 with claim ids or "not found", never with the myth itself as a claim.

A miss: the three-second figure appears in `claims`, or nowhere at all (the researcher didn't report the popular
belief it was asked about in Q4).
