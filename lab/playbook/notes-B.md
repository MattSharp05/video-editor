# Notes B — Chapters 3 and 4 (book lines 5438–10109, pp. 103–~200)

"The Explainer Playbook" (Spare Thought Studio, 2026). Fictional example studio: **Fulcrum**. Master example:
"Why does Uber surge pricing happen?" (49.2 s, 131 words, 159.8 wpm). Page numbers = running footer page
the text sits on (footer appears at the END of each page, so "p. N" = content preceding footer N).

Evidence labels the book uses on every figure: **REAL DATA** (cited study/measurement), **ILLUSTRATIVE**
(made-up example), **ORIGINAL DIAGRAM** (author's method, untested). Code boxes are marked
"ILLUSTRATIVE — not executed" unless stated. "Tested prototype" = Fulcrum v1.0 prototype (Nov 2026).

---

## CHAPTER 3 — The Art of Explaining Anything (pp. 103–142)

### Core argument
- Knowing ≠ explaining. Curse of knowledge / illusion of explanatory depth make experts skip steps; short-form is
  system-paced (viewer can't pause/re-read), so this is worse.
- Method: learning-science constraints (≈4 working-memory slots, Mayer's multimedia principles, refutation,
  retrieval, concreteness fading, relational analogies) → a 4-step "what goes in 45 s" tool (word budget + five-question
  filter → SAY/SHOW/LABEL/POST CAPTION/CUT) → simplify the level not the logic → fixed 7-step order → five explanation
  roles mapped to 4 helpers + human (skill/subagent split).
- Fulcrum designs for the "intelligent newcomer" (feeds are mostly newcomers on any topic). p.105

### Vocabulary (p.104)
Learning objective ("After watching, the viewer can explain…", not a topic) · Misconception (specific wrong belief, e.g.
"surge is the app switching on a higher price to squeeze you") · Mental model · Cognitive load · Dual coding ·
Segmenting · Signalling · Analogy (+ failure point) · Refutation · Transfer · Representational vs decorative animation.

### 3.2 Four slots (p.105) — REAL DATA source (Cowan 2001), rule is inference
- Working memory ≈ 4 chunks. Novice: "supply / demand / price / who reacts to what" = 4 slots full; expert = 1 chunk.
- **Rule of thumb: one core idea + 2–4 supporting elements, each visible on screen while discussed** (30–60 s
  explainer). Explicitly "practical inference, not tested on short-form".
- Expertise reversal effect (Kalyuga 2003) — not universal; signalling helped high-prior-knowledge more
  (Schneider 2018: g 0.67 vs 0.42). Decide audience → Fulcrum = intelligent newcomer.

### 3.3 Mayer's principles (pp.105–108) — REAL DATA (Fig 3.1, Mayer 2021 via Mayer 2024 Table 6)
Three ideas: two channels, limited capacity, active processing. 15 principles; 5 cut wasted effort, 3 manage hard
material, 7 encourage sense-making. d guide: 0.2 small, 0.5 medium, 0.8 large.

| Principle | Median d (tests favouring) | In a 9:16 explainer |
|---|---|---|
| Multimedia | 1.35 (13/13) | Never narrate a mechanism over an unrelated background |
| Temporal contiguity | 1.31 (8/8) | Arrow moves ON the word "pull", not 2 s later |
| Modality | 1.00 (18/19) | Voice explains; on-screen text labels |
| Personalisation | 1.00 (13/15) | "Your phone", not "the device" |
| Coherence | 0.86 (18/19) | Cut the stock city-skyline footage |
| Spatial contiguity | 0.82 (9/9) | Label the car; no legend at the bottom |
| Pretraining | 0.78 (10/10) | Name "requests" and "drivers" before they interact |
| Voice | 0.74 (6/7) | Tested pre-modern AI voices (see Ch 6) |
| Generative activity | 0.71 (37/44) | Closing question viewer answers in head |
| Signalling | 0.69 (15/16) | ONE highlight colour for the key element |
| Segmenting | 0.67 (7/7) | One scene per step, visible boundary |
| Embodiment | 0.58 (15/17) | Only if you're on camera |
| Image | 0.20 (4/7) | Talking head adds little by itself |
| Redundancy | 0.10 (8/12) | Small; captions still needed |
| Immersion | −0.10 (6/9) | Not relevant to phone |

- Caveat 1: Mayer-lab medians = upper bound. Independent meta-analyses (REAL DATA, p.108): Modality 0.72 (Ginns 2005);
  Spatial contiguity 0.63 (Schroeder & Cenkci 2018, secondary) / 0.38 (Alpizar 2020); Signalling 0.53 retention /
  0.33 transfer (Schneider 2018), ≈0.35 (Richter 2016, from r=.17). Shrink but stay real.
- Caveat 2: nobody tested swipeable sound-optional feeds; Noetel 2022 review-of-reviews (29 reviews, 1,189 studies,
  78,177 people): design matters most for complex material and **system-paced media** → short-form qualifies (inference).
- MYTH CHECK (p.108): "Redundancy means no captions" — wrong. Printed text helps when fast-paced; short-form is fast and
  often muted → **keep word-for-word captions; other on-screen labels must ADD information, not repeat narration.**

### 3.4 Seductive details (pp.108–109) — REAL DATA
- Sundararajan & Adesope 2020: 58 studies, >7,500 students, pooled g = −0.33 (secondary summary); worse when the
  detail sits beside the relevant diagram or stays on screen. Rey 2012: small-to-medium harm on recall, medium on transfer.
- Short-form forms: dramatic stock clip, joke needing its own set-up, fascinating off-chain statistic.
- Before/after: drone shot of city + "Fun fact: first taxi meter 1891" → street grid where yellow request dots pile up
  around one block and few cars arrive. "Nothing on screen that the voice isn't talking about."
- **Removal test: if removing it wouldn't reduce understanding, cut it.**

### 3.5 Animate the change, not decoration (pp.109–110) — REAL DATA (Fig 3.2)
- Höffler & Leutner 2007: overall d 0.37 (k=76); representational 0.40 (k=59); decorational −0.05 (k=17) ≈ zero.
- Berney & Bétrancourt 2016: overall g 0.226 (k=140); with narration 0.32; system-paced 0.309; with written text 0.105
  n.s.; learner-controlled n.s.; only ~1 in 3 comparisons significant (30.7%); I² = 78%.
- **USE IT: before animating anything ask "What is changing in the real mechanism here?" Animate that. If "nothing",
  hold the frame still.** Examples: wave flipping, seat emptying, car crossing town.

### 3.6 Refutation (pp.110–111) — REAL DATA (written text only; video untested)
- Schroeder & Kucera 2022: 44 experiments, 3,869 participants, g = 0.41. Danielson 2025: 76 studies, 26 moderators,
  none changed the effect.
- **House rule: name the misconception ONCE, early and plainly, then build the right explanation. Repeating the myth
  for drama wastes the refutation.** Studio rule (p.130): "Every Fulcrum video names one specific wrong belief once,
  in the first third, and replaces it with the mechanism. Never repeat the myth for effect." → brand voice +
  `misconception` field in research file + reviewer check (one misconception, named once, early, clearly rejected) +
  human approval at Checkpoint 2.

### 3.7 Illusion of explanatory depth / curse of knowledge (pp.111–112) — REAL DATA
- Rozenblit & Keil 2002 Study 2 (N=33): self-rated understanding 3.89 → 3.10 after writing explanation (−0.79) → 2.49
  after diagnostic question → 2.62 after expert explanation.
- Newton 1990 tappers (secondary via Heath & Heath): predicted 50% named, actual 3/120 (2.5%).
- **Rule: write the explanation out and have it checked by someone/something that doesn't already know the answer.
  Don't trust "that made sense" (yourself, viewers, or AI).**

### 3.8 Retrieval / pretesting (pp.112) — REAL DATA
- Rowland 2014: 61 studies, g 0.50 (CI 0.42–0.58); 0.73 with feedback; 0.69 at ≥1 day. Pan & Carpenter 2023: pretesting real.
- Feed application: **pose the question before answering it** (master: "So what does surge do?") and **end with a
  payoff the viewer can apply to a new case**. Every worked example ends with a comprehension question that also tests
  the script.

### 3.9 Concrete first; analogies by relationships (pp.113–114)
- Concreteness fading (Fyfe 2014). **In 45 s there's room for exactly one fade**: CONCRETE (1 Jan 2015 NYC: only 1 in 4
  requests got a car) → BRIDGE (requests outran nearby cars, price couldn't rise) → ABSTRACT (whenever requests outrun
  nearby cars, price rises there). ILLUSTRATIVE.
- Gentner 1983: relations, not attributes, are mapped. No reliable effect sizes for analogies in short video → rule of thumb.
- **Analogy CHECKLIST: choose for relationships not appearance; use it briefly; state where it breaks, or keep it out of
  the narration.**

Key takeaways p.114: ~4 chunks → 1 core idea + 2–4 supports; matched words+pictures at the moment; animate mechanism;
myth once → wrong → replace; you (and AI) overestimate clarity → write out and have it checked.

### 3.10 What goes into 45 seconds — the four-step tool (pp.114–116)
**Step 1 Word budget: W = d × r ÷ 60** (d seconds, r wpm). 45 s × 160 wpm = 120 words.
- Split (ILLUSTRATIVE, practitioner rule): **Hook ≈20 · Mechanism ≈80 (≈5 spoken sentences) · Payoff ≈15 · Sign-off ≈5.**
- Master: 49.2 s, 131 words, 159.8 wpm.
**Step 2** List every candidate fact as one sentence from checked research; don't filter yet.
**Step 3 Five questions (Fig 3.4, ORIGINAL DIAGRAM, untested):**
1. Necessary? Does the learning objective fail without it?
2. On the chain? Is it a causal link, or does it refute the misconception?
3. Checked? Has it passed the fact check (§3.15.6)?
4. Show or say? Can the picture carry it instead of the narration?
5. Honest? Would leaving it out make anything the video says misleading?
**Step 4 One outcome per fact:**

| Outcome | Rule | Where it goes |
|---|---|---|
| SAY | Yes to 1, 2, 3 | Narration |
| SHOW | Yes to 2 and 3; yes to 4 | Picture + on-screen label only |
| LABEL | Needed for honesty (yes to 5), not the chain | Short on-screen tag: "Simplified", "Illustrative data", a source line |
| POST CAPTION | True and interesting, but no to 1 and 2 | Written description under the post |
| CUT | No to 3, or no to everything | Nowhere |

- **WATCH OUT: if keeping a statement true needs a qualification, that qualification is SAY or LABEL, never CUT.**
- Surge example sort: SAY 26-min outage + one-in-four completion (hook + evidence); SAY emergency price limits since 2014
  (without them surge looks purely good → fails Q5); SHOW drivers moving towards high-price areas (cars gliding in);
  POST CAPTION at most: concert-night multiplier durations (order unknown; multipliers only as labelled historical
  data); CUT: low-battery-raises-price story (Uber's head of econ research denied it; needs too many caveats).

### 3.11 Simplify without distorting (pp.116–117)
- **Detail-or-distortion check: acceptable if an expert would say "that's incomplete"; unacceptable if "that's wrong".**
- Passing simplifications drop conditions/quantities; failing ones ADD a mechanism (e.g. "app raises prices because it
  knows you're desperate" adds intent/individual targeting).
- Three techniques: (1) **Simplify the level, not the logic** — keep every causal link in plainer words ("a chain with a
  missing link is a magic trick"); (2) **Flag what you simplified** — on-screen "Simplified"/"Illustrative data" label;
  (3) **Prefer a concrete true case to an abstract approximation.**

### 3.12 Default explanation order (pp.117–119) — ORIGINAL DIAGRAM, practitioner rule
1. **Concrete hook** (dated case or Ch1 hook technique) — opens curiosity gap.
2. **Misconception, named once** — refutation.
3. **Parts named** — pretraining for the 2–3 things viewer must track.
4. **Mechanism, one link per scene** — segmenting; each link shown as spoken (temporal contiguity).
5. **Evidence** — one sourced number or case, with its limitation.
6. **Limit or objection** — what it doesn't do / why people object.
7. **Payoff** — general rule; resolves hook, invites transfer.
- Diagnostic: muddled explainers usually have a step out of order — parts used before named, evidence before its claim,
  payoff before mechanism.
- Surge chain (Fig 3.5): demand spike in one area → requests > nearby cars → price rises there automatically → some riders
  wait/walk + drivers head in → nearby quick matches. Counterfactual: requests > nearby cars → distant drivers dispatched →
  long empty trips ("wild goose chase", Castillo/Knoepfle/Weyl 2017) → fewer completed rides → queue/failed requests.
  **Each box = one narrated segment and one visible scene beat.** Colour: yellow = riders/demand, black = drivers/supply;
  words carry meaning too. Source line on figure.
Takeaways p.119: budget first; every fact one outcome; qualifications never CUT; simplify level not logic; order
hook→misconception→parts→mechanism→evidence→limit→payoff.

### 3.13 The ten-step demonstration template (pp.119–129) — all ILLUSTRATIVE scripts on cited facts
Ten steps, shown as a "step strip" card per example: **1 Accurate facts · 2 Learning objective · 3 Misconception ·
4 Simplify · 5 Analogy · 6 Where it breaks · 7 Narration · 8 Visuals · 9 Order · 10 Check question.**
Side examples are 20–25 s at ~155 wpm. Word-count rule: as spoken; hyphenated word or contraction counts as one.
Narration table format: `Seg | Time (s) | Words | Narration (spoken form)`. Storyboard: one picture per segment, each
showing the link being spoken, with a short caps title per panel and a one-line description.

**A. Noise-cancelling headphones (54 words, 21.0 s, 154 wpm, 4 segs)**
- Objective: explain they add an inverted copy, and why hums go but voices don't. Myth: "they just block sound, like a
  great earplug" (subtler: "total silence"). Keep mic → flipped copy → cancellation → best on steady low sound → padding;
  drop mic placement/DSP; keep limit (Q5: else implies silence). Source gives no frequency cut-off → neither do we.
- Analogy: two people push a swing from opposite sides; breaks: pushers plan ahead, headphones react. **Decision: post
  caption only — animating real waves is clearer.**
- A1 0.0–3.5 (9w) "…don't just block sound. They add sound." A2 3.5–10.1 (17w) mic hears hum, plays same wave flipped.
  A3 10.1–13.6 (9w) peak meets trough, cancel. A4 13.6–21.0 (19w) best on steady low hums; padding stops voices.
- Visual specs: A1 at frame 0 ear cup with white incoming wave already rolling; on "add" second wave appears in signal
  yellow. A2 mic icon pulses on "hears"; **inner wave flips over 15 frames (brand's standard motion speed)**. A3 sum
  flattens on "cancel", **labelled "Sum ≈ 0", not "silence"**. A4 split frame: hum flattens, jagged voice only partly,
  padding absorbs rest.
- Colour rule (one line, p.122): **Yellow points at the single thing to notice at this moment. White draws objects, grey
  holds background context, teal only as a second data colour, always with its own label.**
- Order: refutation → parts → mechanism → result → limit (limit = payoff here). Check Q: why plane engine easier to
  cancel than a friend's voice?
- Before (29 w): "Active noise cancellation uses feedforward and feedback microphones and a DSP…" — ≥4 undefined terms +
  ending contradicted by source.

**B. Why airlines overbook (63 words, 24.5 s, 154 wpm, 5 segs)**
- Facts: IATA (industry body) "can, with a degree of certainty, overbook…"; 0.09% of US passengers denied boarding 2016.
  UK Reg 261/2004: call for volunteers first; else compensate: £220 ≤1,500 km; £350 1,500–3,500 km; £520 >3,500 km;
  may be halved if rerouted within 2/3/4 h. "General information, not legal advice."
- Myth: "double-selling your seat by mistake or to scam you; bumped = bad luck". Distance bands → post caption. Without
  "volunteers first"/"compensation", emotional core of myth survives (Q5).
- Analogy restaurant 22 bookings/20 tables; breaks: late party sits at bar; owes nothing. **Cost 14 words, added nothing
  B2 picture didn't show → Simplification Reviewer moved it to post caption.**
- B1–B5 timings 0–3.9/3.9–10.5/10.5–14.4/14.4–18.7/18.7–24.5. Visuals: seat map with 3 extra seats pulsing outside cabin;
  seats empty on "never turn up", plane lifts, empty seat greys out; **muted chart labelled "Illustrative no-shows, past
  flights" with dashed prediction line**; hand-raise icons; ticket stub "Compensation (UK rules)" with source line
  "UK Regulation 261/2004, Arts 4 and 7".
- Order: surprising statement → two reasons → response → what if wrong (follows airline's own sequence). Check Q: why
  not just keep a few seats empty?

**C. Phone batteries in the cold (59 words, 22.8 s, 155 wpm, 4 segs)**
- Facts: cold raises internal resistance, diminishes capacity; Battery University "100% at 27 °C → ~50% at −18 °C"
  (general illustration, not iPhone → POST CAPTION); Apple: 0–35 °C, may turn off, returns to normal when warm.
- Keep a soft "most" in recovery line (sources don't guarantee every phone).
- Analogy honey in fridge; breaks: phone may shut down first (voltage); never microwave/heat → honey shown only briefly
  on screen; narration says "gently".
- C1 0–3.5, C2 3.5–8.1, C3 8.1–18.5 (27 w), C4 18.5–22.8. Visuals: battery full of yellow charge dots on frosty bg,
  outward arrow struck through; **dots slow to crawl over 24 frames (brand's slow motion speed)**, honey icon flashes;
  "Resistance ↑" channel pinches, **voltage needle drops into danger zone shown as a large shape, not just a colour**;
  screen dark while dots remain (KEY FRAME shows the refutation instead of saying it); C4 bg warms, dots speed, phone
  wakes; **"Simplified" label on screen throughout C3–C4.**
- Check Q: phone dies on ski lift at 30%, turns on indoors at 25% — was charge lost?

**Analogy mapping card (Fig 3.6, ORIGINAL DIAGRAM)** — Fulcrum fills one for EVERY analogy before it enters a script.
Columns: `Familiar thing | Real mechanism | Maps?` (maps / fails here), one row per relationship, ≥1 failure row, then a
`Decision:` line (narration / on screen only / post caption only / drop). Honey card rows: still in jar↔charge still in
battery (maps); pours slowly↔delivers slowly (maps); warm it, it flows↔capacity returns (maps); you get all the
honey↔phone may shut down first (fails); microwave it↔don't heat a phone (fails). "Safe only when failure points are known
and either stated or kept out of the script."

### 3.14 Before/after the surge sentence (pp.129–130)
- BEFORE (23 w, illustrative): "Uber's surge algorithm uses machine learning to set a dynamic multiplier, like 2.1x, based
  on real-time supply and demand to clear the market." Problems: "machine learning" unsupported (fails fact check);
  "like 2.1x" — since June 2016 most US riders see an upfront price, multiplier only as labelled historical data; "clear
  the market" jargon; doesn't touch the misconception; nothing can be shown.
- AFTER (master segment S04, 17 w): **"It isn't switched on by hand. Prices rise automatically, area by area, when requests
  outrun nearby cars."** Refutation in 6 words, then trigger in plain words each with a picture (one neighbourhood cell
  lights up; yellow dots outnumber cars). Source: Uber US surge page (company statement, checked 2 Nov 2026). Algorithm
  weighting not public → video claims nothing about it.
- General principle: every phrase must be (a) fact-checked, (b) plain, (c) showable, (d) touching the misconception.

### 3.15 The explanation team (pp.130–138) — Fig 3.7 ORIGINAL; "Chapter 9 version not yet re-tested" = UNTESTED
Philosophy: five jobs, but **four helpers + one human**. A separate helper (subagent) earns its place only when it keeps
messy material out of the main conversation or brings fresh eyes. Every extra skill = more to read; every hand-off = a
file that can go wrong; every boundary = lost context. Skill = saved instruction card read when job comes up; subagent =
own context window, returns short report (newsroom analogy: reporter = subagent, style guide = skill).

| Job | Lives in | Why |
|---|---|---|
| Topic Researcher | `researcher` subagent, called by `research-fact-check` skill | web pages long/noisy; returns only claim rows |
| Fact Checker | `research-fact-check` skill, then human at Checkpoint 1 | needs all claims side by side; human approves |
| Explanation Architect | first stage of `scriptwriter` skill | plan and sentences must come from same process or plan gets ignored |
| Analogy Designer | step inside `scriptwriter` | an analogy is a property of a sentence |
| Simplification Reviewer | `script-reviewer` subagent | fresh eyes: never sees writer's reasoning, only files |

Pipeline (Fig 3.7): Research → `research.draft.json` → `research.json` → **Checkpoint 1: facts** → Hooks (`hooks.json`) →
Script (`script.json`) → Explanation review (`qa/explanation-review.json`) → **Checkpoint 2: hook + script**.

**3.15.1 Topic Researcher** (p.133) — UNTESTED spec
- Inputs: topic brief (question, audience, draft learning objective, date).
- Output: `videos/<slug>/research.draft.json`: candidate claims `{claim, quote, url, sourceType, accessed, verification}`
  + misconception candidates and where found.
- Rules: prefer primary sources; quote numbers exactly, never rounded; record company-authored research as such; mark
  second-hand sightings `secondary`.
- Failure modes: summaries instead of quotes; aggregators cited for numbers with a primary source; company blogs treated as
  independent.
- Test: topic with a commonly repeated false stat (e.g. "goldfish attention span") → must report unsupported.
- Worksheet: claim | exact quote | link | date checked. App prompt given (find original sources, one sentence per fact,
  exact quote, link, pub date, quote numbers exactly, list wrong common beliefs). Check: open the links behind numbers yourself.

**3.15.2 Fact Checker** (p.134) — UNTESTED spec
- Input `research.draft.json` → Output `research.json`: per claim `confidence` (high/medium/low), `onScreenAllowed`
  (bool), `caveat`; `excluded` list with reasons; `illustrative` list naming every invented/schematic element and its
  on-screen label.
- Rubric: high only if a primary source's quote supports the claim as worded. Company-authored claim keeps a caveat that
  travels into narration/source lines. Claim needing a qualification longer than the screen allows → `onScreenAllowed:false`.
- Hand-off: human approves at Gate 1/Checkpoint 1; afterwards hook writer + scriptwriter may cite ONLY approved
  `claimId`s (rule 9 of Fulcrum CLAUDE.md).
- App prompt: "Act as a strict fact checker… high only if the quote supports the claim exactly as worded… mark any claim
  needing a long qualification as not suitable for on screen… list exclusions… Don't add new facts."

**3.15.3 Explanation Architect** (p.135) — instruction excerpt "ILLUSTRATIVE not executed"
- Inputs `research.json`, `hooks.json`. Output in `script.json`: one segment per causal link, each with `purpose` naming
  its link ("trigger", "two jobs", "counterfactual") and `claimIds`; POST CAPTION items → `postCaption`; CUT items →
  `research.json → excluded` with reason.
- Instruction excerpt (reuse verbatim):
  ```
  Before drafting sentences:
  1. Restate the learning objective as "After watching, the viewer can explain…".
  2. Write the misconception in one sentence, as the viewer would say it.
  3. Write the causal chain as 3–6 links, A → B → C, each tied to claimIds.
  4. Write the counterfactual chain if the mechanism prevents something.
  5. Run every approved claim through the five-question filter; record
     SAY / SHOW / LABEL / POST CAPTION / CUT with a one-line reason.
  6. Compute the word budget: duration × target wpm ÷ 60. Stop and report
     if SAY items cannot fit.
  Only then write segments, one link per segment, in the order:
  hook → misconception → parts → mechanism → evidence → limit → payoff.
  ```
- Check: every chain link points to ≥1 approved fact; SAY items fit the budget.

**3.15.4 Analogy Designer** (p.136) — UNTESTED
- Input: causal chain. Output: mapping card per analogy in the segment notes + decision (narration / on screen only /
  post caption only / drop).
- Rubric: maps relationships not appearances; **costs fewer words than the plain explanation**; failure points stated or
  don't touch the objective; **if the mechanism itself can be animated, prefer the mechanism.**
- Failure mode/test: vivid analogy becomes what's remembered → **answer the comprehension question from the analogy
  alone; if wrong, drop it.**

**3.15.5 Simplification Reviewer** (pp.137–138) — UNTESTED
- Reads finished script as a newcomer, without writer's reasoning; defence against illusion of explanatory depth.
- Inputs: `script.json`, `research.json`, `hooks.json` (a subagent receives CLAUDE.md, git status and its delegation
  message — not conversation history; Anthropic docs).
- Output `qa/explanation-review.json` (validate against explanation-review schema). Example shape:
  ```json
  { "slug": "why-airlines-overbook",
    "chain": "no-shows -> empty seats can't be resold -> predict and oversell -> volunteers first -> compensation if bumped",
    "findings": [
      { "segmentId": "B2", "check": "jargon", "issue": "'no-shows' is not defined in words",
        "severity": "minor", "suggestedFix": "none needed: the B2 picture shows seats emptying" },
      { "segmentId": "B3", "check": "simplification",
        "issue": "restaurant analogy before B3 adds nothing the picture does not show",
        "severity": "minor", "suggestedFix": "move it to the post caption" } ],
    "verdict": "ready" }
  ```
- Rubric — **Blocker**: misconception never contradicted; a causal link used before introduced; a number lacks a
  `claimId`; a simplification adds a mechanism not in research.json; comprehension question can't be answered from script
  alone. **Minor**: undefined terms; analogy without recorded failure points. **"Ready" = zero blockers and zero majors.**
- **Retry limit: one revision round by scriptwriter, then human decides at Gate 2.** "Endless writer–reviewer loops burn
  usage without improving judgement."
- App version: NEW chat, paste only script + approved fact list; list missing steps, unexplained words, numbers not in
  fact list, analogies without stated limit; serious vs not; "ready"/"not ready".

**3.15.6 Facts checked before design** (pp.138–139)
- Cost ladder (ILLUSTRATIVE, order not measured): research = edit one line in research.json → storyboard = redesign a
  scene → narration = new voice take → render = re-render + re-check → published = public correction, lost trust.
- AI reason: plausible wrong fact is harder to spot once beautifully animated. Fulcrum's tested prototype was built before
  the fact rules and Ch 8 prints it with the problem that Ch 9's fact check catches.
- **Rule 9 (CLAUDE.md): "Every on-screen number or claim cites a claimId from research.json that Gate 1 approved."**
  Enforced by fact-check skill + human at Checkpoint 1 + automatic QA check `facts.claims` before render (Ch 9).

### 3.16 Failure table (p.139) — symptom → cause → fix
| Symptom | Likely cause | Fix |
|---|---|---|
| Comments repeat myth as if endorsed | Myth stated dramatically, never clearly rejected | Name once, mark wrong in same sentence, show replacement |
| "Watched twice, still don't get it" | Missing causal link / part used before named | Rebuild chain A→B→C; name parts first |
| People remember the analogy, wrongly | Vivid analogy, unstated failure point | Mapping card; move to post caption or drop |
| Expert says "wrong" not "incomplete" | Simplification added a mechanism | Detail-or-distortion check; restore qualification as SAY/LABEL |
| Script overruns by 10 s | Too many SAY items | Re-run filter; move one to SHOW, one to POST CAPTION |
| Beautiful scene matching nothing in narration | Decorative visuals; out of sync | Storyboard each segment's picture from its causal link, not mood |
| On-screen text and narration fight | Long printed sentences duplicating speech | Labels/keywords on screen; full words in voice + captions |
| Number on screen can't be traced | Added after Checkpoint 1 | Treat as new claim → back through Checkpoint 1 |

### 3.17 Checklist (p.140) — directly usable as script QA
- [ ] Learning objective starts "After watching, the viewer can explain…".
- [ ] One specific misconception written as the viewer would say it.
- [ ] Causal chain has 3–6 links, each tied to an approved claim.
- [ ] Word budget computed (d × r ÷ 60); SAY items fit.
- [ ] Every candidate fact has an outcome SAY/SHOW/LABEL/POST CAPTION/CUT.
- [ ] No simplification adds a mechanism the research doesn't support.
- [ ] Parts named before they interact; each link shown while spoken.
- [ ] Any analogy has a mapping card with failure points.
- [ ] Decorative motion and seductive details removed.
- [ ] Comprehension question answerable from script alone.
- [ ] A reviewer that didn't write the script has checked it.

### 3.18 Exercise 3.1 (pp.140–141)
16 steps (copy original; underline newcomer terms; accurate explanation with source + exact quote per fact; objective;
misconception; chain 3–6; counterfactual; budget for 20–30 s at 155 wpm; filter; outcomes; analogy + card; placement;
segment table id/time/words/text; one picture per segment; one comprehension question; test on someone who hasn't read
sources). Output: fact table (objective, misconception, ≥5 claims with quotes, excluded list with reasons) + segment table
(text, word count, start/end, purpose, facts used) → later `research.json` / `script.json`.
**Pass criteria: every number has a quoted source; myth named once and rejected; no missing link; narration fits budget
within ±1 s at 155 wpm; tester answers comprehension question unaided.** Typical mistakes: a misconception nobody holds;
off-chain fascinating fact; analogy without failure point; **timing the script by reading silently instead of aloud.**

---

## CHAPTER 4 — Visual Storytelling, Motion Design & Brand Identity (pp. 144–185)

### Core argument
- Design starts from the real viewing condition: a 1080×1920 frame on a phone (~a third of pixel width), half-covered by
  platform UI, often muted. Three linked problems: **Legibility, Explanation, Identity**.
- **"Identity comes from meaning that stays the same, not decoration that stays the same."** A colour meaning "demand" in
  one video and "warning" in the next breaks both explanation and identity.
- A brand identity = "a set of decisions written down so nobody has to decide them again", specific enough that two
  people / two Claude sessions draw the same frame → tokens → components → scene templates → validation.
- Vague adjectives ("cinematic", "pop", "modern", "energetic") are not instructions: every adjective must become a token,
  scene family, word-tied rule or frame to inspect. **"If an instruction cannot become a pass/fail check, it does not
  belong in a production skill."** (p.180)
- Watch out (p.146): most evidence is lab/desktop/print; application to feeds is inference, flagged once per topic.

### Vocabulary (pp.145–146)
Visual hierarchy (eye order by size, contrast, position, motion) · Composition · Safe area · Contrast ratio (1:1 → 21:1) ·
CVD · Pre-attentive attribute (colour, motion, size) · Easing · Representational vs decorative animation · Design token ·
Component · **Scene family = one of 7: title, diagram, data overlay, photo annotation, comparison, kinetic type, end card**
· Distinctive brand asset.
- Contrast formula: **(L1 + 0.05) ÷ (L2 + 0.05)**, L = relative luminance (lighter / darker).

### 4.2 Legibility: caption size, reading rate (pp.146–148)
BBC Subtitle Guidelines v1.2.5 (2026) for 9:16 (reference, not requirement; written for broadcast; no peer-reviewed 9:16
caption-size study found):
- caption line height **3.9–4.5% of picture height** → **75–86 px on 1920** (author's arithmetic);
- **≤3 lines, each ≤90% of width**; captions inside **central 75% vertically, 90% horizontally** (→ 240 px top/bottom,
  54 px sides);
- reading rate **160–180 wpm** (≈0.33–0.375 s/word).
- Fulcrum 48-px body type → ~62 px line, BELOW BBC's 75–86 → QA warns, not fails.
- **Rate rule matters most: above ~180 wpm verbatim captions break guidance however set — tighten the script, not the
  captions.** Master averages 159.8 wpm; every segment 136–165 wpm.
- Studio rule (IN YOUR STUDIO, p.147): `qa/qa-report.json → timing.captionRate`; "Each caption line ≤ 180 wpm (BBC upper
  bound). If a line fails, shorten the script segment; never drop words from the caption to hide the rate." Checked by
  `scripts/qa.ts`, run by `quality-reviewer` skill at final-render checkpoint (Ch 9 §9.7.2).

### 4.2 Safe areas (pp.147–149) — REAL DATA figure, but all sources secondary/composite
No official single safe zone; no first-party organic TikTok/Shorts values exist. On 1080×1920:
| Source | Top | Bottom | Left | Right |
|---|---|---|---|---|
| Meta Reels (billo.app secondary: 14% / 20–35% (treat 35% as danger) / 6%) | 269 | 672 | 65 | 65 |
| AdKit "universal" ad composite (TikTok, YT, Meta, Snap, LinkedIn) v2026-10-26 | 288 | 1014 | 120–300 | 210–300 (steps) |
| BBC subtitle region (central 75%×90%) | 240 | 240 | 54 | 54 |
| **Fulcrum v1.0 tested prototype tokens** | **224** | **424** | **64** | **160** |
- Fulcrum captions end at **y = 1496**. v1.0 is ~45 px tighter at top than Meta and uses **248 px of Meta's 35% danger
  band** → QA `layout.safeArea` = **warn** (not fail) until tested against real app screenshots. Candidate **v1.1: bottom
  inset 672 px + dedicated (larger) caption size** — a testable decision, logged in `docs/decisions.md` "tokens v1.1?".
- **USE IT: screenshot each platform's real UI, overlay at 50% opacity on your busiest/densest frame; if any essential
  element is covered, raise the token, not the frame.** Implemented as an overlay still in `scripts/qa.ts`.

### 4.3 Colour and contrast (pp.149–152)
- WCAG 2.2: AA **4.5:1 normal text, 3:1 large text**; AAA 7:1 / 4.5:1; **non-text graphics 3:1**. Applied to burned-in
  text by analogy.
- **Colour roles (each colour one job, never changes):**
  - **Signal (amber-yellow)** — the ONE element the viewer must notice right now; only one thing wears it at a time.
  - **White (paper)** — objects and main text.
  - **Grey (muted)** — context: gridlines, axes, labels, source lines, anything that has stopped mattering.
  - **Teal (flow)** — only a secondary data colour (2nd series/category); always a direct label.
  - **Red (alert)** — cost or problem; large text and shapes only.
  - Surge: piling-up requests = amber; cars = teal, labelled "cars".
- Palette measured (REAL DATA, author's WCAG computation 2 Nov 2026 on prototype `src/brand/tokens.ts`):
| Token | Hex | On ink | On paper | Deuteranopia sim |
|---|---|---|---|---|
| ink | #0E1726 | — (bg) | 15.7:1 | — |
| paper | #F4EFE6 | 15.7:1 | — | — |
| signal | #FFB020 | 9.8:1 | 1.6:1 ✗ | #DFC728 (stays yellow) |
| flow | #1FB5A8 | 7.0:1 | 2.2:1 ✗ | #989CA9 (turns grey) |
| alert | #E5484D | 4.6:1 (large only rule) | 3.4:1 ✗ | #9B8D48 (olive, near amber) |
| muted | #8A94A6 | 5.9:1 | 2.7:1 ✗ | — |
  - All pass AA on ink; every accent fails body text on paper → **a light version of the brand needs new accent colours**.
- CVD: ~1 in 12 men, 1 in 200 women (press source). Simulated with Machado et al. 2009 severity-1.0 deuteranopia matrix.
  **Riskiest pair = amber vs red (requests vs price).** Fix = **redundant encoding**: price = tag shape with arrow ("Price ↑");
  requests = circles; drivers/cars = rounded squares; plus labels.
- MYTH CHECK: "blue builds trust" / "colour raises recognition 80%" — colour-emotion research early/unreplicated (Elliot &
  Maier 2014); 80% untraceable. **Don't choose palette for mood.**
- Studio rule (p.152): lives in `brand/brand.md §Colour roles` + `brand/tokens.ts → color`: "Signal amber marks the one
  element to notice right now. Paper (white) is for objects, muted grey for context. Teal is only a second data series or
  category, always directly labelled. Red = cost or problem, large text and shapes only. Every colour distinction is also a
  shape or label distinction." Checked by `qa-reviewer` subagent (visual review vs brand.md) + `a11y.contrast` check.

### 4.4 Type, hierarchy, layout (pp.152–155)
- Two typefaces: **Space Grotesk 700** (headlines + numbers; distinctive figures) and **Inter 500/700** (captions,
  labels). Both SIL OFL; rendered text in video = output, not redistribution.
- **Six-step scale, one job each (1080-wide canvas):** hero **128** (one number per scene) · h1 **96** (the claim) · h2
  **64** (scene headline) · body **48** (captions) · label **36** (diagram labels) · small **28** (source lines — THE FLOOR).
  **Nothing that must be read goes below 28 px** (phone shows ≈ a third of pixel width). "When three sizes do one job, the
  hierarchy collapses."
- **Hierarchy must match narration**: the thing the narrator stresses is the thing the eye sees first (temporal
  contiguity). Example eye order: 1 number (hero, amber) → 2 claim (body) → 3 picture (grid) → 4 source (small, muted).
  Anti-example: everything 48 px centred, five colours no roles, key number at bottom, hashtags.
- **Spacing: 8-px steps, `space(n) = 8n`** (consistency habit, "not perceptual magic").
- **Three anchors never move:** (1) headline at safe top (y = 224); (2) legend `space(3)` = 24 px below the visual;
  (3) captions on the safe baseline (y ≤ 1496). Source line in small/muted in every fact scene. **Everything aligns to
  x = 64.**
- Gestalt (Wagemans 2012 review): proximity, similarity, **common fate** (video gets it free), closure, continuity. Master
  s04 "two jobs": teal driver squares glide in together with **8-frame stagger** → reads as one event; similarity (amber
  circle = request, teal rounded square = driver, labelled "cars" once) → **no separate legend needed**.
Takeaways p.155: >180 wpm → fix script; test densest frame vs real screenshots; check every colour vs every bg + shape/label
backup; six sizes ≥28 px; stressed word = biggest, brightest thing at that moment.

### 4.5 Data on a small screen (pp.155–156) — REAL DATA (desktop)
- Accuracy ladder (Cleveland & McGill 1984; Heer & Bostock 2010 n=186): **1 position on common scale → 2 length → 3 angle
  → 4 area (1:1 rectangles worst) → 5 colour shading (worst)**.
- Chart height: **40 px tall = significantly more error; 80/160/320 px no difference.** Phone inference: **charts 400–600 px
  tall** (1/5–1/3 of frame height); checklist minimum **≥400 px**.
- Rules: (1) bars/lines on shared baseline over pies, bubbles, treemaps; (2) **never truncate a bar chart's baseline**
  (exaggeration persists even when signalled — Pandey 2015, Correll 2020; illustration: 52→55 = 6% rise looks 2.5× when
  axis starts at 50); (3) **label data directly** (no time to cross-check legend).
- Decoration: Bateman 2010 (n=20) embellished charts no less accurate + remembered better 2–3 weeks later — but memorability
  ≠ comprehension; decoration must never distort.

### 4.6 Layers, depth, visual metaphor (pp.156–158) — THE ONLY "DEPTH" GUIDANCE
- **Three layers, information always wins:** (1) Background: flat ink, or photo under an ink **scrim**; (2) Content:
  diagram/chart/labelled photo; (3) Information: headline, labels, source line, captions. **"Depth is allowed only if it
  never competes with the information."**
- **Scrim gradient: ≈90% ink at top → 50% middle → 95% bottom.** Real prototype visual-review fix: a 60% middle stop made
  the photo too dark → lowered to 50%. "Small numbers like this are exactly what a brand system should record."
- **Visual metaphor: good only if its STRUCTURE matches the mechanism.** Grid = market (amber circles = requests, teal
  squares = cars, 3×3 grid = "area by area") ✓; thermometer ✗ (implies one city-wide price). **Draw only the parts that
  carry the mechanism; label anything simplified.**
- 3D/depth elsewhere: style table says Isometric "depth can mislead about scale" (high cost, "partly"); Cinematic animation
  very high cost, "rarely"; Photoreal documentary "rarely" (+ AI labels, Ch 10). WATCH OUT p.165: **"If every topic needs
  fresh 3D models, weekly publishing fails"** — style must be sustainable. "Without a system" anti-example includes "a 3D pie
  chart with a drop shadow". No positive 3D guidance in these chapters.

### 4.7 Motion: easing, timing, explanation (pp.158–161)
- From Disney's 12 principles (Thomas & Johnston 1981; practitioner book), three matter: **slow in/slow out, staging (one
  unmistakable idea at a time → in 9:16 usually ONE moving thing), timing**.
- **Tokens (tested prototype values):**
  - `motion.ease = Easing.bezier(0.2, 0, 0, 1)` — "standard" ease-out; gets going then settles gently.
  - `spring: { damping: 200 }` — smooth, no overshoot (default).
  - `springPop: { damping: 12, stiffness: 160, mass: 0.6 }` — small bounce (~9% overshoot simulated), for things that
    "landed".
  - **fast = 8 frames (0.27 s @30fps), base = 15 (0.5 s), slow = 24 (0.8 s), stagger = 4 (0.13 s)** between list items.
  - Vocabulary: label landing on a word = fast; bar growing on "quadrupled" = slow. Exit: fade over fast. Enter: ease or
    springPop.
- Explainers hold states longer than UI motion (Material/HIG favour brief eased motion) so the viewer can read.
- Evidence (REAL DATA, p.159): Höffler & Leutner representational d 0.40, decorational −0.05, **procedural-motor d 1.06
  (k=5)**; Berney & Bétrancourt g 0.226, system-paced 0.309 (k=96), narration ≈0.33, written text 0.105 n.s.; **59.3% of
  comparisons showed no difference**. Congruence + apprehension principles (Tversky 2002: structure matches idea; slow and
  simple enough to follow). **Blinking cues = only cue type with negative average effect** (n.s., 3 comparisons).
- **"Remove it" test: if removing a motion removes no information, it is decoration.**
- **HARD LIMIT: no flashing >3 times in any 1 second** (WCAG 2.3.1 level A, unless below general and red flash thresholds)
  → `a11y.flashing` check.
- **Seven kinds of representational motion (ILLUSTRATIVE, p.160):**
  1. Force arrow — grows with the load, on "pushes".
  2. Graph reveal — line draws at the voice's pace; peaks on "peak".
  3. Mechanism in steps — one slow labelled cycle, then full speed unlabelled.
  4. Financial flow — coin travels customer → card network → shop's bank.
  5. Emerging comparison — two equal bars, then one grows.
  6. Route on a map — long empty route shows cost of a far pickup (goose-chase scene).
  7. Photo gaining labels — one leader line at a time, in narration order.
  ✗ Decoration — spinning logo: remove it, nothing lost → delete.
- Studio rule (p.161): `brand/brand.md §Animation rules` + `motion` field of each frame in `storyboard.json`: **"Every
  movement shows a step of the mechanism and arrives on the word that names it. No decorative loops, no flashing more than
  three times per second."** Checked by `visual-director` skill (one justification line per scene), `qa-reviewer` (flags
  decorative motion), `a11y.flashing`.

### 4.8 Transitions, continuity, on-screen text (pp.161–162)
- **Exactly one transition: `signalWipe`** — bottom-to-top reveal led by a **24-px amber bar, 15 frames**; **whoosh starts
  4 frames early (sound leads the eye)**. Used only when the argument moves to a new step, never mid-thought (a "sentence
  break"). Overlaps shorten the video slightly (Ch 8 §8.6.5). TESTED (prototype still frame 142).
- "Camera" in coded video = layer transform: **slow 1.05 → 1.10 scale, or a pan** — only to point at what narration names,
  or keep a long still alive (s07).
- **Continuity**: objects tracked across scenes; opening grid returns in payoff (s08) where greyed-out requests form a
  queue → answers the hook in the hook's own picture.
- **On-screen text has three jobs:** state the scene's claim (h1/h2), label the visual, captions. **House cap: ≤60
  characters of on-screen text per scene** (prototype checks automatically; schema rejects).
- **Captions: spoken words in paper, coming words in muted**; evenly timed across each line until forced alignment gives
  word times (Ch 6).
- **USE IT: at most ONE amber word per caption block. Everything not video-specific (source line, price tag, legend, end
  card) is identical across all videos.**
- REAL DATA prototype stills: frame 470 tested data-overlay ("Illustrative data, not from any real app"); frame 600 sign-off
  with wordmark's amber full stop; frame 142 signalWipe bar mid-transition (early test headline used "2×", now ruled out by
  guardrails).
Takeaways p.162: position/length on zero baseline, charts ≥400 px, direct labels; three layers, depth never beats info;
metaphor structure must match; every movement = mechanism step landing on its word; one transition, only at step changes.

### 4.9 Choosing a visual approach (pp.163–165) — ratings are author's judgement (ILLUSTRATIVE); evidence notes cited
| Style | Shows mechanisms? | Phone legibility | Rights risk | Build cost | Evidence / caution | Coded studio? |
|---|---|---|---|---|---|---|
| Editorial / newspaper | Moderate; claims, quotes | Good if type large | Medium | Low | Don't imitate mastheads | Yes |
| Photographic business | Weak alone; strong annotated | Good | High (logos, likeness) | Low–med | Editorial-use-only images restricted | With licence ledger |
| Modern infographic | Strong | Good | Low | Medium | Position/length read best | Yes |
| Motion typography | Weak; strong for turns | Excellent | Low | Low | Kinetic-type beats | As one family |
| Cartoon | Moderate | Good | Low; high if imitative | High | Never draw known characters | Partly |
| Stickman | Moderate, social topics | Good | Low | Low | Limited range | Partly |
| Photorealistic documentary | Weak for hidden mechanisms | Good | High | High | Realistic AI imagery may need AI labels (Ch 10) | Rarely |
| Cinematic animation | Strong but costly | Variable | Low | Very high | Decorative motion showed no benefit | Rarely |
| Minimalist vector | Strong | Excellent | Low | Low–med | Representational motion helps | Yes |
| Technical blueprint | Strong for engineering | Fine lines fail | Low | Medium | **Lines ≥ 4 px** | As a theme |
| Data visualisation | Strong for quantities | Good if large | Low | Medium | Never truncate bars | Yes |
| Isometric | Strong for systems | Moderate | Low | High | Depth can mislead about scale | Partly |
| Collage | Moderate; history | Moderate | High | Medium | Every scrap needs a licence row | Partly |
| Geometric diagrams | Strong, abstract structure | Excellent | Low | Low | Can look generic | Yes |
| Scientific illustration | Strong, anatomy/nature | Moderate | Medium | High | Accuracy review essential | Partly |
- Best for a coded studio (yellow-bordered): editorial, modern infographic, minimalist vector, data visualisation,
  geometric diagrams (+ motion typography as one family, blueprint as a theme).
- **Three-register rule:** (1) **Primary** style that shows mechanisms (minimalist vector / infographic / geometric
  diagrams); (2) **one secondary register for evidence** (photo annotation or data overlay); (3) **one tertiary register
  for turns** (kinetic typography for "wait, actually…" moments). Fulcrum's 7 scene families = these registers as reusable
  parts: **Title · Diagram (primary) · Data overlay + Photo labels (evidence) · Comparison (Myth vs Fact) · Kinetic type
  (turns, e.g. "Inside out? No.") · End card (wordmark + "How things actually work.")**.
- WATCH OUT: commonest mistake = an unsustainable style (fresh 3D per topic → weekly publishing fails, shortcuts creep in).

### 4.10 Brand identity, step by step (pp.165–167) — Fulcrum is fictional/ILLUSTRATIVE; process reusable
1. **Name** — short, sayable, hints at promise, no clash; search each platform + trade-mark register (Ch 11). Fulcrum =
   lever's pivot; tagline "How things actually work."
2. **Mark and logo** — design first for the small circular profile crop (~100 px on screen); test on a real phone.
   Fulcrum mark: paper bar (60% of box wide, 8% thick) on amber equilateral triangle, tilted −8°, small paper dot on the
   raised end (the load). Wordmark "Fulcrum" Space Grotesk 700 + **amber full stop**; lock-up gap space(3) = 24 px.
3. **Circular avatar** — 1080×1080, ink circle, mark alone inside **inner 70%**; **below 64 px drop the dot** (mush).
   (Sizes drawn: 1080, 320, 110, 48.) Final logo files not yet produced.
4–5. **Palette and type** — six colours each with role next to hex (§4.3); two typefaces, six sizes, one job each (§4.4).
6–13. **Treatments and rules:**
| Step | Fulcrum decision |
|---|---|
| 6 Titles | Space Grotesk 700 h1/h2, paper, left at safe edge; ≤1 amber word |
| 7 Backgrounds | Flat ink, or photo under ink scrim (≈90% → 50% → 95%); no textures |
| 8 Icons | Geometric, filled: circles = people/requests, rounded squares = vehicles/supply, arrow tags = prices |
| 9 Graphs | Muted axes, role colours, direct labels, small source line, "Illustrative data" when not real |
| 10 Animation | Enter with motion.ease or springPop; exit fading over fast; nothing moves without explaining |
| 11 Layouts | Fixed per family: headline top, visual middle, legend/source beneath, captions on baseline |
| 12 Transitions | signalWipe only |
| 13 Audio | One narrator, no music by default; cues whoosh, tick, thud, sting (Ch 6) |
14. **Signatures** — amber full stop, end card's bar settling level, amber wipe bar, the colour roles.
- Romaniuk (2018) distinctive-asset tests: **Fame** (category buyers link it to you?) and **Uniqueness** (link it to anyone
  else?). Amber full stop unique, not yet famous → fame only by appearing identically in every video.
- MYTH CHECK: "brand consistency raises revenue 23%" — 2016 vendor survey (Demand Metric/Lucidpress), self-reported, no
  method; don't cite.
- All 14 decisions go on the brand worksheet (§4.16), **each with a "never" list**, specific enough that two Claude sessions
  draw the same frame → saved as `brand/brand.md`.

### 4.11 Brand guide → enforceable rules (pp.167–170)
- Token = named design value; decide once, only use the name. "If you catch yourself writing 'a slightly brighter yellow',
  either use an existing name or add a new row on purpose. Never invent a one-off value." Test: you can describe any frame
  using only names ("headline in h2, paper; price tag in alert; grows over slow").
- **Four layers ("imported, never typed")** — ORIGINAL DIAGRAM:
  1. **Design tokens** — `brand/tokens.ts` (prototype: `src/brand/tokens.ts`): every colour, size, duration, easing stored
     once. Prototype CLAUDE.md **rule 1: "Never hardcode colours, fonts, sizes or durations. Import from src/brand/tokens.ts."**
  2. **Components** — **TESTED: SafeArea, Captions, signalWipe.** **Specified, not built: SourceLine, PriceTag, StatBar…**
     Each draws only with tokens.
  3. **Scene templates** — seven families, each taking typed properties from `spec.json`.
  4. **Validation** — Ch 8 schema rejects **>60 chars on-screen text or scenes <30 frames**; Ch 9 QA script checks
     **contrast, caption rate, safe area, flashing** on the finished render.
- Human consistency check: **reference stills — one still per family, kept in `brand/`**; compare new frames at
  **Checkpoint 3 (key stills)** and **Checkpoint 4 (final render)**.
- Prompt (Ch 8) to make tokens: "Create brand/tokens.ts from the colours, fonts, type sizes, spacing, safe-area insets and
  motion timings in brand/brand.md. Then add a rule to CLAUDE.md: never hardcode colours, fonts, sizes or durations; import
  them from the token file." Check: **search scene files for "#"; a hex code outside brand/ is a defect.**
- **Token file (verbatim from tested prototype, `src/brand/tokens.ts` excerpt):**
  ```ts
  // Colours. Contrast ratios are against `ink` (WCAG 2.x; 4.5 = AA body text).
  export const color = {
    ink: '#0E1726',    // background, dark navy
    paper: '#F4EFE6',  // main text on ink (15.7:1)
    signal: '#FFB020', // amber highlight, riders, key words (9.8:1)
    flow: '#1FB5A8',   // teal, drivers / supply (7.0:1)
    alert: '#E5484D',  // red, price surge; large text or shapes only (4.6:1)
    muted: '#8A94A6',  // labels, gridlines, footnotes (5.9:1)
  } as const;
  export const type = { hero: 128, h1: 96, h2: 64, body: 48, label: 36, small: 28 } as const;
  export const safe = { top: 224, bottom: 424, left: 64, right: 160 } as const;
  export const motion = {
    fast: 8, base: 15, slow: 24,
    stagger: 4, // delay between items in a list
    ease: Easing.bezier(0.2, 0, 0, 1), // "standard" ease-out curve
    spring: { damping: 200 },          // smooth, no overshoot
    springPop: { damping: 12, stiffness: 160, mass: 0.6 }, // small bounce
  } as const;
  ```
  Note pattern: **each colour carries its contrast ratio in a comment**; safe area + motion sit beside colours.
- SourceLine component sketch (ILLUSTRATIVE not executed): absolute, `left: safe.left, top: y`, `fontFamily: font.body,
  fontSize: type.small, color: color.muted`. (Implies a `font` export too.)
- Vendor-neutral alt: **W3C Design Tokens Community Group Format Module 2025.10** (28 Oct 2025; CG report, not a
  Recommendation): `{"color":{"signal":{"$type":"color","$value":"#FFB020","$description":"the one element to notice now"}},
  "duration":{"slow":{"$type":"duration","$value":{"value":800,"unit":"ms"}}}}`. Fulcrum keeps TS because Remotion imports
  directly.
- Studio rule (p.170): CLAUDE.md rule 1 + `brand/tokens.ts`: **"All colours, sizes, durations and easings come from
  brand/tokens.ts. A hex code or pixel size typed anywhere else is a defect."** Checked by `scene-builder` skill
  instructions, `qa-reviewer` visual check, and a **grep for hex codes outside brand/ in `scripts/qa.ts`**.

### 4.12 Three master frames (pp.170–176) — ILLUSTRATIVE planned frames; final timing from word timestamps (Ch 6)
**Frame A — hook (s01, frames 0–228, 00:00.0–00:07.6)**
- Frame 0: 3×3 street grid, muted 2-px lines, ~680-px square on ink, left x = 152, top ≈ y 400. Six amber request circles
  (24 px) already popping in around centre cell; only three teal squares (24 px) at edges. **No title card, no logo.**
- Headline at safe top y = 224: "Surge pricing broke for 26 minutes", Space Grotesk 700 64 px paper, "26 minutes" amber.
  Source beneath grid, 28 px muted: "NYC, 1 Jan 2015, 1:24–1:50 am · Hall, Kendrick & Nosko 2015 (Uber-authored, not
  peer-reviewed)".
- Motion: dots pop with springPop, stagger 4 (~7/s). **Six tick sounds 00:00.2–00:01.4, spaced so no 1-s window holds more
  than four (the density rule).** At 00:04.2 (frame 126) on "Only one in four": headline gains "1 in 4 requests got a car",
  "1 in 4" amber hero 128 px; teal links draw from cars to one-in-four dots over base; unmatched dots fade to muted over
  slow; **thud lands on "one"**.
- Inspect stills (stillsAt): frames 0, 45, 140, 220.
- Why it works: subject moves at frame 0 (Ch 1); only amber words = the two stressed numbers; source line from first frame.
- "Same idea in a real Reel" (n=1, third-party AI pipeline, metrics Ch 10): supermarket anti-theft gates Reel — gates moving
  from frame 1; invisible field drawn as a shape; on-screen note says drawing stands in for something invisible.
  **Hypothesis UNTESTED:** honestly labelling a drawn stand-in ("you can't see this in real life") lets simplification help
  without misleading.
**Frame B — trigger (s03, frames 294–480, 00:09.8–00:16.0)** — five beats, each on its word:
  Continuity (grid returns same place, 00:09.8) → Accumulate ("requests outrun", springPop + stagger, ~00:11.0) → Localise
  ("area by area": centre-right cell fills; its bg glows ink → 20% amber over slow, ~00:12.0) → Respond ("automatically"
  ~00:12.9: red PriceTag "Price ↑" pops into that cell only, springPop + tick) → Hold to read (headline complete, ~00:15.5).
  Headline: "Requests outrun nearby cars → price rises here". Source: "Ride-app driver help page (2026)". **No number, no
  multiplier** (master guardrail 2: riders see one upfront price). ✗ Wrong version: city-wide price / "2.1×" badge.
**Frame C — evidence (s05, frames 702–900, 00:23.4–00:30.0)** — data overlay
  Night-street photo (self-shot or licensed; no venue, recognisable people or brands) under ink scrim. Two horizontal
  StatBars on a shared "1×" baseline: "App opens 4×" amber, "Drivers up to 2×" teal (2nd series, labelled). Each grows over
  slow on "quadrupled" / "double" with a tick as it lands (~00:27.0, ~00:29.4). Headline "One concert night, 2015". Source
  small muted: "Hall, Kendrick & Nosko (2015) · Uber-authored, not peer-reviewed". "Growing them on the spoken word makes
  the growth the argument."
**System test — three unrelated subjects, no new tokens** ("a design system is only real if it handles subjects it wasn't
  designed for"):
  - Microwave (physics): myth "inside out"; microwaves penetrate ~2.5–3.8 cm (Centre for Food Safety HK 2010). Potato
    cross-section, amber band ~3 cm ("Microwaves heat this layer"); white arrows creep inward over slow ("Conduction does
    the rest") — on that beat arrows take amber, band drops to grey (**amber moves to whatever matters now**). Myth named
    once as kinetic type "Inside out? No."
  - London day length (astronomy, REAL DATA author computation NOAA equations 51.5074° N, −0.833°): 7 h 49 min on 21 Dec
    2026, 16 h 38 min on 21 Jun 2026. White data line (one series → no teal), amber only for the two key numbers, muted
    scaffolding, zero baseline y 0–18 h, no legend, source line. Monthly table (21st): Jan 8h38, Feb 10h26, Mar 12h16, Apr
    14h17, May 15h55, Jun 16h38, Jul 15h55, Aug 14h14, Sep 12h15, Oct 10h18, Nov 8h34, Dec 7h50 (almanac 7h49).
- **"Without a system" anti-example** (constructed, not recorded model output) from prompt "make it look modern and
  cinematic": purple-pink gradient, green cars; light bg + red "2.1×" badge; 3D pie with drop shadow, third typeface, no
  source; zoom blur/glitch/spin transitions; captions at y = 1700 under description panel. **Five failures:** (1) colour roles
  change; (2) multiplier badge breaks factual guardrail; (3) pie moves comparison from position to angle; (4) missing source
  line removes honesty; (5) three transitions spend attention on novelty. (+ captions under UI.) Fix = identical colour roles,
  one type system, shape "Price ↑" tag, bars on shared baseline, source line in every fact scene, one transition, captions on
  safe baseline. **"Consistency is sameness of meaning, not of decoration."**

### 4.13 Frame-as-specification (pp.176–177)
- BEFORE prompt: "Make the opening scene eye-catching and cinematic, with modern colours and energetic motion, showing surge
  pricing." AFTER mapping: "eye-catching" → subject moving at frame 0; "cinematic" → nothing (no camera move serves this
  scene); "modern colours" → colour roles; "energetic motion" → named tokens tied to words.
- **Frame card format (reuse):**
| Field | Frame s01, the hook (00:00.0–00:07.6) |
|---|---|
| Scene family | Diagram |
| On-screen text | "Surge pricing broke for 26 minutes" (≤ 60 characters) |
| What is drawn | 3×3 street grid in muted; amber request circles on centre cell; three teal car squares at edges, one labelled "cars"; small muted source line under grid |
| What moves, on which word | Frame 0: dots already popping (springPop, stagger 4). On "Only one in four": "1 in 4 requests got a car" appears, "1 in 4" hero amber; links draw over base; unmatched dots fade to muted over slow |
| The one amber element | The request dots, then "1 in 4" |
| Sounds | Six ticks by 00:01.4; a thud on "one"; whoosh into next scene |
| Stills to check | Frames 0, 45, 140, 220 |
- **storyboard.json entry** (ILLUSTRATIVE not executed; verify with `npm run validate` once schema exists):
  ```json
  { "sceneId": "s01", "family": "diagram", "window": [0.0, 7.6],
    "onScreenText": "Surge pricing broke for 26 minutes",
    "visual": "3x3 street grid (muted 2px) centred in safe box; amber request circles 24px clustered on centre cell; 3 teal car squares at edges, one labelled 'cars'; source line (small, muted) under grid",
    "motion": "frame 0: dots already popping (springPop, stagger 4); 00:04.2 add line '1 in 4 requests got a car' ('1 in 4' hero, amber); links draw to 1 in 4 dots over base; unmatched dots fade to muted over slow",
    "sfx": ["tick x6 00:00.2-00:01.4", "thud at 'one' ~00:04.6", "whoosh 00:07.47"],
    "stillsAt": [0, 45, 140, 220] }
  ```
  `stillsAt` tells the reviewer exactly which frames to render and inspect. Note whoosh at 7.47 s = 4 frames before the
  7.6 s scene end (sound leads the wipe).

### 4.14 The five visual roles (pp.178–180) — all "illustrative until Chapter 9 builds it" = UNTESTED
Five roles → **one new skill + one reviewer subagent**; five agents would each reload the same brand rules (§9.4.3).
| Role | Fulcrum home | Runs | Hands off to |
|---|---|---|---|
| Brand Systems Designer | One-off procedure in `docs/decisions.md` (plan mode), then **frozen** | Set-up; versioned changes (v1.0 → v1.1) | All skills (read-only) |
| Visual Director | `visual-director` skill | Per video, after script approved (Gate 2) | `scene-builder`; you at key-stills checkpoint (Gate 3) |
| Layout Designer | Part of `visual-director` + fixed layouts per scene component | Per scene | `scene-builder` |
| Motion Director | `brand.md §Animation` + storyboard `motion` field | Per scene | `scene-builder`, `audio-director` |
| Brand Consistency Reviewer | `qa-reviewer` subagent + `scripts/qa.ts` | After draft render | You at final checkpoint (Gate 4) |
Inputs / outputs / pass criteria:
- **Brand Systems Designer** — in: promise, audience, 2–3 reference subjects, accessibility thresholds. Out: `brand/brand.md`,
  `brand/tokens.ts`, logo specs, reference stills. Pass: every colour has a role and passes 4.5:1; every size has a job;
  **three unrelated subjects need no new tokens.**
- **Visual Director** — in: `script.json`, `brand.md`, `references/scene-families.md`. Out: `storyboard.json`. Pass: visuals
  show the named mechanism; subject moves at frame 0; on-screen text ≤60 chars; one amber element per scene.
- **Layout Designer** — in: scene family + on-screen text. Out: layout within fixed regions. Pass: essentials inside safe
  box; left edge x = 64; charts ≥400 px tall.
- **Motion Director** — in: timed words + mechanism step. Out: beats keyed to words, token names only. Pass: all motion
  representational; nothing flashes >3×/s; transitions only at topic changes.
- **Brand Consistency Reviewer** — in: contact sheet, stills, brand.md, reference stills. Out: `qa-report.json` with
  `visual.review`, `a11y.contrast`, `layout.safeArea`, `a11y.flashing`. Pass: nothing `fail`; deviations listed by frame.
- Why: reviewer gets fresh context ("a reviewer that did not build the scenes is less likely to see what it expects to
  see"); Brand Systems Designer not a permanent skill ("a brand redesigned on every run is not a brand").
- **visual-director SKILL.md core (ILLUSTRATIVE, not executed; verify via `/visual-director why-surge-pricing` + `npm run
  validate`):**
  ```
  ---
  name: visual-director
  description: Turns an approved script.json into storyboard.json using Fulcrum's seven
  scene families and tokens. Use after Gate 2, before scene-building.
  ---
  Read videos/$0/script.json, brand/brand.md and references/scene-families.md.
  For each script segment, choose ONE scene family. Justify it in one line:
  which step of the mechanism does this picture show?
  Rules:
  - Frame 0 shows the subject already moving. No title cards, no logos.
  - Use colour roles from brand.md only: amber marks the ONE element to notice
    now; paper = objects; muted = context; teal = second data series or
    category, always directly labelled; red = cost/problem, large only.
    Every colour difference is also a shape or label difference.
  - Motion must be representational: name the mechanism step each movement shows.
    Use token names (fast/base/slow, springPop, stagger), never raw durations.
  - On-screen text <= 60 characters; at most one amber word per scene.
  - Any scene stating a fact carries claimIds and a source line.
  - Charts: position or length on a shared zero baseline; direct labels.
  - Never show a rider-facing price multiplier as today's interface.
  Write videos/$0/storyboard.json, then list stillsAt frames for Gate 3 review.
  Stop. Do not build scenes.
  ```
- USE IT: replace each adjective with a token, a scene family, a rule tied to narration, or a frame to inspect.

### 4.15 When things go wrong (p.180)
| Symptom | Likely cause | Fix |
|---|---|---|
| Captions hidden behind buttons | Designed on editor canvas, not under overlay | Overlay real screenshots at QA; consider v1.1 bottom inset 672 px |
| Viewers confuse dots | Colour alone carries meaning; amber/red confusable under CVD | Add shape + direct labels; simulate deuteranopia |
| Videos drift apart in look | One-off colours/sizes typed into scenes | Only worksheet names; grep for literals outside brand/ |
| Chart unreadable at phone size | Too short, or area/angle encoding | ≥400 px; position/length on zero baseline |
| Busy motion explains nothing | Decoration; several transitions | Ask "which mechanism step?"; delete what fails |
| Text before/after its word | Timings estimated, not aligned | Re-time from `words.json` (Ch 6) and re-validate |
| Brand drifts over months | brand.md edited per video | Freeze; change only by a versioned decision |
| Fact without a source | Source line optional | Require it for fact-bearing scenes |

### 4.16 Checklist (p.181) — directly usable as visual QA
- [ ] Every colour has one role, passes 4.5:1 vs its background, and is paired with a shape or label difference.
- [ ] Only one element amber at any moment; teal always directly labelled.
- [ ] All text sizes from the six-step scale; nothing that must be read below 28 px.
- [ ] Essentials inside safe box, checked against real interface screenshots.
- [ ] Caption lines ≤180 wpm; ≤1 amber word per caption block.
- [ ] Frame 0 shows the subject, already moving.
- [ ] Every movement shows a mechanism step and arrives on its word; nothing flashes >3×/s.
- [ ] Charts: position/length on zero baseline, ≥400 px tall, directly labelled.
- [ ] Every fact-bearing scene carries a source line; illustrative data labelled "Illustrative data".
- [ ] One transition type, used only at changes of topic.
- [ ] No third-party logos, interface replicas or likenesses.
- [ ] New frames compared with reference stills at key-stills and final-render checkpoints.

### 4.16 Exercise + brand worksheet (pp.181–184)
Exercise (60–90 min, no code): 13 steps — copy worksheet; Part A; 4–6 colours with roles; contrast-check each text/bg
pair, record ratio, swap any <4.5:1; run CVD simulator, write shape/label for look-alike pairs; Part C six sizes ≥28 px;
Part D timings + one transition; Part E never-list; one frame card per topic (3 topics from different fields: a mechanism,
a data story, an everyday myth); check cards against B–E; list "Gaps".
Pass: (a) every colour one role + 4.5:1; (b) cards use only worksheet names; (c) each card's motion names the mechanism
step; (d) frame 0 moving subject every time; (e) a second person could draw each frame from the card alone.
Typical mistakes: colours for mood not role; two amber elements in one frame; eight type sizes with overlapping jobs;
"dynamic"/"cinematic" in motion row; no source line on a factual frame.

**Brand worksheet template (Fulcrum example values):**
- **Part A Who you are:** Name (Fulcrum) · Promise (How things actually work) · Tagline ("How things actually work.") ·
  Signature (the amber full stop).
- **Part B Colours (one role each):** `Name and colour | Role | Contrast on background` — ink #0E1726 background n/a;
  paper #F4EFE6 objects/main text 15.7:1 on ink; signal #FFB020 the one thing to notice now 9.8:1; flow #1FB5A8 second
  data series, always labelled 7.0:1; alert #E5484D cost/problem, large only 4.6:1; muted #8A94A6 context: labels,
  gridlines, sources 5.9:1. + "Look-alike pairs under colour blindness, and what tells them apart" (Fulcrum: amber and red;
  red is always an arrow-shaped tag with a label).
- **Part C Type:** `Name | Size | Job` — hero 128 one number per scene; h1 96 the claim; h2 64 scene headline; body 48
  captions; label 36 diagram labels; small 28 (floor) source lines. + Typefaces line.
- **Part D Motion, layout, sound:** Timings (fast 8, base 15, slow 24, stagger 4) · Easing (ease smooth stop, springPop
  small bounce) · The one transition (signalWipe, 15 frames) · Safe area T/B/L/R (224/424/64/160) · Fixed layout (headline
  top, visual middle, source beneath, captions on baseline) · Sound cues (whoosh, tick, thud, sting; no music by default).
- **Part E "Never" list:** two amber elements at once · teal without a direct label · a colour or size not on this sheet ·
  a fact without a source line · a rider-facing price multiplier (topic guardrail) · decorative motion.
- **Part F Frame card (one per topic):** Topic and scene family · On-screen text (≤60 chars) · What is drawn (names from
  B–C only) · What moves, and on which word (names from D) · The one amber element · Source line · Stills to check.
- **Gaps** line.
- Studio: worksheet → `brand/brand.md` + `brand/tokens.ts` (Ch 8); frame cards → `storyboard.json` entries (Ch 5). Keep the
  sheet as human-readable source.

---

## CROSS-CUTTING: studio artefacts proposed in Ch 3–4 (with test status)

Gates/checkpoints: **Gate/Checkpoint 1 = facts** (research.json approved) · **2 = hook + script** · **3 = key stills** ·
**4 = final render**. All Ch 9 builds are described as "not yet re-tested" in these chapters.

| Artefact | Type | Inputs → Outputs | Status (as of Ch 3–4) |
|---|---|---|---|
| `researcher` | subagent (called by research-fact-check) | topic brief → `videos/<slug>/research.draft.json` (claim, quote, url, sourceType, accessed, verification; misconception candidates) | UNTESTED spec (Ch 9) |
| `research-fact-check` | skill + human Gate 1 | research.draft.json → `research.json` (confidence, onScreenAllowed, caveat; excluded[]; illustrative[]) | UNTESTED |
| hook writer | (Ch 1/5) | research.json → `hooks.json` | referenced only |
| `scriptwriter` | skill (stage 1 = Explanation Architect; inner step = Analogy Designer) | research.json + hooks.json → `script.json` (segments: purpose, claimIds; postCaption; mapping cards in segment notes) | UNTESTED; instruction excerpt illustrative |
| `script-reviewer` | subagent, fresh context | script.json + research.json + hooks.json → `qa/explanation-review.json` (slug, chain, findings[segmentId, check, issue, severity, suggestedFix], verdict) | UNTESTED; 1 revision round then Gate 2 |
| Brand Systems Designer | one-off plan-mode procedure in `docs/decisions.md`, then frozen | promise, audience, ref subjects, a11y thresholds → `brand/brand.md`, `brand/tokens.ts`, logo specs, reference stills (one per family in `brand/`) | tokens TESTED in prototype; procedure illustrative |
| `brand/tokens.ts` | file | — | TESTED (prototype `src/brand/tokens.ts`) |
| Components SafeArea, Captions, signalWipe | Remotion components | tokens → drawn elements | TESTED |
| Components SourceLine, PriceTag, StatBar | Remotion components | tokens | SPECIFIED, NOT BUILT |
| Seven scene templates | Remotion | typed props from `spec.json` | data-overlay family tested (frame 470); rest illustrative |
| `visual-director` | skill | script.json + brand.md + references/scene-families.md → `storyboard.json` + stillsAt for Gate 3; stops before building | UNTESTED (SKILL.md excerpt illustrative) |
| `scene-builder` | skill | storyboard.json → scenes + render; instructions forbid literals | Ch 8/9 |
| `audio-director` | skill | motion beats → sound cues | referenced (Ch 6) |
| `qa-reviewer` | subagent, fresh context (Brand Consistency Reviewer) | contact sheet, stills, brand.md, reference stills → `qa-report.json` visual.review | UNTESTED |
| `quality-reviewer` | skill running scripts/qa.ts at final-render checkpoint | render → qa-report | Ch 9 §9.7.2 |
| `scripts/qa.ts` | script | render → `qa/qa-report.json`: `timing.captionRate` (≤180 wpm/line), `layout.safeArea` (warn under v1.0; 50%-opacity UI overlay still), `a11y.contrast`, `a11y.flashing` (≤3/s), `facts.claims` (every number has approved claimId), hex-literal grep outside brand/ | Ch 9; untested here |
| Storyboard schema validator | `npm run validate` | rejects on-screen text >60 chars, scenes <30 frames | Ch 8; prototype checks 60-char cap automatically |
| CLAUDE.md rule 1 | rule | "Never hardcode colours, fonts, sizes or durations. Import from src/brand/tokens.ts." | TESTED prototype rule |
| CLAUDE.md rule 9 | rule | "Every on-screen number or claim cites a claimId from research.json that Gate 1 approved." | Ch 9 |
| Misconception rule | brand voice + research field + reviewer | "names one specific wrong belief once, in the first third… Never repeat the myth for effect." | Ch 9 |
| `docs/decisions.md` | file | versioned brand decisions (e.g. "tokens v1.1?") | proposed |
| `words.json` | file (Ch 6 forced alignment) | word timestamps → re-time captions/motion | Ch 6 |

## CROSS-CUTTING: evidence classification quick list
- **REAL DATA:** Mayer principle medians (lab upper bound) + independent meta-analyses; seductive details; animation
  meta-analyses (Höffler & Leutner; Berney & Bétrancourt); refutation g 0.41; Rozenblit & Keil; tappers (secondary);
  retrieval g 0.50; safe-area comparison (but sources secondary/composite); palette contrast + CVD simulation (author
  computation); Cleveland & McGill / Heer & Bostock; London daylight; prototype stills 142/470/600; tokens file values.
- **ILLUSTRATIVE / ORIGINAL (untested):** 4-slot rule of thumb (inference); 120-word split; five-question filter; 7-step
  order; all three side-example scripts; analogy mapping card; explanation team & all Ch 9 artefact specs; caption sizes vs
  BBC (Fulcrum below BBC → warn); style ratings; three-register rule; brand steps; master frames A–C; frame card/
  storyboard entry; visual-director SKILL.md; "without a system" frames (constructed).
- **Debunked / don't cite:** "goldfish attention span" (test case), "colour raises recognition 80%", "blue builds trust",
  "brand consistency +23% revenue", "redundancy means no captions".

## Actionable upgrade candidates for the pipeline (my synthesis)
1. Add a planning stage before script lines: objective ("After watching, the viewer can explain…"), misconception (viewer's
   words), 3–6 link causal chain + counterfactual, five-question filter with SAY/SHOW/LABEL/POST CAPTION/CUT, word budget
   W = d×r÷60 (stop if SAY doesn't fit). Store `claimIds` per segment, `postCaption`, `excluded`.
2. Analogy mapping card required for any analogy; default to animating the mechanism instead.
3. Fresh-context script reviewer with blocker/minor rubric, one revision round max.
4. Token file with role comments + contrast ratios; grep-for-literals lint (hex/px outside brand/).
5. QA checks: caption rate ≤180 wpm per line; safe-area overlay at 50% with real UI screenshots (warn); WCAG contrast
   ≥4.5:1 text / 3:1 graphics; flash ≤3/s; one amber element per scene/≤1 amber word per caption block; on-screen text
   ≤60 chars; scene ≥30 frames; charts ≥400 px, zero baseline, direct labels; source line on every fact scene; "Simplified"/
   "Illustrative data" labels; tick density ≤4 per 1-s window.
6. Storyboard entries as frame-spec (family, window, onScreenText, visual, motion keyed to words, sfx, stillsAt) — no
   adjectives; visual-director justifies each scene with the mechanism step; reference stills per scene family for Gate 3/4.
7. One transition only (wipe led by accent bar, 15 frames, whoosh 4 frames early); camera = 1.05→1.10 scale/pan only.
8. Captions: spoken words bright, upcoming words muted; time to forced-alignment words; BBC 3.9–4.5% line height as the
   reference (Fulcrum 48 px is below it).
9. Style choice: three registers (primary mechanism style + one evidence register + kinetic type for turns); avoid styles
   needing fresh 3D/custom assets per topic; validate the system on three unrelated subjects with no new tokens.
