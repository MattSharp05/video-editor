# Notes C — Chapter 5 "Scriptwriting & Creative Direction" and Chapter 6 "The Complete AI Explainer Production Workflow"

Source: book.txt lines 10110–14513. Page refs = running-footer page numbers (pp. 186–~300). "Fulcrum" = the book's example studio/channel; master example = `why-surge-pricing`, 49.2 s, 131 words, 30 fps, 1080x1920 vertical. Book marks many studio artefacts ILLUSTRATIVE / UNTESTED; flagged below.

---------------------------------------------------------------------
# CHAPTER 5 — Scriptwriting & Creative Direction (pp. 186–222)

## Core argument
- A video is decided on paper before it's animated. Three documents, in order, each ending at a human checkpoint: **facts (research.json) → words (script.json) → pictures (storyboard.json)**. Order matters: script before research invents a mechanism that sounds right; storyboard before script shows things the words never mention. (p.187)
- The most expensive error is "a confident, fluent, wrong sentence"; defence is procedure (research questions first, one claim per line, source type + confidence). (p.189)
- Stories help memory via *chains of causes* (so/but/because), not heroes. (p.191–192)
- Write for the ear: system-paced, heard once. When too long, **cut words, never speed up the voice**. (p.194)
- Hook is a promise; payoff is the contract — "No answer line, no hook." (p.196)
- Amateur vs pro: how much is decided before production. A "production-ready plan" = same words, but every word has a time, every number a claim id, every scene a picture, so the scene builder invents nothing. (p.209–210)
- Roles talk only through files; human (creative director) approves at checkpoints; recurring rejections become dated brand rules. (p.212–216)

## Glossary (p.187–188)
Research question (one a source can settle: "How long did surge fail in NY?" yes; "Is surge good?" no) · Claim (one checkable statement with quote, source, date, confidence, id F01…) · Excluded list (found but not used, with reason) · Narrative question (the one question viewer carries; hook opens, payoff closes) · Payoff & stakes · Causal connective (so, because, but) · Writing for the ear · Word budget · Storyboard · Creative direction (tone/look/sound/emphasis written down so a person or AI can follow).

## 5.1 Three documents before any video (p.187)
| # | Doc | Question | Checkpoint |
|---|---|---|---|
|1| research.json | What are we allowed to say? | CP1: you check each fact at its source |
|2| script.json | What will we say, and when? | CP2: you approve hook and words |
|3| storyboard.json | What will viewer see and hear each second? | CP3: you approve frame 0 and every scene |

## 5.2 Topic selection — five tests (p.188–189) (rules of thumb, not tested)
1. **Felt question** — in viewer's words, about a lived moment?
2. **Hidden mechanism** — a cause they can't see that a diagram can show?
3. **Verifiable core** — traceable to good sources within a working day?
4. **Visualisable** — showable without logos, faces or app copies?
5. **One-line payoff** — answer in under 20 words?
- Fail test 3 or 5 → park the topic. Subject ("ride-hailing economics") vs topic ("Why does the same ride cost more exactly when everyone needs one?").
- USE IT: write the one-line payoff BEFORE research (surge: "Something always decides who gets a ride: the price or the queue", 12 words). Can't draft one → no topic yet.
- Best topics replace a half-formed explanation the viewer already holds (curiosity tracks *felt* closeness to answer; Wade & Kidd 2019, lab trivia — plausible not proven for feeds).

## 5.3 Research/claims format (p.189–191)
- Procedure: write research questions first → one claim per answer (or "not found") → record source type + confidence.
- **Six-column research sheet: `id | claim | quote | source | date read | confidence`**. Add one row per fact. Write the id next to each script line that uses it: every factual script line ends with `(F02)`; every id is a row.
- Fail rule: line with no id → find a source and add a row, or cut the line. If the quote doesn't match your wording, **change the wording, not the quote**.
- Source types recorded: Academic / Company-authored / Company page / Press (also "company blog", "company help page (US)", "refereed paper"). A company's own study is usable but script must say who wrote it (aloud and on screen). Pair company data (what happened) with independent work (why).
- Trace popular stories to origin (railway gauge/Roman chariot example; Snopes).
- **Excluded list** with reasons, including safety omissions (e.g. supermarket anti-theft gate Reel left out how to defeat them). Master excluded: battery-level pricing story, "2.1× vs 2.0×" anecdote, Chen & Sheldon figures, unverified elasticities, emergency-cap formula, "Times Square 50% saving", today's app shown as a multiplier.
- Master research output: 8 research questions → candidate claims (researcher helper) → CP1 human checks every quote at source → 16 approved claims F01–F16 (5 carry most of the script).
- Researcher role must: a claim or "not found" per question; quote wording for every number; mark company-authored work; `verification: "secondary"` where only a report was seen. Pass: every claim has quote, source type, access date, confidence; every exclusion has a reason. (p.215–216)

Example claim rows (p.199) — format: `id | claim as approved | source type · confidence | caveat the script must honour`:
- F01 | Surge failed citywide NY for 26 min, 1:24–1:50am, 1 Jan 2015 | company-authored · medium | Not peer-reviewed; figure caption says 20 min, use 26 from text
- F02 | ~25% of requests completed during outage | company blog · medium | from blog not paper's chart
- F04/F05 | concert: app opens 4× normal; driver supply up to 2× | company-authored · medium | one event; not controlled vs F01
- F08 | Surge applies "when there are more riders in a given area than available drivers"; "hyperlocal level in real time" | company help page (US) · high | Uber US, checked 2 Nov 2026
- F11 | Too-low prices cause a "wild goose chase" | refereed paper · high (mechanism) | a model, not a measurement; no numbers
- F14: since June 2016 most US riders see one upfront price → no rider-facing multiplier in video except labelled historical 2015 data. Research question 6 ("what do riders see today?") existed specifically to block the "2.1×" error.

## 5.4 Stories / ABT (p.191–193)
- Mar et al. 2021 meta-analysis: narrative > expository by g≈0.55 overall (memory 0.72, comprehension 0.48); texts not videos; I²=98%, publication bias. Authors warn against forcing everything into story.
- Causal links drive recall (Trabasso & van den Broek 1985, children).
- **ABT check (And, But, Therefore; Randy Olson)** catches list-like drafts. List: "Surge is automatic. And it changes by area. And…" vs story: "Surge broke and most requests failed. But surge is automatic and does two jobs. Therefore without it, cars chase distant pickups and the queue decides."

## 5.5 Six structures (p.193–194) — choose by what the viewer brings (wrong belief / question / nothing). Proportions illustrative.
| Structure | Proportions | Suits viewers who… | Watch out for | Example |
|---|---|---|---|---|
| Mystery → Explanation → Payoff | 20/60/20 | have seen effect, never cause | mystery must be real, not manufactured | ears popping on a plane |
| Misconception → Correction → Demonstration | 15/25/60 | hold a specific wrong belief | repeating myth reinforces it — name once | banks lend out deposits |
| Question → Investigation → Mechanism | 15/45/40 | already ask the question | drags: cap at two candidate answers (✕ try A, ✕ try B) | why cost more when I need it |
| Unexpected fact → Cause → Implication (THE MASTER) | 20/55/25 | hold no belief; a fact creates one | fact must be accurate as worded; it becomes the promise | surge broke 26 min |
| Before → Mechanism → After | 20/60/20 | see a change, not the process | weak stakes unless "after" matters | how iron rusts |
| Comparison → Insight → Conclusion | 35/40/25 | confuse two similar things | needs a shared axis | surge vs fixed toll |
All spend most time in the middle and end by paying off the opening promise. Master = Unexpected fact → Cause → Implication with one myth-correcting beat inside the cause.

## 5.6 Write for the ear (p.194–196)
- Natural narration ≈ **150–165 wpm**. Rule: too long → cut words, never speed up voice.
- **Word budget W = r × t ÷ 60**. Master: speech 00:00.2–00:48.9 → t=48.7 s, r=160 → W≈130; final 131. 49 s holds a hook, 6–7 short sentences and a sign-off; no room for "Have you ever wondered…" or a second example.
- Segment rate wpm = W ÷ t × 60; content segments 157–165 wpm; turns (S03, sign-off S10) deliberately slower (~136). Overall 131/49.2 s ≈ 160 wpm.
- At ≤165 wpm, word-for-word captions stay under BBC subtitle top speed 160–180 wpm.
- **Eight ear rules** (stored in studio as `ear-rules.md`, read by scriptwriter skill):
  1. One idea per sentence (needs a list → two sentences).
  2. Subject first ("Prices rise automatically…" before the detail).
  3. **12 words soft, 20 hard** limit per sentence ("Twenty-six" counts as one word).
  4. Causal joins: so · but · because · without. No but/so? probably a list.
  5. Numbers as people say them: say "one in four", not "25 percent". Captions may use digits ("1 in 4") for muted viewers while voice says "one in four".
  6. No orphan pronouns ("it" must point to the sentence just before).
  7. Concrete, then the label ("Long, empty trips…" then "a wild goose chase").
  8. Read it aloud at speed — if you stumble, the voice engine will too.
- Eye vs ear: "Surge pricing, which is applied by neighbourhood whenever demand exceeds supply, results in approximately 25 percent higher completion…" → "Prices rise automatically, area by area, when requests outrun nearby cars."

## 5.7 Promise check (p.196)
- Write the hook's implied question in one line, then point to (quote) the script line that answers it. Can't point → no hook.
- Master: Hook H1 "New Year's Eve, New York: surge pricing broke for twenty-six minutes. Only one in four ride requests got a car." → implied Q "Why would a price decide whether you get a car at all?" → payoff S09 "So when the price can't rise, the shortage doesn't vanish. It becomes a queue."
- Studio: `promiseCheck` field on each hook (hooks.json) and `payoff` field in script.json; scriptwriter writes it, reviewer checks, you approve at CP2. Rule text: "Before a hook is selected, write its implied question and quote the script line that answers it. No answer line, no hook." (Built ch.9)

## 5.8 Decisions at a glance (p.197)
| Decision | If… | Then… |
|---|---|---|
| Topic go/no-go | fails verifiable core or one-line payoff | park it |
| Source handling | best data company-authored | use, name affiliation on screen + aloud, pair with independent evidence for mechanism |
| Structure | named wrong belief | Misconception→Correction→Demo, myth named once |
| | no belief, startling fact | Unexpected fact→Cause→Implication |
| | confuses two things | Comparison→Insight→Conclusion on shared axis |
| Word budget | window t at r | draft to W=r×t÷60; cut, don't speed up |
| Fairness | touches harm, money, blame | name strongest objection in one line; **no sound effect on that beat** |
| Numbers | exact in source | say as people say it; caption in digits; cite claim id |
| | approximate/contested | leave out, or say "about" and show range |
| Payoff | reuses no image from setup | add a visual callback, or rewrite |
| Stop revising | no blocking reviewer findings + promise check passes | take to CP2 |

## 5.9 The master explainer in 18 steps (p.197–209), 4 phases, checkpoints after Step 3 (facts) and after Step 18 (words CP2, storyboard CP3)
**Phase 1 Decide & research (1–4)**
1. Topic rationale — score five tests (surge: all pass; verifiable core "pass with caveats", company-authored datasets).
2. Research questions — written before searching (master's 8: what Uber says triggers surge & area; person or automatic; evidence on demand & supply; what happens when surge absent; mechanism by which low prices worsen shortage; what riders see today — multiplier or price; emergency limits & since when; which common beliefs are false).
3. Fact-check — research skill delegates to researcher subagent; human checks each quote at source = CP1. 16 claims F01–F16.
4. Viewer misconception — "Surge is the app switching on a higher price to squeeze you." Two errors (someone switches it on; only extracts money). Myth replaced once (S04); S08 concedes "can still feel unfair". Beginner: CP1 "is the most important ten minutes of the whole video".
**Phase 2 Write (5–8)**
5. Three hooks — 3 verbal (H1–H3) + 3 visual (V1–V3) from ch.1; chose H1+V1 (testable bet); runner-up H3+V1 saved for A/B test (ch.10). Fact-opening hook → source line on screen from frame 0.
6. Narrative structure — chosen Unexpected fact (natural experiment, evidence before argument; lets payoff call back). ABT beat map: And S01–S02; But S03–S06; Therefore S07–S09.
7. Narration in four drafts: D1 (before research, 75 words, fluent and wrong in 5 places: multiplier as today's app; myth as fact; battery myth; "paid double" out of date; "wait ten minutes" unsourced, no mechanism). D2 (~170 words, accurate but kept everything, >1 min, no single narrative question). D3 (cut to budget: each sentence tested "does the payoff need this?"; ended "So surge is good for everyone" → rejected by reviewer). D4 final 131 words:
   > New Year's Eve, New York: surge pricing broke for twenty-six minutes. Only one in four ride requests got a car. So what does surge do? It isn't switched on by hand. Prices rise automatically, area by area, when requests outrun nearby cars. Higher prices do two jobs: they nudge anyone who can wait to wait, and pull in drivers from across town. After one concert, a study co-written by Uber's economists found app opens quadrupled, and drivers peaked at double. Without surge, cars get sent on long, empty trips to distant pickups: a wild goose chase. It can still feel unfair, so since twenty fourteen Uber has limited it in US emergencies. So when the price can't rise, the shortage doesn't vanish. It becomes a queue. Fulcrum. How things actually work.
   Note "twenty fourteen", "twenty-six", "one in four" spelled as spoken.
8. Timing & word counts — one segment = one idea. Table (seg · time · words · wpm · decision):
   S01 0.0–4.2 · 11 · 157 (place+time anchor before number) | S02 4.2–7.6 · 9 · 159 (number as said; ends on stakes word) | S03 7.6–9.8 · 5 · 136 (five-word turn, slower) | S04 9.8–16.0 · 17 · 165 (correction first, 6 words, then trigger) | S05 16.0–23.4 · 20 · 162 ("two jobs" announces structure; parallel halves) | S06 23.4–30.0 · 18 · 164 (who wrote study stated before result) | S07 30.0–35.9 · 16 · 163 (concrete picture before term) | S08 35.9–41.8 · 16 · 163 (objection named, answered with dated fact) | S09 41.8–47.0 · 14 · 162 (payoff in two short sentences; last word is the image) | S10 47.0–49.2 · 5 · 136 (sign-off). Planned times are estimates; audio director re-times from real voice (ch.6).
**Phase 3 Direct (9–15)**
9. Visual treatment — ONE paragraph governs every picture decision (e.g. "A single top-down street grid is the video's world. Amber dots are ride requests; teal squares are cars; red appears only for price and problems. The camera never moves on the map… Evidence scenes leave the map for a dimmed night-street photograph with bar charts and a muted source line; mechanisms return to the map. No logos, app screens, people or venues. The payoff reuses the opening map."). Fixed colour roles; representational animation (motion shows the change being explained).
10. Opening frame — frame 0 = visual hook V1 (grid already filling with request dots; no black frame, logo or title card). Hook text on screen from frame 0 + small muted source line ("NYC, 1 Jan 2015, 1:24–1:50 am · Hall, Kendrick & Nosko 2015 (Uber-authored, not peer-reviewed)"). First spoken words describe what's already on screen (temporal contiguity).
11. Scene-by-scene storyboard — 30 fps; a shot holds one visual change; 15-frame brand transition ("signal wipe") starts at each scene boundary; camera locked on map. Scenes s01–s09; shots split a/b/c per visual change. Shot list (shot · words · time · picture · on-screen text): s01-a S01 0–4.2 grid, request dots pop around one block, three cars, "Surge pricing broke for 26 minutes"+source · s01-b S02 4.2–7.6 links draw to 1 in 4 dots, unmatched pulse then grey, adds "1 in 4 requests got a car" · s02 S03 7.6–9.8 dark bg, words spring in, "So what does surge do?" ("do?" highlighted) · s03-a 9.8–12.9 3×3 grid, one cell fills "Requests outrun nearby cars" · s03-b 12.9–16.0 price tag "Price ↑" pops in that cell, adds "→ price rises here"+source · s04-a/b/c 16.0–19.5/–21.4/–23.4 split panels; a third of dots fade "Some riders wait or walk"; cars glide in "Drivers head in" · s05 23.4–30.0 dimmed night-street photo, two bars grow from 1× baseline, "One concert night, 2015", "App opens 4×", "Drivers up to 2×"+source · s06 30.0–35.9 map, one car traces long route while dots pile up, "No surge: the wild goose chase", "Long empty trip" on "wild" · s07 35.9–41.8 rainy street slow push-in, leader-line label "Limited in US emergencies since 2014"+source · s08 41.8–47.0 s01 map returns as two panels, greyed dots form queue "Price can't rise → the queue decides" · s09 47.0–49.2 logo mark, bar settles level, wordmark+tagline.
   Frame numbers at 30fps: s01-a 0–126, s01-b 126–228, s02 228–294, s03-a 294–387, s03-b 387–480, s04-a 480–585, s04-b 585–642, s04-c 642–702, s05 702–900, s06 900–1077, s07 1077–1254, s08 1254–1410, s09 1410–1476. Request dots 4-frame stagger; arriving cars 8-frame stagger.
12. Text overlays rules: one idea per shot, **≤60 characters** (longest 46); not transcripts (carry the phrase to remember; word-for-word repeat = redundancy problem); every on-screen number cites a claim id ("26","1 in 4","4×","2×","2014" → F01,F02,F04,F05,F13); historical numbers say so ("One concert night, 2015"); source lines travel with the data (s01,s03,s05,s06,s07).
13. Camera & motion direction — motion as verbs tied to words, only brand-defined motion settings: **Pop** (demand event appearing), **Draw** (line traced), **Grey** (failure: lose colour but stay, become s08 queue), **Glide** (supply responding, staggered), **Grow** (bars on "quadrupled"/"double"), **Push-in** (s07 only, the one camera move, on sensitive beat), **Settle** (end card bar goes level).
14. Narration direction — persona fixed in `brand/brand.md`: calm, neutral British English, 155–165 wpm, one continuous take. Per-segment notes: S01 even, no dramatic pause before "twenty-six"; S02 slight lift, ~0.3 s pause after "car"; S03 conversational, slower; S04 light stress on "isn't","automatically"; S06 no tone change on "co-written by Uber's economists"; S08 lower energy on "It can still feel unfair"; S09 land "queue" as last stressed word. Audio director turns these into voice-engine settings.
15. SFX with timestamps — sound confirms what picture shows, never carries meaning alone (muted viewers). **No music** in master. Cue sheet:
   | Time | Cue | Tied to |
   |---|---|---|
   | 00:00.2–00:01.4 | tick ×6 | first six request dots |
   | ≈00:04.6 | thud | "one" (in "one in four") |
   | ≈00:12.9 | tick | "automatically" (price tag lands) |
   | ≈27.0, ≈29.4 | tick ×2 | each bar landing |
   | ≈35.3 | tick | "chase" |
   | 35.9–41.8 | none | s07 sensitive beat (emergencies) |
   | ≈46.5 | thud | "queue" |
   | 47.0 | sting | end card, bar settles |
   | 7.47, 9.67, 15.87, 23.27, 29.87, 35.77, 41.67, 46.87 | whoosh | each signal wipe, **4 frames before** the boundary |
   **Limit: max 4 cues per second.** The ×6 ticks in 1.2 s deliberately violate it (5 in one second) — caught and respaced in ch.6 Step 7. "Plans get checked, not trusted."
**Phase 4 Land & check (16–18)**
16. Payoff — names what the hook's failure was; 14 words, no new term; picture (s08) rearranges opening map's greyed dots into a queue (visual callback ~40 s later). Test: say it as a spoken reply to the hook.
17. QC review — script-reviewer subagent reads the files of Draft 3 cold (research.json, hooks.json, script.json), never the writer's reasoning. Findings: blocking/major/minor each with a fix. Fix & resubmit; **after two rounds, anything still blocking comes to you**. Master findings: (1 Blocking) "So surge is good for everyone" unsupported → payoff rewritten; (2 Blocking) "Uber's economists found…" sounds independent → "a study co-written by Uber's economists" + on-screen "Uber-authored, not peer-reviewed"; (3 Blocking) no fairness objection, studio guardrail 6 requires one → S08 added; (4 Major) "Surge isn't a switch" ambiguous → "It isn't switched on by hand"; (5 Minor) term before picture → reordered. Promise check then passed.
18. Revised direction — storyboard changes before CP3: price tag shows no number (old "2.1×" badge from prototype broke guardrail); s05 photo has no venue or people (rights/likeness); s07 lost its SFX, gained push-in. Then CP2 (script) and CP3 (storyboard via stills from first build). **Only then is money spent on a voice.**

## 5.10 Production-ready plan as files (p.210–212) — ILLUSTRATIVE, UNTESTED ("ask Claude to run npm run validate")
script.json excerpt:
```json
{ "slug": "why-surge-pricing", "version": 4, "targetWpm": [150,165], "totalWords": 131, "estDurationS": 49.2,
  "segments": [
    { "id": "S04", "sceneId": "s03", "purpose": "Refute 'switched on by hand'; state the trigger",
      "text": "It isn't switched on by hand. Prices rise automatically, area by area, when requests outrun nearby cars.",
      "captionText": "…same…", "words": 17, "start": 9.8, "end": 16.0, "wpm": 165,
      "claimIds": ["F08","F10"], "emphasis": ["isn't","automatically"] } ],
  "payoff": "So when the price can't rise, the shortage doesn't vanish. It becomes a queue.",
  "postCaption": "Why does a ride cost more exactly when everyone needs one? …" }
```
storyboard.json excerpt:
```json
{ "slug": "why-surge-pricing", "frames": [
  { "sceneId": "s01", "family": "diagram", "window": [0.0, 7.6],
    "onScreenText": "Surge pricing broke for 26 minutes | 1 in 4 requests got a car",
    "visual": "V1 street grid; amber request dots around one block; three teal cars; source line muted, small",
    "motion": "dots springPop, stagger 4 frames from frame 0; at 4.2 s links draw to 1 in 4 dots over motion.base; unmatched dots grey over motion.slow",
    "sfx": ["tick x6 0.2-1.4 s", "thud ~4.6 s on 'one'", "whoosh 7.47 s"],
    "stillsAt": [0, 126, 220] },
  { "sceneId": "s05", "family": "dataOverlay", "window": [23.4, 30.0], "onScreenText": "One concert night, 2015",
    "visual": "dimmed night-street photo, no venue or people; StatBar 'App opens 4x', StatBar 'Drivers up to 2x' from 1x baseline; source '…Uber-authored, not peer-reviewed'",
    "motion": "bars grow over motion.slow on 'quadrupled' and 'double'",
    "sfx": ["tick ~27.0 s","tick ~29.4 s","whoosh 29.87 s"], "stillsAt": [760, 890] } ] }
```
Scene families: diagram, dataOverlay, comparison… Stills checked at CP3: frame 0, the moment "1 in 4" lands, last frame before each wipe.
- Second example (Misconception→Correction→Demo, 20 s): "Banks lend out your savings, right? Not quite. When a bank makes a loan, it adds a new deposit to the borrower's account. That deposit is new money. The Bank of England explained in twenty fourteen that most money today is created this way." (44 words ≈16.5 s). Myth named once as viewer's own question; correction two words; demo one action (two side-by-side ledgers); screen says "Simplified" where 20 s can't cover limits.

## 5.11 Six creative roles, one set of files (p.212–216)
Mechanisms: skill (reusable instruction card), subagent (helper in separate context, reports back), or you. **Roles talk only through files.** Human approves before money is spent.
| Role | Implemented as | Reads | Writes | Must | Pass standard |
|---|---|---|---|---|---|
| Topic Researcher | `research-fact-check` skill delegating to `researcher` subagent | topic, felt question, learning objective | research.json | claim or "not found" per question; quote wording for every number; mark company-authored; verification "secondary" where only a report seen | every claim has quote, source type, access date, confidence; every exclusion has reason |
| Scriptwriter | `scriptwriter` skill (after `hook-writer`) | approved claims, hooks.json, brand.md, ear-rules.md | script.json | word budget first; claimId per factual line; 150–165 wpm; misconception named once; end on promiseCheck line | totals and rates recompute from segments; no uncited factual line |
| Script Quality Reviewer | `script-reviewer` subagent (opus) | research.json, hooks.json, script.json ONLY | qa/explanation-review.json (severity, line, rule or claim, fix) | apply rubric without writer's reasoning | no unresolved blocking findings |
| Creative Director | you, owning brand/brand.md | everything | gate approvals in gates.json; new lines in brand.md | choose topic; approve hook+words (Gate 2), frame 0+storyboard (Gate 3) | decisions recorded with dates |
| Storyboard Architect | `visual-director` skill | script.json, brand.md, tokens.ts, scene-families.md | storyboard.json | scene family per segment group; subject alive at frame 0; motion tied to words; overlays ≤60 chars; no logos/likenesses/replicas; stillsAt includes frame 0 and each landing | windows match segments; every on-screen number traceable; rights check clear |
| Audio Director | `audio-director` skill | script.json, narration notes (Step 14), cue plan | narration/*, re-timed spec.json | announce cost before a paid take (after Gates 2 and 3); one continuous take; SFX keyed to words or visual changes | ch.6 audio checks |
- Why researcher is a subagent: web pages bloat context; only claim rows come back. Why reviewer is a subagent: fresh eyes only if it can't see the writer's reasoning; receives files + short brief.
- **Reviewer rubric (pass/fail)**: misconception named once and corrected; chain of causes unbroken trigger→payoff; promise = payoff; every number traces to an approved claim with caveat honoured; no jargon before its picture; fairness/harm acknowledged where relevant; no sentence over 20 spoken words. After two rounds, blocking findings → human.
- Creative director never automated (CLAUDE.md rule 10: "skills propose; only you approve"). Recurring rejection ("no venue photos", "no SFX on harm") → dated line in brand rulebook. Rule text: "When a gate rejection would apply to future videos, add it to brand.md with the date and the video it came from."
- Claim ids in studio: `segments[].claimIds` (script.json) and `scenes[].claimIds` (spec.json); automatic check `facts.claims` (ch.9). Rule: "Every on-screen number or claim cites a claimId from research.json that Gate 1 approved."
- Reviewer prompt (UNTESTED; test by planting a number with no claim id) — studio version:
  > Read only research.json, hooks.json and script.json in videos/<my-slug>/. Do not ask me why I wrote anything. Review the script against these rules: myth named once and corrected; causes unbroken from trigger to payoff; the payoff answers the hook's implied question; every number cites an approved claim and honours its caveat; no term before its picture; fairness acknowledged where relevant; no sentence over 20 spoken words. List findings only: line, rule, severity (blocking, major, minor) and a suggested fix. Do not rewrite.
  Failure handling: if it rewrites, repeat "findings only"; if it praises everything, ask it to quote the line that answers the hook's implied question — if it can't, that's the first finding. Rerun in a new chat/session after fixes.
- Gates: CP1–3 = Gates 1–3, approvals recorded in `gates.json`.

## 5.12 Templates (p.217–219)
Script template:
```
SCRIPT: ________  Version: __  Date: ______
PROMISE
 Topic as a felt question: ____
 One-line payoff (under 20 words): ____
 Structure: ____ -> ____ -> ____
 What the viewer brings (circle): belief / question / nothing
 Myth, named once (or "none"): ____
BUDGET
 Speaking time t = __ s   Rate r = __ wpm   Word budget W = r x t / 60 = __ words
HOOK
 Spoken hook: ____  Implied question: ____  Answer line (copy it from the script): ____
SEGMENTS (one idea each; 20 spoken words at most)
 S01  time __ to __  words __  wpm __  claim ids __
      text: ____   stress these words: ____
 (one block per segment)
TOTALS  words __  time __ s  overall wpm __
EAR CHECK [ ] subject first [ ] so/but/because present [ ] numbers said as people say them
          [ ] no orphan "it" [ ] concrete before the label [ ] read aloud at speed with a timer
FAIRNESS  Strongest objection, in one line: ____
```
Storyboard template (one panel per shot; shot = one visual change; keep text in dashed safe area):
```
SHOT s__   Time __ to __
Scene type: map / data / comparison / title / other: __
Picture (one change): __
Words (segment and first word): __
On-screen text (60 characters at most): __
  Numbers on screen and their claim ids: __
  Source line on screen? yes / no
Motion verb (pop / draw / grey / glide / grow / push-in / settle), and on which word: __
Sound cue and time, or "none" (say why): __
Stills to check (which moments): __
Rights check: no logos, faces or app copies [ ]
```
In storyboard.json: scene type = scene family; times also as frame numbers at 30 fps; stills as `stillsAt` frame numbers.

## 5.13 When it goes wrong (p.219–220)
| Symptom | Cause | Fix |
|---|---|---|
| Confident line wrong after render | drafted before research / claim approved unread | research questions first; quotes at source at CP1; automatic claim check |
| Accurate but feels like a list | no narrative question; "and" joins | ABT; one main question; causal connectives |
| Narration sounds rushed | over budget fixed by speeding voice | recompute W; cut sentences |
| "That's not what you promised" comments | payoff misses implied question | promise check; reviewer rule |
| Company study presented as independent | source type not recorded | mark company-authored; state affiliation aloud + source line |
| Misconception becomes takeaway | myth shown more than correction | name once; screen time on mechanism |
| Visuals contradict words (old multiplier badge) | storyboard reused old asset | check storyboard vs script + guardrails at CP3 |
| Every video sounds slightly different | direction lives in chat history | direction notes in script.json + brand.md; one narrator persona |

## 5.14 Checklist (p.220)
Five tests pass incl. payoff <20 words · research questions before searching, each claim or "not found" · every claim has quote, source type, access date, confidence; company-authored labelled · excluded list with reasons incl. safety · structure chosen by what viewer brings · word budget before drafting; content segments 150–165 wpm · every factual line cites claim id; every on-screen number traceable · misconception named once; fairness/harm acknowledged · promise check passes with quoted answer line · every shot has time, picture, words, text, sound; stills listed · fresh-eyes reviewer: no unresolved blocking findings before CP2.

## 5.15 Exercise (p.221–222): 16 steps topic→plan (3–4 h). "Good when": every factual line cites a claim with a quote; segments 150–165 wpm and totals add up; payoff answers hook; frame 0 shows subject; no logos, likenesses, or unlabelled illustrative data. Typical mistakes: drafting before research; company study as independent; speeding voice to fit; pictures narration never mentions.


---------------------------------------------------------------------
# CHAPTER 6 — The Complete AI Explainer Production Workflow (pp. 223–261)

## Core argument
- A finished script is ~20 decisions away from a video. 25 stages in 5 phases, 4 checkpoints (Gates); each stage writes a named file (data contract) so any stage can be redone alone. (p.224, 227)
- Automate the mechanical (scripts), human-check the judgements. Spend late. Audio quality = credibility. Meaning survives sound-off. Rights travel with assets. (p.225–226)
- **Stage 14 (voice) is the hinge**: before it every duration is an estimate; after it, scene windows, captions and SFX move to real word times in words.json. (p.231)
- Fix the source, never the output: revisions return to the stage that caused the problem. (p.231)
- AI usage runs out because of *carried context*, not typing; work stage by stage from files, /clear between stages, scripts for checks. (p.253–255)
- Everything in this chapter's provider steps is UNTESTED except two SFX recipes, the loudness measure command, and the two-pass loudnorm (TESTED). (p.234, 246, 249)

## 6.2 Vocabulary (p.224–225)
Pipeline stage (defined inputs → defined output) · Artefact (file a stage writes) · **Data contract** (agreed file name, fields, types; lets you re-run one stage) · Asset (media your code doesn't generate) · TTS · **Forced alignment** (known script + audio → start/end time per word; word-highlighted captions depend on it) · **ASR read-back** (transcribe generated voice, compare with script; catches mispronunciation & skipped words) · Integrated loudness (LUFS, EBU R128; ffmpeg loudnorm/ebur128) · True peak (dBTP; keep ≤ −1, aim −1.5 because final AAC compression pushes it up) · Ducking (sidechain compressor) · **Asset licence ledger** (`assets/licences.json`: source, licence, author, date obtained, attribution duty) · Draft render vs final render · Checkpoint = saved, versioned state of all files at an approval point.

**Four checkpoints (Gates)**: G1 you check facts (after stage 3) · G2 approve final words (after 7) · G3 approve the look using still frames (around 10–11) · G4 watch finished video on a phone (at 21). Nothing moves past a checkpoint until you say yes.

## 6.3 Six workflow principles (p.225–226)
1. **Every stage writes a file** — "If it only exists in the chat, you cannot redo it." File in/file out, contracts = schemas in `src/spec/`; schema check rejects malformed spec.json before render (tested in prototype).
2. **Automate the mechanical, check the judgements** — deterministic stages (loudness, JSON validation, extracting stills, burning captions) are scripts, never improvised by a model. Judgements (claim true as worded? frame 0 clear? payoff answers hook?) AI drafts/pre-checks, human approves. "Automate where errors are cheap to detect; put a human where an error would be published as fact."
3. **Spend late** — settle words before voice, stills before full renders. Veo 3.1 1080p: $0.08 Lite / $0.12 Fast / $0.40 Standard per second (Oct 2026, relayed). Gate 2 blocks any paid voice or render; Gate 3 passed on rendered stills.
4. **Audio quality is part of credibility** — Newman & Schwarz 2018: echo → research & researcher rated ~0.6 lower on 5-pt scale; "bad phone line" radio → ~0.2 lower. (MTurk, deliberate listening.)
5. **Meaning must survive with sound off** — SFX reinforce, never carry meaning alone; every video gets captions generated from the aligned voice.
6. **Rights travel with assets** — record licence when the asset enters the project, not at upload. Editorial photo can't appear in sponsored video; personal music licence doesn't cover client film.

## 6.4 The 25 stages (Fig 6.1, p.227–232). Card fields: Goal · In→out · Tools · You decide · Goes wrong · Feeds. Labels: SCRIPT (automate) / AI drafts, you approve / YOU.
**Phase A · Find & verify**
1. Topic discovery (AI/approve) — how/why question with mechanism + misconception. learning log → topic brief. Tools: notes, `analytics-interpreter`. Decide: answerable honestly in 49 s? Wrong: trendy topic, no mechanism. Feeds 2.
2. Research (AI/approve) — claims with quotes & dates. brief → `research.draft.json`. Tools: `researcher` subagent. Decide: which sources are primary? Wrong: summaries of summaries. Feeds 3.
3. Source validation (AI/approve) — confirm each claim at source; confidence; excluded list. draft → `research.json`. Tools: `research-fact-check`. **Gate 1**. Wrong: "secondary only" claim printed as fact. Feeds 4, 6.
   - Why 1–3 matter most: false claim at stage 3 costs a deleted row; at stage 24 a correction, re-render, trust. Nothing downstream may cite an unapproved claim; every on-screen number in spec.json carries a `claimId`; QA check `facts.claims` fails on any unapproved id.
**Phase B · Write**
4. Hook ideation (AI/approve) — ≥3 verbal + ≥3 visual hooks. research.json → `hooks.json`. Tools: `hook-writer`. Decide: does each promise have a payoff? Wrong: unapproved numbers. Feeds 5.
5. Hook selection (YOU) — one combination plus a rival. hooks.json → selected. Tools: hook matrix (ch.1). Wrong: no stated hypothesis. Feeds 6.
6. Scriptwriting (AI/approve) — segmented spoken script with wpm. → `script.json`. Tools: `scriptwriter`. Decide: final words. Wrong: writing for the eye. Feeds 7.
7. Explanation review (AI/approve) — misconception named, causal chain clear, promise = payoff. → `explanation-review.json`. Tools: `script-reviewer`. **Gate 2**. Wrong: reviewer shares writer's reasoning. Feeds 8.
**Phase C · Design**
8. Visual direction (AI/approve) — scene family + frame-0 plan. script.json → notes. Tools: `visual-director`. Decide: is frame 0 alive? Wrong: decorative imagery. Feeds 9, 10.
9. Brand consistency (SCRIPT) — check tokens & rules. notes → notes. Tools: `tokens.ts`, `brand.md`. Decide: accept deviations. Wrong: hard-coded colours. Feeds 10.
10. Storyboarding (AI/approve) — picture, words, motion, sound per scene. → `storyboard.json`. Tools: `visual-director`. Decide: no logos/likenesses. Wrong: ignores script's timing. Feeds 11.
11. Scene specification (SCRIPT) — renderable data. → `spec.json`. Tools: `scene-builder`, schema check (zod). **Gate 3** on rendered stills. Wrong: valid schema, broken fact (prototype's "2.1×"). Feeds 12, 13.
12. Assets (AI/approve) — photos, images, fonts + licences. → `assets/`, `licences.json`. Tools: stock, own photos, models. Decide: does licence fit use? Wrong: no ledger row. Feeds 13, 19.
   - Where G3 sits: after storyboard, on rendered stills from the spec, not a full video ("A still costs seconds; a full render minutes, and you'd only be checking one frame anyway").
**Phase D · Produce (13–20 run together in code: one spec.json, one composition; listed separately because each fails separately)**
13. Animation (AI/approve) — build/reuse scenes. spec.json → scene code. Remotion components. Decide: does the motion explain? Wrong: duplicated scene family. Feeds 19.
14. Voiceover (SCRIPT) — whole script voiced in one pass. text, lexicon → `narration.wav`, `tts.json`. TTS adapter. Decide: accept take. Wrong: generated before G2; re-takes joined mid-sentence. Feeds 17, 18. **THE HINGE.**
15. Sound effects (AI/approve) — sparse cues on visual events. cues → `sfx[]`. ffmpeg-made SFX. Decide: density & taste. Wrong: SFX carrying meaning alone. Feeds 17.
16. Music & licensing (YOU) — a bed or none; license it. → file + ledger row. Decide: needed at all? which tier? Wrong: personal licence on client work. Feeds 17.
17. Audio sync (SCRIPT) — align words; re-time scenes. → `words.json`, re-timed spec.json. Tools: alignment, read-back. Decide: resolve mismatches. Wrong: durations estimated from script. Feeds 18, 19.
18. Captions (SCRIPT) — caption lines from aligned words. → `narrationTimeline`. Captions component. Decide: line breaks on meaning. Wrong: even-split drift. Feeds 19.
19. Assembly (SCRIPT) — one timeline. spec.json, assets → composition (`Explainer`). Wrong: asset missing from public/. Feeds 20.
20. Rendering (SCRIPT) — draft & final. → `draft.mp4`, `final.mp4`. Remotion CLI. Decide: draft vs final settings. Wrong: a full render just to check one frame. Feeds 21.
**Phase E · Ship & learn**
21. QA (SCRIPT + AI) — format, timing, loudness, facts, rights. → `qa-report.json`, contact sheet. Tools: `qa.ts`, ffprobe, `qa-reviewer`. **Gate 4**: watch on a phone. Wrong: a check marked not-run. Feeds 22, 23.
22. Revisions (AI/approve) — fix at the owning stage. report → upstream file. Decide: which stage owns the problem? Wrong: patching the render. Feeds back upstream.
23. Export (SCRIPT) — platform files and covers. final.mp4 → copies. ffmpeg, `publishing-prep`. Decide: cover frame. Wrong: re-encoding twice. Feeds 24.
24. Publication (YOU) — caption, hashtags, disclosures. → live post. Platform apps. Decide: post text; AI disclosure. Wrong: auto-posting skips disclosure. Feeds 25. **Publication stays manual**; ch.9 enforces with a hook that blocks upload commands.
25. Analytics review (AI/approve) — snapshots at fixed ages. → `analytics/snapshots/`, learning log. `analytics-interpreter` (ch.10). Decide: what changes next? Wrong: reading one video as proof. Feeds 1 (learning log → next topic).
- Rule: "Fix the source, never the output." Caption error fixed in script.json; mispronunciation → lexicon + new take. A patched render is undone by next re-render.
- Stage boundaries are a design choice, not an industry standard.

## 6.5 Toolkit (p.232–238; prices checked Nov 2026, USD ex VAT; "re-check before you subscribe")
**Controller**: Claude Code (Pro $20/mo, Max $100, Ultra $200; not Free). Doesn't render or synthesise — writes/runs code that calls tools. OpenAI Codex reads AGENTS.md and SKILL.md from `.agents/skills`.
**Workhorse**: ffmpeg — measures/normalises loudness, ducks music, extracts stills, generates SFX, re-wraps exports. LGPL 2.1+ default, GPL 2+ with libx264; running it on your files doesn't affect your videos' licence.
**Animation**: Remotion (React→MP4; free for individuals & teams up to 3; 4+ incl. contractors need company licence; book's choice — deterministic from checked JSON, first-party transitions/captions/audio) · Motion Canvas (MIT, last commit Jul 2026) · Revideo (MCanvas fork, headless, MIT) · Manim Community (Python, maths, MIT, active) · GSAP (free commercial since 2025 except competing no-code builders) · lottie-web (MIT, no commits since Nov 2024).
**TTS providers**:
| Option | Price | Licence/notes |
|---|---|---|
| ElevenLabs Free/Starter/Creator | $0 (10k credits)/$6 (30k)/$22 (121k) per month | Free = no commercial licence; Starter adds it; Creator adds professional voice cloning |
| Google Chirp 3 HD / WaveNet | $30 / $4 per 1M chars; 1M / 4M free per month | pay as you go |
| Amazon Polly Neural / Generative | $16 / $30 per 1M chars | free tiers 12 months |
| OpenAI gpt-4o-mini-tts | ≈$0.015/min | secondary source |
| Cartesia | Pro $5/mo (100k credits); overage $65/1M on Pro | 1 credit/char |
| Kokoro (open weights) | $0 | Apache 2.0 — cleanest open choice for monetised; usual setup installs espeak-ng (GPL; matters only if redistributing software) |
| Piper / piper1-gpl | $0 | MIT but archived / GPL v3 successor |
| Coqui XTTS-v2 | $0 | non-commercial (CPML); Coqui shut Jan 2024; dormant since Feb 2024 — no one to sell commercial licence |
- PlayHT gone (Meta acquired team Jul 2025, shut 31 Dec 2025). Sora discontinued (app 26 Apr 2026, API 24 Sep 2026) — do not build on it.
- **What was tested**: no voice provider was run. ElevenLabs unreachable from test machine. Only voice generated: espeak-ng (free, robotic) as a test voice for timing/loudness — not for publishing. UNTESTED: every provider step. Check: make one short test take, listen on a phone before voicing a whole script.
- **Cost per narration (Fig 6.2)**, master = 746 chars, 131 words, ~0.82 min: ElevenLabs Creator $0.136/take ($0.41 for three; 746×$22÷121,000); Chirp 3 HD $0.022 ($0.067; 746×$30÷1M; $0 within free 1M/mo); gpt-4o-mini-tts $0.012 ($0.037); Kokoro $0. Lesson: voice cost is small; **number of takes matters more than unit price**.
- **Choose provider in order: 1 commercial licence? (free tiers & NC fail) → 2 word timestamps? (if not, add forced alignment) → 3 listening test (your script, phone speaker + earbuds).** Then put provider behind an **adapter** (`scripts/tts/`; switching = one config line; `.env` `TTS_PROVIDER`).
**Alignment/transcription/captions** — three routes: (1) provider timestamps (still run a read-back); (2) forced alignment — WhisperX (BSD-2, maintained, local) or ElevenLabs forced-alignment API (billed at STT rate); (3) transcription with word timestamps — `@remotion/install-whisper-cpp` runs whisper.cpp locally with token-level timestamps from a **16-bit 16 kHz WAV**; OpenAI whisper-1 $0.006/min but deprecated — don't hard-code. For 49 s all under a cent → choose on reliability and offline use. Fulcrum **burns captions in** (brand typography). Watch out: CapCut's June 2025 terms (broad sublicensable licence reported) — keep client material out.
**Images & generated video**: Midjourney $10/$30/$60/$120 mo (stealth needs Pro; >$1M revenue companies need Pro/Mega) · Gemini image Nano Banana 2 / Pro ≈$0.045–0.151 / $0.134–0.24 per image · Adobe Firefly (price not checked; trained on licensed/public-domain; IP indemnity only if you buy entitlement) · FLUX.1 [dev] (weights non-commercial; outputs usable commercially) · Stability AI (free under $1M revenue, Community Licence) · Veo 3.1 Lite/Fast/Standard 1080p $0.08/$0.12/$0.40 per s · Runway Standard/Pro/Max $15/$35/$95 mo ($12/$28/$76 annual; Gen-4.5 ≈$0.29/s on Standard, ≈$0.12/s on Max) · Sora discontinued.
- USE IT: a mechanism explainer rarely needs generated video; draw diagrams in code. Generated imagery only as atmosphere (dimmed street behind data overlay), never depicting a real event/company that could pass for documentation.
**Stock/PD**: Pexels (no selling unaltered copies; no implied endorsement by people/brands), Unsplash (no compiling into competing service), Pixabay (no standalone redistribution; no commercial use of recognisable brands) — commercial use in edited video without attribution OK. Editorial-use images have no model/property releases → not for "commercial, promotional, advertorial, or endorsement purposes" (sponsorship turns it into breach). US federal works no copyright; NASA imagery generally free with credit but not logos; Wikimedia: prefer CC0/CC BY over share-alike.
**Music & SFX**: Epidemic Sound Creator/Pro ≈$9.99/$16.99 mo annual ($17.99/$39.99 monthly) — Creator own channels one per platform, no client/ads; Pro client work & ads, up to 3 channels/platform · Artlist Social/Pro ≈$9.99/$24.92 annual — one channel per platform / client work · TikTok Commercial Music Library free (business accounts see only "Commercial Sounds") · Freesound free: CC0, CC BY 4.0 (credit), CC BY-NC 4.0 (no monetised use) · Self-generated with ffmpeg: you own it. Platform libraries (TikTok, Meta Sound Collection) are not clearance to re-upload elsewhere. YouTube: Short >1 min with active Content ID claim is blocked worldwide until resolved. **Fulcrum default: no music; SFX generated by `scripts/make-assets.sh`.**
**Editors/automation/storage**: DaVinci Resolve free / Studio $295 one-off · Premiere Pro $22.99/mo annual · Final Cut Pro $299.99 or Apple Creator Studio $12.99/mo · Audacity free GPL3 · n8n self-hosted free for internal/personal (not as a service) · Zapier/Make from ≈$20/$9 mo · Backblaze B2 $6.95/TB/mo, free egress up to 3× stored · Cloudflare R2 $0.015/GB/mo, no egress, 10 GB-month free.

## 6.6 Decisions at a glance (p.238)
| If… | Then… | Because |
|---|---|---|
| monetised channel | only plans/assets whose terms say "commercial" | free tiers exclude (ElevenLabs Free, CC BY-NC) |
| topic is a mechanism | draw in code; skip generated video | every element carries meaning |
| need real-world photo | self-shoot or stock with no people/brands; log it | editorial-only breaks on sponsorship |
| TTS returns no timestamps | add forced alignment | captions & re-timing need real word times |
| cross-post to 3 platforms | no music, or licence naming all three | libraries platform-bound; Content ID blocks long Shorts |
| team reaches 4 (contractors count) | budget Remotion company licence | free covers ≤3 |
| provider changes price/closes | swap adapter config | vendor churn normal (PlayHT, Sora) |
| unsure whether to automate | automate only if a script can detect the failure | undetectable errors need a checkpoint |

## 6.7 Worked audio example, step by step (stages 14–18 + audio half of 21) (p.238–252). Values illustrative (master voice never generated).
Flow (Fig 6.3): script.json (spoken text) + lexicon.json → [G2: no paid voice before Gate 2] → TTS adapter (whole script) → narration.wav + tts.json → ASR read-back → readback.json (mismatches only) → LISTEN · FIX · RE-TAKE FULL SENTENCES → forced alignment → words.json → re-time spec.json (voice sets the clock) + brand/audio SFX from make-assets.sh → render voice+SFX(+ducked bed) → measure+normalise (−14 LUFS, ≤−1 dBTP) → qa-report.json → you listen on phone + earbuds.
Beginner five habits: spell numbers out for the voice; list tricky words before generating; voice whole script in one go, redo whole sentences; let real word times set timing; measure loudness before upload.

**Step 1 — Lock the spoken text.** TTS reads exactly what it's given. Each segment has `text` (voice: "…broke for twenty-six minutes.") and `captionText` (screen: "Surge pricing broke for 26 minutes"). "The voice gets words; the screen gets digits." Master: 10 text fields, 131 words, 746 chars. Check pace before paying: wpm = W÷t×60 (S04: 17÷6.2×60 = 164.5). A segment >165 wpm on paper will rush/overrun → cut words before generation.
**Step 2 — Pronunciation lexicon.** Most TTS errors: names, abbreviations, numbers, units, heteronyms ("lead"). Master avoids most (no spoken abbreviations, numbers spelled out, authors named on screen only). Provider-neutral list; studio translates per provider (phoneme markup, dictionaries, respelling). `narration/lexicon.json` (ILLUSTRATIVE; check: test take, readback.json zero mismatches on these words):
```json
{ "Uber": { "say": "OO-ber", "note": "brand name; check the provider does not read 'you-ber'" },
  "twenty fourteen": { "say": "twenty fourteen", "note": "keep as two words; never 'two thousand fourteen'" },
  "Fulcrum": { "say": "FULL-krum" },
  "quadrupled": { "say": "kwod-ROO-pld", "note": "stress on second syllable" } }
```
**Step 3 — Voice the script and record cost.** Trade-off: whole script = consistent tone/pacing; per scene = cheaper re-takes. Default: **whole script, then re-take full sentences only** so joins fall at natural pauses. audio-director announces expected cost first, writes `tts.json` after (UNTESTED; check with `npm run validate`):
```json
{ "provider": "<configured in .env as TTS_PROVIDER>", "voice": "fulcrum-narrator-en-GB",
  "settings": { "speed": 1.0, "style": "calm, specific, warm" },
  "characters": 746, "costUsd": 0.022, "generatedOn": "2026-11-02" }
```
TIP: judge voice on a phone speaker and cheap earbuds, never only studio headphones (bone conduction dominates 1–2 kHz in self-hearing).
**Step 4 — Read the take back.** ASR transcribe, compare word by word ignoring punctuation/case; only mismatches matter. Manual version: tick each sentence while listening. `readback.json`:
```json
{ "asrText": "new year's eve new york surge pricing broke for twenty six minutes only one in four ...",
  "mismatches": [ { "expected": "quadrupled", "heard": "quadruple", "at": 27.41 } ] }
```
ASR mishears too → human listens to each flagged word. (Clipped "-d" turned a past finding into present-tense claim.) Fix lexicon or text, then re-take the **whole sentence**.
**Step 5 — Align words to time.** `words.json`, one row per word:
```json
[ { "word": "New", "start": 0.20, "end": 0.36, "segmentId": "S01" },
  { "word": "Year's", "start": 0.36, "end": 0.62, "segmentId": "S01" },
  { "word": "Eve,", "start": 0.62, "end": 0.95, "segmentId": "S01" },
  { "word": "Only", "start": 4.22, "end": 4.47, "segmentId": "S02" },
  { "word": "one", "start": 4.47, "end": 4.66, "segmentId": "S02" } ]
```
**Step 6 — Let the voice set the clock.** Each scene's window runs from first word of its first segment to first word of next scene. **F = round((t_next − t_start) × 30) + T**, T = transition overlap (15 frames for signalWipe) for every scene except the last. Worked: s04 first word "Higher" at 16.3 s (not 16.0), s03 starts 9.8 → s03 F = round(6.5×30)+15 = 210 frames (vs 201 planned). Total = Σ durations − (n−1)×15; re-validate spec. Check **`timing.lastWord`: final word ends ≥0.3 s before last frame** (master by 00:48.9).
  - Plain English box: video length comes from the scene plan, not the audio; if voice is longer, end is cut off silently. TESTED failure: 53-s test narration on 21-s prototype → file stopped at 21 s mid-sentence. Fix: lengthen scenes to fit voice (re-timing rule); **never trim or speed the voice**. Verify by playing the last five seconds of the file.
**Step 7 — Place SFX.** Few, keyed to picture events: tick when something lands, whoosh into each wipe, thud for heavy moment, sting for sign-off. Tracks (Fig 6.4): voice, scenes, SFX, music (none by default), ducking. Whoosh time = (boundary frame − 4)/30 (frame 228 → 224 → 7.467 s). "≈" cues take their word's start from words.json. Full planned cue map in §5 Step 15 (adds whooshes 07.47 s01→s02, 09.67, 15.87, 23.27, 29.87, 35.77, 41.67, 46.87; s07 no SFX by rule).
  - **Density rule: no more than 4 SFX in any one-second window** (script check in `scripts/qa.ts`, better than an ear). Six ticks evenly 0.2–1.4 s = 0.24 s apart → window 0.2–1.2 holds 5 → FAIL. Fix: space 8 frames (0.27 s): 0.20, 0.47, 0.73, 1.00, 1.27, 1.53 → max 4 → PASS. Visual stagger stays 4 frames — not every dot needs a sound.
  - TESTED SFX recipes (Fulcrum prototype, Remotion 4.0.539, Nov 2026; `scripts/make-assets.sh`); filters keep 300 Hz–3 kHz so noise sounds like air; 48 kHz stereo to match voice:
```bash
# Whoosh: 0.6 s pink noise, band-passed, fast-in/slow-out envelope
ffmpeg -y -loglevel error -f lavfi -i "anoisesrc=d=0.6:c=pink:a=0.6" \
  -af "highpass=f=300,lowpass=f=3000,afade=t=in:d=0.25,afade=t=out:st=0.25:d=0.35,volume=0.5" \
  -ar 48000 -ac 2 public/sfx/whoosh.wav
# Tick: 40 ms 1.8 kHz sine blip with very short fade-out
ffmpeg -y -loglevel error -f lavfi -i "sine=f=1800:d=0.04" \
  -af "afade=t=out:st=0.005:d=0.035,volume=0.6" -ar 48000 -ac 2 public/sfx/tick.wav
```
  thud and sting follow the same pattern but are UNTESTED.
**Step 8 — Mix, with or without music.** No music (default): **voice 1.0, whoosh 0.7, ticks 0.8**. Each cue = `<Audio>` from `@remotion/media` in a `<Sequence>` at its frame (prototype-tested). Core package's old `<Audio>` is now `<Html5Audio>`; docs recommend `@remotion/media`. With a licensed bed: render voice+SFX+video from Remotion, then mix bed in ffmpeg with sidechain compressor keyed to voice. **Starting values: bed gain 0.25 (≈−12 dB), ratio 8:1, attack 20 ms, release 300 ms, threshold every phrase crosses**; tune by ear. sidechaincompress defaults (threshold 0.125, ratio 2, attack 20, release 250) duck too gently for speech. `normalize=0` stops amix scaling inputs down. (ILLUSTRATIVE; syntax run on synthetic audio, ffmpeg 6.1.1):
```bash
ffmpeg -i music.wav -i voice.wav -filter_complex \
 "[1:a]asplit=2[sc][vox];[0:a]volume=0.25[bed];\
  [bed][sc]sidechaincompress=threshold=0.05:ratio=8:attack=20:release=300[duck];\
  [duck][vox]amix=inputs=2:duration=longest:normalize=0[mix]" \
 -map "[mix]" -ar 48000 mix.wav
```
**Step 9 — Measure loudness, then normalise once.** "Platforms turn loud videos down. They do not turn quiet ones up." No platform publishes an official target; YouTube playback reference −14 LUFS since 2019 (turns down, never up); 2026 survey: −14 is observed behaviour, no official TikTok/Instagram target. EBU R128 broadcast −23; AES TD1008 −18 speech (−16 music). **House rule: −14 LUFS integrated, true peak ≤ −1 dBTP** (convention, not platform rule). Delivering at −23 is the costly mistake. 1 LU = 1 dB.
  - Prototype measure (TESTED): `ffmpeg -i out/surge.mp4 -af loudnorm=print_format=summary -f null -` → −39.2 LUFS / −26.9 dBTP (two quiet SFX, no voice — meaningless until narration exists).
  - **loudnorm defaults to −24 LUFS → always set the target.** Two-pass (TESTED v2, 2 Nov 2026, ffmpeg 6.1.1, espeak-ng narrated render: −17.5 before → −14.2 LUFS, −1.4 dBTP after):
```bash
# Pass 1: measure; copy input_i, input_tp, input_lra, input_thresh, target_offset from JSON
ffmpeg -hide_banner -i renders/final.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -
# Pass 2: apply, video untouched
ffmpeg -i renders/final.mp4 -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=<input_i>:measured_TP=<input_tp>:measured_LRA=<input_lra>:measured_thresh=<input_thresh>:offset=<target_offset>:linear=true" \
  -c:v copy -c:a aac -b:a 192k -ar 48000 renders/final-norm.mp4
# Re-measure
ffmpeg -i renders/final-norm.mp4 -af loudnorm=print_format=summary -f null -
```
  - **Why TP −1.5 not −1**: AAC re-encode raises true peak. TP=-1 test gave −14.1 LUFS but −0.9 dBTP (fail); TP=-1.5 gave −14.2/−1.4 (pass). Still above −1 → rerun both passes with TP=-2 (untested). Peak limiter after loudnorm = alternative, untested.
  - loudnorm falls back to **dynamic** mode if linear gain would exceed TP or target LRA < source LRA (v2 test did); add print_format=json to pass 2 to see `normalization_type`. Dynamic upsamples to 192 kHz → hence `-ar 48000`. Record `audio.loudness` (pass: −14 ± 1 LUFS, ≤ −1 dBTP).
  - Plain-English prompt: "Measure the loudness of my render. If it is not −14 LUFS, normalise it in two passes with a true-peak target of −1.5, then measure it again." Expected: −14 ± 1 LUFS, TP ≤ −1. Fail → repeat with TP −2.
  - USER EVIDENCE (Spare Thought anti-theft gates Reel, third-party AI-agent pipeline, n=1, unaudited): SFX stem 96.994 s, 48 kHz stereo; silencedetect (−45 dB, gaps ≥0.3 s) → 49 silent gaps (sparse separate cues, first at 0.51 s). Final mix −20.7 LUFS (6.7 LU below −14). Narration 327 words in 96.55 s ≈ 3.4 words/s ≈ 203 wpm (well above 150–165 target — style difference worth testing). Habit: measure before every upload. Fig 6.6 references: −14 YouTube/Fulcrum, −16 AES music, −18 AES speech, −23 EBU R128; prototype −39.2.
**Step 10 — Captions from aligned words.** From words.json, never even split (prototype Captions component splits evenly as a placeholder → drift). Caption lines must: break at meaning boundaries; ≤2 lines; use captionText forms ("26", "1 in 4"); **≤180 wpm** (top of BBC 160–180) checked by `timing.captionRate`. S01 → "New Year's Eve, New York:" / "surge pricing broke for 26 minutes." (colon is natural break; number on line the picture's "26" reinforces).
**Step 11 — Audio QA.** Before Gate 4, qa-report.json must pass `audio.loudness`, `timing.lastWord` (by 00:48.9), `timing.captionRate`, SFX density rule, no unresolved read-back mismatches. Then human listens on phone speaker and earbuds ("no check can hear a bored voice or a misplaced pause").
**Second cue map — fridge (30 s, illustrative)**: myth "a fridge makes cold" → it moves heat out. One low thud for compressor starting (the one event heard at home); 4 ticks as labels land; **no continuous hum** (no meaning, competes with voice). Signal yellow on the one element to notice (heat moving out); parts white; background grey.
Key takeaways: spoken text gets words, captions digits; check every segment's wpm before paying; lexicon + whole take + read-back; re-take full sentences; re-time from words.json; SFX few, keyed, ≤4/s, none in sensitive scenes; −14 ± 1 LUFS, ≤ −1 dBTP on final file.

## 6.8 Text for a voice engine — before/after (p.253)
- BEFORE (research notes): "On 1 Jan 2015 NYC's surge broke for 26 mins (1:24–1:50am) & only 25% of reqs were filled." Problems: TTS must guess "1 Jan 2015", "NYC's", "mins", "1:24–1:50am", "&", "reqs" (providers guess differently); four numbers in ~4 s is more than a listener can hold; "25%" says less to the ear than "one in four".
- AFTER (S01–S02 spoken form): "New Year's Eve, New York: surge pricing broke for twenty-six minutes. Only one in four ride requests got a car." Changes: every number a word the voice can't misread; clock times moved to the on-screen source line; percentage → easier ratio; split at natural pause gives picture a cue point ("1 in 4" link at 00:04.2). 20 words in 7.4 s ≈ 162 wpm.
- Rules derived: expand abbreviations/symbols; spell numbers; move dates/times/precise figures to on-screen source line; percentages → ratios; split sentences at natural pauses that align with picture cue points.

## 6.9 Efficiency: why AI production runs out of allowance (p.253–255)
- Usage comes from what the agent **carries**, not what you type: each turn re-reads instructions, opened files, tool output, earlier reasoning. A session with 5 research pages + 2 scene files + a render log pays for all of them every step ("backpack of every book opened today"). Each subagent has its own context window but counts toward the same plan limits. Regeneration multiplies everything.
- Anthropic published Claude Code average (enterprise): ~$13 per developer per active day; 90% under $30 (software teams, not video).
- Fig 6.7: (A) one long chat — late turn carries research pages, scene code, render logs, history; (B) stage by stage — `/clear` between stages, scripts report in a few lines; context = instructions + 1–2 input files + this stage's skill + task.
| Claim | Verdict | Why |
|---|---|---|
| Work from files and clear session between stages | Genuine | /clear drops context; next stage reads only its files |
| Keep CLAUDE.md short; move detail into skills | Genuine | CLAUDE.md loads every session; skill bodies only when used |
| Use scripts for deterministic checks | Genuine | QA script reports in few lines; model inspecting frames reads far more |
| Render stills before full renders | Genuine | G3 needs frames not video |
| Cache generated assets by input hash | Genuine | unchanged text+voice+settings → reuse narration.wav |
| Delegate verbose research to subagent | Genuine, with a cost | keeps pages out of main context; tokens still count |
| Clipped shorthand prompts | Mostly speculative | instructions small share; ambiguity causes rework |
| Always cheapest model | Speculative | failed check costs a rerun; match model to task (ch.12) |
| Studio gets cheaper as AI "learns your style" | False as stated | nothing improves unless you change files |
(Verdicts = book's reading of documented mechanisms, not measurements.)
- **Cache by input hash**: fingerprint everything that produced a file (text, voice, settings); unchanged fingerprint → reuse, don't pay again.
- **Cost controls that work**: (1) Save a named version at each checkpoint ("gate1: facts approved") with git (survives sessions; /rewind only within a session). (2) Measure revisions, not impressions: per-video log of voice takes, draft renders, sessions, checkpoint rejections with reasons → "storyboard went back twice because frame 0 was unclear" (fixable). Ch.12 turns log into cost per published video incl. discarded attempts.

## 6.10 In your studio — three rules (p.255–257)
1. **Voice sets the clock** → `videos/<slug>/narration/words.json` + re-timed spec.json (`scenes[].durationInFrames`, `sfx[].atFrame`, `narrationTimeline`). Enforced by audio-director skill, `validate-on-edit.sh` hook, QA checks `timing.lastWord`, `timing.captionRate`. Rule text: "After the voice is generated, re-time every scene, caption and SFX cue from words.json, then re-validate. Never render a final with script-estimated timings." (ch.9 §9.5 Step 5, §9.7.2)
2. **Measure loudness before upload** → `scripts/qa.ts` check `audio.loudness`; enforced by quality-reviewer skill and Gate 4 (fail or not-run blocks approval). Rule text: "Final mix: −14 ± 1 LUFS integrated, true peak ≤ −1 dBTP, measured on the rendered file. Set loudnorm's targets explicitly (I=-14, TP=-1.5), then re-measure." (§9.7.5)
3. **Every asset has a licence row** → `videos/<slug>/assets/licences.json` + global `docs/licences.md`. Enforced by QA check `rights.licences` and rights check at Gate 3. Rule text: "No file enters assets/ without a ledger row: source, licence, URL, author, date, attribution duty. Editorial-only and non-commercial assets are refused." (§9.7.5)
- Ledger row example (doc form): `night-street-01.jpg · self-shot · owned · no link · Fulcrum · obtained 2 Nov 2026 · no attribution needed · no people, signage or vehicles identifiable`. JSON (ILLUSTRATIVE, UNTESTED):
```json
{ "file": "images/night-street-01.jpg", "source": "self-shot", "licence": "owned", "url": "",
  "author": "Fulcrum", "obtained": "2026-11-02", "attributionRequired": false,
  "notes": "No people, signage or vehicles identifiable" }
```
- **Audio-director contract** (ch.9 writes full SKILL.md):
  - Purpose: approved script → timed, measured audio layer.
  - Runs when: Gate 2 approved in `gates.json`; otherwise stops and says so.
  - Inputs: script.json (spoken `text`), lexicon.json, brand.md §Voice, `.env` provider (read by the adapter, **never by Claude**).
  - Outputs: narration.wav, tts.json, readback.json, words.json; re-timed spec.json.
  - Steps: announce cost → voice whole script → read-back → stop for listening if mismatches → re-take full sentences only → align → re-time → validate.
  - Quality rubric: no unresolved mismatches; segments 150–165 wpm or flagged; SFX ≤4/s, none in sensitive scenes; last word ≥0.3 s before end.
  - Handoff: `quality-reviewer` (renders and measures).
  - Must not: regenerate more than twice without asking; re-take part of a sentence; add music without a licence row.

## 6.11 When things go wrong (p.257–258)
| Symptom | Cause | Fix |
|---|---|---|
| Captions drift ahead of voice | even-split timing | lines from words.json |
| Picture changes a beat before words | script-estimated durations | re-time from words.json |
| Upload quieter than neighbours | mix −20 to −24 LUFS or loudnorm default | two-pass to −14 explicit target |
| Name mispronounced once | no lexicon entry; one word regenerated | add entry; re-take whole sentence |
| Short blocked on YouTube | music claim on Short >1 min | remove bed or license for YouTube |
| Sponsored video uses editorial photo | ledger missing/ignored | ledger row at import; rights.licences |
| Usage limit hit mid-video | one long session; repeated renders | stage-by-stage sessions; stills first; cache |
| Provider disappears | vendor hard-wired | adapter in scripts/tts/; documented fallback voice |
| Narration stops mid-sentence at end | video shorter than voice (length from scene plan) | re-time scenes to voice; never trim voice |
| True peak > −1 dBTP after normalising | AAC raised peak | both passes TP=-1.5, re-measure |

## 6.12 Checklist (p.258)
Every stage writes a named file · no paid voice/image/video before Gate 2 · spoken text and caption text separate; numbers spelled out for voice · pronunciation list covers every name, number, heteronym · whole script one pass; re-takes full sentences; read-back mismatches resolved by ear · voice length matches video length; nothing cut · scenes/captions/SFX re-timed from words.json, re-validated · SFX ≤4/s, none in sensitive scenes, none carrying meaning alone · loudness on final file −14 ± 1 LUFS, TP ≤ −1 dBTP · every asset has ledger row with fitting licence · revision log updated (takes, renders, sessions, checkpoint rejections).

## 6.13 Exercise 6.1 (p.258–259) — audio plan, 16 steps: spoken form per segment; spell numbers; caption form with digits; count words; pace; rewrite >165 wpm; list names/abbrevs/numbers/heteronyms + how to say; read aloud vs list; cue table (time, cue, visual event, scene); ≤4 kinds of cue; cross out until no second has >4; remove cues in sensitive scenes; one asset ledger row (file, source, licence, link, author, date, attribution duty); check monetised-use licence. Typical mistakes: digits left in spoken text; **SFX cued to music beats** (should be visual events); logging licence after asset already in a render; trusting loudnorm default.

---------------------------------------------------------------------
# CONSOLIDATED: studio artefacts proposed in ch.5–6 (all built "in Chapter 9" unless noted)
Status key: TESTED = run in book's prototype; ILLUSTRATIVE/UNTESTED = not executed.

**Skills**: `research-fact-check` (delegates to researcher; writes research.json) · `hook-writer` (hooks.json, with `promiseCheck`) · `scriptwriter` (script.json; reads approved claims, hooks.json, brand.md, ear-rules.md) · `visual-director` (storyboard.json; reads script.json, brand.md, tokens.ts, scene-families.md) · `scene-builder` (spec.json + zod schema check) · `audio-director` (contract above) · `quality-reviewer` / `qa-reviewer` (renders & measures; qa-report.json) · `publishing-prep` (exports) · `analytics-interpreter` (snapshots, learning log). All UNTESTED here.
**Subagents**: `researcher` (own context; returns claim rows only) · `script-reviewer` (opus; reads only research/hooks/script; writes `qa/explanation-review.json` with severity, line, rule or claim, fix; 2 rounds then human).
**Hooks**: `validate-on-edit.sh` (re-validate spec on edit) · a hook that blocks upload commands (publication stays manual).
**Scripts**: `scripts/tts/` adapter (provider from `.env` TTS_PROVIDER) · `scripts/make-assets.sh` (ffmpeg SFX; whoosh+tick TESTED) · `scripts/qa.ts` checks: `facts.claims`, `timing.lastWord`, `timing.captionRate`, `audio.loudness`, `rights.licences`, SFX density (≤4/s) · `npm run validate` (schemas in `src/spec/`, zod) · Remotion CLI renders (draft/final; stills).
**Files per video** (`videos/<slug>/`): research.draft.json, research.json (claims F01…, excluded list), hooks.json, script.json, qa/explanation-review.json, storyboard.json, spec.json, assets/ + assets/licences.json, narration/lexicon.json, narration/narration.wav, narration/tts.json, narration/readback.json, narration/words.json, renders draft.mp4/final.mp4/final-norm.mp4, qa-report.json + contact sheet, gates.json, analytics/snapshots/, revision/cost log.
**Global files**: brand/brand.md (narrator persona; dated rejection rules), ear-rules.md, tokens.ts, scene-families.md, docs/licences.md, CLAUDE.md (rule 10: skills propose, only you approve; guardrail 6: fairness objection required).
**Remotion specifics**: 30 fps; signalWipe 15-frame transition; `<Audio>` from `@remotion/media` inside `<Sequence>` (TESTED in prototype, Remotion 4.0.539); Captions component currently even-split placeholder (must be replaced by words.json-driven); `@remotion/install-whisper-cpp` + `@remotion/captions` for local transcription.

# KEY NUMBERS (quick reference)
150–165 wpm narration target (persona 155–165) · W = r×t÷60 · turns/sign-off slower (~136 wpm) · sentence 12 soft / 20 hard spoken words · payoff <20 words · overlays ≤60 chars · captions ≤180 wpm, ≤2 lines · 30 fps · 15-frame wipe · whoosh 4 frames before boundary · dot stagger 4 frames, car stagger 8 frames · SFX ≤4 per any 1-s window; none in sensitive scenes · mix voice 1.0 / whoosh 0.7 / tick 0.8 · bed 0.25 (−12 dB), 8:1, 20 ms/300 ms · −14 ± 1 LUFS, TP ≤ −1 dBTP (target −1.5), LRA 11, AAC 192k 48 kHz · last word ≥0.3 s before last frame · whisper.cpp needs 16-bit 16 kHz WAV · SFX 48 kHz stereo · reviewer: 2 rounds max then human · audio-director: ≤2 regenerations without asking · voice ~$0–0.14 per take for 49 s.
