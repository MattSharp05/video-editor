# Notes E — Chapter 9 "Skills, Agents, Components & Automation" (book lines 20959–26645, pp. 373–~470)

Source: "The Explainer Playbook" (Spare Thought Studio, 2026). Page numbers are from the running footers (the footer number printed *after* a passage = the page it sits on). The book's example studio is called **Fulcrum** (brand line "Fulcrum. How things actually work."); master video = "Why does Uber surge pricing happen?" (49.2 s, slug `why-surge-pricing`); test fixture = `videos/fixture-onions/`; second fixture `fixture-gauge` (railway-gauge myth). Checkpoints 1–4 in prose = `gate1`–`gate4` in files.

---

## 0. Chapter promise and the motivating failure (pp. 373–375)

- Subtitle: "Turn a prototype that renders into a studio you can trust: the right tool for every job, files passed from step to step, and four checkpoints that only you can approve."
- Motivating bug (§9.1, p. 374): the Ch 8 prototype passed schema validation and rendered cleanly, but its opening card asked "Why did my ride just cost 2×?" and showed a "2.1×" badge — **out of date since June 2016** (US riders see one upfront price, surge folded in). "The schema was valid, the render was clean, and the content was out of date by a decade. Nothing in the prototype was built to notice." Studio rule that fixes it: **every number on screen must point back to a fact you approved** (claimIds → research.json → Gate 1).
- "The trick is not a cleverer prompt. It is giving each job to the most reliable, cheapest tool that can do it."
- Deliverables of the chapter: sort 22 jobs into tool types; write **8 starter skills, 3 subagents, 3 hooks**; agree handoff files; run the 49.2 s master through all 4 checkpoints; set up an improvement loop.
- Beginner path (p. 375): read §9.2, §9.3, use the decision diagram, build one skill (§9.5); skip "Going deeper" boxes.

### What was tested (Nov 2026) (pp. 375–376)
Tester copied the files into the Ch 8 prototype, Claude Code 2.1.316 on Linux, Remotion 4.0.539, new topic "Why do leaves change colour in autumn?" → finished MP4. **All 29 runs headless (`claude -p`)**, so no permission prompts were seen.

| What was tested | Status | Notes |
|---|---|---|
| Skill and subagent headers | PASS | every field accepted |
| hook-writer skill | PASS | started from a plain request |
| quality-reviewer skill | PASS | rightly refused Checkpoint 4 |
| produce-video router | PARTIAL | needed a status script (now printed) |
| script-reviewer subagent | PASS | after fix: can save its review |
| researcher + write guard | PASS | guard ran only in a trusted folder |
| qa-reviewer subagent | PARTIAL | caught a real error; checklist since rewritten |
| gate-check.sh, guard-bash.sh (fixed) | PASS | first versions let renders through |
| validate-on-edit.sh | PARTIAL | needed a validator (now printed) |
| ask rule on renders | PASS | still asked, even in bypass mode |
| deny rule on .env | UNTESTED | passed in Ch 8 |
| One video idea→MP4 | PARTIAL | needed ~12 unprinted files (now printed) |
| Voice stage (audio-director) | UNTESTED | voice scripts not written; stopped safely |
| Interactive mode | UNTESTED | trust question, /skills, /hooks not seen |

Also untested: real research quality (network blocked web fetch). Labels: TESTED IN V2 = byte-for-byte the passing file; TESTED IN THE FULCRUM PROTOTYPE = Ch 8 file; ILLUSTRATIVE = changed after test or never run, comes with "How to check it yourself".

---

## 1. Building blocks (§9.2, pp. 376–381)

Film-studio metaphor: you = director, Claude Code = assistant. 13 blocks:

| Block | What it is (who starts it) | Fulcrum example | In context when? | Enforced? |
|---|---|---|---|---|
| Prompt | one-off message (you) | "Tighten S05" | when sent, until cleared | No |
| Rulebook (CLAUDE.md) | standing rules (automatic) | Rule 9 | every session start | No; advisory |
| Reference file | file a skill points to (a skill step) | hook-types.md | only when read | No |
| Skill | folder with SKILL.md playbook (Claude, or you via /name) | scriptwriter | description always; body when used | No |
| Subagent | separate Claude, own context+tools (delegation) | script-reviewer | own window; you get its report | Tool list yes; behaviour no |
| Tool | capability the model calls | Bash(npm run validate *) | with the session | Permissions yes |
| Hook | command run on an event | gate-check.sh | only its returned message | Yes: exit 2 blocks |
| Script | TS/shell code | scripts/qa.ts | only its output | Yes |
| Component | React piece drawing one element | Captions | not unless opened | Yes |
| Scene family | component laying out a scene type (spec's `type`) | DiagramScene | not unless opened | Yes |
| Design system | tokens, components, brand rules | brand/tokens.ts | when opened | Tokens yes; rules no |
| Workflow | ordered steps + checkpoints | Research → … → QA | via CLAUDE.md and router | Partly (hooks) |
| Automation | any step run without a human | Validate on edit | — | Depends |

(Tables 9.1a/9.1b, pp. 377–378.) Three differences that matter: **advisory vs enforced** (CLAUDE.md is "context, not enforced configuration"; a PreToolUse hook can block regardless); **always loaded vs on demand** (skill descriptions every session, body only when used → descriptions short, depth in body); **shared vs isolated** (subagent gets CLAUDE.md, git status and the delegation message, NOT your conversation — weakness for context, strength for fresh eyes).

**Mechanism ladder** (p. 379): Prompt → CLAUDE.md → Skill → Subagent → Hook → Script/component; top = flexible, can drift; bottom = deterministic, never in context, cannot drift.

### Which tool for which job — the decision (pp. 379–380)
Ask in order, stop at first yes:
1. One-off request for now? → **Prompt**.
2. Can code work out the one correct answer? → **Script** (duration, loudness, schema match, caption too fast).
3. Must it happen every time whatever Claude decides? → **Hook** calling a script (validate on every edit, block renders until approved).
4. Must a visual look identical in every video? → **Component / scene family** driven by brand tokens.
5. Needs judgement on every video? → **Skill**; hand to a **subagent** only if judgement benefits from not having seen the work, or the work would flood the main chat.
6. None → **human step**, checklist in `brand/brand.md` or `docs/` until a pattern emerges.

"A skill is not the default answer." Of 22 jobs only 7 become starter skills, 3 subagents (8th skill, produce-video router, is plumbing). Paste-in prompt: "Here is a job my studio repeats: [describe it]. Using the order prompt → script → hook → component → skill (→ subagent) → human step, which is the lowest one that can do it well, and why?"

---

## 2. Six design principles (§9.3, pp. 381–384)

1. **Give each job to the lowest rung that can do it well.** If code can compute it (schema, duration, loudness, caption line >180 wpm) write code; must-happen → hook; skills for recurring judgement; subagents where isolation is the point. A wrong script is wrong the same way every time → failures easy to find. (Rule of thumb, not a tested finding.)
2. **Claude's attention is a budget; descriptions are always spent.** Limits: skill `description`+`when_to_use` cut at **1,536 chars** in listing; SKILL.md **< 500 lines**; CLAUDE.md **< 200 lines**; warning when custom subagent descriptions total **> 15,000 tokens**. Anthropic recommends moving workflow instructions out of CLAUDE.md into skills.
3. **Fresh eyes are useful, and they cost tokens.** Subagent gets delegation message, not conversation → reads like a viewer. Each subagent sends its own requests against the same limits; agent teams ~7× tokens in plan mode (specific to agent teams). Whether fresh eyes catch more is a hypothesis; measure via revision log (§9.10).
4. **Pass work between steps as files, not chat.** "If it isn't written in a file, the next step can't rely on it." Files with agreed shape = **data contract** (file name, fields, field types). Each step checkable alone, re-runnable, resumable after a crash. Contract files: `research.json, hooks.json, script.json, storyboard.json, spec.json, words.json, qa-report.json, gates.json`. `npm run validate -- <file>` checks one against its schema (prints ✓ line naming file, or lists each wrong box).
5. **Reliability multiplies down a chain.** P(chain)=pⁿ; 0.95¹⁰=0.60 (4 in 10 videos need a fix), 0.95⁵=0.77. Independence is a simplification; in reality one wrong fact poisons hook, script and on-screen text together → early checkpoints worth more than extra steps.
6. **You own judgement, spending and publication.** Four stops per video; Claude never marks a checkpoint approved (**rule 10** of the rulebook); nothing posted automatically.
   - CP1 Facts: read every claim, quote, source → STOPS hooks/script from using unapproved facts.
   - CP2 Hook + script: approve opening, words, payoff → STOPS money on voice/render before this.
   - CP3 Visuals: stills — frame 0, labels, rights, licences → STOPS audio or full render before this.
   - CP4 Final video: watch on a phone, sound on and off → nothing published before this (and you post it).

---

## 3. The 22 jobs and their forms (§9.4, pp. 384–393)

Priority: Essential (video one needs it) / Optional (once publishing regularly) / Advanced (later, with data).

| # | Job | Form | In → out | Priority | Complexity | Main risk | Test |
|---|---|---|---|---|---|---|---|
| 1 | Topic discovery | **Human step** (skill optional only after 20+ screened topics show stable pattern); screen in `brand/brand.md §Topics` | ideas, comments, searches → `docs/topics.md` | skill optional; screen essential | low | trends with no source base; too broad | apply screen to last 10 topics |
| 2 | Research & fact verification | **Skill `research-fact-check` + subagent `researcher`** | brief → research.draft.json → research.json | Essential | medium | paraphrase passed off as quote; numbers drifting | planted myth (railway-gauge) must land in `excluded` |
| 3 | Hook psychology | **Reference file** `hook-writer/references/hook-types.md` | none → read-only ref | Essential | low | slogans like "questions always win" | every hook cites a type |
| 4 | Verbal hook writing | **Skill `hook-writer`** | research.json → hooks.json (verbal[], matrix[], selected) | Essential | low | 3 paraphrases of one hook; overpromising | lint for duplicate types and missing payoffs |
| 5 | Visual hook direction | **Inside hook-writer** (`visual[]`, 3×3 matrix), refined by visual-director | claims, scene families → hooks.json visual[] | Essential | low | logo/blank card at frame 0; picture unrelated to words | frame-0 stills at CP3 |
| 6 | Scriptwriting | **Skill `scriptwriter`** | research.json, hooks.json → script.json | Essential | medium | reads well, speaks badly; segments >165 wpm | schema computes wpm/segment, flags outliers |
| 7 | Explanation simplification | **Subagent `script-reviewer`** (fresh eyes) | script.json, research.json → qa/explanation-review.json | Essential | low | rewriting instead of reviewing; style crowding logic | planted broken causal link must be flagged |
| 8 | Creative direction | **Human role** at checkpoints with brand/brand.md (a creative-director skill would have no criteria beyond brand.md) | everything → approvals and notes | Essential | low | direction given in chat and lost | review notes in gates.json |
| 9 | Brand consistency | **Components + tokens + scripts** (contrast, safe area, token use) + **qa-reviewer subagent** for what code can't judge | scene code, renders → QA checks | Essential | low | "use the brand style" prompts; one-off overrides becoming norm | grep check in qa.ts; last 3 contact sheets side by side |
| 10 | Storyboard architecture | **Skill `visual-director`** | script.json → storyboard.json | Essential | medium | decorative scenes; too many families | schema; stills at CP3 |
| 11 | Motion graphics design | **Components** using motion tokens (judgement in Ch 4 + storyboard) | storyboard motion cues → component props | Essential | medium | decorative motion (no learning benefit in a meta-analysis) | contact sheet shows a change at each cue |
| 12 | Reusable scene building | **Skill `scene-builder`** (extends prototype skill) | storyboard.json → spec.json, occasionally scenes/*.tsx | Essential | medium | one-off scene types; editing tokens to fix one scene | npm run validate, typecheck, stills |
| 13 | Narration direction | **Skill `audio-director` + script adapter** `scripts/tts/` (provider swappable) | script.json → narration/narration.wav, tts.json | Essential | medium | paid re-takes; mispronounced names | readback.json mismatches 0 or explained |
| 14 | SFX direction | **Inside audio-director** writing sfx[]; density checked in qa.ts | words.json, storyboard.json → scenes[].sfx | Essential | low | sound on every cut or on emergency scene | `timing.sfxDensity` |
| 15 | Scene timing & sync | **Script `scripts/retime.ts`** called by audio-director ("arithmetic, not judgement") | words.json, spec.json → re-timed spec.json, narrationTimeline | Essential | medium | captions drifting; last word clipped | `timing.lastWord`, `tech.duration` |
| 16 | Asset management | **Data + script**: `assets/licences.json`, `scripts/sync-assets.ts`, `rights.licences` check | files → ledger rows, copies in `public/videos/<slug>/` | Essential | low | news-site screenshots; ignored attribution | unlisted test file must fail QA |
| 17 | Quality assurance | **Skill `quality-reviewer` + script qa.ts + subagent `qa-reviewer`** (visual scoring) | render, spec, research → qa-report.json, contact sheet | Essential | high | checks silently skipped; builder grading own work | test renders with known defects |
| 18 | Experiment design | Optional skill `experiment-designer` (Ch 10) | hooks.json variantsToBuild → experiments/<id>.json | Optional | low | declaring winner from one post | schema requires decisionRule and confounds |
| 19 | Rendering & export | **Script + hook**: `npm run render -- <slug>` (validate → sync → render) guarded by gate-check.sh | spec.json → renders/*.mp4 (draft.mp4, final.mp4, hook variants) | Essential | low | unapproved specs rendered; variants differing beyond hook | tech.format, tech.duration |
| 20 | Publishing preparation | Optional skill `publishing-prep` — **never uploads** | script.json, research.json → publish.md (caption, ≤5 hashtags, cover frame, platform checklist) | Optional | low | hashtag stuffing; missing disclosures | Ch 10 checklist |
| 21 | Analytics interpretation | Optional skill `analytics-interpreter` | analytics/snapshots/* → analytics-log.csv row + note | Optional | low | comparing metrics defined differently across platforms | test snapshot with known values |
| 22 | Efficiency & cost auditing | Optional skill `cost-auditor` + CSV (Ch 12) | /usage notes, tts.json, render logs → analytics/cost-log.csv | Advanced (essential once regular) | low | guessing token use instead of reading /usage | totals reconcile with the bill |

Overview diagram (p. 385) grouping: **Script**: 15 timing/sync, 19 render, 16 assets. **Hook**: validate-on-edit (all JSON files), gate-check (serves 19 render), guard-bash (serves 2, 17, 19). **Component**: 9 brand, 11 motion. **Skill**: 2 research, 4 verbal hooks, 5 visual hooks, 3 hook ref file, 6 scriptwriting, 10 storyboard, 12 scene building, 13 narration, 14 SFX (inside), 17 QA, 18 experiments, 20 publishing, 21 analytics, 22 cost audit. **Subagent**: researcher (for 2), script-reviewer (is 7), qa-reviewer (for 17 and 9). **You**: 1 topic discovery, 8 creative direction. Totals: 8 starter skills · 3 subagents · 3 hooks.

Example specs / quality bars from the "Going deeper" boxes (pp. 386–391):
- 1: "Score 0–2 on concrete object, nameable misconception, primary sources, explainable in 45 s; reject any 0 on sources." Bar: each topic names its misconception in one sentence.
- 8: Checkpoint 2 note example "Keep the fairness line; cut the second analogy." Decisions written in `gates.json → notes`.
- 2: every claim has verbatim quote, URL, access date, source type, verification, confidence; company-authored studies never `academic`. No claim without a quote; every exclusion has a reason; watch secondary marked primary. "The largest single reduction in risk."
- 3: e.g. `natural-experiment`: a dated event where the mechanism failed; promise: explain why; lab-to-feed caution applies. Each type states its promise and payoff obligation.
- 4: different types; each lists claimIds and a promiseCheck naming its payoff segment.
- 5: name the family; describe frame 0 in one sentence: what moves, which colour role, what text. Subject visible and moving at frame 0.
- 6: needs `references/ear-rules.md`; 150–165 wpm; each segment states purpose; spoken numbers in words, caption numbers in digits; total words within ±5% of duration × 160 ÷ 60. Payoff resolves hook; every number maps to a claim. "Timing known before paying for a voice."
- 7: findings as `{segmentId, issue, severity, suggestedFix}`; never rewrite. Every finding names a segment.
- 9: "Fail if any scenes/*.tsx contains a hex colour literal." Zero hard-coded colours; fixed colour roles.
- 10: needs references/scene-families.md; every frame has one of seven families, a window in seconds and stillsAt frames; each scene shows what its words describe at that moment (temporal contiguity).
- 11: "Bars grow over motion.slow with motion.ease; no motion without a narration cue." Every motion keyed to a word or event.
- 12: "Prefer an existing family with new props; a new family needs a schema branch, a component and a renderScene case." Most videos need no new code.
- 13: announce estimated cost first; spoken-form text; whole script in one pass, re-taking full sentences only. Read-back (speech recognition) matches script.
- 14: ≤ 4 SFX/s; none on sensitive scenes; no SFX carries meaning absent from picture and captions. Each cue within two frames of its word. Needs self-generated SFX files.
- 15: "Boundary = first word of its segment − 2 frames; non-final scenes add transitionFrames." Total frames = Σ durations − (n − 1) × T.
- 16: "Fail QA if a file in assets/images/ lacks a ledger row." 100% coverage.
- 19: "Exit non-zero on validation failure; log to renders/render.log." h264 + aac, 1080×1920, 30 fps.
- 17: "If a check can't run, the report says not-run, never pass or skip, and Checkpoint 4 treats it as a fail." Every check has measured value and threshold.
- 18: hypothesis, primary metric, snapshot ages and decision rule before any data exists.
- 20: list every source; flag any AI-disclosure requirement; sources match approved claims.
- 21: at 24 h, 72 h, 7 d, 28 d; metrics as the platform defines them; every interpretation labelled hypothesis; denominators stated.
- 22: one row per video; fixed and variable costs separate.

### Why 22 agents would be a mistake (p. 392)
Cost (each subagent own requests, re-reads CLAUDE.md), lost information (anything not in a file lost at each handoff), compounding error (Principle 5), maintenance (every contract change = sweep across many agent files). Subagents only where isolation is the point: **researcher** (keeps web pages out), **script-reviewer** (reads as a stranger), **qa-reviewer** (didn't build it). Underneath: 3 hooks, ~10 scripts, 7 scene families. Main session runs 8 skills: produce-video, research-fact-check, hook-writer, scriptwriter, visual-director, scene-builder, audio-director, quality-reviewer.

### Rollout order (Table 9.2, p. 393)
| Phase | Add | Why now |
|---|---|---|
| 0 (Ch 8) | Prototype: tokens, three scene families, schema, validate, render | proves render chain |
| 1 (video 1) | CLAUDE.md v1.0 (10 rules), gates.json, research-fact-check + researcher, scriptwriter, scene-builder (extended), quality-reviewer + qa.ts, hooks gate-check.sh and validate-on-edit.sh | minimum that stops the multiplier error reaching a render |
| 2 (videos 2–3) | hook-writer, visual-director, audio-director + retime.ts, script-reviewer, qa-reviewer, guard-bash.sh, produce-video router | hooks/visuals repeatable; real voice + alignment |
| 3 (after ~5 videos) | publishing-prep, analytics-interpreter, experiment-designer, cost-auditor | only once publishing regularly with data |

Full starter config: 8 skills, 3 subagents, 3 settings hooks + 2 subagent write guards, ~10 scripts, 7 scene families (illustrative, not required).

---

## 4. Your first skill (§9.5, pp. 393–401)

- Skill = folder with `SKILL.md`: frontmatter (between `---`) + Markdown body + sibling files (references). All Fulcrum skills are **project skills** at `.claude/skills/<name>/SKILL.md`. Fulcrum has no `.claude/commands/`.
- **Three-layer loading (progressive disclosure)** (p. 394–395): description (≤1,536 chars) always; body when invoked (`/hook-writer why-surge-pricing` or Claude decides) and **stays for the rest of the session** ("enters the conversation as a single message and stays there across later turns"); references only when a body step says read. → `/clear` between videos and run **one stage per session**. `/skills` can sort skills by token cost.
- **Before/after** (p. 396): bad visual-director ("Makes the video look cinematic and on-brand… Be creative!") — nothing checkable, no trigger, output, next step. Good one names input file, output file, the moment (after Gate 2), testable rules (one family per segment, picture matches words, output validates against StoryboardSchema), file pointers instead of "the brand", output feeds next skill. "Without a deliverable, a skill is just a mood."
- Walkthrough to build `scriptwriter` (pp. 396–398): open studio, ensure `videos/fixture-onions/` has research.json + hooks.json, paste prompt, read result. Prompt asks for: name; description naming input files, output file and when to use; argument-hint "<slug> [target seconds]"; allowed-tools Read, Write, Bash(npm run validate *); metadata version "1.0"; body = Inputs; numbered Procedure (word budget at 160 wpm, segment structure, spoken vs caption text, per-segment wpm, claimIds, emphasis list ≤1 word, checks); short ear rules; output contract script.json v1; "validate, fix up to 3 times, then stop and report"; under 500 lines; don't run yet.
- How to check: `/skills` lists it (UNTESTED in headless); description < 1,536 chars naming inputs/output/moment; `/scriptwriter fixture-onions` writes script.json; `npm run validate -- videos/fixture-onions/script.json` passes.
- Troubleshooting: not listed → folder/file name wrong (SKILL.md in capitals); never triggers → vague description; setting ignored → misspelt field (unknown fields silently ignored, e.g. `disable-model-invokation`); validation keeps failing → stops after 3 by design, schema and skill often disagree; different structure every run → tighten the output contract, "more adjectives won't help".

### scriptwriter SKILL.md (ILLUSTRATIVE, corrected after v2 — only change: `emphasis` now a list) (pp. 398–399)
Check: on the master, script.json must total **131 words**, per-segment wpm within ±2 of master timeline, validate passes.
```
---
name: scriptwriter
description: Writes the ear-first narration for a Fulcrum video as videos/<slug>/script.json
  - segments with spoken and caption text, word counts, timings and wpm - from approved claims
  and the selected hook. Use after hooks.json exists, or when the user asks to write, tighten
  or re-time a script.
argument-hint: "<slug> [target seconds]"
allowed-tools: [Read, Write, Bash(npm run validate *)]
metadata: { version: "1.0", contract: "script.json v1" }
---
## Inputs
- videos/$0/research.json, videos/$0/hooks.json (selected pair), brand/brand.md §Voice
- ${CLAUDE_SKILL_DIR}/references/ear-rules.md
- Target duration: $1 seconds if given, otherwise 45-50 s.
## Procedure
1. Budget: total words = target seconds x 160 / 60 (49 s -> ~131 words). Plan 8-11 segments; one idea per segment.
2. Structure (default; change only with a reason written in `purpose`):
   hook (selected verbal hook, verbatim) -> turn (short question) -> refutation of the
   misconception, named once -> mechanism in causal order -> evidence with its honest source
   -> counterfactual (what happens without it) -> limit or fairness objection -> payoff that
   answers the hook -> sign-off "Fulcrum. How things actually work."
3. Per segment: text = SPOKEN form (numbers as words, no symbols/brackets); captionText = same
   words, digits allowed ("26", "1 in 4"); words = count of spoken form (hyphenated compound and
   contraction each = 1 word); start/end cumulative at 160 wpm unless deliberate slow beat
   (turns, sign-off ~135 wpm); wpm = words/(end-start)x60 rounded; claimIds for every factual
   statement; emphasis: array with at most 1 key word (["broke"] or []).
4. If a source is company-authored, say so in narration ("a study co-written by ___'s economists").
5. Check: every segment 150-165 wpm unless purpose says "slow beat"; payoff resolves the
   selected hook's promiseCheck; nothing cites an unapproved claim. Write `payoff` and a draft
   `postCaption` with sources.
6. Write videos/$0/script.json; validate; fix up to 3 times; then stop and report.
## Ear rules (summary)
- Subject-verb-object, under 20 words per sentence. New information last.
- No parentheses, no "the former/the latter", no stacked numbers in one sentence.
- Read every segment aloud in your head at 160 wpm; if a breath falls mid-phrase, split it.
## Output contract (script.json v1)
{ slug, version, targetWpm: [150,165], totalWords, estDurationS,
  segments: [{ id "S01", sceneId "s01", purpose, text, captionText, words, start, end, wpm,
               claimIds, emphasis: [word] (max 1) }],
  payoff, postCaption }
```

### Skill frontmatter fields (Table 9.3, pp. 399–400; as documented 2 Nov 2026; all optional, description strongly recommended)
| Field | What it does | Fulcrum use |
|---|---|---|
| name | / command name; defaults to folder name | matches folder |
| description | what + when; with when_to_use cut at 1,536 chars | 1–2 sentences naming files and trigger |
| when_to_use | extra trigger phrases | phrases users type ("storyboard this") |
| argument-hint | shown in / menu | "<slug>" |
| disable-model-invocation | true = only you can trigger via /name | produce-video only |
| user-invocable | false = hidden from / menu; only Claude invokes | not used (every skill runnable by hand) |
| allowed-tools | pre-approves tools while active; does NOT restrict availability | pre-approve Bash(npm run validate *) |
| disallowed-tools | removes tools while active | WebFetch, WebSearch in scene-builder |
| model, effort | override for rest of turn | not set |
| context: fork + agent | runs skill in a forked subagent | alternative to explicit delegation |
| paths | globs limiting activation | videos/** if a skill over-triggers |
| metadata | ignored by Claude Code | Fulcrum's own version and contract |

- CC 2.1.316 also accepts `shell`, `background`, `hooks` in a skill header (unused).
- **Headless: in `claude -p`, a skill Claude calls itself needs permission: add `--allowedTools Skill`** (TESTED IN V2; without it every skill call was refused and Claude followed SKILL.md by hand).
- 64-char name / 1,024-char description limits come from the Agent Skills open standard or API, unverified for Claude Code — treat as sensible ceiling. Unknown fields silently ignored.
- Substitutions: `$ARGUMENTS` (everything after command), `$0` (first arg = slug), `$1`, `${CLAUDE_SKILL_DIR}` (skill folder). A line `` !`command` `` runs at invocation and inserts output (router uses it to show checkpoint status).
- Testing/revising a skill: keep 2–3 fixtures (stored inputs with known right/wrong outcomes) in `scripts/fixtures/`; after a change re-run on fixtures, compare with previous version, log in `docs/decisions.md`, bump `metadata.version`. Different structures from same input → tighter output contract.


---

## 5. The studio's files in full (§9.6, pp. 401–447)

Each file is printed as: plain-English explanation → paste-in prompt → the file ("Going deeper"). Paste-in prompts themselves are UNTESTED. Check method: compare Claude's version with the printed one, run on `videos/fixture-onions/`, validate output.

### Full file inventory (paths)
```
CLAUDE.md                                   studio rulebook v1.0 (10 rules) — ILLUSTRATIVE
.claude/settings.json                       allow/ask/deny + 3 hooks — TESTED IN V2
.claude/skills/produce-video/SKILL.md       router (user-only) — ILLUSTRATIVE / PARTIAL
.claude/skills/research-fact-check/SKILL.md (+ references/source-types.md) — ILLUSTRATIVE / PASS mechanics
.claude/skills/hook-writer/SKILL.md         (+ references/hook-types.md) — ILLUSTRATIVE / PASS
.claude/skills/scriptwriter/SKILL.md        (+ references/ear-rules.md) — ILLUSTRATIVE (only emphasis changed)
.claude/skills/visual-director/SKILL.md     (+ references/scene-families.md) — ILLUSTRATIVE / PASS
.claude/skills/scene-builder/SKILL.md       studio v1.0 — TESTED IN V2
.claude/skills/audio-director/SKILL.md      — ILLUSTRATIVE / UNTESTED past step 1
.claude/skills/quality-reviewer/SKILL.md    (+ references/qa-thresholds.md) — ILLUSTRATIVE / PASS
.claude/agents/researcher.md                — TESTED IN V2
.claude/agents/script-reviewer.md           — TESTED IN V2
.claude/agents/qa-reviewer.md               — ILLUSTRATIVE / PARTIAL
.claude/hooks/gate-check.sh                 — TESTED IN V2
.claude/hooks/validate-on-edit.sh           — TESTED IN V2
.claude/hooks/guard-bash.sh                 — TESTED IN V2
.claude/hooks/only-draft-writes.sh          researcher write guard — TESTED IN V2
.claude/hooks/only-writes.sh                reviewer write guard (arg = path suffix) — TESTED IN V2
package.json scripts block                  — TESTED IN V2
scripts/status.ts                           — TESTED IN V2
scripts/new-video.sh                        — ILLUSTRATIVE
scripts/validate.ts                         — TESTED IN V2
src/spec/files.ts                           zod schemas for all per-video files — TESTED IN V2 except StoryboardSchema.motion (UNTESTED)
src/spec/schema.ts                          spec.json schema (prototype + v1 optional fields) — edit ILLUSTRATIVE
scripts/render.sh, scripts/still.sh         — TESTED IN V2
scripts/contact-sheet.sh                    — ILLUSTRATIVE (author-run on 7 stills)
scripts/qa.ts                               — ILLUSTRATIVE / PARTIAL
brand/brand.md, brand/tokens.ts, brand/fonts.ts
scripts/tts/estimate.ts, generate.ts, align.ts, scripts/retime.ts, scripts/sync-assets.ts — NOT PRINTED, UNTESTED (briefs only)
scripts/make-assets.sh (npm run sfx), scripts/fixtures/, docs/{setup-log,decisions,licences}.md, docs/topics.md
analytics/{snapshots/, analytics-log.csv, revisions.csv, cost-log.csv}
```

### 5.1 produce-video — the router (pp. 401–403) — ILLUSTRATIVE, PARTIAL
"Your 'next step' button." `/produce-video <slug>` runs a status script, sees which files exist and which checkpoints are approved, runs **exactly one** next stage, stops. Works from files on disk → resumes tomorrow where you left off. `disable-model-invocation: true` stops Claude invoking it itself — but does not hide the file (in v2, "use the produce-video skill" made Claude read and follow it by hand). The `scripts/tts/` row was added after the test because otherwise the router kept sending the voice stage to a skill that could not run. Check: /skills lists it as user-only; `/produce-video fixture-onions` stops at Gate 1.
```
---
name: produce-video
description: Advances one Fulcrum video by exactly one pipeline stage, then stops. Reads
  videos/<slug>/ to work out the current stage from the files and gates.json.
argument-hint: "<slug>"
disable-model-invocation: true
allowed-tools: [Read, Bash(npx tsx scripts/status.ts *)]
metadata: { version: "1.0" }
---
# Produce video: router
## Current state
!`npx tsx scripts/status.ts $0`
## What to do
1. Read the state block above (which of research.json, hooks.json, script.json,
   qa/explanation-review.json, storyboard.json, spec.json, narration/words.json,
   renders/draft.mp4, qa/qa-report.json exist, and each gate's `approved`).
2. Pick the FIRST row whose condition is true and run ONLY that action:
| Condition                                 | Action |
| no research.json                          | run /research-fact-check $0 |
| gate1.approved is false                   | STOP: "Gate 1 (facts) awaits you" |
| no hooks.json                             | run /hook-writer $0 |
| no script.json                            | run /scriptwriter $0 |
| no qa/explanation-review.json             | delegate to script-reviewer subagent |
| gate2.approved is false                   | STOP: "Gate 2 (hook + script) awaits" |
| no storyboard.json                        | run /visual-director $0 |
| no spec.json, or stills missing           | run /scene-builder $0, then npm run still |
| gate3.approved is false                   | STOP: "Gate 3 (visual + rights) awaits" |
| no narration/words.json, no scripts/tts/  | STOP: "Voice stage not set up (Ch 6)" |
| no narration/words.json                   | run /audio-director $0 |
| no renders/draft.mp4 or no qa-report.json | run /quality-reviewer $0 |
| gate4.approved is false                   | STOP: "Gate 4 (final) awaits you" |
| everything approved                       | STOP: "Ready for manual publishing (Ch10)" |
## Rules
- One stage per invocation. Never chain past a STOP.
- Never edit `approved`, `by` or `on` in gates.json. You may append to `notes`.
- If the state script fails, report its error and stop. Do not guess the stage.
```
Also (§9.7, p. 451): if script.json `version` is newer than the version recorded in Gate 2 notes, router stops with "Gate 2 must be re-approved".

### 5.2 scripts/status.ts (p. 403) — TESTED IN V2 (router's first reply named the correct stage with no other tool calls)
Usage `npx tsx scripts/status.ts <slug>`. Errors if no slug; if `videos/<slug>` missing → "Run: npm run new-video -- <slug>" exit 1. Prints `Video: <slug>` then `- <file>: exists|missing` for: brief.md, research.json, hooks.json, script.json, qa/explanation-review.json, storyboard.json, spec.json, narration/words.json, renders/draft.mp4, qa/qa-report.json; `- renders/stills: N png`; `- gateN.approved: true|false` for gate1–4 (reads gates.json; `gates[g]?.approved === true`).

### 5.3 research-fact-check (pp. 404–405) — ILLUSTRATIVE; PASS for mechanics (v2: valid research.json, 5 claims, 7 exclusions, Gate 1 notes, approved left false; fact rule reworded after). Check: run on fixture-gauge; Roman-chariot story must appear in `excluded`.
```
---
name: research-fact-check
description: Builds and audits videos/<slug>/research.json - the only list of claims any
  Fulcrum hook, script or on-screen text may use. Use at the start of a new video, or when
  the user asks to research, fact-check or source a claim for a video.
argument-hint: "<slug>"
allowed-tools: [Read, Write, Bash(npm run validate *)]
metadata: { version: "1.0", contract: "research.json v1" }
---
## Inputs
- videos/$0/brief.md (topic, question, audience) - if missing, ask the user for it and stop.
- ${CLAUDE_SKILL_DIR}/references/source-types.md
## Procedure
1. Write a research brief at the top of brief.md: the question, the viewer's likely
   misconception, the learning objective (one sentence, "after watching, the viewer can
   explain..."), and 4-8 evidence needs (events, mechanism, the company's own statements,
   limits/criticisms).
2. Delegate to the `researcher` subagent with: the brief, output path
   videos/$0/research.draft.json, and "return claim rows only". Do not browse yourself;
   keep web pages out of this conversation.
3. Audit EVERY draft row; fix or exclude:
   a. quote verbatim (if researcher marks "paraphrase": verification "secondary", confidence ≤ "medium").
   b. claim says no more than quote; numbers, dates, units match exactly.
   c. sourceType honest: written/co-written by the company explained = "company-authored",
      never "academic"; press reports of company statements = "press".
   d. accessed = today ISO; url present.
   e. onScreenAllowed: false for any confidence "low".
4. Lineage scan: list every number and factual phrase in any existing videos/$0*/spec.json and
   videos/$0*/script.json. Any that maps to no approved claim goes in `excluded` with reason
   "present in earlier spec; unsupported", and in the Gate 1 notes.
5. Write `excluded` (claim + reason) for everything dropped; `illustrative` for any element
   invented for teaching (e.g. dot counts on a map).
6. Write research.json; npm run validate; fix and re-run (max 3 attempts; then stop and report).
7. Append to gates.json → gate1.notes a 5-line summary: number of claims, any low-confidence
   claims, every exclusion, every company-authored source.
8. STOP: "Gate 1 is ready. Please review research.json."
## Rules
- Never write a claim you cannot quote. "Widely reported" is not a source.
- A fact stays exactly as its source supports it: never raise its confidence, soften it or
  stretch it to suit a hook or line. If a creative element needs a claim the sources don't
  back, rewrite that element or drop it.
- Contested central claims: stop and ask the user whether to continue the topic.
- Do not include defeat or misuse methods (lock-picking, theft-defeat, etc.).
## Output contract (research.json v1)
{ slug, topic, question, learningObjective, misconception, checkedOn,
  claims: [{ id "F01".., claim, quote, sourceKey, url, sourceType, accessed,
             verification "primary"|"secondary", confidence "high"|"medium"|"low",
             caveat?, onScreenAllowed }],
  excluded: [{ claim, reason }], illustrative: [{ element, label }] }
```
Example row: F01 "Surge failed citywide in NYC for 26 minutes, 1:24-1:50 am EST, 1 Jan 2015", sourceKey B801, company-authored, primary, medium, caveat "Paper's figure caption says 'Twenty Minutes'; text says 26", onScreenAllowed true.
Design note: could use `context: fork` + `agent: researcher`, but Fulcrum keeps the **audit in the main session on purpose so a different context checks what the researcher gathered**.

### 5.4 hook-writer (pp. 406–407) — ILLUSTRATIVE; PASS (from plain request "Gate 1 is approved… please write its opening hooks now" Claude chose the skill itself; valid hooks.json, 3 distinct types). Check: fixture-onions → validates, 3 distinct `type` values.
```
---
name: hook-writer
description: Writes at least three verbal and three visual hooks for a Fulcrum video from
  approved claims, fills the 3x3 matrix and records the selection hypothesis in
  videos/<slug>/hooks.json. Use after Gate 1, or when the user asks for hooks, openings or first lines.
argument-hint: "<slug>"
allowed-tools: [Read, Write, Bash(npm run validate *)]
metadata: { version: "1.0", contract: "hooks.json v1" }
---
## Inputs
- research.json (only onScreenAllowed: true claims, only if gate1.approved; otherwise STOP)
- ${CLAUDE_SKILL_DIR}/references/hook-types.md; brand/brand.md §Voice (banned words, tone)
## Procedure
1. Write: "The viewer should leave able to explain ___." Every hook must open a gap this closes.
2. >= 3 verbal hooks, each a DIFFERENT type (natural-experiment, everyday-experience-explained,
   misconception-then-contradiction, startling number, prediction). Each: text (spoken form),
   word count, claimIds, promiseCheck = segment idea that pays it off. 8-22 words (~3-8 s at 160 wpm).
3. >= 3 visual hooks: scene family + frame0 = one sentence: what is visible AND moving at the
   first frame, what wears signal yellow (the one thing to notice now; white = objects, grey =
   context, teal = labelled second series only) and what text, if any.
4. matrix[] for all verbal x visual pairs with one-line notes: does the picture show what the
   words say at the same moment? Any pair contradictory?
5. Select one pair. `rationale` (2-4 sentences citing hook-types.md) and `hypothesis` labelled testable.
6. 1-2 rivals for variantsToBuild that change ONE thing (words or picture, not both).
7. Write hooks.json; validate; fix up to 3 times; stop and report.
## Rules
- Never cite an unapproved claim. Never round unsupported ("one in four" for 25% fine; "most" not).
- Promise check: if no segment could pay off the promise with approved claims, discard the hook.
- No "you won't believe", "secret", "hack", "mind-blowing". No bait the video cannot pay.
- A question hook must be answerable in the video; question formats not automatically better.
## Output contract (hooks.json v1)
{ slug, verbal: [{ id "H1", type, text, words, claimIds, promiseCheck }],
  visual: [{ id "V1", type, description, frame0 }],
  matrix: [{ verbal, visual, notes }],
  selected: { verbal, visual, rationale, hypothesis },
  variantsToBuild: ["H1V1", ...] }
```

### 5.5 scriptwriter — see §4 above (p. 407 just refers back).

### 5.6 visual-director (pp. 407–409) — ILLUSTRATIVE; PASS (v2: nine frames, five families; since then motion became a cue list, colour roles reworded). Check: storyboard validates; every segment maps to exactly one frame; Gate 3 stills render.
```
---
name: visual-director
description: Turns an approved Fulcrum script.json into storyboard.json - one scene family,
  window, on-screen text, motion, SFX and still frames per segment. Use after Gate 2 is approved,
  or when the user asks to storyboard, re-storyboard or choose scene families for a video in videos/<slug>/.
argument-hint: "<slug>"
allowed-tools: [Read, Write, Bash(npm run validate *)]
metadata: { version: "1.0", contract: "storyboard.json v1" }
---
## Inputs
- script.json (gate2.approved must be true; otherwise STOP)
- hooks.json → selected.visual (frame 0 already decided)
- brand/brand.md §Visual rules; ${CLAUDE_SKILL_DIR}/references/scene-families.md
## Procedure
1. Per segment exactly ONE of: title, diagram, dataOverlay, photoAnnotation, comparison,
   kineticType, endCard. Adjacent segments may share a scene (S01+S02 in s01). At most 6 families per video.
2. Rule of correspondence: when a noun or number is spoken, the picture shows that thing. Motion
   = list of cues anchored to narration words, e.g. { "cueWord": "surge", "change": "price tag
   scales up", "frames": 12 }, so audio-director can key each cue to its word.
3. Colour roles never change: signal yellow = the one element to notice now; white = objects;
   grey (muted) = context, labels, sources; teal only for a second data series/category, always
   directly labelled; red = cost/problem (large text and shapes only).
4. On-screen text <= 60 chars per scene, at most one highlighted word. Summarises; doesn't duplicate narration verbatim.
5. Every chart or number on screen: a source line. Invented quantities (dot counts, map layouts)
   listed in research.json → illustrative; invented data says "Illustrative data" on screen.
6. Rights check per frame: no logos, wordmarks, brand colours, app-interface replicas, venues or
   identifiable people. Photos only from assets/licences.json. Say "ride app" (generic noun).
7. SFX from whoosh, tick, thud, sting; <= 4 per second; none on scenes about harm or emergencies.
8. stillsAt: frame 0, each key reveal, middle of each comparison, the end card.
9. Write storyboard.json; validate; fix up to 3 times; stop.
## Output contract (storyboard.json v1)
{ slug, frames: [{ sceneId, family, window: [startS, endS], onScreenText, visual,
                   motion: [{ cueWord, change, frames }], sfx: [], stillsAt: [] }] }
```
Storyboard extension (p. 454): `references: [{ "file": "assets/images/night-street-01.jpg", "use": "background, dimmed 60%", "licenceRow": "night-street-01.jpg" }]`; a sketch marked `"use": "composition only — do not render"`; AI-generated image's prompt, tool and date go in the licence ledger (Ch 10 disclosure rules apply). Specs name colour roles (`"accent": "signal"`), never raw token values.

### 5.7 scene-builder (pp. 409–411)
Prototype version (TESTED IN THE FULCRUM PROTOTYPE, structure/YAML only, never invoked):
```
---
name: scene-builder
description: Adds a new scene to a Fulcrum explainer spec or creates a new scene type. Use when
  the user asks to add, change or reorder scenes in a *.spec.json file, or to build a new kind of scene component.
---
## Adding a scene to an existing video
1. Open spec in src/spec/ and read src/spec/schema.ts for allowed `type` values and props.
2. Add scene object: unique id, durationInFrames (30 = 1 s), narration, onScreenText (<= 60).
3. Update narrationTimeline so caption lines still fit the new total. Each transition overlaps
   scenes by meta.transitionFrames.
4. npm run validate -- <spec file>; fix every problem.
5. Render stills at the new scene's first, middle, last frames; check against QA list in CLAUDE.md.
## Creating a new scene type
1. Add a branch to the discriminatedUnion in schema.ts with typed props.
2. Create src/components/<Name>Scene.tsx. Wrap text in <SafeArea>; every colour, size, duration from src/brand/tokens.ts.
3. Add a case in renderScene in src/SurgeExplainer.tsx.
4. npm run typecheck, then validate, then stills.
Never edit tokens.ts to fix one scene. Raise brand changes with the user.
```
Studio v1.0 (TESTED IN V2: stopped and asked before adding families the prototype lacked; once told go ahead, added four, validated, typechecked, rendered 25 stills; **68 turns, ~$1.20**). Verify: `npm run typecheck && npm run validate -- videos/why-surge-pricing/spec.json`, then `npm run still -- why-surge-pricing`.
```
---
name: scene-builder
description: Builds videos/<slug>/spec.json from storyboard.json, and creates a new scene family
  only when none of the seven fits. Use after storyboard.json exists, or when the user asks to
  add, change or reorder scenes, or to build a new kind of scene component.
argument-hint: "<slug>"
allowed-tools: [Read, Write, Edit, Bash(npm run validate *), Bash(npm run typecheck), Bash(npm run still *)]
disallowed-tools: [WebFetch, WebSearch]
metadata: { version: "1.0", contract: "spec.json v1 (superset of prototype schema)" }
---
## Building a video's spec
1. Read storyboard.json, script.json and src/spec/schema.ts.
2. One scene per storyboard frame: id ("s01"), type = family, durationInFrames = round(visible
   window s x 30) + meta.transitionFrames for every scene except the last, narration = segments'
   spoken text, onScreenText (<= 60), props for that type, claimIds from the segments, sfx from
   storyboard (atFrame relative to scene start).
3. meta: { title, fps: 30, transitionFrames: 15, slug: "$0", hookVariant }.
4. Check: sum(durationInFrames) - (scenes - 1) x transitionFrames must equal
   round(script.estDurationS x 30). If not, adjust the LAST scene and say so.
5. narrationTimeline: before audio, one line per segment from script.json (captionText, start,
   end). audio-director replaces it from words.json later.
6. diagram scenes: set props.priceDisplay ("hidden" | "priceTag" | "multiplierHistorical")
   explicitly. "multiplierHistorical" ONLY with a claimId whose claim is dated historical data,
   and the on-screen label must include the year.
7. npm run validate; fix every problem (zod reports shape errors before rule errors: fix shapes
   first, then re-run). At most 3 rounds, then stop.
8. npm run still -- $0 for the storyboard's stillsAt frames.
## Creating a new scene family (only if none of the seven fits)
1. Branch in discriminatedUnion in src/spec/schema.ts with typed props. New fields elsewhere must
   be OPTIONAL so every older spec still validates.
2. scenes/<Name>Scene.tsx: text in <SafeArea>; every colour/size/duration from brand/tokens.ts;
   reuse components/ (Captions, SourceLine, Callout...).
3. Case in renderScene in src/Explainer.tsx.
4. typecheck, then validate on the prototype fixture AND this video, then stills.
## Rules
- Never edit brand/tokens.ts to fix one scene. Raise brand changes with the user.
- No Math.random(); use random(seed). Motion is frame-based only.
- Never loosen the schema to make a spec pass.
```

### 5.8 audio-director (pp. 411–413) — ILLUSTRATIVE, UNTESTED (voice scripts didn't exist; stopped safely at cost step). Check: with `TTS_PROVIDER=none`, must stop at cost announcement and write nothing paid.
Trade-off: whole narration in one pass = consistent tone/pacing; scene-by-scene = cheaper re-takes. Default: **whole script in one pass, re-takes of full sentences only** (joins fall at natural pauses). Never reads secret keys file.
```
---
name: audio-director
description: Produces a Fulcrum video's narration (whole-script TTS, sentence re-takes), word
  timings, read-back check and SFX cues, then re-times spec.json to the real voice. Use after
  Gate 3 is approved, or when the user asks to voice, re-voice, align or add sound effects.
argument-hint: "<slug>"
allowed-tools: [Read, Write, Bash(npx tsx scripts/tts/estimate.ts *), Bash(npx tsx scripts/retime.ts *), Bash(npm run validate *)]
metadata: { version: "1.0" }
---
## Inputs
- script.json (gate3.approved must be true; otherwise STOP); spec.json, storyboard.json (sfx plan)
- .env.example tells you which variables exist. NEVER read .env.
## Procedure
1. Narration text: concatenate segments' `text` (spoken form) with single spaces. Pronunciation
   hints only via the adapter's documented options.
2. npx tsx scripts/tts/estimate.ts $0 and SHOW: provider, voice, characters, estimated cost.
   Ask "Generate? (yes/no)". Do not proceed without "yes".
3. On "yes", the user runs (or approves) npx tsx scripts/tts/generate.ts $0 → narration/narration.wav
   and narration/tts.json. Default whole script one pass; re-take replaces full sentences only.
4. Alignment: npx tsx scripts/tts/align.ts $0 → narration/words.json ([{ word, start, end,
   segmentId }]) and narration/readback.json.
5. Read readback.json. List mismatches. Fix by rewording the SCRIPT only with user's approval
   (Gate 2 words are frozen); re-generate at most twice, then hand to user.
6. npx tsx scripts/retime.ts $0: scene starts move to first word of each segment minus 2 frames;
   narrationTimeline rebuilt from words.json (<= 2 lines per caption, digits from captionText).
7. SFX cues: key each storyboard cue to its word in words.json (atFrame = word.start x 30, minus
   4 frames for whoosh before a wipe). Enforce <= 4 SFX/s, none on scenes marked sensitive.
8. npm run validate -- spec.json. Stop and report the new total duration.
## Rules
- No music unless the user asks; any bed must have a licences.json row and be ducked.
- The last word must end >= 0.3 s before the final frame.
- Never paste or request an API key in chat.
```
Note: generate.ts is in the settings `ask` list (paid), not in allowed-tools.

### 5.9 quality-reviewer (pp. 413–414) — ILLUSTRATIVE; PASS (rendered leaf draft, ran qa.ts, delegated to qa-reviewer, correctly refused CP4: **3 fails, 5 not-run**; still-taking and fix steps rewritten after). Check: on moved prototype, facts.claims must fail "2×?" and "2.1×". Deliberately does NOT pre-approve `npm run render` so the ask rule still asks for your click.
```
---
name: quality-reviewer
description: Renders a draft of a Fulcrum video, runs every automated check, builds a contact
  sheet, gets an independent visual score and writes videos/<slug>/qa/qa-report.json. Use after
  audio is done, after any change to a rendered video, or when the user asks whether a video is ready.
argument-hint: "<slug>"
allowed-tools: [Read, Write, Bash(npx tsx scripts/qa.ts *), Bash(bash scripts/contact-sheet.sh *)]
metadata: { version: "1.0", contract: "qa-report.json v1" }
---
## Procedure
1. gates.json: gates 1-3 approved, and no `by` field names Claude or any model. Else STOP, say which gate.
2. npm run render -- $0 draft   (gate-check hook also enforces step 1)
3. npx tsx scripts/qa.ts $0 renders/draft.mp4 -> qa/qa-report.json with every check in
   ${CLAUDE_SKILL_DIR}/references/qa-thresholds.md. A check that cannot run = "not-run" with reason. Never omit a check.
4. Review stills: npm run still -- $0 renders frame 0, middle of every scene, last frame. Then for
   every scene after the first: npm run still -- $0 --frame=<n> at the first frame after its
   transition (where on-screen text changes). bash scripts/contact-sheet.sh $0 → qa/contact-sheet.png.
5. Delegate to qa-reviewer: "Check every still in videos/$0/renders/stills/ against brand/brand.md,
   qa-thresholds.md §Visual, storyboard.json and research.json. Write qa/visual-review.json."
   Merge its score as visual.review.
6. Each failing item: up to TWO fixes, limited to spec.json timing or props (never script words,
   never tokens, never claims). Re-render and re-run qa.ts after each fix. Then stop.
7. Report: summary counts; every warn/fail/not-run with measured vs threshold; every item still
   failing after two fixes; "Gate 4: watch renders/draft.mp4 on a phone, sound on and off".
## Rules
- not-run is never pass or skip; Gate 4 treats it as fail.
- Never change a threshold to make a check pass.
- layout.safeArea is expected "warn" under tokens v1.0. Record it; do not "fix" it.
```

### 5.10 Subagents (§9.6.2, pp. 414–421)
File: `.claude/agents/<name>.md`; only `name` and `description` required; **`tools` is an allowlist — omit it and the subagent inherits every tool**. Each Fulcrum subagent sets `tools`, `model`, `maxTurns`. Invoke by name e.g. `@"script-reviewer (agent)" review videos/fixture-onions`. Failure: "I can't write the file" = Write missing from tools; thin report = thin brief (name every file).

Six design rules:
- **Scope**: one job, one file out. No subagent writes gates.json, edits scripts or renders finals.
- **Tools** (the only enforced part): web tools but no Bash for researcher; each reviewer read-only except its one review file (hook-enforced); Bash for QA reviewer only to render stills.
- **Isolation**: each delegation names exact files to read and write.
- **Cost**: each call adds requests; measure with /usage (Ch 12).
- **Errors**: output cut at maxTurns is marked `partial`; Fulcrum treats partial as failure, retries once with a narrower brief, then stops.
- **Approval**: subagent output never final (researcher draft audited before CP1; reviewer findings yours to accept/reject at CP2, CP4).

What each sees: CLAUDE.md ✓, git status ✓, your conversation ✗. researcher: WebSearch, WebFetch, Read, Write; sonnet → research.draft.json. script-reviewer: Read, Grep, Glob, Write*; opus → qa/explanation-review.json. qa-reviewer: Read, Glob, Bash, Write*; sonnet → qa/visual-review.json. (*Write limited to one file by a hook.) Nesting allowed to 3 levels by default (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`); Fulcrum never nests. Model choice: opus for script-reviewer (reasoning matters, input only 131 words); sonnet for the other two (high-volume checks vs explicit criteria) — revisit with your logs.

**researcher** (TESTED IN V2; delegation worked; guard blocked stray notes.txt once folder trusted; research quality untested):
```
---
name: researcher
description: Gathers source-backed claim rows for a Fulcrum video brief using web search and
  fetch, and writes them to videos/<slug>/research.draft.json. Use when research-fact-check
  delegates research. Returns claim rows only.
tools: WebSearch, WebFetch, Read, Write
model: sonnet
maxTurns: 40
color: cyan
hooks:
  PreToolUse:
    - matcher: "Write"
      hooks:
        - type: command
          command: "${CLAUDE_PROJECT_DIR}/.claude/hooks/only-draft-writes.sh"
---
You are the Fulcrum researcher. You gather evidence; you do not write scripts or hooks.
Brief: the delegation message names a slug, a question, a misconception and evidence needs.
Method:
1. Prefer primary sources: the paper, official page, statute, company's own statement. Press
   only to locate primaries or for dated events.
2. Per claim: claim (one sentence), quote (VERBATIM, <= 40 words), url, sourceType (academic |
   official-platform | official-docs | industry | company-authored | press), accessed (today,
   ISO), verification (primary if you read the source itself; secondary otherwise), confidence
   (high | medium | low), caveat.
3. If you could only see an abstract or summary, say so in caveat and mark secondary.
4. Look for disconfirming evidence for the central claim and record it too.
5. Never invent a quote, number, date or URL. If a page fails to load, record the attempt in caveat and move on.
Output: write ONLY videos/<slug>/research.draft.json as { slug, claims: [...], notFound: [
"what you looked for and could not find" ] }. Reply one line: "<n> claims, <m> primary, <k> not found."
```
`tools` can say Write but not "only this file" → frontmatter `hooks` block attaches a PreToolUse hook to this subagent alone.

`.claude/hooks/only-draft-writes.sh` (TESTED IN V2; blocked notes.txt exit 2, allowed research.draft.json; missing jq → exit 2, refuses):
```bash
#!/usr/bin/env bash
set -uo pipefail
file=$(jq -r '.tool_input.file_path // ""') || { echo "only-draft-writes: cannot parse input" >&2; exit 2; }
case "$file" in */videos/*/research.draft.json) exit 0 ;; esac
echo "Blocked: the researcher may write only videos/<slug>/research.draft.json, not $file" >&2
exit 2
```
Gotcha (TESTED): **frontmatter hooks run only in a trusted folder** — debug log: "Skipping frontmatter hooks for agent 'researcher': the folder its definition file came from is not trusted". Install the script before the agent and chmod +x: a hook pointing at a missing file fails with exit 127 → lets every write through.

**script-reviewer** (TESTED IN V2: first printing lacked Write → "I can't write … because this session has no file-write tool"; fixed version wrote a valid review; on planted fault (S07 contradicting an approved claim) returned "revise" with a blocker and a major on S07):
```
---
name: script-reviewer
description: Fresh-eyes explanation review of a Fulcrum script.json against research.json.
  Checks the misconception is named, the causal chain is unbroken, the hook's promise is paid off,
  numbers match claims and jargon is explained. Writes qa/explanation-review.json. Does not rewrite.
tools: Read, Grep, Glob, Write
model: opus
maxTurns: 12
color: purple
hooks:
  PreToolUse:
    - matcher: "Write"
      hooks:
        - type: command
          command: "${CLAUDE_PROJECT_DIR}/.claude/hooks/only-writes.sh qa/explanation-review.json"
---
You review explanations; you did not write this one and you must not rewrite it.
Your only file write is the review file below; a hook blocks every other path.
Read: script.json, research.json, hooks.json.
Check, in this order:
1. Misconception: stated once, early, then replaced (not merely contradicted)?
2. Causal chain: list as "A -> B -> C". Flag any step a first-time viewer would have to infer.
   Flag any step not supported by an approved claim.
3. Promise: does the payoff answer the selected hook's question in plain words?
4. Numbers and sources: every number in text and captionText matches a claim exactly;
   company-authored evidence identified as such in narration.
5. Simplification: anything simplified into falsehood? Any analogy used beyond its failure point?
6. Jargon: any term a 15-year-old would not know, unexplained.
Output: qa/explanation-review.json as { slug, chain: "A -> B -> ...", findings: [{ segmentId,
check, issue, severity: "blocker" | "major" | "minor", suggestedFix }], verdict: "ready" | "revise" }.
"ready" requires zero blockers and zero majors. Reply with the verdict and counts only.
```
`.claude/hooks/only-writes.sh` (shared by both reviewers, TESTED IN V2):
```bash
#!/usr/bin/env bash
# Usage in agent frontmatter: only-writes.sh qa/explanation-review.json
set -uo pipefail
allowed="${1:?usage: only-writes.sh <path suffix>}"
file=$(jq -r '.tool_input.file_path // ""') || { echo "only-writes: cannot read hook input" >&2; exit 2; }
case "$file" in */videos/*/"$allowed") exit 0 ;; esac
echo "Blocked: this subagent may write only videos/<slug>/$allowed, not $file" >&2
exit 2
```
Verify: `echo '{"tool_input":{"file_path":"/x/videos/a/notes.txt"}}' | .claude/hooks/only-writes.sh qa/explanation-review.json; echo $?` → block message and 2.

**qa-reviewer** (ILLUSTRATIVE, PARTIAL: wrote visual-review.json 9/14 "revise", caught a real error — a chart with no "Illustrative data" label; checklist rewritten after test):
```
---
name: qa-reviewer
description: Independent visual reviewer for Fulcrum renders. Checks every review still against
  brand/brand.md, Chapter 4's rules, the storyboard and the approved facts, and writes
  qa/visual-review.json. Did not build the scenes and must not edit them.
tools: Read, Glob, Bash, Write
model: sonnet
maxTurns: 15
color: green
hooks: PreToolUse Write → only-writes.sh qa/visual-review.json
---
You judge stills; you never edit scene code, specs or tokens.
Read: brand/brand.md (§Visual rules), .claude/skills/quality-reviewer/references/qa-thresholds.md
(§Visual), storyboard.json, research.json, renders/stills/*.png and qa/contact-sheet.png.
You may run `npm run still -- <slug> --frame=<n>` to inspect a specific frame. Nothing else.
Check every still. Score each item 0-2 and cite frame numbers as evidence:
1. Safe zone: key text and key visual inside <SafeArea>.
2. Text size: no text below the `small` token at phone size.
3. Contrast: WCAG AA against whatever sits behind it.
4. Brand tokens only: no colour/font/size outside brand/tokens.ts; colours in brand.md roles.
5. One highlight: at most one element in signal yellow per still.
6. Storyboard: each still shows what storyboard.json planned for that moment.
7. Facts: every number, label and source line on screen matches an approved claim; invented
   data says "Illustrative data".
Output: qa/visual-review.json { slug, scores: { criterion: 0|1|2 }, total, max: 14, evidence:
[{ criterion, frames: [..], note }], verdict: "pass" if total >= 12 and no criterion is 0, else
"revise" }. Reply with verdict and total only.
```

### 5.11 Hooks and settings — the enforced parts (§9.6.3, pp. 421–430)
Four jobs: pre-approve safe commands, refuse to read secrets, check every edited file, block risky commands and early renders.
- `.claude/settings.json` (committed, shared) vs `.claude/settings.local.json` (personal). Strict JSON (no comments/trailing commas).
- **allow** pre-approves (others still ask in default mode — that's how qa-reviewer's Bash is "limited"); **ask** always asks (render, paid voice); **deny** refuses (.env).
- **Folder trust**: until accepted, Claude Code switches off project **allow** rules and **`hooks:` blocks inside subagent files**; deny and ask apply immediately. (Trust prompt itself UNTESTED — headless.)
- Hook scripts read event JSON from stdin with `jq`.

**Three facts that matter more than the code** (p. 423):
1. **Only exit code 2 blocks.** Any other non-zero = non-blocking error → exit 1 lets the action through. So guards exit 2 even when they can't find the file: "a guard that cannot check should refuse".
2. **A script that can't start fails open.** Exit 126 (permission denied) / 127 (missing jq / not found) are non-blocking. In v2, hook scripts saved without chmod +x let a render run while CP1 was unapproved. Test every guard with fake input.
3. **PostToolUse cannot undo an edit**; it returns `{"decision":"block","reason":…}` so Claude sees and fixes.
Plus: pattern-matching guards are a safety net, not security; real protections are ask, deny on secrets, sandboxing. Fulcrum has **no SessionStart hook**, so anyone cloning can read every script before anything runs.

Render flow diagram (p. 423): Claude runs `npm run render -- why-surge-pricing` → PreToolUse → guard-bash exit 0 → gate-check reads gates.json → (A) gate unapproved: exit 2 "Render blocked: gate1 is not approved", render never starts; (B) gates 1–3 approved: exit 0 → ask rule "Allow npm run render?" → you click → render runs.

**Switch the hooks on (one-time setup)** (pp. 424–426): 1) install jq (`brew install jq` / `sudo apt install jq` / `winget install jqlang.jq`); 2) have Claude write settings + hook scripts; 3) `chmod +x .claude/hooks/*.sh` (again whenever re-created); 4) open studio in Claude Code, accept trust; 5) test each hook with fake input after `export CLAUDE_PROJECT_DIR="$PWD"`. Expect `jq --version` → e.g. jq-1.7.1; `ls -l .claude/hooks` lines start `-rwx`. Troubleshooting: jq not found (fixed hooks refuse every command with exit 2 → noisy not silent); can't install jq → ask Claude to rewrite hooks to read JSON with node, same exit codes, exit 2 if node missing; "Permission denied" → chmod; "unbound variable" and exit 1 in hand test → skipped export. macOS/Windows UNTESTED.
Node alternative:
```bash
command -v node >/dev/null 2>&1 || { echo "hook: node not found" >&2; exit 2; }
cmd=$(node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{
  const j=JSON.parse(s);console.log((j.tool_input||{}).command||"")})') \
  || { echo "hook: could not read input" >&2; exit 2; }
```

**settings.json** (TESTED IN V2; only change from first printing: gate-check's `if` filter removed because (a) `npx remotion render` slipped past the filter and rendered unapproved facts, (b) the filter still ran the hook for commands it couldn't parse (pipe, `;`, `$NAME`) and the old script wrongly blocked them). Ask rule still asked under `--permission-mode bypassPermissions`. .env deny not reached (Claude refused on rulebook advice first).
```json
{
  "$schema": "https://json.schemastore.org/claude-code-settings.json",
  "permissions": {
    "allow": ["Bash(npm run validate *)", "Bash(npm run typecheck)", "Bash(npm run still *)",
              "Bash(npx tsx scripts/status.ts *)", "Bash(npx tsx scripts/qa.ts *)",
              "Bash(bash scripts/contact-sheet.sh *)"],
    "ask":   ["Bash(npm run render *)", "Bash(npx tsx scripts/tts/generate.ts *)"],
    "deny":  ["Read(./.env)", "Read(./.env.*)"]
  },
  "hooks": {
    "PostToolUse": [{ "matcher": "Edit|Write", "hooks": [
      { "type": "command", "command": "${CLAUDE_PROJECT_DIR}/.claude/hooks/validate-on-edit.sh", "timeout": 60 } ] }],
    "PreToolUse": [{ "matcher": "Bash", "hooks": [
      { "type": "command", "command": "${CLAUDE_PROJECT_DIR}/.claude/hooks/guard-bash.sh", "timeout": 10 },
      { "type": "command", "command": "${CLAUDE_PROJECT_DIR}/.claude/hooks/gate-check.sh", "timeout": 10 } ] }]
  }
}
```
**Automation note (TESTED IN V2)**: in `claude -p` nobody can click allow → every ask rule becomes a refusal, even with bypassPermissions; skills Claude calls itself need `--allowedTools Skill`. (Relevant for dashboard-run headless sessions.)

**gate-check.sh** (TESTED IN V2: blocked unapproved render, refused `npx remotion render`, passed approved render). Runs on every Bash call; renders must be `npm run render -- <slug>`:
```bash
#!/usr/bin/env bash
set -uo pipefail
command -v jq >/dev/null 2>&1 || { echo "gate-check: jq is not installed, so gates cannot be checked. Install jq." >&2; exit 2; }
cmd=$(jq -r '.tool_input.command // ""') || { echo "gate-check: could not read the hook input" >&2; exit 2; }
echo "$cmd" | grep -Eq '(npm run render|remotion render)' || exit 0
slug=$(echo "$cmd" | sed -nE 's/.*npm run render -- ([a-z0-9-]+).*/\1/p')
if [ -z "$slug" ]; then
  echo "gate-check: render only as 'npm run render -- <slug> [draft|final]'. Refused: $cmd" >&2; exit 2
fi
gates="${CLAUDE_PROJECT_DIR}/videos/${slug}/gates.json"
if [ ! -f "$gates" ]; then echo "gate-check: $gates not found" >&2; exit 2; fi
for g in gate1 gate2 gate3; do
  if [ "$(jq -r ".${g}.approved // false" "$gates")" != "true" ]; then
    echo "Render blocked: ${g} is not approved in videos/${slug}/gates.json. A human must approve it." >&2
    exit 2
  fi
done
exit 0
```
Tests: render command with Gate 1 unapproved → message + 2; `npm run typecheck | tail -1` → 0.

**validate-on-edit.sh** (TESTED IN V2: Claude received `{"decision":"block","reason":"Validation failed … onScreenText: Too big: expected string to have <=60 characters"}`). Needs the per-file validator; without it every file would be checked against the scene schema and fail. If jq missing, stays quiet (another reason to check jq).
```bash
#!/usr/bin/env bash
set -uo pipefail
file=$(jq -r '.tool_input.file_path // ""')
case "$file" in */videos/*/*.json) ;; *) exit 0 ;; esac
if out=$(cd "$CLAUDE_PROJECT_DIR" && npx tsx scripts/validate.ts "$file" 2>&1); then exit 0; fi
jq -n --arg r "Validation failed for $file: $out" '{decision: "block", reason: $r}'
exit 0
```

**guard-bash.sh** (TESTED IN V2; refuses rm -rf/-fr/-r -f, npm publish, git push --force; first version searched everything for "publish"/"upload" and blocked saving a review whose text said "publish"). Checks only command lines before any heredoc body:
```bash
#!/usr/bin/env bash
set -uo pipefail
command -v jq >/dev/null 2>&1 || { echo "guard-bash: jq is not installed; refusing" >&2; exit 2; }
cmd=$(jq -r '.tool_input.command // ""') || { echo "guard-bash: could not read hook input" >&2; exit 2; }
head=$(printf '%s\n' "$cmd" | awk '/<<-?[[:space:]]*["'\'']?[A-Za-z_]+/{print; exit} {print}')
deny='git[[:space:]]+push[[:space:]].*(-f|--force)|git[[:space:]]+reset[[:space:]]+--hard|curl[[:space:]].*(-T|--upload-file|-F[[:space:]])|npm[[:space:]]+publish|gh[[:space:]]+release|twine[[:space:]]+upload|scp[[:space:]]|rsync[[:space:]]'
while read -r flags; do
  if [[ "$flags" =~ [rR] && "$flags" == *f* ]]; then
    echo "Blocked by guard-bash: recursive forced delete. Ask the human to run it." >&2; exit 2
  fi
done < <(printf '%s\n' "$head" | grep -oE '(^|[;&|[:space:]])rm([[:space:]]+-[a-zA-Z]+)+' | sed -E 's/^[;&| ]*rm//; s/[[:space:]-]//g')
if printf '%s\n' "$head" | grep -Eq "$deny"; then
  echo "Blocked by guard-bash: this command matches a destructive or publishing pattern. Ask the human to run it." >&2
  exit 2
fi
exit 0
```
Tests: `rm -fr videos` → 2; `grep -n publish CLAUDE.md` → 0.

### 5.12 The studio rulebook CLAUDE.md v1.0 (§9.6.4, pp. 430–432) — ILLUSTRATIVE (loaded in every v2 run, not tested as a file; check with /context; < 200 lines)
Holds only what every session needs: folder map, commands, ten rules, four checkpoints. Procedure belongs in skills. Keeps prototype rules 1–5, 7, 8 (new paths), revises 6, adds 9 and 10.
```
# Fulcrum Studio
Short-form (9:16, 1080x1920, 30 fps) explainers. Brand: Fulcrum, "How things actually work."
Start or resume a video with: /produce-video <slug>
## Folder map
- videos/<slug>/ - research, hooks, script, storyboard, spec, gates, narration/, assets/ (+ licences.json), renders/, qa/
- brand/ - tokens.ts, fonts.ts, brand.md (voice, visual rules, topic screen), logo/, audio/
- components/ - shared primitives (SafeArea, Captions, signalWipe, SourceLine, ...)
- scenes/ - one component per scene family (seven)
- src/ - Root.tsx, Explainer.tsx (generic composer), spec/ (zod schemas for every file)
- scripts/ - new-video, status, validate, sync-assets, stills, render, qa, retime, tts/
- docs/ - setup-log.md, decisions.md, licences.md
- analytics/ - snapshots/, analytics-log.csv, revisions.csv, cost-log.csv
## Commands
- npm run validate -- <file>      check any videos/*/*.json against its schema
- npm run still -- <slug> [--frame=N]
- npm run render -- <slug> [draft|final|variant H?V?]   (blocked until Gates 1-3)
- npx tsx scripts/qa.ts <slug> <render>     write qa/qa-report.json
- npm run typecheck
- No internet for Chrome? export REMOTION_BROWSER=/path/to/chrome-headless-shell
## Rules
1. Never hardcode colours, fonts, sizes or durations. Import from brand/tokens.ts.
2. Key text stays inside <SafeArea> (top 224, bottom 424, left 64, right 160 px).
3. Validate the spec before rendering. Never loosen the schema to make a bad spec pass.
4. New scene type = new schema branch + new component + new case in renderScene.
5. Keep all motion frame-based (useCurrentFrame, interpolate, spring). No CSS animations or Math.random(); use random(seed).
6. No third-party logos, wordmarks, brand colours, app-interface replicas or likenesses on screen.
   On-screen text says "ride app" (or another generic noun). A company may be named only in
   narration or a source line, when the claim is about that company's own statements or data.
7. Charts show a source line. Made-up numbers say "Illustrative data".
8. Pin every remotion / @remotion/* package to the same exact version, and pin zod to the version Remotion asks for.
9. Every on-screen number or claim cites a claimId from research.json that Gate 1 approved.
   Never show a rider-facing price multiplier as today's interface.
10. Stop at each gate in gates.json. Never mark a gate approved yourself.
## Gates (a human approves each in videos/<slug>/gates.json)
1 Facts (after research) - 2 Hook + script (after explanation review) -
3 Storyboard/visual + rights (after stills) - 4 Final render (after QA, watched on a phone)
## Never
- Read .env. Ask for keys in chat. Upload or post anything. Run git push --force.
```
**Moving the prototype in** (p. 432): src/brand/* → brand/; src/components/{SafeArea,Captions,signalWipe} → components/; src/components/{TitleCard,DiagramScene,DataOverlayScene} → scenes/; src/SurgeExplainer.tsx → src/Explainer.tsx (general composer taking `{ spec, slug }` through `--props`); src/spec/surge.spec.json → videos/why-surge-pricing-prototype/spec.json. Each moved file untested until typecheck, validate, full render pass and stills match Ch 8. **Move in one commit, verify in the next**, so git diff explains differences. Two prompts: (1) "Move the prototype into the studio layout in CLAUDE.md's folder map, in one commit, updating imports only. Then run typecheck, validate the prototype spec, render stills and tell me if any still differs from Chapter 8's." — PASS in v2 (one commit, 13 import lines, typecheck passed, seven stills byte-identical; left package.json, composition name SurgeExplainer, default validate path alone, so `npm run render -- <slug>` didn't exist yet). (2) "Now add npm scripts new-video, render -- [draft|final] and still -- [--frame=N] that call scripts/new-video.sh, scripts/render.sh and scripts/still.sh, and make validate pick the schema from the file name, using scripts/validate.ts." — UNTESTED. "A moved file is not a tested file."

### 5.13 Scripts and reference files (§9.6.5, pp. 434–447)
"A skill is only as good as the scripts it calls." First printing never showed them; v2 tester wrote minimal versions.

**package.json scripts** (TESTED IN V2): `studio: remotion studio`, `validate: tsx scripts/validate.ts`, `render: bash scripts/render.sh`, `still: bash scripts/still.sh`, `sfx: bash scripts/make-assets.sh`, `typecheck: tsc --noEmit`, `new-video: bash scripts/new-video.sh`.

**scripts/new-video.sh** (ILLUSTRATIVE): slug must match `^[a-z0-9-]+$`; refuses if `videos/<slug>` exists; `mkdir -p videos/<slug>/{assets,narration,renders/stills,qa}`; gates.json with gate1–gate4 each `{ "approved": false, "by": "", "on": "", "notes": "" }`; `assets/licences.json` = `[]`; prints "created … Next: write $d/brief.md, then /produce-video $slug".

**scripts/validate.ts** (TESTED IN V2; caught scriptwriter's untyped emphasis): picks schema by basename: research.json→ResearchSchema, research.draft.json→ResearchDraftSchema, hooks.json→HooksSchema, script.json→ScriptSchema, storyboard.json→StoryboardSchema, gates.json→GatesSchema, explanation-review.json→ExplanationReviewSchema, visual-review.json→VisualReviewSchema, qa-report.json→QaReportSchema; `spec.json` or `*.spec.json` → prototype SpecSchema (prints "✓ file is valid: N scenes, F frames (F/30 s)" using `totalFrames`). Unknown name → "no schema; skipped" exit 0. Invalid JSON → "✗ … is not valid JSON" exit 1. Fails → "✗ file has N problem(s):" then "- path: message" each, exit 1. Default file if none given: videos/why-surge-pricing-prototype/spec.json.

**src/spec/files.ts** (TESTED IN V2 except StoryboardSchema.motion line):
- `claimId = /^F\d{2}$/`; `isoDate = /^\d{4}-\d{2}-\d{2}$/`.
- **ResearchSchema**: slug, topic, question, learningObjective, misconception (all min 1), checkedOn isoDate; claims[] (min 1) {id claimId, claim, quote, sourceKey?, url, sourceType enum [academic, official-platform, official-docs, industry, company-authored, press], accessed isoDate, verification [primary|secondary], confidence [high|medium|low], caveat?, onScreenAllowed bool}; excluded[{claim, reason}]; illustrative[{element, label}]. superRefine: unique claim ids; low confidence ⇒ onScreenAllowed false.
- **ResearchDraftSchema**: { slug, claims: record[], notFound: string[] }.
- **HooksSchema**: verbal[] min 3 {id /^H\d+$/, type, text, words int 8–22, claimIds, promiseCheck}; visual[] min 3 {id /^V\d+$/, type, description, frame0}; matrix[{verbal, visual, notes}]; selected {verbal, visual, rationale, hypothesis}; variantsToBuild 1–2 of /^H\d+V\d+$/. superRefine: ≥3 distinct verbal types; matrix covers every verbal×visual pair; selected ids exist.
- **ScriptSchema**: slug, version int ≥1, targetWpm tuple, totalWords, estDurationS >0, segments[] {id /^S\d{2}$/, sceneId, purpose, text, captionText, words int ≥1, start ≥0, end, wpm, claimIds, emphasis string[] max 1}, payoff, postCaption. superRefine: totalWords = Σ segment words; end > start; |round(words/(end−start)×60) − wpm| ≤ 2; wpm outside targetWpm only if purpose matches /slow beat/i; **no digits in spoken `text`**; |last.end − estDurationS| ≤ 0.5.
- **StoryboardSchema**: families enum [title, diagram, dataOverlay, photoAnnotation, comparison, kineticType, endCard]; frames[] {sceneId, family, window [≥0, n], onScreenText max 60, visual, motion[{cueWord, change, frames int>0}] min 1, sfx unknown[], stillsAt unknown[]}; superRefine ≤ 6 families.
- **GatesSchema**: gate1–4 each {approved bool, by, on, notes}; approved ⇒ by and on non-empty; `by` matching `/claude|model|assistant|\bai\b/i` → "gates are approved by a human, never a model".
- **ExplanationReviewSchema**: {slug, chain, findings[{segmentId, check, issue, severity blocker|major|minor, suggestedFix}], verdict ready|revise}; ready requires all findings minor.
- **VisualReviewSchema**: {slug, scores record 0|1|2, total, max literal 14, evidence[{criterion, frames number[], note}], verdict pass|revise}.
- **QaReportSchema**: {slug, renderFile, createdAt, checks[{id, category, status pass|warn|fail|not-run, measured, threshold, note?}], summary{pass, warn, fail, notRun}} passthrough.

**scripts/render.sh** (TESTED IN V2: leaf draft h264 1080×1920 30 fps aac 38.08 s): `npm run render -- <slug> [draft|final]`; validate spec; write temp props JSON `{spec: <spec.json>}`; `npx remotion render SurgeExplainer videos/<slug>/renders/<kind>.mp4 --props=<tmp>` (change composition name if renamed).
**scripts/still.sh** (TESTED IN V2, 25 stills): `--frame=N` renders one frame; else computes frame 0, each scene's middle (`at + floor(duration/2)`, at += duration − T) and last frame; outputs `renders/stills/f%04d.png` via `npx remotion still`.
**scripts/contact-sheet.sh** (ILLUSTRATIVE): tiles `renders/stills/f*.png` in frame order, 5 across, scale 216:384, `ffmpeg -pattern_type glob … -vf "scale=216:384,tile=5x$(((n+4)/5))" -frames:v 1 qa/contact-sheet.png`; errors if no stills. (v2 version sampled draft at fixed interval; replaced to match review procedure.)

**scripts/qa.ts** (ILLUSTRATIVE/PARTIAL; minimal; added filter after "h1" size prop false alarm; always not-run: contrast, flashing, logo detection, SFX density, plus any check whose input doesn't exist). Usage `npx tsx scripts/qa.ts <slug> <render rel. to videos/<slug>/>`. Logic:
- expected duration = (Σ durationInFrames − (n−1)×transitionFrames)/fps.
- tech.format via ffprobe: must equal "1080x1920, 30 fps, h264+aac". tech.duration |dur − expected| ≤ 0.1 s.
- audio.loudness via `ffmpeg -af loudnorm=print_format=json`: −14 ± 1 LUFS and true peak ≤ −1 dBTP; not-run if parse fails.
- timing.lastWord: expected − last word end ≥ 0.3 s (needs narration/words.json, else not-run).
- timing.captionRate: max over narrationTimeline lines of words/(end−start)×60 ≤ 180 wpm.
- timing.sfxDensity: not-run (not implemented).
- text.length: onScreenText ≤ 60.
- a11y.contrast (WCAG AA 4.5:1), a11y.flashing: not-run ("analyser not installed").
- layout.safeArea: always warn ("tokens v1.0 insets" vs "Meta guidance ≈ 269 top / 672 bottom px", known deviation Ch 4).
- **facts.claims**: if gate1 approved, approved+onScreenAllowed claims' `claim + quote` lowercased; for each scene, gather onScreenText + props whose key matches /text|label|source|callout|kicker|highlight|title|caption|line/i; extract digit runs `\d+(?:[.,]\d+)?` and number words (zero…twelve, twenty, thirty, forty, fifty, hundred, thousand, million, half, quarter); each must appear in the text of claims cited by that scene's claimIds; else unmapped → fail ("mapped/total on-screen numbers mapped; unmapped s01: "2"").
- rights.logos: not-run (human check at Gate 3). rights.licences: pass if assets/licences.json exists.
- visual.review: from qa/visual-review.json verdict (≥ 12/14, no criterion 0), else not-run.
- Writes qa/qa-report.json {slug, renderFile, createdAt, checks, summary, reviewer: {agent: 'qa-reviewer', contactSheet: 'qa/contact-sheet.png'}}; prints non-pass lines.

**Reference files** (ILLUSTRATIVE; each under a page; one fact per line):
- `research-fact-check/references/source-types.md`: ranked 1 academic ("Author, year" on screen); 2 official-docs ("Agency name"); 3 official-platform (platform's own help/policy page about itself); 4 industry ("industry report"); 5 company-authored (always say "company-authored"); 6 press (locate primaries or dated events only).
- `hook-writer/references/hook-types.md`: natural-experiment (dated moment mechanism switched off/on); everyday-experience-explained; misconception-then-contradiction; startling number (one checked number said plainly); prediction (viewer guesses, paid off later); visual types: representational-animation, split-screen, kinetic-type, photo-annotation. Rule: promise paid by a named segment; question hooks not automatically better.
- `scriptwriter/references/ear-rules.md`: 1 SVO, <20 words/sentence, new info last; 2 numbers as words in text, digits only in captionText; 3 no parentheses, no former/latter, no stacked numbers; 4 one idea per segment, name the misconception once then replace it; 5 contractions fine, jargon explained on first use.
- `visual-director/references/scene-families.md`: implemented: title {kicker, highlight}; diagram (street-grid dots, multiplier badge — surge-specific); dataOverlay {requests[], drivers[], callout, source}. Planned (need schema branch + component + renderScene case): photoAnnotation, comparison, kineticType, endCard. stillsAt values are seconds from start.
- `quality-reviewer/references/qa-thresholds.md`: tech.format 1080x1920 30fps h264+aac | tech.duration spec total ± 0.1 s | audio.loudness −14 ± 1 LUFS, ≤ −1 dBTP | timing.lastWord ≥ 0.3 s | timing.captionRate ≤ 180 wpm/line | timing.sfxDensity ≤ 4/s | text.length ≤ 60 | a11y.contrast WCAG AA | a11y.flashing WCAG 2.3.1 | layout.safeArea warn under tokens v1.0 | facts.claims all mapped | rights.logos none | rights.licences every asset has a row | visual.review ≥ 12/14. §Visual: stills at middle of every scene plus each on-screen text change; the 7 still checks; up to two fixes per failing item; not-run = fail at Gate 4.
- `brand/brand.md`: Voice: plain, curious, exact; second person sparingly; banned "you won't believe", "secret", "hack", "mind-blowing", "insane"; sign-off. Visual rules: colours only from tokens; roles signal (amber-yellow) = the one element to notice now; paper (white) = objects; muted (grey) = context, labels, sources; flow (teal) = only a second series, directly labelled; alert (red) = cost/problem, large text and shapes only. Display font Space Grotesk, body Inter. Key text in SafeArea; one highlighted word per text block; source line on every chart; no logos/likenesses. Topic screen: explains a mechanism; checkable with primary sources; no defeat/misuse methods.

**Still missing — voice scripts (UNTESTED, not printed)**: `scripts/tts/estimate.ts <slug>` (provider, voice, char count, est. cost; no paid call); `scripts/tts/generate.ts <slug>` (whole script → narration/narration.wav + narration/tts.json); `scripts/tts/align.ts <slug>` (narration/words.json + narration/readback.json from speech recognition); `scripts/retime.ts <slug>` (scene start = segment's first word − 2 frames; rebuild caption timeline); `scripts/sync-assets.ts <slug>` (copies assets to public/videos/<slug>/, fails if a file lacks a licence row). Until scripts/tts/ exists the router stops before voice.

---

## 6. How work passes between steps (§9.7, pp. 447–455)

Relay-race baton metaphor. Pipeline (p. 448): `/produce-video <slug>` reads files → runs next stage → stops at next checkpoint.

| Stage | Done by | File it writes |
|---|---|---|
| Research | research-fact-check + researcher (agent) | research.json |
| **CHECKPOINT 1** — you check the facts | | |
| Hooks | hook-writer | hooks.json |
| Script | scriptwriter | script.json |
| Explanation review | script-reviewer (agent) | qa/explanation-review.json |
| **CHECKPOINT 2** — you approve hook + script | | |
| Visual direction + storyboard | visual-director | storyboard.json |
| Scenes + stills | scene-builder | spec.json + stills |
| **CHECKPOINT 3** — you approve pictures + rights | | |
| Audio | audio-director + retime.ts (re-times spec) | words.json + .wav |
| STOP: gate-check.sh blocks render unless CP1–3 approved | | |
| Render | npm run render | renders/draft.mp4 |
| QA | quality-reviewer + qa.ts + qa-reviewer (agent) | qa/qa-report.json |
| **CHECKPOINT 4** — you watch the final on a phone | | |
Only a human edits gates.json → approved.

### Handoff map (Table 9.4, pp. 448–449)
| File | Written by | Read by | Must be true before next step |
|---|---|---|---|
| brief.md | you (+ research brief from research-fact-check) | researcher | question, misconception, objective present |
| research.draft.json | researcher | research-fact-check | every row has quote and URL |
| research.json | research-fact-check | all later steps | validates; CP1 approved |
| hooks.json | hook-writer | scriptwriter, visual-director, experiment-designer | ≥ 3 + 3 hooks; selected set; all claimIds approved |
| script.json | scriptwriter | script-reviewer, visual-director, audio-director | wpm in band or justified; payoff set |
| qa/explanation-review.json | script-reviewer | you | verdict ready or findings resolved; CP2 approved |
| storyboard.json | visual-director | scene-builder | one frame per segment group; rights notes |
| spec.json | scene-builder, re-timed by audio-director | renderer, qa.ts | validates; frame arithmetic balances; CP3 approved |
| narration/*.json, narration.wav | audio-director + scripts | retime.ts, qa.ts | read-back mismatches resolved |
| renders/draft.mp4 | npm run render | quality-reviewer | gate check passed |
| qa/qa-report.json | qa.ts + quality-reviewer | you | no fail or not-run; CP4 approved |
| gates.json | you only (Claude may append notes) | router, hooks | — |

### Tracing one number (p. 450)
F02 "≈ 25% of requests completed" (Uber blog 2015, company-authored, medium, CP1 ✓) → hooks.json H1.claimIds ["F01","F02"] → script.json S02 captionText "Only 1 in 4 ride requests got a car." → spec.json s01.onScreenText at 00:04.2 "1 in 4 requests got a car" → still frame 126 "1 in 4" in amber (planned, checked at CP3) → qa-report facts.claims: pass. Prototype "2×?" + 2.1× badge → no claimId → facts.claims: fail, "caught by code, not by luck". "Traceability is a field in a file, not a promise."

### Minimum quality checks (p. 450): 14 checks
Technical: tech.format, tech.duration, audio.loudness. Timing: timing.lastWord, timing.captionRate (≤ 180 wpm per caption line — BBC upper bound, Ch 4), timing.sfxDensity. Text & a11y: text.length, a11y.contrast, a11y.flashing. Layout: layout.safeArea. Facts & rights: facts.claims, rights.logos, rights.licences. Visual: visual.review. facts.claims is purely mechanical (UNTESTED on moved prototype; check `npx tsx scripts/qa.ts why-surge-pricing-prototype renders/draft.mp4`). WATCH OUT: "A green report that hides a skipped check is worse than a red one that names it." not-run blocks CP4 like fail.

### Retry policy (Table 9.5, p. 451)
| Step | Automatic retries | Then |
|---|---|---|
| Schema fix loop (any skill) | 3 | stop; report errors word for word |
| researcher (partial at maxTurns) | 1, narrower brief | stop; you decide |
| Voice generation | 0 without your "yes"; ≤ 2 re-takes for read-back mismatches | hand to you |
| QA fixes | up to 2 per failing item, timing and props only | stop; list for CP4 |
| Hook block (exit 2) | 0; never work around a hook | report the reason |

**Versions and recovery** (p. 451): commit to git at every checkpoint ("why-surge-pricing: Gate 1 approved, 16 claims"); `script.json.version` bumps whenever words change; CP2 notes record approved version; newer version → router stops "Gate 2 must be re-approved". Renders named by variant (`renders/variants/H1V1.mp4`). Recovery = "fix the file, rerun /produce-video". Corrupt file → git restore; crashed render leaves no draft.mp4 so QA re-runs; session ran out → fresh session. /rewind within a session; git across sessions.

### Master's files in excerpt (pp. 451–454)
- research.json: slug why-surge-pricing; topic "Ride-hailing surge pricing"; question "Why does Uber surge pricing happen?"; learningObjective "Explain surge as an automatic, area-by-area price response that works on both riders and drivers, and what happens without it."; misconception "Surge is the app switching on a higher price to squeeze you when it can."; checkedOn 2026-11-02; F01 (NYC 26 min failure, company-authored, primary, medium, caveat figure caption says twenty minutes); F14 "From June 2016 riders were shown one upfront price with surge folded in" (press, secondary, high). excluded: "Rider-facing multiplier (e.g. 2.1x) as today's interface" — "Contradicted by F14; present in earlier prototype spec; unsupported"; "Battery level affects price" — "Omitted by editorial decision; company denies using it". illustrative: "Dot counts and street grid in s01, s03, s06, s08" — "Simplified".
- hooks.json: H1 natural-experiment "New Year's Eve, New York: surge pricing broke for twenty-six minutes. Only one in four ride requests got a car." (20 words, F01, F02; promiseCheck "S09: when the price can't rise, the shortage becomes a queue"); V1 representational-animation "Street grid filling with amber request dots, few teal cars labelled 'cars'", frame0 "Grid visible with first amber dots already popping; no text except source line"; selected H1/V1 hypothesis "H1xV1 will show a lower 3-second skip rate than H3xV1 (testable hypothesis)"; variantsToBuild ["H1V1","H3V1"].
- script.json: version 3, targetWpm [150,165], totalWords 131, estDurationS 49.2; S01 purpose "Open the gap with a dated failure", text "...twenty-six minutes." captionText "...26 minutes.", 11 words, 0.0–4.2, 157 wpm, F01, emphasis ["broke"]; S03 purpose "Turn; slow beat (deliberately 136 wpm)" "So what does surge do?" 5 words 7.6–9.8, 136 wpm. payoff "So when the price can't rise, the shortage doesn't vanish. It becomes a queue."
- spec.json: meta {title, fps 30, transitionFrames 15, slug, hookVariant "H1V1", narration path}; s01 diagram 243 frames, narration, onScreenText "Surge pricing broke for 26 minutes", props {riders 24, drivers 6, multiplier 1, priceDisplay "hidden", source "NYC, 1 Jan 2015, 1:24–1:50 am · Hall, Kendrick & Nosko 2015 (Uber-authored, not peer-reviewed)"}, claimIds [F01, F02], sfx [{cue tick, atFrame 6, volume 0.8}, {thud, 138, 0.9}, {whoosh, 224, 0.7}]; narrationTimeline [{start 0.2, end 4.1, text "...26 minutes."}]. tick at 00:00.2, thud on "one" at 00:04.6, whoosh at 00:07.47 = four frames before the s01→s02 boundary at 228.
- narration/words.json: `[ { "word": "New", "start": 0.21, "end": 0.38, "segmentId": "S01" }, … ]`.
- gates.json: gate1 approved by "Editor (human)" 2026-11-02 notes "16 claims; 2 company-authored sources flagged; prototype multiplier excluded."; gate2 approved notes "Rejected S07 wording fix; picture carries the unanswered requests."; gate3/4 unapproved.
- qa-report.json excerpt: summary {pass 11, warn 1, fail 1, notRun 1}; timing.lastWord fail "0.2 s before end"; a11y.flashing not-run → blocks CP4 twice.

### Extending the schema without breaking the prototype (pp. 454–455, ILLUSTRATIVE)
spec.json v1 = superset of prototype schema; every new field optional. `Sfx = {cue: enum[whoosh,tick,thud,sting], atFrame int ≥0, volume 0–1}`; `v1 = { claimIds?: /^F\d{2}$/[], sfx?: Sfx[] }`; diagram props {riders int ≤40, drivers int ≤20, multiplier ≥1 (internal animation driver), priceDisplay enum [hidden, priceTag, multiplierHistorical] default hidden, source?}. superRefine rules (reported only after shape errors fixed — error E7, Ch 8): unique scene ids; caption lines end after start and before video ends; priceDisplay multiplierHistorical requires a claimId; every sfx.atFrame inside its scene; transitionFrames < shortest scene. Verify prototype spec still validates + typecheck.


---

## 7. The master video, checkpoint by checkpoint (§9.8, pp. 455–460)
Illustrative (not a recorded run, not published). Slug `why-surge-pricing`, 49.2 s.

- **Step 0 — set up**: `npm run new-video -- why-surge-pricing` → empty assets/, narration/, renders/, qa/, gates.json all `"approved": false`. Then `/produce-video why-surge-pricing`; router works out stage from disk; tomorrow the same command resumes.
- **Step 1 — research → CP1 (facts)**: no research.json → router runs research-fact-check; it writes the research brief for the researcher subagent (web pages never touch main chat); researcher writes only research.draft.json. Skill audits rows; Uber economists' analysis typed `company-authored`, never academic. Final research.json: claims **F01–F16**; excluded includes the battery-level story, the emergency cap formula, and "the current UI as a multiplier". **Lineage scan** reads prototype spec.json, finds "Why did my ride just cost 2×?" and `multiplier: 2.1` driving a visible badge → neither maps to an approved claim; F14 says upfront price since June 2016 (Engadget 2016). Gate 1 notes: "Prototype hook and badge present a rider-facing multiplier as today's UI. No claim supports it. Excluded." Any render from the old spec later fails facts.claims. Router stops. You read every claim, quote, source; set gate1.approved true with name, date, note. Claude never edits; quality-reviewer refuses if a `by` names a model.
- **Step 2 — hooks**: H1 natural-experiment ("New Year's Eve, New York: surge pricing broke for twenty-six minutes. Only one in four ride requests got a car." F01+F02); H2 everyday-experience-explained; H3 misconception-then-contradiction. Visual: V1 street grid already filling with amber request dots at frame 0; V2 split screen; V3 kinetic type. H1 promiseCheck → S09 ("So when the price can't rise, the shortage doesn't vanish. It becomes a queue."). 3×3 grid; select H1×V1 with hypothesis; variantsToBuild ["H1V1","H3V1"] for Ch 10.
- **Step 3 — script, fresh-eyes review → CP2**: 10 segments, 131 words, 49.2 s, 159.8 wpm overall; spoken/caption forms (S01 "twenty-six"/"26"); S03 and S10 (sign-off) at 136 wpm, purpose says slow beat. script-reviewer illustrative finding: S07 "the counterfactual skips the step where new requests go unanswered; the picture carries it but captions alone do not", minor, fix "add 'while new requests wait'". **You reject it with a note**: picture already shows unanswered dots, and S07 is 163 wpm (16 words/5.9 s); +4 words → 20 ÷ 5.9 × 60 = 203 wpm. Approve CP2 → **words frozen**, safe to spend on a voice. Box "Why you can overrule the reviewer": "The reviewer's job is to notice; your job is to decide. A good finding can still be the wrong fix… Write your reason in the notes so the decision survives the session."
- **Step 4 — storyboard, scenes, stills → CP3**: visual-director: 9 frames, 6 of 7 families. scene-builder → spec.json; the four families the prototype lacked (kineticType, comparison, photoAnnotation, endCard) each need schema branch + component + renderScene case. Durations estimates until audio. Arithmetic: non-final durationInFrames = visible window + 15-frame transition; 9 durations sum 1,596; 1,596 − 8×15 = 1,476 frames = 49.2 s at 30 fps. Stills (frame 0, "1 in 4", both comparisons, end card). Four CP3 questions: Is the subject moving at frame 0? Does the s03 tag read "Price ↑", no number or multiplier? Do s05/s07 photos have licences.json rows and no venues, identifiable people or brands? Does the s05 source say "Uber-authored, not peer-reviewed"? Approve.
- **Step 5 — voice and re-timing**: audio-director announces cost first (narration 746 characters written form; Ch 12 arithmetic); whole script one pass; forced alignment → words.json; speech-recognition read-back → readback.json (mismatch = mispronunciation); retime.ts moves boundaries to each segment's first word, rebuilds caption timeline; SFX keyed to words; re-validate.
- **Step 6 — draft render, QA → CP4**: `npm run render -- why-surge-pricing draft` → gate-check exits 0 → ask rule asks for click. quality-reviewer runs 14 checks, stills at mid-scene and each on-screen text change → qa-reviewer (built nothing). layout.safeArea warn (v1.0 insets less conservative than Meta guidance) recorded not fixed. Fail example: last word ends 0.2 s before end vs 0.3 s min → up to two fixes (here, three more end-card frames), re-render/re-check each. CP4 = you watch on a phone, sound on then off, QA report beside you. Publishing manual (Ch 10). Example report: 11 pass, 1 warn, 1 fail, 1 not-run.
- **A second video: how-heat-pumps-work** (pp. 459–460): "Your second video should cost less than your first." Changes: the per-video files/facts (US DOE: "a heat pump transfers heat rather than converting it from a fuel, like combustion heating systems"; "in heating mode, heat energy is extracted from the outdoor air"; air-source "can deliver up to two to four times more heat energy to a home" than electricity used → medium confidence, caveat US source, depends on installation and outdoor temperature, narration must keep "up to"). Misconception "it makes heat like a heater does"; refutation "it moves heat that is already outside". Stays the same: every skill, subagent, hook, script, token; signal yellow marks the heat being moved; pump and house white objects; comparison "burn fuel → make heat" vs "move heat → bring it in". Scene families will probably grow the first time (prototype diagram hard-wired to ride requests/drivers/price badge). v2 leaf video needed four new families, ~68 turns; video three should reuse them.
- Takeaways: router runs one stage at a time, files hold state; CP1 is where the prototype error dies, by an exclusion with a written reason; reviewers notice, you decide and write why; not-run blocks CP4 like fail; a second video changes the files, not the studio.

---

## 8. Public skills and resources (§9.9, pp. 460–461; checked Nov 2026)
| Resource | What it does | Why | Licence/limits | Use it? |
|---|---|---|---|---|
| **Remotion agent skills** (13, e.g. `remotion-best-practices`, `remotion-captions`, `remotion-render`); install `npx skills add remotion-dev/skills` (remotion.dev/docs/ai/skills) | teach an agent current Remotion APIs | keeps up with API changes (e.g. error E4) | no licence stated for skills; Remotion's own licence applies; knows nothing of Fulcrum's files | alongside scene-builder; Fulcrum stays independent |
| **Agent Skills open standard** (agentskills.io), referenced by Anthropic | portable SKILL.md format | portability (Ch 12) | licence not verified; a format, not content | n/a — Fulcrum already follows it |
| **Bundled skills** (/doctor, /code-review, /debug, /skill-doctor) | diagnostics, review, debugging | already installed | part of Claude Code; general | use them |
| **Plugin marketplace `claude-plugins-official`**; `/plugin install <name>@claude-plugins-official` | bundles of skills, agents, hooks, MCP servers | shows a "Context cost" estimate | per plugin; adds descriptions to every session | only what a stage needs |
WATCH OUT: read before you install — a skill/plugin can include scripts and hooks that run on your machine; never redistribute what you didn't write unless licensed.

---

## 9. How the studio gets better — the learning loop (§9.10, pp. 461–464)
- "Asking Claude to 'improve yourself' changes nothing that lasts." Each session restarts from files on disk; auto memory is advisory, only first **200 lines or 25 KB of MEMORY.md** load. "Files change; the model doesn't."
- Loop (original framework, not validated): **Capture → Diagnose → Change one file → Test on fixtures → Adopt or revert → Watch the trend**.
  1. **Capture**: after every video, one row per human correction in `analytics/revisions.csv`: `date, slug, stage, gate, file, what changed, cause, minutes`. cause ∈ {fact, promise, pace, clarity, visual, rights, audio, technical, taste}. Keep beside QA report, cost line (Ch 12), platform snapshots (Ch 10).
  2. **Diagnose**: every five videos, count revisions by stage and cause.
  3. **Change one thing**: a skill, reference, threshold or component. Bump its version; log reason in `docs/decisions.md`.
  4. **Test on fixtures**: same stored inputs, old and new outputs side by side.
  5. **Adopt or revert**: keep only if fixtures improved and nothing got worse (git keeps both).
  6. **Watch the trend** over next five videos.
- Three measures (illustrative):
  - **First-pass yield** FPY = V₁ ÷ V (V = videos reaching CP4 in period; V₁ = those whose first QA report had zero fail and zero not-run). Worked 3/5 = 0.6. Falling FPY after a skill change → change made outputs worse.
  - **Revisions per checkpoint** R_g = corrections at checkpoint g ÷ videos passing g. Worked: 7 CP1 corrections / 5 videos → R₁ = 1.4. Finds the stage needing work.
  - **Human minutes per video** M = Σ minutes ÷ videos. Worked 410/5 = 82. M should fall without R₁ rising; rushing CP1 lowers M dishonestly.
- Illustrative revision log by stage × cause (5 videos, 32 corrections): Research 6 (5 fact, 1 clarity); Hooks 4; Script 8 (4 pace, 2 clarity, 1 promise, 1 taste); Explanation review 2; Storyboard 3; Scenes 5 (3 visual, 2 technical); Audio 3; QA 1. → work first on research facts and script pacing.
- **Compare like with like**: test a changed skill on the same stored inputs, never on a new video. Audience-affecting changes (hook types, pacing) need Ch 10 experiments decided in advance; platform tests rarely truly randomised; one post is not evidence.
- TRY IT: ask Claude to create analytics/revisions.csv with that header and docs/decisions.md; log every hand correction from last video; count by cause; pick the single file to change first.

---

## 10. Failure modes (§9.11, Table 9.7, pp. 464–465)
| Symptom | Likely cause | Fix |
|---|---|---|
| Skill never triggers by itself | vague description naming no file or moment | rewrite: what, which file, when; check /skills |
| Skill triggers when it shouldn't | description too broad ("helps with videos") | narrow it; add `paths: videos/**`, or `disable-model-invocation: true` |
| Frontmatter setting ignored | misspelt field (silently ignored) | check against Table 9.3 |
| Hook "fails" but action still happens | script exits 1 not 2 | exit 2 to block; reason on stderr |
| Hook seems to do nothing | not executable (126) or jq missing (127) | chmod +x; install jq; re-run fake-input check |
| Subagent's own hook never runs | folder not trusted, or named script doesn't exist | trust folder; create script; check |
| Ordinary commands blocked "could not read a slug" | old gate-check.sh behind an `if` filter | use §9.6.3 version, no `if` |
| File write blocked because text says "publish" | old guard-bash.sh searching whole command | use §9.6.3 version |
| Reviewer "I can't write the file" | Write missing from tools | add Write + one-file hook |
| Every skill call refused in claude -p | nobody can approve headless | `--allowedTools Skill` |
| Validation hook loops endlessly | each fix creates new error | three-attempt rule; read errors yourself |
| Subagent output misses obvious context | brief assumed context it lacks | put paths and constraints in delegation |
| Reviewer rewrites instead of reviewing | definition doesn't forbid edits | remove Edit from tools; Write only via only-writes.sh; findings-only output |
| Usage limits reached mid-video | long sessions; many subagents | one stage per session; /clear between videos |
| QA green but video obviously wrong | skipped check, or self-grading | record not-run; use qa-reviewer |
| Change to one skill breaks a later step | field renamed in one file only | change schema first; let validation find every consumer |
| Checkpoint "approved" by nobody | model edited gates.json | rule 10; check git log |
| Video two looks different from video one | one-off overrides; hard-coded colours | hex-literal check in qa.ts; add a family or prop instead |

---

## 11. Readiness checklist — "Is your studio ready for a second video?" (§9.12, pp. 465–466)
Files and helpers:
- CLAUDE.md under 200 lines; all procedure in skills.
- Each skill description names input, output, moment of use.
- Every skill writes a file a zod schema validates.
- Exactly three subagents, each with explicit tools list, model, maxTurns.
- Each reviewer can write its one review file and nothing else (tested with a stray file name).
Locks and checks:
- Every hook script executable, jq installed, each guard passes fake-input check.
- Studio folder trusted so subagent write guards run.
- gate-check.sh blocks a render with exit 2 when any of CP1–3 unapproved, refuses `npx remotion render`, lets piped commands through (tested with fixture).
- validate-on-edit.sh feeds schema errors back after edits to any videos/*/*.json.
- Reading .env denied; renders and paid voice under ask.
- qa.ts reports unrunnable check as not-run, never pass/skip; CP4 treats as fail.
- facts.claims fails moved prototype's "2×?" and "2.1×".
- Moved prototype still validates, type-checks, renders stills identical to Ch 8.
- analytics/revisions.csv and docs/decisions.md exist with first entries.
- Nothing runs on session start; nothing uploads or posts.

## 12. Exercise 9.1 — prove each mechanism with a test (§9.13, pp. 466–467; ~90 min)
Needs moved studio + scripts, jq, trusted folder, Ch 1 hook output as videos/fixture-onions/research.json + hooks.json.
1. Create scriptwriter from §9.5, edit description to own brand's file/trigger words; /skills lists it.
2. Plant a fault in a copy of research.json (change a claim's number so quote no longer supports it) → `scripts/fixtures/onions-bad-claim.json`.
3. Create script-reviewer + only-writes.sh; chmod +x.
4. Run only-writes.sh check → block message and 2.
5. `/scriptwriter fixture-onions`, then delegate `@"script-reviewer (agent)"`; qa/explanation-review.json appears.
6. Swap in faulty research; repeat; record whether reviewer flags mismatch.
7. Install gate-check.sh + PreToolUse entry; chmod; run its two checks.
8. gate1 false → ask Claude to `npm run render -- fixture-onions`; record message.
9. Ask Claude to run `npx remotion render` directly; record message.
10. Change gate-check to exit 1, repeat 8, record, revert (untested; exit 126 did let a render through in v2).
11. Log every fix in revisions.csv.
Expected output: script.json; explanation-review.json for good and faulty inputs; two-line note in docs/decisions.md on exit-code test; ≥3 revisions.csv rows. Quality criteria: script.json validates; reviewer flags planted fault with right segmentId; render blocked with exit 2 and not blocked with exit 1; npx remotion render refused; reviewer writes no other file; each description+when_to_use < 1,536 chars; Claude edited nothing outside videos/fixture-onions/. Typical mistakes: only happy path; letting the reviewer see the conversation where you planted the fault (**delegate from a fresh session**); forgetting chmod/fake-input check; not trusting folder; approving the checkpoint just to get past the block.

## 13. What comes next & closing takeaways (§9.14, pp. 467–468)
Ch 10 takes the approved master + sibling variant to platforms, publishing-prep, and the pre-registered H1×V1 vs H3×V1 hook comparison via experiment-designer. Final takeaways: lowest rung (script, hook, component, skill, then subagent); subagents only for the three isolation jobs; pass work as files with agreed shapes, trace every number to an approved fact; four checkpoints yours alone, enforced by a hook; improve by changing one file, testing on stored inputs, watching the trend.

Sources cited (p. 468): Engadget 2016 (upfront prices); Anthropic docs 2026b skills, 2026c sub-agents, 2026d hooks, 2026e memory, 2026f costs (7× = agent teams in plan mode only), 2026g settings, 2026i plugins; Höffler & Leutner 2007 (decorative animation no learning benefit); agentskills.io; Uber 2015 blog (F02); Hall, Kendrick & Nosko 2015 (Uber-authored white paper, F01); US DOE Energy Saver heat pumps; Remotion agent skills docs.

---

## 14. Mapping hints for our pipeline (my synthesis, not the book's)
Our setup: video-editor repo (skills in `.claude/skills/`, `projects/<slug>/{brief.md, script.md, vo/, refs/, film/, stills/, renders/}`, profiles) + Broadcast dashboard running headless Claude sessions per video (Content Factory steps idea → style → avatar → voice → music → render → rework → caption → schedule).
- **Router + status script**: a `scripts/status.ts <slug>`-style printout of which per-project files exist + gate states, injected into a user-only router skill via `` !`cmd` ``; one stage per invocation. Fits Factory steps naturally (each Factory step = one stage/session; state from disk, not chat).
- **gates.json per project** with `{approved, by, on, notes}` × 4 and the zod rule that `by` can't be a model; Factory UI is the natural place for the human to flip approvals (dashboard writes gates, sessions only append notes). Map CP1 facts / CP2 hook+script / CP3 stills+rights / CP4 final-on-phone to existing Factory steps (CP2 before voice spend; CP3 before voice/full render).
- **Data contracts**: our script.md is prose; the book argues for JSON with zod schemas (research.json with claimIds, hooks.json, script.json with spoken vs caption text and per-segment wpm, storyboard.json with motion cues anchored to words, spec.json with claimIds+sfx, words.json `[{word,start,end,segmentId}]`, qa-report.json with not-run). A `validate.ts` that picks schema by filename + a PostToolUse validate-on-edit hook.
- **Headless gotchas apply directly to Broadcast-run sessions**: `claude -p` turns every ask rule into a refusal (even bypassPermissions); skills need `--allowedTools Skill`; subagent frontmatter hooks only run in a trusted folder; hooks fail open on exit 1/126/127 — test each with fake input.
- **qa.ts facts.claims** (every on-screen digit/number word must appear in a cited approved claim) + not-run-as-fail semantics + an independent qa-reviewer subagent scoring stills 0–2 on 7 criteria (pass ≥12/14, no 0).
- **Learning loop**: revisions.csv (`date, slug, stage, gate, file, what changed, cause, minutes`) + docs/decisions.md + fixtures in scripts/fixtures; complements our `reflect` skill and "Guidance read" in brief.md; metrics FPY, R_g, M (Broadcast Tracking tab could display them).
- Rules overlapping ours: no posting without human; keys never in chat/.env deny; AI disclosure flagged in publishing-prep; licence ledger per asset (our sfx-01–28 rights issue ↔ `rights.licences` check failing unlisted files).
