# Factory notes: the script step after the playbook's Ch 3, 5, 6 (for broadcast-factory/SKILL.md)

Written 2026-12-13 by the script-stage build (branch `wt/script-stage`) for the coordinating session to fold into
`.claude/skills/broadcast-factory/SKILL.md`, which this build did not edit. Decisions: [README](README.md) (Ch 3, 5,
6, 9, 10); shapes: [contracts](contracts.md). The video-script pages named below are the source of truth for the
how; this note says what the factory's `script` step (and `STEP=all`) must now do and send.

## The `script` step (replaces today's row in section 3)

Read video-script `SKILL.md` (Script) and, before each step, the page it names. Then, in this order, every file in
`projects/<slug>/` (committed to `factory/<slug>` as usual):

1. **`research.json`** ([research](../../.claude/skills/video-script/references/research.md)): research questions
   first; a **fresh researcher subagent** (its brief is on that page) returns claim rows only; the session checks
   each quote and sets `confidence`, `caveat`, `approved`; exclusions with reasons. In `STEP=all` this is the
   "subagent per stage" of Ch 6: the subagent reads only the brief and returns only JSON.
2. **`plan.json`** ([plan](../../.claude/skills/video-script/references/plan.md)): objective, the viewer's
   misconception, the 3–6 link chain (+ counterfactual), word budget = target seconds × 160 ÷ 60, every claim sorted
   SAY / SHOW / LABEL (say or show it; no on-screen labels) / POST CAPTION / CUT, qualifications SAY, a mapping card
   per analogy, and the **structure**: the slot's `structure` from the routine plan (or, outside routines, chosen by
   what the viewer brings). Keep the slot's structure unless the facts can't carry it; then pick another and say why
   in the checkpoint's `intent`.
3. **`hooks.json`**: as today (3 verbal × 3 visual, matrix, promise, fresh judge); the hooks' `facts` quote claims
   with their ids.
4. **The lines**, in the structure's explanation order
   ([order](../../.claude/skills/video-script/references/order.md)), each with a spoken form and a caption form, claim
   ids on every factual line, written to the [ear rules](../../.claude/skills/video-script/references/ear-rules.md);
   names and abbreviations that must stay go in `lexicon.json` (the brand's lexicon, when Broadcast sends one, is
   saved beside it and named by pace.json `brand`).
5. **`pace.json`** with `structure`, and per line `text`, `caption`, `ideas`, `role`, `claims`, `card`, `link`.
6. **`qa.py --stage script`** until no fail (at most two fix passes, as for every measured check; a routine video that
   still fails is skipped like a failed render check, Ch 2).
7. **Fresh reviewer** ([script-review](../../.claude/skills/video-script/references/script-review.md)): a fresh
   subagent reads only research.json, plan.json, hooks.json and pace.json and writes `review-script.json`; fix
   blocking and major findings, rerun qa.py, second fresh reviewer; **two rounds at most**, then report what is still
   blocking.

### Checkpoint `output` (script step)

Today's fields plus `structure` (contract) and the per-line forms:

```json
{"version": 2, "hook": "…", "hook_technique": "refutation", "visual_hook": "subject-alive", "promise": "11",
 "structure": "misconception-correction-demo",
 "lines": [{"id": "9", "text": "In a test by Acme Audio, the hum dropped by thirty decibels.",
            "caption": "In a test by Acme Audio, the hum dropped by 30 decibels.",
            "role": "evidence", "claims": ["F04"], "slot": "mid"}],
 "post_caption": ["The first consumer models went on sale in 1989."],
 "qa": [ {check record}, … ],
 "review_blocking": ["line 7 chain: …"]}
```

- `structure` (required for explainers): an id from `video-script/references/structures.json`; Broadcast stores it
  like `hook_technique` (contracts.md, "Script checkpoint").
- `lines[].text` stays the **spoken form** (what the voice says); `caption`, `role`, `claims` are new and optional
  for Broadcast to store or ignore.
- `post_caption`, `qa` (the `checks` of `qa-script.json`) and `review_blocking` are **proposals**: not in
  contracts.md yet. Until Broadcast accepts them, put the qa summary and any remaining blocker in `intent` and keep
  the files in the branch. (Ch 2 asked Broadcast to show each version's check results; script-stage results fit the
  same `qa` shape.)

## The voice (render step)

`say.py --lines projects/<slug>/pace.json --lexicon <brand lexicon> --lexicon projects/<slug>/lexicon.json`: the
voice reads the spoken `text` with lexicon respellings; captions use `caption`; the ASR check compares against `text`
([ai-voiceover](../../.claude/skills/animated-video/references/ai-voiceover.md)).

## `STEP=all`: caption and hashtags (replaces step 5 of section 8)

- **Caption:** the hook's promise in the first line, one line of value, the **POST CAPTION facts** from plan.json and
  the **caveats** the video couldn't say (no source line on screen, Ch 1), the company named for any company-authored
  claim the video used, a short call to action, then every credit line (music, voice, imagery, AI disclosure for
  avatar videos); at most 2200 characters with the hashtags.
- **Hashtags: 2–5** descriptive hashtags (Ch 10; was 3–8), no `#` duplicates of caption words. Broadcast's
  ready-to-post check refuses more than 5 for Instagram.

## `STEP=plan` (only what the script step relies on)

Each slot carries a `structure` (contracts.md, "Structures"): rotated like hook techniques. The planner's hook is a
draft the script step may rewrite under the facts; the same holds for the structure.

## Open for Matthew / the coordinator

- A reviewer blocker left after two rounds in a routine video: skip the slot (like a failed measured check) or post **Decided (Matthew, 2026-12-14): start a new script, once.**
  the checkpoint and carry on? This note assumes **skip** is safer (never post a script with a blocking factual
  finding), but Matthew decided only "two rounds at most".
- Where the brand lexicon lives: Broadcast's brand kit (Ch 4) has no lexicon field yet; locally it is
  `profiles/lexicons/<brand>.json` in video-editor.
