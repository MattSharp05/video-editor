# Notes A — The Explainer Playbook, lines 1–5437
Front matter, Introduction, Ch 1 "The Psychology of Hooks" (pp. 24–60), Ch 2 "The Science of Retention & Pacing" (pp. 61–102).
Page numbers = book's running-footer page numbers. "pX" = page.

---

## 0. Front matter and conventions (pp. 1–9)

**Evidence tags used everywhere (p3, p17):**
- REAL DATA = chart from published research/official figures, source underneath or in chapter notes.
- ILLUSTRATIVE = invented example/model for teaching; not a measurement. Covers everything about the practice studio Fulcrum, its videos and hypothetical numbers.
- TESTED = code/step that actually ran and passed in the book's test studio (**Remotion 4.0.539, November 2026**). A TESTED block is byte-for-byte identical to a file (or continuous excerpt) from a prototype that was installed, checked and rendered to MP4; label gives the file path.
- UNTESTED = written carefully but not run; always has a "How to check it yourself" line.
- Box types: "In plain English" (What is it / Why does it matter / How does it work / What do I do / What should happen / What if it fails — a 6-question explainer format), "● Beginner path", "◆ Going deeper", "USE IT", "WATCH OUT", "MYTH CHECK", "TRY IT", "IN YOUR STUDIO" (where a principle will live: file, skill/check, chapter that builds it).
- Testable hypotheses are always called hypotheses, never findings (p17).
- Two standing warnings for science chapters (p17): (1) most learning research is classroom/lab, longer lessons, paid participants — say so when applied to feeds; (2) where no good evidence exists (ideal hook length, universal cut rate, "eight-second attention span") say so rather than invent a number.
- Everything checked November 2026; check official pages before relying on price/command/platform rule (p4).

**Book structure (pp. 2, 5–9):** Part I Science (Ch1 Hooks, Ch2 Retention & Pacing, Ch3 Explaining), Part II Craft (Ch4 Visual/Motion/Brand, Ch5 Script & Creative Direction, Ch6 Production Workflow — 25 stages, audio), Part III Studio (Ch7 Anatomy, Ch8 Build — 21 s prototype tested, Ch9 Skills/Agents/Components/Automation — 22 jobs, checkpoints, file formats), Part IV Business (Ch10 Growth/Platforms/Algorithms, Ch11 Monetisation, Ch12 Economics — 15 cost metrics). Forward refs worth knowing for the pipeline: §4.2 legibility/safe areas, §4.3.1 caption size/length/rate, §4.11 brand guide → enforceable rules, §4.14 five visual roles, §5.5 six structures, §5.9 master in 18 steps, §5.11 six creative roles, §6.4 25 stages, §6.7 audio worked example (Step 8 = music ducking), §6.9 efficiency/allowance, §7.7 rule-placement decision tool, §7.11 visual consistency system, §8.8 spec file + validation, §9.4 22 jobs, §9.7 hand-offs (§9.7.2 = hook/frame-0 rules), §10.8 metric definitions, §10.11 experiments, §12.4 cost metrics.

---

## 1. Introduction (pp. 10–22)

**Core argument:** Two disciplines must meet — creative craft (research, hooks, explanation, design, narration, pacing, sound, captions, publishing, honest analytics) and studio engineering (Claude Code project where craft decisions become reusable rules, building blocks and checks). Craft without system = hard to repeat, video 2 drifts from video 1 in colour/type/pacing/accuracy. System without craft = polished videos nobody finishes. "Home cook vs restaurant kitchen" (p11).

**Format scope (p10, p16):** 15–90 s vertical explainer, especially 30–60 s; Instagram Reels, TikTok, YouTube Shorts. 9:16, 1080×1920 px, screen a few inches wide, next video one swipe away, many watch muted; buttons cover right side, profile/caption text covers bottom (safe zones Ch4); platform decides distribution with unpublished weights (Ch10).

**Craft ↔ studio pairings (diagram p11):** Hooks → `hook-writer` skill; Explanation → `script-reviewer` subagent; Visual design → design tokens (colour, type, timing); Sound → `audio-director` skill; Analytics → experiment log (data contract). Left column craft items: Research, Hooks, Explanation, Visual design, Script, Sound, Distribution, Analytics. Right column: CLAUDE.md, Skills, Subagents, Claude Code hooks, Design tokens, Scene components, Data contracts, Render & QA.

**The 11 parts of an AI Studio (p12–13)** — "a well-organised folder, not a robot":
- THE TEAM: (1) Claude Code; (2) Rulebook CLAUDE.md (standing house rules read every session); (3) Skills (instruction cards, one job each; folder with SKILL.md, loaded only when needed); (4) Subagents (helpers with own desk/workspace, one narrow job e.g. research or independent review — "used sparingly"); (5) Hooks (Claude Code hooks: scripts that run automatically at set moments so a rule is enforced not just stated).
- THE LOOK: (6) Design system — tokens: colour, type, spacing, safe areas, timing ("a paint colour with a name"); (7) Scene components — React blocks rendered by Remotion.
- THE LINE: (8) Data files — claims, hooks, script, storyboard, scene plan (carry a video research→render); (9) Assets & licences — every image and sound logged with a licence record; (10) Render & review — four checkpoints you approve; (11) Feedback loop — analytics become experiments, not hunches.
- "And you": the director; Claude asks before changing files; you approve at each checkpoint.
- An AI studio IS: folder you own, your rules written once, reusable instructions and scenes, you checking at key moments. IS NOT: trained/fine-tuned model, generic chatbot or one enormous prompt, someone's template pack renamed.

**Seven-step teaching loop (p15):** Principle → Evidence → Explanation → Original demonstration → Practical implementation → Evaluation → Improvement. Example applied to one hook principle: Principle "information gaps raise curiosity" → Evidence Kang 2009 → Explanation why a gap pulls a scroller → Demo H1 "the 26-minute outage" → Implementation `hooks.json` promise check → Evaluation skip rate, pre-registered test → Improvement revise the hook-writer rule. (Useful as a template for how any new rule enters the pipeline: rule + evidence + check + metric + revision path.)

**Two creative approaches (p16–17):** Animated/diagram-led (drawn shapes, diagrams, moving graphs, vector illustration, kinetic typography, **simple 3D**, step-by-step mechanisms) — best for invisible/abstract processes. Photographic/editorial (licensed photos, archive, product shots, financial data, documentary footage annotated with labels, callouts, charts) — best where credibility depends on the real world. "Most good videos use both: diagram for the mechanism · photo + chart for the evidence."

**Four checkpoints (p18–19)** — nothing moves on and no money is spent until approved; publishing is always a manual step:
1. Stage 1 Research (facts + sources) → CHECKPOINT 1 "You check the facts" before hooks or script. (Gate 1 in Ch9.)
2. Stage 2 Hook & script (words + payoff) → CHECKPOINT 2 "You approve hook + script" before paid voice or render. (Gate 2.)
3. Stage 3 Storyboard (frames + look) → CHECKPOINT 3 "You approve the look" before audio and full render. (Gate 3.)
4. Stage 4 Render & QA (voice, sound, QA) → CHECKPOINT 4 "You watch the final cut on a phone, before publishing."

**Running example (p18–20):** "Why does Uber surge pricing happen?" — 49.2 s, 131 words (Ch2), 12 chapters' worth of stages. Misconception: app flicking on a higher price to squeeze you. Mechanism: one price doing two jobs (riders and drivers). Honesty: key measurements from an Uber-economist co-written, non-peer-reviewed study → video says so on screen and in narration; since 2016 most US riders see an upfront price, not a multiplier → video never shows a multiplier as today's app screen. Ch8 = 21 s prototype (tested); Ch9 shows why Checkpoint 1 would stop that prototype, builds full video. Per-chapter: Ch1 hook H1×V1; Ch2 49.2 s/131 words; Ch3 misconception + cause chain; Ch4 frames + design tokens; Ch5 research→script→board; Ch6 voice and sound plan; Ch10 publish plan + pre-registered test; Ch11 asset licensing note; Ch12 cost per video.

**Fulcrum brand (p19):** fictional practice studio, tagline "How things actually work." Small palette where each colour has a fixed meaning; two openly licensed typefaces; lever-and-fulcrum logo; a **sign-off sound**; folder structure, skills, subagents, agreed file formats handing work stage to stage. Studio palette is **amber and teal** (printed in book as yellow and white); yellow/amber = demand (requests), white/teal = supply (cars) (p45, p54). "Fulcrum is a template, not a product."

**The one real video (p20):** Spare Thought Studio Reel on how supermarket anti-theft gates work; made with a third-party AI-agent pipeline, NOT Fulcrum; n = 1, platform-defined unaudited numbers; appears Ch1, 4, 6, 10; never treated as proof.

**Requirements (p10):** Ch1–6 no software. Ch7–9 need computer (≥4 GB RAM), paid Claude plan (Pro $20/mo or $17/mo yearly as of 2 Nov 2026; Max, Ultra, Team, Enterprise, API also), Node.js, git, ffmpeg, Remotion (free for individuals/orgs ≤3 people). Paid voice optional (Ch6 compares). ~90-day roadmap at a few hours/week. Rule of thumb: "a reliable simple studio beats an elaborate unreliable one" — build simple studio (Ch8) before automating (Ch9).

**Not covered (p21):** training/fine-tuning, long-form YouTube, live, podcasting, AI agency manual. No guarantees of views/income.

---

## 2. Chapter 1 — The Psychology of Hooks (pp. 24–60)

### Core argument
A hook is a promise: "stay, and you'll find out something worth knowing." Opening has two jobs — (1) STOP (catch the eye in the very first frame), (2) PROMISE (open a question the viewer wants answered) — then the rest of the video has one: PAY OFF (answer clearly and honestly). "A hook is only as good as the payoff that keeps its promise." Popular hook statistics are untraceable or about ads; lab mechanisms (curiosity, surprise, attention) are usable to *generate* options, which are then *tested* (Ch10). Clever wording is fine-tuning; the idea and the first frame do the heavy lifting. (p25, p30)

**Verbal hook** = first one or two sentences of narration, roughly first ~5 s, plus any big on-screen text. **Visual hook** = frame 0 (very first frame, before anything moves) up to ~2 s; for some viewers frame 0 is the only frame they ever see. Both must make sense alone: muted viewers get only picture; listeners who glance away get only words. (p25)

**Eight terms (p26):** Information gap; Open loop (raised early, answered later; the hook opens it); Payoff; Promise (what the hook commits the video to, intended or not); Bayesian surprise (how much something changes expectations — predicts where eyes go); Hook matrix (verbal × visual grid); Clickbait (promise bigger than or different from delivery); Frame 0.

### The eight principles (pp. 26–33)
General caveat: borrow the *direction* of effects, not their *size* (p26).
- **P1 Curiosity strongest when we almost know the answer** (p26–27). Loewenstein 1994 info-gap; needs a "priming dose". Kang et al. 2009 (19 students, 40 trivia Qs): inverted U, fitted peak at **0.46 confidence** ("about half sure"); curve = 0.49 − 0.39P + 4.77P(1−P); curiosity–uncertainty r = .44; each SD of curiosity ≈ +3.7 s willingness to wait (answers 5–25 s). REAL DATA, lab. Wade & Kidd 2019 (87 online): curiosity tracks *felt* closeness (r = .23) more than actual (r = .09), ~5% variance; didn't re-find the peak. USE IT: pick a gap the viewer can feel the edges of ("Why does a ride cost more exactly when everyone needs one?" vs "What is the price elasticity of ride-hailing supply?").
- **P2 An open question helps people remember the answer** (p27–28). Gruber, Gelman & Ranganath 2014 (14 s waits): recall 70.6% vs 54.1% immediate (+16.5 pts), 45.9% vs 28.1% one day (+17.8); incidental faces +4.2/+4.0 pts. REAL DATA. Marvin & Shohamy 2016 (65 people, ~1 week): curiosity predicted choosing to wait (OR 4.93); answers more interesting than expected remembered better (OR 1.19 per unit prediction error). Two rules: a question the video answers is a learning device not just bait; **payoff should be at least as good as the promise, ideally better**; overselling guarantees a disappointing surprise.
- **P3 Asking for a guess raises curiosity; surprise does the teaching** (p28–29). Brod et al. 2018: predicting first improved learning vs judging answers; pupil surprise response only after predicting. Vogl et al. 2020 (3 studies): surprise and curiosity predict further exploration. **Condition: surprise helps only when resolved**; unexplained surprise = confusion. 4-step "predict first" flow: Ask for a guess ("What share got a car? Hold your guess.") → viewer commits privately → **reveal fast (within ~2 s)** → explain.
- **P4 The eye goes where things change** (p29). Itti & Baldi 2009 (50 clips, 8 observers): surprising regions predict gaze better than intensity contrast (ROC ~0.7 vs 0.6; chance 0.5, human ceiling ~0.8). In random 1–3 s fragments, gaze clustered right after each cut — cuts reset where people look; does NOT show they help understanding. Motion *onset* grabs attention, ongoing motion largely ignored (Abrams & Christ 2003); moving/looming (growing) objects capture attention, receding don't (Franconeri & Simons 2003). Millisecond effects — explain a glance, not a decision to keep watching. Illustrative frame-0 designs: ✓ "one region changes" (eye lands on dots), ✕ "everything moves" (nothing stands out), ✕ "logo sting" (moves, says nothing). USE IT: put the subject where the picture changes unexpectedly; a map already filling with dots at frame 0, not a logo sting.
- Section 1.2 takeaways: aim for the half-known; payoff ≥ promise; predict-first only if reveal + explain fast; frame 0 shows the subject, changing in one place.
- **P5 Question hooks aren't better by default; clickbait has a cost** (p30–31). Lai & Farbrot 2014 Norwegian field tests: self-referencing question headlines reportedly +175% clicks in first test, but confounded, clicker n unreported (figure via BPS Research Digest). KQED/Landrum 2019 mock feed: clicks barely differed, question headlines rated less credible, more often mistaken for satire/fake news. Scacco & Muddiman 2020: plain summary headlines beat some curiosity-style ones (abstract only checked). Robertson et al. 2023 (12,448 Upworthy tests): each negative word +2.3% relative CTR, each positive −1.0%; sadness +0.7%/SD, fear −0.7%, joy −0.9%, anger 0.0 (ns, p=.666); baseline 1.39% → ~1.42% per negative word. REAL DATA. Molyneux & Coddington 2020 (~480): clickbait didn't significantly lower credibility but lowered perceived quality for one of two stories by 0.11 on 5-pt scale. "Small, but only ever in one direction." Implication: wording moves clicks by single-digit *relative* %; a question earns its place only when **specific, self-relevant and answered in the video**. Fulcrum bans "You won't believe what happens next" outright.
- **P6 Strong emotion predicts sharing, but clicks and shares differ** (p31). Berger & Milkman 2012 (6,956 NYT articles): anger +34%/SD, awe +30%/SD for most-emailed; practical value helped, sadness hurt (read off figure). Instagram treats **sends** as a ranking signal (Ch10). USE IT: honest registers — awe about a mechanism, practical value ("You'll know why your fare jumped"); manufactured anger is not.
- **P7 Easy-to-read, "you"-relevant openings help, within limits** (p32). Alter & Oppenheimer 2009 fluency → favourable + judged more likely true. Self-reference memory effect couldn't be checked at source → "use you" is a rule of thumb. Upshot: readable frame-0 text, plain words, "you" only where it's true.
- **P8 Famous hook stats describe ads, not explainers; some are myths** (p32–33):
  - "1.7 s" = Facebook 2016 average time per feed item on mobile (2.5 s desktop), method unpublished; not an attention span or hook length.
  - "63% hook in 3 seconds" = TikTok 2020 guide: >63% of highest-CTR *auction ads* show key message/product in first 3 s; no sample size or base rate.
  - "8 s, shorter than a goldfish" = 2015 Microsoft Canada marketing report citing a stats website whose sources didn't contain it. MYTH: "Don't cite it, even as a joke."
  - **There is no evidence for an ideal hook length.** 3-second convention reflects how platforms count views + habit. A hook takes as long as it takes to open a specific gap and signal the answer is coming; skip rate and retention data decide (Ch10).
- 1.3/1.4 takeaways: question hooks not better by default and can cost credibility; fix idea + first frame first; clickbait cost small but always negative; never promise more than you pay off.

### 1.5 The eight hook decisions (p33) — table to reuse
| Decision | Options | Choose this when… | Why |
|---|---|---|---|
| Statement or question? | Statement · question · refutation | See decision rule below | Mixed evidence (P5); refutation in Ch3 |
| How specific? | Generic · a named object, place or number | Always specific | Rule of thumb (P1) |
| What does frame 0 show? | Subject moving · text · a person · a brand sting | The subject, already moving, where the change happens | P4 |
| How big is the promise? | Answerable here · bigger than the video | Only what the payoff can keep | P2, P5 |
| Which emotion? | Awe · practical value · stakes · outrage | Awe, practical value or honest stakes; never manufactured outrage | P6 |
| Do words and picture match? | Same · different | Same thing, same moment (= temporal contiguity, Ch3) | Ch3 |
| How long? | Set by content | Usually one or two sentences | No valid optimum (P8) |
| What do you test? | Verbal swap · visual swap · both | One change at a time | Ch10 |

**Statement-or-question decision rule (p34):** What does your research give you?
- A dated, surprising fact → lead with it as a statement; let the picture show it (e.g. H1).
- An everyday experience → ask the specific question that experience raises (e.g. H2).
- A wrong belief people hold → name it once, then contradict it (e.g. H3).
- None of these → you don't have a hook yet; go back to research (Ch5).

### 1.6 Thirteen verbal hook techniques (pp. 34–38)
Grouping (book's own, for browsing): OPEN A GAP = T1, T2, T8, T13; SURPRISE = T4, T5, T9, T10; CORRECT/PREDICT = T3, T7; REVEAL/RELATE = T6, T11, T12.
Each card: how it works · weak · strong · must deliver · misleads when · evidence. All examples ILLUSTRATIVE. Claim codes (F01…) refer to approved facts in research file.

| # | Name | How it works | Strong example | Must deliver | Misleads when | Evidence |
|---|---|---|---|---|---|---|
| T1 | Specific gap question | Names a gap the viewer half-feels and signals the answer | "Why does cutting an onion make you cry, when a whole one on the counter never does?" (weak: "Ever wondered about onions?") | cutting, two enzymes, a gas | answer is "nobody knows" or never comes | Kang 2009, Gruber 2014; question headlines mixed |
| T2 | "You almost know this" | Reminds viewers they do this often so the gap feels close | "You tap your card at the till all the time. So where does a card with no battery get its power?" | reader's field powering the coil | the "you" claim is false for much of the audience | Wade & Kidd 2019 felt closeness |
| T3 | Refutation | States the viewer's wrong belief, then calls it wrong at once | H3: "Surge pricing feels like the app squeezing you. But when it switched off one night, most people got no car at all." | mechanism, and what is fair in the complaint | belief is a straw man or contradiction overstates | Schroeder & Kucera 2022; Ch3 |
| T4 | Dated, startling number | Concrete number + specific event, for surprise and stakes | H1: "New Year's Eve, New York: surge pricing broke for twenty-six minutes. Only one in four ride requests got a car." (F01, F02) | mechanism, and that source is company-authored | number loses caveats or is rounded into drama | Itti & Baldi 2009; concreteness = rule of thumb |
| T5 | Counter-intuitive claim | Contradicts intuition so the viewer's prediction fails | "Your contactless card has no battery. The shop's reader powers it, through the air." | induction, simple enough to repeat | counter-intuitive only via slippery phrasing | Vogl 2020; Brod 2018 |
| T6 | Hidden mechanism | Points at something happening out of sight inside a familiar object | "The moment your knife cuts an onion, two enzymes start making a gas, and it drifts up to your eyes." | two-enzyme chain, visualised | simplified until false ("onions release acid") | P1; rule of thumb |
| T7 | Predict first | Asks for a guess so answer tests the viewer's belief | "When surge pricing broke on New Year's Eve, what share of ride requests got a car? Hold your guess." | the number within ~2 s, then the reason | reveal held to the end to force watch time | Brod 2018; untested in feeds |
| T8 | Everyday experience, explained | Opens on recognised experience, explains it unexpectedly | H2: "Why does the same ride cost more exactly when everyone needs one?" (F08) | area-by-area trigger and both effects of the price | experience invented ("You've definitely been stranded…") | P1, P7 |
| T9 | The contradiction | Two true facts side by side that seem incompatible | "Surge pricing makes rides cost more. On one concert night, it also meant every request got a car." | two jobs of price, noting concert claim F07 is from Uber's own blog | one half is a marketing claim presented as independent fact | Resolvable incongruity: rule of thumb, unverified |
| T10 | Before and after | Two states of one thing; asks what changed | "A whole onion: no sting. One cut later: tears. What changed?" | enzyme reaction triggered by cutting | "after" is staged/exaggerated | P4 |
| T11 | Unusual comparison | Links unfamiliar thing to a familiar one, unexpectedly | "A contactless card is a radio with no battery, powered by the very signal it's answering." | the comparison, and where it breaks down | analogy implies something false and is never corrected | Analogies aid but can mislead (Ch3) |
| T12 | Honest stakes | Says what's at stake for real people | "On the busiest night of the year, a price decides who gets a ride home, and when it can't, a queue does." | both outcomes incl. fairness objection | stakes inflated or unsupported personal benefit promised ("Wait ten minutes and your fare will drop") | Berger & Milkman 2012 |
| T13 | Visual or verbal mystery | Shows something unnamed; identifying it becomes the gap | "This wire loop is inside the card in your wallet. It's why the card works without a battery." (weak: "Guess what this is!" over a blur) | coil's function | mystery lasts long enough to feel like a trick | Jepma et al. 2012 perceptual curiosity |

Weak examples worth keeping as anti-patterns: "Ever wondered about onions?", "Contactless payments are interesting.", "Most people are wrong about surge pricing.", "Surge pricing is really important.", "Contactless cards are clever.", "Onions have chemicals in them.", "Here's a fun fact about surge.", "Let's talk about ride prices.", "Surge pricing is complicated.", "Onions are different when you cut them.", "A contactless card is like magic.", "This affects everyone!", "Guess what this is!".

Two patterns without their own card (p38): **Forward reference** ("Here's why…") — mixed support; use only when it names its subject ("Here are the twenty-six minutes that showed what surge pricing does"). **Mistake framing** ("The common belief about surge pricing has one thing backwards") = refutation + small negative-word click benefit; name the error, never accuse the viewer.

**Skill-ready one-line instructions for references/hook-types.md (p53):**
- T1 One question naming a specific object and a contrast the viewer has experienced; answerable from approved claims.
- T2 Open with a habit the viewer repeats; ask about its hidden step.
- T3 State the wrong belief in the viewer's words; contradict it with one approved fact.
- T4 Lead with one approved number, with place and date, spelled as spoken.
- T5 State one true fact most viewers would predict wrongly; resolve it.
- T6 Describe an invisible process at a moment the viewer knows.
- T7 Ask for one numerical or binary prediction; reveal in the next sentence.
- T8 Describe the everyday experience in under 15 words; end with the specific "why".
- T9 Pair two approved claims that seem to conflict; do not resolve them in the hook.
- T10 Name states A and B in parallel phrases, then ask what changed.
- T11 Compare to one familiar object; record the analogy's failure point.
- T12 State a concrete consequence for a person; no "everyone".
- T13 Pair with a visual revealing a hidden part; name the object in the first sentence.

**IN YOUR STUDIO — promise rule (p38):** house rule in `brand/brand.md` (Hooks section) + field `promiseCheck` in each hook written by hook-writer; reviewer checks against script. Verbatim: **"Each verbal hook states, in promiseCheck, the script segment that pays it off. No payoff segment, no hook."** Built in §9.7.2.

### 1.7 Fourteen visual hook approaches (pp. 39–41)
Sound-off stat: industry survey 83% sound-off among US consumers, method unpublished (Verizon Media & Publicis 2019) → frame 0 must carry the topic alone.

**Four frame-0 rules (p39):**
1. Subject on screen and **already moving at frame 0**. No logo, no title card on black, no fade-in.
2. **One line of text, readable in under a second**, inside the safe area. Fulcrum hook text **≥ 96 px**; Ch4 sets position.
3. **One point of change.** If everything moves, nothing surprises.
4. Picture and words refer to the same thing at the same moment ("twenty-six minutes" over the outage, not a stock photo of a car).

All 14 are ILLUSTRATIVE original designs, none tested (p39).

| VH | Name | Frame 0 → first 2 s | On-screen text | Sound | Why it works | Main risk |
|---|---|---|---|---|---|---|
| 1 | Subject alive at frame 0 | Street grid; yellow request dots popping in around one block (4-frame stagger), three cars at edges | "Surge pricing broke for 26 minutes" | tick, ≤4/s | Surprise + motion in one region (lab) | Busy grid: keep the rest still |
| 2 | Unexpected scale | Card filling the screen; antenna coil glows round its edge | "There's an antenna in here" | soft rising hum | Novelty (rule of thumb) | Label it "Simplified" |
| 3 | Extreme close-up | Illustrated onion cells, one wall splitting; particles drift up | "This is why you cry" | faint crack | One specific change (RoT) | No gore-like textures |
| 4 | Moving comparison | Split: "Price can rise"/"Price frozen", same dots; cars glide in left, dots pile up right | two labels | whoosh | Visible difference (RoT) | Halves everything; test on a phone |
| 5 | Apparent impossibility | Card over reader, glow pulsing, battery icon crossed out; chip lights | "No battery. So what powers it?" | soft tone | Expectation violation (lab) | Must be resolved |
| 6 | Visual contradiction | Price tag climbing as cars stream in | "Higher price → more cars?" | tick per car | Prediction error (lab) | Second half must be true and sourced |
| 7 | Diagram reveal | Onion outline; two enzyme icons slide in; arrows draw cell → eye | "Two enzymes, one gas" | tick per label | Signalling (Ch3, lab) | Three labels maximum |
| 8 | Object transformation | Whole onion morphs into cut one over 24 frames; a wisp rises | "One cut. Then tears." | self-made knife sound | Before/after (RoT) | Can look gimmicky |
| 9 | Counter-intuitive data | "Completed rides" bar falls 100% → 25% | "Surge off → 1 in 4 got a car" | thud | Surprise (lab) | Source and date on the frame |
| 10 | Unusual framing | Night city from above; one district glows and intensifies | "Price rises here, not everywhere" | none | Region-specific change (lab) | Don't imitate an app's interface |
| 11 | Kinetic typography | Huge "1 in 4" slams in; counter 100% → 25% | the number | thud | Big-number salience (RoT) | Next scene must show the mechanism |
| 12 | Dramatic scale change | City view zooming to one block over 1.5 s | "One block. Too many requests." | whoosh | Looming captures attention (lab) | Start mid-zoom |
| 13 | Familiar object, seen differently | Card cross-section as engineering drawing; layers separate | "Your card, opened" | paper slide | Hidden mechanism (RoT) | No real brands or logos |
| 14 | Photo plus motion graphics | Licensed night street, dimmed; callout draws to taxi rank | "Requests > nearby cars" | tick | Signalling on real imagery (RoT) | Licence it; no identifiable people (Ch6, Ch11) |

**Faces (p41):** faces capture attention in labs; TikTok 2020 says 1 in 3 highest view-through ads "break the fourth wall" (no base rate). Face-to-camera openings suit on-camera creators; Fulcrum is diagram-led so doesn't use them. (Relevant to our avatar cut-ins: a face at the hook is defensible but evidence is ad-only.)

**TRY IT — Rescue a weak hook (15 min, p41):** pick half-understood topic → write lazy version ("Bread going stale, explained.") → find one surprising checkable fact, turn into specific question/statement → sketch frame 0 (what moves before you speak?) → check the promise (can the video answer it?) → write two more versions with different techniques.

### 1.8 Worked example: hooks for surge pricing (pp. 42–48)
Facts F01–F16 approved in Ch5 research file.
Verbal hooks: H1 (20 words) T4 dated number, F01, F02 — pays off "why a price failure meant fewer cars, not cheaper rides". H2 (12 words) T8, F08 — pays off "what triggers surge and what it does". H3 (22 words) T3 refutation, F01, F02 — pays off "why the squeeze belief is incomplete, and what the price is doing".
WATCH OUT: H1 and H3 carry caveat everywhere — F01/F02 from Uber economists' working paper + Uber blog, not peer-reviewed → **source line on screen from 00:00**.

Visual hooks: V1 moving map (VH1) — grid with yellow request dots filling one block, few cars; at 00:04.2 one dot in four links to a car, the rest pulse and grey out (CHOSEN; "shows the event the words describe"). V2 split screen (VH4) — "shows the answer before the question". V3 big number (VH11) — "readable sound-off; no mechanism yet". Frame-0 V1 text: "SURGE PRICING BROKE FOR 26 MINUTES"; source line "NYC, 1 Jan 2015, 1:24–1:50 am · Uber-authored, not peer-reviewed".

**3×3 hook matrix (p44) — reusable format.** Rows H1–H3, columns V1–V3; each cell one sentence fit + one sentence risk; fill: yellow = strong, white = mixed, grey = weak. "Design analysis, not a prediction." In-plain-English: if every box looks the same, hooks are too alike → rewrite one with a different technique.
- H1×V1: Same event, same moment; sets up payoff callback. Risk: caveat must be legible at frame 0. → CHOSEN
- H1×V2: Explains outcome before words pose it. Weak.
- H1×V3: Redundant with spoken number; no mechanism until scene 2.
- H2×V1: Words about cost, picture about requests. Mild mismatch.
- H2×V2: Answers visually in 2 s, before voice. Spoils the loop.
- H2×V3: Mismatch: "1 in 4" not in the words.
- H3×V1: Shows evidence as contradiction is spoken: most complete pairing for a misconception. → RIVAL
- H3×V2: Clearest visual refutation, but text-heavy.
- H3×V3: Number lands long before words; sound-off and sound-on viewers get different stories.
Rationale: choice H1×V1 (concrete gap on dated sourced event; V1 shows what words describe from frame 0; map returns in payoff scene where greyed dots form a queue; risk: needs caveat at 00:00). Rival H3×V1 changes **one thing only (the words)** so differences can be pinned on verbal hook. "This choice is a hypothesis, not a result."

**Annotated frame 0 (p45), 6 labelled decisions:** (1) subject on screen at frame 0; (2) one region changes, rest still; (3) one claim, readable in under a second; (4) source and caveat from 00:00; (5) safe area kept clear (text away from UI); (6) colour roles — yellow = demand, white = supply. No ride-app interface or branding.

**Storyboard conventions (p46):** 30 fps; narration starts at **00:00.2**; ~**160 wpm**; **≤ 4 sound cues per second**; key frames at 0.0, 1.0, 2.0, 4.2, 5.0 s.

Storyboard A, H1×V1 (master):
| Time | Narration | Text and picture | Sound |
|---|---|---|---|
| 00:00.0 | — | "Surge pricing broke for 26 minutes"; grid, first dots pop in (4-frame stagger) | — |
| 00:00.2–00:02.0 | "New Year's Eve, New York:" | Source line visible; dots keep arriving round one block | tick on first 6 dots (00:00.2–00:01.4) |
| 00:02.0–00:04.2 | "surge pricing broke for twenty-six minutes." | Dots crowd the block; three cars idle at edges | — |
| 00:04.2–00:05.0 | "Only one…" | Add "1 in 4 requests got a car"; links draw to one dot in four over 15 frames | thud at "one" (≈00:04.6) |
Gap fully open by 00:04.2, stays open until payoff at 00:41.8.

Storyboard B, H2×V2: 00:00.0 "Same ride. Higher price. Why?" split, same requests both sides; 00:00.2–02.8 "Why does the same ride cost more…" labels, cars glide in left, whoosh on split; 02.8–04.6 "…exactly when everyone needs one?" right dots pile up, grey rings spin, tick per car (≤4/s); 04.6–05.0 pause/hold. Failure: **the split answers the question before it ends — a spoiled gap.**

Storyboard C, H3×V3: 00:00.0 small "1 in 4" on black; 00:00.2–03.2 "Surge pricing feels like the app squeezing you." "1 in 4" scales slowly 120 px → ≈320 px; 03.2–05.0 "But when it switched off…" counter 100% → 25% over 1.8 s, thud at 25%. H3's 22 words = 22 ÷ 160 × 60 = 8.25 s, so the payoff clause lands after 5 s. Failure: number arrives first — helpful sound-off, confusing sound-on.

**Pre-registered hook test plan (p48) — template:**
- Hypothesis: H3×V1 lowers skip rate vs H1×V1 because naming the viewer's belief makes the gap personal. Untested.
- Variants: H1V1 (control) and H3V1, identical after the hook. H3 ~0.7 s longer, shifting later timings.
- Method: Trial Reels, or separate posts a week apart (Ch10).
- Primary metric: **skip rate** (Instagram: share of views skipped within first 3 s). Secondary: average watch time, sends per reach.
- Snapshots: 24 h, 72 h, 7 d.
- Decision rule: prefer a variant only if it wins on skip rate at **both 72 h and 7 days**; otherwise record "no detectable difference" and keep the control.
- Confounds recorded: posting time, topic novelty, trends, account changes.

### 1.9 Before and after (p49)
Three ways weak hooks fail: (1) TOO VAGUE ("Surge pricing explained." — a label, no gap); (2) TOO FOREIGN ("Let's talk about dynamic market clearing." — can't recognise the question); (3) BROKEN PROMISE ("You won't believe…!" — may be rated lower quality).
Before: "You won't believe what surge pricing is really doing to you!" + stock photo fading in + title card "SURGE PRICING EXPLAINED" spending a second saying nothing. After: H1×V1.
Changes and why: removed "You won't believe" (banned; generic curiosity has quality cost P5); removed "really doing to you" (implies a conspiracy the video won't support); added dated, sourced event (P1, P2); stock photo → mechanism changing in one region at frame 0, no app interface (P4); title card removed (spends first second saying nothing); source line at 00:00 (company-authored source).

### 1.10 In your studio: the hook-writer skill (pp. 50–54)
**Four hook roles → studio mapping (p50–51):**
| Role | What does it | Why |
|---|---|---|
| Hook research | No separate skill: part of `research-fact-check` skill → `research.json` | hooks may use only approved facts; second skill would repeat searching |
| Verbal hook writer | `hook-writer` skill, verbal section → `hooks.json` | needs only fact list + brand rules; small, runs in main conversation |
| Visual hook director | same skill, visual section → visual hooks + matrix | both kinds designed together to fill matrix; `visual-director` later expands the chosen one |
| Hook quality reviewer | scoring rubric for self-check, then `script-reviewer` subagent | marking own work is weak; subagent has own context, doesn't see writer's reasoning |
Flow diagram: research-fact-check → research.json → CHECKPOINT 1 → hook-writer (≥3 verbal + ≥3 visual, 3×3 matrix, promise check each; self-check with rubric first) → hooks.json → scriptwriter (uses chosen hook as S01–S02; writes the payoff) … script-reviewer subagent checks each promise check against the script → CHECKPOINT 2 approve the pair … visual-director expands chosen visual hook into storyboard; you approve frame-0 still → CHECKPOINT 3.
"Every extra skill or helper adds hand-offs and things that can break" (§9.4).

**Skill vs subagent vs neither (p51):** Skill = reusable instructions run in main conversation. Subagent = separate context helps (keep bulky reading out of chat, or unbiased review). Neither, just a small script = mechanical check (e.g. counting words). Ch7 explains.

**Hook scoring rubric (p51) — 0/1/2 on six criteria:**
| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Specificity | Generic ("ever wondered") | Topic named | Object, moment or number named |
| Grounding | Uses an unapproved fact | Approved but loosely paraphrased | Cites claim IDs; wording matches the claim |
| Promise | No identifiable payoff | Payoff implied | promiseCheck names the payoff segment |
| Honesty | Overstates or hides a caveat | Neutral | Carries the caveat where needed |
| Sound-off | Meaning lost without audio | Partly carried by text | Frame 0 + text carry the topic alone |
| Contiguity | Words and picture show different things | Loosely related | Same thing, same moment |
Pass: **≥ 9/12 with no zeros** (house rule, not research; revise from own data per Ch10).

**SKILL.md for hook-writer (p52) — ILLUSTRATIVE, not executed** ("Verify by invoking /hook-writer why-surge-pricing in Claude Code and validating the output with npm run validate"). Path `.claude/skills/hook-writer/SKILL.md`; YAML frontmatter + Markdown + neighbouring reference files. Checkpoint 1 = "Gate 1", Checkpoint 2 = "Gate 2" in Ch9 names. Reproduced:
```
---
name: hook-writer
description: Writes verbal and visual hooks for a Fulcrum video from approved claims,
fills the hook matrix and records a promise check for each hook. Use after Gate 1
(facts) is approved and before scriptwriting.
argument-hint: <video-slug>
---
# Hook writer
## Inputs
- videos/$ARGUMENTS/research.json — use ONLY claims listed there. If gates.json shows
  gate1.approved is not true, stop and say so.
- brand/brand.md — voice rules, banned phrases, colour roles.
- references/hook-types.md — the thirteen verbal techniques, fourteen visual approaches
  and the review rubric.
## Steps
1. Read the learning objective and misconception in research.json.
2. Write at least 3 verbal hooks, each using a DIFFERENT technique from references/hook-types.md.
   - Spoken form, ≤ 25 words, numbers spelled as spoken.
   - Each hook lists the claimIds it relies on. No claim, no number.
   - Write promiseCheck: the exact payoff the script must deliver.
3. Write at least 3 visual hooks, each a different approach. For each, describe frame 0 precisely:
   subject, what is already moving, on-screen text (≤ 60 characters), source line if a claim is shown.
   Never depict a logo, app interface or recognisable person.
4. Fill the 3×3 matrix: one sentence per cell on fit and risk.
5. Score every hook against the rubric in references/hook-types.md. Rewrite any hook scoring 0 on any criterion.
6. Propose ONE selected pair and ONE rival that changes a single variable. State the selection as a
   hypothesis, never as a prediction of results.
7. Write videos/$ARGUMENTS/hooks.json in the contract format. Then run: npm run validate -- $ARGUMENTS
## Never
- "you won't believe", "mind-blowing", "secret", "hack", or promises the video cannot pay off.
- A question whose answer is not in research.json.
- Claiming one hook "will perform better".
```
Key constraints to lift: verbal ≤ 25 words, numbers spelled as spoken; on-screen text ≤ 60 chars; gate file `gates.json` with `gate1.approved`; no logo/app UI/recognisable person; ≥3 each; single-variable rival; banned list.

**hooks.json data contract excerpt (p53–54) — ILLUSTRATIVE** ("Verify with npm run validate -- why-surge-pricing once the hooks schema exists (Chapter 9)"):
```json
{
  "slug": "why-surge-pricing",
  "verbal": [
    { "id": "H1", "type": "dated-startling-number",
      "text": "New Year's Eve, New York: surge pricing broke for twenty-six minutes. Only one in four ride requests got a car.",
      "words": 20, "claimIds": ["F01", "F02"],
      "promiseCheck": "S09 pays off: when the price can't rise, the shortage becomes a queue." },
    { "id": "H3", "type": "refutation",
      "text": "Surge pricing feels like the app squeezing you. But when it switched off one night, most people got no car at all.",
      "words": 22, "claimIds": ["F01", "F02"],
      "promiseCheck": "S04 refutes 'switched on by hand'; S08 names the fairness objection; S09 resolves." }
  ],
  "visual": [
    { "id": "V1", "type": "subject-alive-frame0",
      "description": "Street grid filling with amber request dots around one block; few teal cars; at 4.2 s one in four links to a car.",
      "frame0": "Grid + 9 amber dots + 3 teal cars; hook text top-left; source line with Uber-authored caveat." }
  ],
  "matrix": [
    { "verbal": "H1", "visual": "V1", "notes": "Same event, same moment; map returns in payoff. Caveat must be legible at frame 0." }
  ],
  "selected": { "verbal": "H1", "visual": "V1",
    "rationale": "Specific dated gap; subject alive at frame 0; visual callback in s08.",
    "hypothesis": "H3V1 will show a lower skip rate than H1V1; untested." },
  "variantsToBuild": ["H1V1", "H3V1"]
}
```
Note: hook frame-0 text placed top-left; type ids are kebab-case technique names. `variantsToBuild` → the pipeline renders both hook variants.

**Hand-offs (p54):** In: research.json (Gate 1 approved) + brand/brand.md. Out: hooks.json → `scriptwriter` skill, which uses selected hook's exact words as **segments S01–S02** and writes the payoff promiseCheck names. Review: at Gate 2 the `script-reviewer` subagent gets hooks.json + script.json (NOT the writer's conversation) and checks each promiseCheck; human approves the pair. Later: `visual-director` expands chosen visual hook in `storyboard.json`; Gate 3 approves the frame-0 still.

**IN YOUR STUDIO — frame-0 rule (p54):** lives in `storyboard.json` (first frame); enforced by `visual-director` skill, by a `qa-reviewer` helper scoring the frame-0 still, and by you at Checkpoint 3. Verbatim: **"Frame 0 shows the video's subject, already changing, with one line of text and any source line. No title cards, logos or fades from black."** Built §9.7.2.

### 1.11 When hooks go wrong (p54–55) — diagnostic table
| Symptom | Likely cause | Fix |
|---|---|---|
| High early skip despite a "good" line | Frame 0 unrelated to words (title card, black, logo) | Subject visible and moving at frame 0 |
| Viewers stay but comments say "clickbait" | Promise bigger than payoff | Rewrite to the payoff you have; re-read promise check |
| Attention but topic feels vague | Generic gap ("ever wondered…") | Name the object, moment or number |
| Answer given away in two seconds | Picture concludes before words open the gap (Storyboard B) | Delay the visual answer |
| Sound-off viewers miss the topic | Meaning only in narration | One line of on-screen text at frame 0 |
| Same opening trick every video | Habituation (rule of thumb) | Rotate techniques; keep the brand constant |
| A number in the hook can't be traced | Hook written before facts approved | Facts first (Checkpoint 1); hook-writer refuses unapproved claims |

### 1.12 Hook checklist (p55)
- Names a specific object, moment or number.
- Every fact is on checked fact list (F1, F2…).
- Promise check names the moment in the script that pays it off.
- Subject visible and changing at frame 0.
- One line of on-screen text carries the topic with sound off.
- Words and picture refer to same thing at same moment.
- Source caveats visible wherever the claim appears.
- No banned phrasing ("you won't believe", "secret", "hack").
- ≥3 verbal and ≥3 visual options written before choosing.
- Choice recorded as a hypothesis, with one rival changing one variable.

### 1.13 Exercise 1.1 — hook matrix (pp. 56–59)
Needs a topic with 3–6 checked facts (source, date, quote); 60–90 min. Warm-up uses the real anti-theft-gates Reel (misconception "the gate knows you didn't pay"); four candidates:
1. "The tall gates at the supermarket exit have no idea whether you paid. So how do they know when someone walks out with something?"
2. "The gates at the supermarket exit can't see your receipt, can't see inside your bag, and still go off when someone walks out without paying."
3. "You paid, you have the receipt, and the gates at the supermarket exit still go off, because they never knew you paid."
4. CHOSEN: "How do the gates at the supermarket exit know you didn't pay?" — the question viewers already have, answered at once with "They don't". (Metrics only in Ch10.)
14-step main task: misconception in viewer's words → number facts → 3 verbal hooks with different techniques → count words → note facts + payoff location → 3 visual hooks with different approaches → for each frame 0 note subject/what moves/text/source line → 9 boxes fit+risk → score all six with rubric → rewrite any zero → tick choice → tick rival changing only words or only picture → write choice as hypothesis.
Good work: every number maps to a checked fact; no two verbal hooks share a technique; each frame 0 names what moves; every promise check names a payoff sentence; selection is a hypothesis. Typical mistakes: writing visual hooks after choosing verbal; promise checks that just say "explains the topic"; a rival changing words and picture at once; facts not on the list.
Claude-app prompt (p57) — reusable:
```
Help me build a hook matrix for a short explainer video.
Topic: [your topic]
The misconception, in the viewer's words: [one sentence]
My checked facts, numbered F1, F2...: [paste them, with source and date]
1. Write three spoken hooks (H1-H3), each with a different technique: specific gap question,
   refutation, dated number, predict first, before and after, and so on. Use only my facts.
   Under 25 words each. Give the word count and the facts used.
2. Write three opening pictures (V1-V3). For each, say what is on screen in the very first frame,
   what is already moving and the one line of text.
3. Make a 3x3 table: H1-H3 down the side, V1-V3 across the top. In each cell, one sentence on fit
   and one on risk.
4. Suggest one pair and one rival that changes only the words or only the picture. Call it a guess
   to test, not a prediction.
Don't invent facts. If a hook needs a fact I didn't give you, say so instead.
```
Worksheet layout (p58): header Topic / Misconception / Facts; "Chosen: H__ × V__", "Rival: H__ × V__", "The rival changes only: words | picture", Hypothesis; per V column: Approach VH___, Frame 0 shows, What moves, Text on screen, Source line, Score __/12; per H row: Technique T___, Hook words, Words __, Facts F__, Payoff at ____, __/12; each cell Fit / Risk / chosen / rival.

Chapter 1 sources of note (p59–60): Imai 2002 Nature (onion enzyme); ISO/IEC 14443-2:2020 (contactless 13.56 MHz, ~10 cm); Hall, Kendrick & Nosko 2015 (NYC 1 Jan 2015 1:24–1:50 am); Anthropic 2026b skills docs.


---

## 3. Chapter 2 — The Science of Retention & Pacing (pp. 61–102)

### Core argument
"The hook buys you three seconds… earning the next forty-five, one beat at a time." Every second after the hook is earned again. Pacing = two different rates — **new information** and **new visual events** — and confusing them causes most pacing mistakes. Working memory is small (~4 chunks); some on-screen change keeps attention topped up, too much spends it on noticing instead of understanding (inverted U, a teaching shape not a measured curve). **No study supports a universal cut rate; *when* a change lands (on its word) matters far more than how often.** Natural narration (~150–165 wpm) is fast enough. Length = shortest complete causal chain + payoff. Captions help everyone; background music doesn't help understanding. Retention curves tell you *where* to look, not *what* went wrong; every reading is a one-cause hypothesis. In the studio: **measure with code (qa.ts), judge with Claude.** (pp. 62, 72, 92)

### 2.2 Vocabulary (pp. 62–63)
- Retention curve: share of starters still watching at each moment; starts 100%, without replays only falls/flat.
- Pacing: rate of new information AND new visual events (two rates).
- **Information density: new idea units per 10 s.** Idea unit = one claim, quantity or causal link the viewer hasn't heard yet.
- Visual event: any change the eye registers — cut, new element, camera move, colour change, **new caption line**.
- Orienting response; habituation (fades when same change repeats predictably).
- Hold: screen time with no new information so the viewer can absorb.
- System-paced: plays at its own speed (feed video), viewer can't slow it.
- wpm = words ÷ seconds × 60.
- Views vs viewers/reach: views count plays incl. replays; viewers/reach count unique accounts.
- AVD (Ch10 "average watch time") = total time watched ÷ views (not people). APV = AVD ÷ length. Ch10 §10.8 definitions take priority.
- Effect sizes: d/g standardised difference (0.2 small, 0.8 large); r correlation; partial η² share of variation.

### 2.3 Evidence (pp. 63–72)
- **2.3.1 Attention budget:** Cowan 2001 — central limit ~4 chunks. A chunk depends on viewer's prior knowledge ("Requests outrun nearby cars" = 1 chunk for someone who knows supply/demand, 3 for a novice) → no fixed facts-per-second. Glass-of-water metaphor: pour one idea at a time; idea + cuts + music + clip → the idea spills. LC4MP (Lang 2000): one limited pool; structural features (cuts) trigger orienting responses that draw on it automatically. Lang et al. 1999: fast pacing + arousing content each raised arousal/effort; combined → overload, recognition & recall dropped (direction only; cut rates/effect sizes unverified). Inverted U is a "strong hunch, not a law" (lab/broadcast adults).
- **2.3.2 Change habituates:** a new element every 1.5 s sliding from the same direction with the same whoosh becomes wallpaper. Cutting, DeLong & Nothelfer 2010 (150 films 1935–2005): shot lengths increasingly correlated with neighbours (~1/f), tracking natural attention swings. **"Rhythm, not speed, is the editor's tool"**; well-edited films alternate short and long shots in structured runs. (No average shot lengths quoted — unverified.)
  - Lillard & Peterson 2011 (60 four-year-olds; fast cartoon scene ~every 11 s vs educational ~34 s vs drawing): delay-of-gratification 146 s vs 257 s vs 242 s; partial η² = .15. REAL DATA but "means almost nothing directly" — pace confounded with fantasy, immediate only, kids. Flagged as the study **everyone misquotes** ("fast editing rots brains").
  - **MYTH CHECK: "Cut every two seconds."** No universal cut rate improves learning/retention for short-form; "change visual every 2–3 s" is a practitioner rule of thumb at best.
- **2.3.3 Timing beats speed — "Change the picture on the word, not on the clock."** Mayer temporal contiguity median d = 1.31 (8/8 tests, one lab; Ch3 says medians overstate feed effects). Coherence (remove extraneous words/pictures/sounds) median d = 0.86. Seductive details meta-analysis (Sundararajan & Adesope 2020, 58 studies, 68 effects) pooled g = −0.33 (from a university summary; primary unverified). Stock clip of a city at night "to keep things moving" costs attention the causal chain needed. Illustration: same sentence "Prices rise automatically, area by area, when requests outrun nearby cars." — on a clock (change every 1.0 s lands mid-word) vs on the word (two changes: tag "Price ↑" pops on "rise/automatically", busy cell glows on "requests outrun"). **USE IT working rule: every visual event must either show the current idea or prepare the next one; otherwise it's decoration, and decoration has a price.**
- **2.3.4 Speech rate:** Guo, Kim & Rubin 2014 edX (6,902,358 sessions): 48–254 wpm, mean 156 (SD 31); faster speakers more engaging but attributed to enthusiasm; advice = cut filler and long pauses rather than speak faster. Murphy et al. 2022 (N=231, 13–14 min lectures): 1×/1.5×/2×/2.5× → 65/60/62/55% immediate (no-video 41%); one week 59/54/53/50%; only 1× vs 2.5× significant (d = 0.24); 1× = 157–166 wpm, 2× = 314–332. REAL DATA; long lectures, underpowered. "Not licence to rush": a 45 s explainer delivers each idea once; understanding ≠ wanting to keep watching.
  - **Fulcrum house range: 150–165 wpm; slower for a question or the payoff; never above ~170 wpm in any segment.** Untested on short-form; starting point not optimum.
  - Ruler: natural speech ~2.5–3 words/s; 120 = floor for questions; 136 = S03 rest; 156 edX mean; 170 ceiling; 210 = Version W; 365 = crammed draft. House range ≈ 2.7 words/s.
  - **Formula speaking rate:** wpm = W ÷ t × 60 (W = words as spoken). Worked: S04 17 words / 6.2 s = 164.5 ≈ 165. "Check every segment before you pay for a voice."
  - **Audio quality = credibility:** Newman & Schwarz 2018 — degraded audio lowered ratings of same talks by 0.60 on 5-pt scale (N=97; CI 0.41–0.79), radio clips 0.19 (N=99). "Clean audio isn't polish. It's credibility." (Ch6 builds audio pipeline.)
- **2.3.5 Length — "as long as the idea needs":** no experiment identifies ideal vertical-explainer length. edX: engagement capped ~6 min regardless of length; <half watched of >9 min videos; follow-up-problem attempts 56/48/43/41/31% across five length groups (REAL DATA; observational; supports "short segments", not "30 s beats 60 s"). Kuaishou 248.2M videos (2 weeks 2024): median 18 s, 44.4% ≤ 15 s — describes what's made, no retention data. "TikTok brain": Chiossi et al. 2023, 60-person lab, only TikTok condition hurt prospective memory — small short-term effect, not lasting harm. **Fulcrum length rule: shortest complete causal chain + its payoff** (surge 49.2 s; ice ~20 s).
- **2.3.6 Open loops:** answer the hook at 0:12 and keep talking → remaining seconds lose their reason; never answer → cheated. **Nest loops like boxes.** Master: big loop opens 0:00 (why would a price decide whether you get a car?), closes 0:41.8–0:47.0; Loop A "So what does surge do?" opens 0:07.6, answered by 0:23.4; Loop B "what happens without it?" opened implicitly by concert evidence, answered by "wild goose chase" 0:30.0–0:35.9. "Each small closure is a reward that buys the next 6–8 seconds."
- **2.3.7 Sound, silence, muted viewer — "Design for sound off. Use sound to confirm, never to carry meaning."** Verizon Media/Publicis 2019: 83% sound off, 92% mobile, 80% more likely to finish with captions — no n/method; TikTok sound-on by default may differ; treat as a design reason, not a measurement. ("69% in public" doesn't appear in its coverage — don't cite.) Captions: Gernsbacher 2015 review of 100+ studies — captions improve comprehension, attention, memory for hearing viewers too (no pooled effect). **Captions are part of pacing:** a changing caption line is a visual event; a caption lagging the voice breaks word–picture timing. Ch4 §4.3.1 sets caption size/length/rate. **Music:** Kämpfe et al. 2011 meta (97 studies): overall r = .03 (66 studies, n=4,501); reading r = −.11; memory r = −.09 (REAL DATA). → **Fulcrum ships with no music by default; any bed optional and ducked under voice (Ch6 §6.7 Step 8).**
  - **TIP silence:** a 0.3–0.5 s gap in narration with no new visual = cheapest hold; lets a number land. Use 2–3 times max in 45 s, just after a key quantity or before the payoff.
- **2.3.8 Can/cannot claim table (p71):**
  - CAN: synchronise each visual change with its word | remove decoration competing with explanation | natural narration ~150–165 wpm; lecture comprehension held to ~2× | fast pacing + arousing content can overload (direction only) | captions aid comprehension/attention; music no overall benefit; clean audio raises credibility.
  - CANNOT: any universal cut frequency | that faster cutting raises adult learning/retention | that speech >165 wpm suits dense single-exposure content | a "hook window" in seconds, or a published second-by-second short-form retention dataset | that 83% of *your* viewers watch muted; that any length is optimal; that short video causes lasting attention deficits.

### 2.4 Ten pacing decisions (p72–73) — Fulcrum rules
| Decision | If… | Then… | Basis |
|---|---|---|---|
| Change the picture? | Narration moves to a new idea unit | Change it on that word (**±3 frames**) | Temporal contiguity |
| (same) | Narration elaborates same idea | Hold; add at most one element showing the elaboration | Coherence; RoT |
| Hold length | A number, label or causal link just appeared | **≥ 1.0 s before the next element; 1.5–2.0 s for a key number** | RoT |
| Words per segment | Segment of t s | **W = t × 160 ÷ 60 (≈2.7 words/s); never above t × 170 ÷ 60** | Speech-rate studies; RoT |
| Density | **> 3 new idea units in 10 s** | Split, move a unit into the visual, or cut | WM limit; RoT |
| Transition | Changing scene family | Start at a sentence boundary, never mid-clause | RoT |
| SFX | Visual event marks a new idea | **One SFX on it; none on elaborations; ≤ 4/s; none on harm or emergency topics** | Fulcrum audio identity; RoT |
| Music | No specific reason | None | Music meta; sound-off survey |
| Silence | Payoff or key number next | 0.3–0.5 s gap, picture held | RoT |
| Length | Planning | Shortest causal chain + payoff + **≤ 2.5 s end card** | RoT |
(Note an internal inconsistency: decision table says density trigger ">3 units in 10 s", but formulas/QA use flag/fail ">5.0". Treat 3 as a soft target and 5 as the hard limit; master averages 3.5 and peaks 4.8.)

**Formulas (p73):** Word budget W_max = t × r ÷ 60 (7.4 s at 160 → 19.7 ≈ 20; S05 uses exactly 20; "write to the budget before writing the words"). Information density D = U ÷ t × 10 (S05: 3 units/7.4 s = 4.1). **Fulcrum flags any segment above 5.0. The densest segments (S01, S04 at 4.8) get the simplest visuals.**

### 2.5 Six pacing moments, frame by frame (pp. 73–79) — all ILLUSTRATIVE
30 fps → 1 frame = 33 ms; 15 frames = 0.5 s; frame/30 = seconds (frame 138 = 00:04.6). **Motion tokens:** `motion.base` (15-frame move), `motion.slow` (24 frames), `signalWipe` transition (15 frames), `motion.stagger` (4 frames between items), easing/spring preset `springPop`. Alert colour outlines. Side-example facts: ice ~9% less dense, water densest at ~4 °C (USGS); traffic Sugiyama 2008 — 22 cars, 230 m circuit, ~30 km/h, jam wave backwards ~20 km/h with no bottleneck.
- **A — The slow hold that works** (traffic 0:18–0:26; 21 words, 8.0 s, 158 wpm; no cut for 8 s): ring road, 22 evenly spaced squares. f0–30 even speed, caption "Nobody braked hard."; f36 "Nobody crashed" → nothing new (absence is the point); f72 "eased" → one car turns amber and slows, gap behind compresses ~10%; f96–160 "the car behind" → following cars turn amber 4 frames apart (motion.stagger), wave travels backwards while cars move forwards; f160–240 wave nearly laps ring, two cars stop, outlined in alert colour. Why: **one causal link and one visual event per clause**; long hold lets viewer watch mechanism (animation beats static, §3.3.4); a motorway clip would add nothing and reset spatial sense.
- **B — Unnecessary fast cuts** (ice 0:06–0:11; 14 words, 5.0 s, 168 wpm "When water freezes, its molecules lock into a lattice that holds them further apart."). Before: 4 shots in 5 s (ice water 0:06.0, iceberg 0:07.2, hexagon lattice 0:08.4 — only mechanism shot, 1.2 s, meets "lattice" by accident — slow-mo cube into drink 0:09.6); iceberg + drink are seductive details; each cut spends attention on "where am I now?". After: one shot — loose jostling molecules; "freezes" (≈f15) jostling slows over motion.slow; "lock" (≈f33) snap into hexagons with springPop; "further apart" (≈f120) amber outline marks one empty hexagon centre labelled "space". "Three cuts become none, plus one emphasis." Every change keyed to a word.
- **C — The reveal that does the explaining** (ice 0:11–0:16; 12 words, 4.6 s, 157 wpm "Same molecules, more space, so ice is about nine percent less dense."): 0:11.0 lattice shrinks left, liquid cluster right, same count ("24 molecules" under both); 0:12.5 "more space" dashed grey box round each group, ice box larger; 0:13.6 "nine percent" bars on one scale water 1.00, ice ≈0.91, gap amber labelled "≈ 9% less dense"; 0:15.0 hold 1.0 s with a tick as label lands. Why: comparison the eye completes before the words finish; **lengths on a common scale are among the most accurately read encodings (§4.3.7) — "the bar explains and the narration confirms."**
- **D — Badly timed transition** (master s04 → s05 at 00:23.4, sentence boundary between S05 "…pull in drivers from across town." and S06). Before: signalWipe on fixed 7.5 s interval starting 00:22.5 mid-"drivers from across town", whoosh 00:22.37 on "drivers" → viewer hears drivers arriving while watching them vanish. After (canonical): wipe begins at sentence boundary 00:23.4, **whoosh 4 frames early (00:23.27) in the pause after "town"**; last driver arrives ~00:22.8 so completed state shows ~0.6 s. **Rule: transitions start on sentence boundaries, never on clock intervals.** Scene s04 length = 237 frames = visible window 222 + 15 for the wipe — worked out from script timings, not chosen; this is Remotion `durationInFrames` (§9.5).
- **E — Narration and graphics fighting** (S06, 18 words, 6.6 s "After one concert, a study co-written by Uber's economists found app opens quadrupled, and drivers peaked at double."). Before: five-row table at 00:23.4 (App opens 4×, Requests ↑, Drivers 2×, Match time 2.6 min, Peak surge 1.8×) — reads five numbers while hearing two; reading and listening compete for the same verbal channel; source line crowded. After (canonical s05): two **`StatBar`s against a 1× baseline**; "App opens 4×" grows over motion.slow from "quadrupled" (≈00:27.0); "Drivers up to 2×" from "double" (≈00:29.4); each lands with a tick; source line "Hall, Kendrick & Nosko (2015) · Uber-authored, not peer-reviewed" up for all 6.6 s. Extra true facts (match time, peak multiplier) stay in research.json — they answer questions this video doesn't ask. **Show only the numbers the narration says, each on its word.**
- **F — A sound effect that earns its place** (s01, 00:04.2–00:05.0): f126–141 on "Only", link lines draw from cars to amber dots over motion.base; f≈138 (00:04.6 "one") **thud ≈120 ms low tone**, first of only two in the video, same frame as "1 in 4 requests got a car" ("1 in 4" in amber); f141–165 three unmatched dots in every four pulse once and grey out over motion.slow. Why: thud carries no meaning picture+caption lack (muted viewer loses nothing); used only twice → no habituation; earlier ticks (first six dots 00:00.2–01.4, <4/s) stop before the first key phrase.
- Takeaways: hold still when the mechanism is happening (a cut resets the viewer); cut related-but-not-explaining shots; let picture complete a comparison before words finish; transitions on sentence boundaries; only numbers the narration says, each on its word; one SFX per new idea, keyed to the word, never carrying meaning alone.

### 2.6 The master, beat by beat (pp. 80–87) — canonical numbers
**49.2 s = 1,476 frames @ 30 fps; 131 spoken words; 159.8 wpm overall; 9 scenes; 8 × 15-frame signalWipe transitions; no music.** ILLUSTRATIVE, unpublished.

Narration track:
| Seg | Time · length | Words | wpm | Narration | Units | Loop status |
|---|---|---|---|---|---|---|
| S01 | 00:00.0–04.2 · 4.2 s | 11 | 157 | New Year's Eve, New York: surge pricing broke for twenty-six minutes. | 2 | Big loop opens |
| S02 | 04.2–07.6 · 3.4 | 9 | 159 | Only one in four ride requests got a car. | 1 | Big loop sharpens |
| S03 | 07.6–09.8 · 2.2 | 5 | 136 | So what does surge do? | 0 | Loop A opens (rest/turn) |
| S04 | 09.8–16.0 · 6.2 | 17 | 165 | It isn't switched on by hand. Prices rise automatically, area by area, when requests outrun nearby cars. | 3 | A partly answered |
| S05 | 16.0–23.4 · 7.4 | 20 | 162 | Higher prices do two jobs: they nudge anyone who can wait to wait, and pull in drivers from across town. | 3 | A closes |
| S06 | 23.4–30.0 · 6.6 | 18 | 164 | After one concert, a study co-written by Uber's economists found app opens quadrupled, and drivers peaked at double. | 3 | Evidence; implicitly opens B |
| S07 | 30.0–35.9 · 5.9 | 16 | 163 | Without surge, cars get sent on long, empty trips to distant pickups: a wild goose chase. | 2 | B closes |
| S08 | 35.9–41.8 · 5.9 | 16 | 163 | It can still feel unfair, so since twenty fourteen Uber has limited it in US emergencies. | 2 | Honesty beat |
| S09 | 41.8–47.0 · 5.2 | 14 | 162 | So when the price can't rise, the shortage doesn't vanish. It becomes a queue. | 1 | Big loop closes: payoff |
| S10 | 47.0–49.2 · 2.2 | 5 | 136 | Fulcrum. How things actually work. | 0 | Sign-off |
Totals 131 words, 17 idea units (editorial judgement), avg density 3.5/10 s. Density per segment (chart): S01 4.8, S02 2.9, S03 0, S04 4.8, S05 4.1, S06 4.5, S07 3.4, S08 3.4, S09 1.9, S10 0. "The rate stays in a narrow band while density rises then falls before the payoff." Timings shift after voice generation (Ch6). Note: hook text spans S01–S02 (= hooks.json selected words as S01–S02).

**Picture/sound/transition track (p82–84):** every scene boundary carries a 15-frame signalWipe whose **whoosh starts 4 frames early**. **Each non-final scene's durationInFrames = visible window + 15.** SFX times are planned, then moved to land on real word timings once voice exists — done by the **`audio-director` skill using `words.json`**. Captions throughout, **≤ 2 lines, digits allowed**. Last word must end by **00:48.9**. SFX vocabulary: tick, thud, whoosh (before each wipe), 0.5 s wipe, sting (end card). Sensitive scene s07 has no SFX.

Scene plan:
| Scene (type) | Window (frames) | durationInFrames | SFX |
|---|---|---|---|
| s01 hook-outage (`diagram`, price hidden) | 00:00.0–07.6 (0–228) | 243 | tick first 6 dots (00:00.2–01.4); thud "one" (≈04.6); whoosh 07.47 |
| s02 turn (`kineticType`) | 07.6–09.8 (228–294) | 81 | whoosh 09.67 |
| s03 trigger (`diagram`, priceTag) | 09.8–16.0 (294–480) | 201 | tick "automatically" (≈12.9); whoosh 15.87 |
| s04 two-jobs (`comparison`) | 16.0–23.4 (480–702) | 237 | whoosh 23.27 |
| s05 concert-evidence (`dataOverlay`) | 23.4–30.0 (702–900) | 213 | tick ≈27.0, ≈29.4; whoosh 29.87 |
| s06 goose-chase (`diagram`) | 30.0–35.9 (900–1077) | 192 | tick "chase" (≈35.3); whoosh 35.77 |
| s07 limits (`photoAnnotation`) | 35.9–41.8 (1077–1254) | 192 | No SFX (sensitive); whoosh 41.67 |
| s08 payoff (`comparison`) | 41.8–47.0 (1254–1410) | 171 | thud "queue" (≈46.5); whoosh 46.87 |
| s09 end-card (`endCard`) | 47.0–49.2 (1410–1476) | 66 | sting 47.0 |
Sum 1,596 − 8×15 = 1,476 frames = 49.2 s. **Scene types taxonomy: diagram, kineticType, comparison, dataOverlay, photoAnnotation, endCard.**

Scene content (on-screen text < 60 chars; claim codes):
- s01: "Surge pricing broke for 26 minutes", then at 00:04.2 "1 in 4 requests got a car". Grid; amber dots pop in from frame 0 (springPop, 4 frames apart); links to 1 in 4 at 04.2. Source line "NYC, 1 Jan 2015, 1:24–1:50 am · Hall, Kendrick & Nosko 2015 (Uber-authored, not peer-reviewed)". (F01, F02)
- s02: "So what does surge do?" ("do?" in amber). Ink only; words spring in; 136-wpm rest. (No claims.)
- s03: "Requests outrun nearby cars → price rises here". 3×3 grid, one cell glows; "Price ↑" tag (no number) pops on "automatically". Source "Ride-app driver help page (2026)". (F08, F10)
- s04: "One price, two jobs" · "Some riders wait or walk" · "Drivers head in". A third of riders fade from "wait" (≈19.5); drivers glide in from "pull" (≈21.4). (F04, F05, F12)
- s05: "One concert night, 2015" · "App opens 4×" · "Drivers up to 2×". Night street (no venue, no people); two StatBars grow on "quadrupled" and "double"; Uber-authored source line throughout. (F04, F05)
- s06: "No surge: the wild goose chase" · "Long empty trip". One car's long route draws across grid as dots pile up. Source "Castillo, Knoepfle & Weyl (2017)". (F11)
- s07: "Limited in US emergencies since 2014". Rainy street, no people or brands; **slow push-in 1.05 → 1.10**. Source "NY Attorney General agreement, 8 Jul 2014 (TechCrunch)". (F13)
- s08: "Price can't rise → the queue decides" · "Price rises: cars come" · "Price frozen: queue grows". Callback to s01 map; greyed dots form a queue from "queue". (F01, F02, F11)
- s09: "Fulcrum." + "How things actually work." Bar settles level; wordmark and tagline. (No claims.)

**2.6.3 Six choices that hold attention (p84–85):**
1. Loop opens before any explanation (dated event, consequence, question before S04 at 09.8). Bet recorded in hooks.json — hypothesis.
2. The 2.2 s turn is a deliberate rest (S03: 5 words, 136 wpm, plain background) just before heaviest content.
3. Densest stretch gets simplest pictures: S04/S05 reuse the s01 grid and add one element per clause — **never a new visual language and a new idea at once.**
4. Evidence follows mechanism (concert numbers at 23.4 confirm what's understood; caveat spoken aloud).
5. Counterfactual sets up payoff; honesty beat lowers density (S08 no SFX, slow push-in).
6. Payoff is a single idea, visual callback to frame 0, planned **≈0.4 s gap after "vanish."**

**IN YOUR STUDIO — word-keyed events (p85):** rule lives in `storyboard.json` (each frame's motion keyed to a word) and `spec.json` (every sound's frame re-timed from real word timings in `narration/words.json`). audio-director re-times; quality reviewer checks (`sync.keyedEvents`). Verbatim: **"Every animation start and SFX is keyed to a word in words.json. Never time a visual event to a fixed interval."** Built §9.7.2.

**2.6.4 Version W — the deliberately weaker version (p85–87)** (anti-pattern catalogue):
1. 00:00–02.5: no narration; animated logo; sting over music bed → promises nothing.
2. 02.5–09.0: "Hey everyone! Today we're talking about surge pricing, which is a type of dynamic pricing…"; stock clips cutting every ~1.5 s; constant music → definition first, no question; cuts carry no mechanism.
3. 09.0–21.0: 42 words in 12 s (210 wpm), ≥6 idea units (D = 5); phone mock-up "2.1×" multiplier as today's interface; whoosh on every cut; unverified "updates every few minutes".
4. 21.0–35.0: "Some people think it's unfair, but economists say…" best evidence buried at 00:30, no caveat; crowd footage; chart 4 s before its words.
5. 35.0–46.0: "There's a lot more to it, like drivers moving… and stuff"; logo background; music swells → mechanism never shown, nothing pulled together.
6. 46.0–49.0: "So now you know! Follow for more!"; follow button; sting → no question asked so no payoff.
Structural faults: no open loop; density spike in middle with empty ends; cuts on a clock; strongest fact at 00:30 not 00:00; music under every word. Two facts would fail Checkpoint 1 (multiplier UI since June 2016 upfront pricing; unverified interval). "None of this shows in a script read silently. All of it shows on a timeline."
Takeaways: open big loop before explaining; close it in the **final fifth**; place rests on purpose (before heaviest stretch, at sign-off); densest segments get simplest, most familiar pictures; evidence after mechanism with caveat on screen; same facts reordered and re-timed make a different video.

### 2.7 Before/after: one crammed segment (p87–88)
S05 draft v0: "Higher prices do two important jobs at once: on the rider side they encourage people who aren't in a hurry to wait a bit or walk, and on the driver side they attract drivers from other neighbourhoods who see the busy area on their map." — 45 words, 5 units; at 160 wpm needs 16.9 s (+9.5 s push), or 365 wpm to fit 7.4 s. v1: 20 words, 3 units, 162 wpm. Edits: (1) cut emphasis words "important", "at once" (split screen says "at once"); (2) "on the rider side… on the driver side" → the picture (two labelled panels; dual coding §3.3.2); (3) the map claim (F12, true) moved out — a third mechanism for another video; (4) **use animatable verbs** — "nudge" (fade for riders) and "pull" (glide for drivers) keep picture and narration in step. "The commonest draft fault is one segment doing two segments' work."

### 2.8 Reading retention graphs (pp. 89–92) — curves ILLUSTRATIVE (no peer-reviewed second-by-second short-edu dataset exists)
- Practical: write down % at each scene change (or every 5 s). If no chart: too new/few views; wait a few days.
- **Platform definitions (2.8.1):** Instagram per-Reel retention chart added **Aug 2025** ("the flatter the line, the more engaged"); beside **skip rate = "the percentage of views from people who decided to skip your reel during those first 3 seconds"**; bottom number is views, repeat views count; viewers = people; reach = accounts shown to. **YouTube Shorts: since 31 March 2025 a view counts every start or replay**; old count continues as **engaged views** (governs monetisation). TikTok: recommendations use videos "watched, finished, liked, or skipped", no weights; analytics definitions unverified.
- WATCH OUT: never compare percentages across platforms; never compare Shorts views across 31 Mar 2025; never mix per-view and per-person rates.
- **Formulas:** APV = AVD ÷ L × 100 (27.1 ÷ 49.2 = 55%, illustrative); treat APV > ~90% on looping platform with care (replays). Drop Δ = R(t₁) − R(t₂); per-second = Δ ÷ (t₂ − t₁) (62% at 07.6 → 48% at 16.0 = 14 pts = 1.7 pts/s). Use to find steepest stretch after the opening.
- **Five shapes (hypotheses, not diagnoses):** (1) Opening cliff — compare size vs own videos; check frame 0, first words, subject visible/moving, whether cover/post caption promised something the opening doesn't show; skip rate measures this. (2) Mid-video ledge — check the 2 s before it: early definition, topic change without a question, density spike (D > 5), mid-sentence transition, wall of text (Version W would ledge ~00:09–00:21). (3) Steady leak — overall rate and density; consistently a bit harder/slower than needed. (4) Exit before the payoff — sharper fall in last 15–20%; big loop closed early. (5) Rewatch bump — local rise/flattening; views ≫ viewers; fast visual, number too quick, or a joke ("worth seeing twice" vs "too fast to catch once").
- **Three rules for honest reading:** compare like with like (own videos, same platform, similar length); one cause per hypothesis ("If the ledge at 00:10 is caused by X, a version without X will show a smaller ledge"); small numbers are noise (a few hundred views wobble several points; ignore features smaller than the wobble between similar videos).

### 2.9 In your studio: four reviewers, three homes (pp. 92–98)
**Principle: "Measure with code. Judge with Claude."** Homes: (1) `scripts/qa.ts` (or paper sheet) for measured checks — free, exact, repeatable: rates, frame offsets, holds, totals; (2) skills (or Claude-app prompt) for judgement — does each segment earn its place, is the payoff one idea; (3) human checkpoints 2 and 4. Three roles use both.

Four roles (job descriptions, not four robots; none is a separate skill or subagent):
| Role | Home in Fulcrum | Kind | Runs at |
|---|---|---|---|
| Pacing Reviewer | scriptwriter self-check + quality-reviewer (`references/qa-thresholds.md` §Pacing) | Skill + script | Gate 2 and Gate 4 |
| Scene Timing Reviewer | `scripts/qa.ts` `timing.*` | Script | Before every still or render |
| Audio-Visual Sync Checker | audio-director re-timing + qa.ts `sync.*` | Skill + script | After voice generation; Gate 4 |
| Retention Hypothesis Designer | `experiment-designer` (optional; Ch10 §10.15) | Skill | After analytics snapshots |
Checkpoints 1–4 = Gates 1–4. Chapter 9 builds qa.ts minimum checks (§9.7.5); these specs extend them. All ILLUSTRATIVE/UNTESTED.

**Pacing Reviewer spec:** Purpose: catch rate/density problems before paying for voice; confirm after render. Inputs: `videos/<slug>/script.json` (`text`, `words`, `start`, `end`, `wpm`); after render `narration/words.json`. Outputs: timing entries in `qa/qa-report.json`; at Gate 2 "segments to rewrite" with reasons. Measured checks:
- `pace.segmentWpm`: 130–170; **warn 166–170, fail > 170**; questions and sign-offs ≥ 120.
- `pace.overallWpm`: 150–165.
- `pace.density`: ≤ 5.0 units/10 s (units tagged by scriptwriter in `emphasis` or a new `units` field; warn if missing).
- `pace.rest`: a segment of ≤ 1 unit in each 15 s after the hook.
- `pace.loop`: hooks.json → `selected` names the question; the `purpose: "payoff"` segment starts after 60% of duration.
Judgement checks (model): any term not yet earned? Does each segment advance the chain or the loop? Is the payoff one idea? Decision: **any fail blocks Gate 2; > 2 warns need written justification in `gates.json` notes.** Handoff: scriptwriter revises (**two rounds at most**), then human decides at Gate 2.

**Scene Timing Reviewer spec:** Inputs `spec.json`, `script.json`, `narration/words.json` (when present). Outputs `timing.*` in qa-report.json. Checks:
- `timing.boundaries`: every transition within ±3 frames of a sentence end (or segment end before audio exists).
- `timing.hold`: ≥ 30 frames after any `onScreenText` with a digit before the next element; **45 for the hook's number**.
- `timing.minScene`: ≥ 30 frames.
- `timing.total`: Σ durations − (n − 1) × T matches spec within ±3 frames (master 1,596 − 8×15 = 1,476).
- `timing.lastWord`: last word ends ≥ 0.3 s before end.
Decision: boundaries and lastWord failures block render; hold warns.

**Audio-Visual Sync Checker spec:** Purpose: picture, captions, sound on one clock. Inputs: `spec.json` (`scenes[].sfx[].atFrame`), `storyboard.json` → `frames[].motion` key words, `narration/words.json`, `narrationTimeline`. Outputs: `sync.*` entries; re-timed spec.json from audio-director. Checks:
- `sync.keyedEvents`: every keyed SFX and animation start within ±3 frames of its word.
- `sync.captions`: a line appears no later than its first word and stays until its last word ends.
- `timing.sfxDensity` (Ch9's id): ≤ 4 SFX/s; none in scenes tagged `sensitive: true`.
- `sync.transitionWhoosh`: each whoosh 4 frames before its transition.
- `sync.music`: any bed ducked under speech (values Ch6).
Decision: keyedEvents failures → audio-director for **one automatic re-timing round**, then human.

qa-report.json example (ILLUSTRATIVE; validate against zod `qaReport` schema via `npm run validate`):
```json
{ "checks": [
  { "id": "pace.segmentWpm", "category": "timing", "status": "pass",
    "measured": "136–165 wpm across S01–S10", "threshold": "130–170 (questions ≥ 120)" },
  { "id": "timing.hold", "category": "timing", "status": "warn",
    "measured": "s05: 24 frames between 'App opens 4×' landing and next element",
    "threshold": "≥ 30 frames", "note": "Bar 2 starts on 'double'; consider delaying by 6 frames" },
  { "id": "sync.keyedEvents", "category": "timing", "status": "pass",
    "measured": "max offset 2 frames (thud on 'one')", "threshold": "±3 frames" },
  { "id": "timing.lastWord", "category": "timing", "status": "pass",
    "measured": "'work.' ends 00:48.7", "threshold": "≤ 00:48.9" }
] }
```
Check record shape: `{id, category, status: pass|warn|fail, measured, threshold, note?}`.

**Retention Hypothesis Designer spec:** Inputs `analytics/snapshots/<slug>/<platform>_7d.json` (metrics as displayed; views kept separate from viewers/reach) + manual reading of curve at scene boundaries; spec.json; script.json. Output: draft `experiments/<id>.json` (schema Ch10) with `hypothesis`, two `variants`, `primaryMetric`, `decisionRule`, `confounds`. Method: (1) steepest stretch after 3 s via drop formula; (2) list what changed in the 2 s before; (3) pick one change; (4) write "If…then…"; (5) name confounds (posting time, topic, platform-wide changes). Quality bar: one variable per hypothesis; **variant buildable by editing only spec.json or script.json**; no causal language about the original video. Handoff: human decides whether worth a second version's cost (Ch12).

**quality-reviewer reference, Pacing section** (`.claude/skills/quality-reviewer/references/qa-thresholds.md`; ILLUSTRATIVE — verify by `/quality-reviewer why-surge-pricing` and checking report cites ids):
```
## Pacing (Chapter 2)
Measured by scripts/qa.ts — do not re-measure; read the results:
- pace.segmentWpm, pace.overallWpm, pace.density, pace.rest, pace.loop
- timing.boundaries, timing.hold, timing.minScene, timing.total, timing.lastWord
- sync.keyedEvents, sync.captions, timing.sfxDensity, sync.transitionWhoosh
Judge, and write one finding per problem (cite segment or scene id):
1. Does every segment either advance the causal chain or keep a loop open? If neither, recommend cutting it.
2. Is there a visual event with no word to justify it? Name the frame.
3. Does the payoff resolve the exact question the hook asked?
4. Is any hold empty (nothing to absorb) rather than restful (just absorbed)?
Never recommend "more cuts" or "faster pace" without naming the idea unit that would benefit.
Never cite an ideal cut rate: none is evidenced.
```
**IN YOUR STUDIO rule verbatim:** "If a pacing rule can be measured, it lives in qa.ts. Claude reviews only what a script cannot measure, and cites the check id it is commenting on." Quality reviewer runs qa.ts then reviews judgement items at Checkpoints 2 and 4. Built §9.7.5.

**Beginner versions (p93–95):** Pacing Reviewer by hand: per segment t, W, U → wpm and D; circle wpm > 170 or D > 5. Claude-app prompt (UNTESTED; check: S05 should give ~162 wpm, 3 units): "For each segment, count the spoken words (numbers as they're spoken), work out words per minute as words ÷ seconds × 60, and list the new idea units: each new claim, quantity or causal link. Flag any segment above 170 wpm or above 5 idea units per 10 seconds. Then tell me where the big question is asked and where it's answered. Give me a table; don't rewrite anything yet." Scene Timing by stopwatch: mark sentence ends; count "one-and" (~1 s) per on-screen number. Sync: write the exact word each event lands on — "any event with no word next to it is on a clock, not on a word: move it or cut it." Retention: "If I change only [one thing], the drop at [time] should get smaller." Note: chat answers can miscount words — recount flagged segments (argument for code measurement).
**Pacing Audit Sheet:** Sheet A (Seg | Length t | Words W → wpm | Units U → D), e.g. S05 7.4 | 20 → 162 | 3 → 4.1. Sheet B (Seg | Visual event or sound | Key word it lands on | On a sentence end or its word? ✓/✗), e.g. S05 Drivers glide in | "pull" | ✓. Four yes/no: rest (0–1 units) at least every 15 s after hook? Big question answered in final 20–30%? Each on-screen number held ≥ 1 s? No sound carrying meaning the picture lacks?

### 2.10 When pacing goes wrong (p98–99)
| Symptom | Likely cause | Fix |
|---|---|---|
| Script runs 15 s long once voiced | No word budget; sentences written for the eye | Budget every segment (t × 160 ÷ 60) first |
| Viewers "can't follow" a slow voice | Density spikes; new visual language with a new idea | Cap density at 5/10 s; one visual vocabulary |
| Transitions feel jarring | On a clock, or mid-clause | Start on sentence ends (word-timing file in studio) |
| SFX feel like noise by 0:20 | Habituation; SFX on every event | One per new idea; ≤ 4/s; silence on sensitive scenes |
| Ledge right after the hook | Context before the question | Strongest fact at 0:00; ask before explaining |
| Drop in the last third | Loop closed early | Answer the big question in the final 20% |
| On-screen numbers forgotten | No hold | Hold ≥ 1.0 s (1.5–2.0 s key number) with a tick |
| A "faster" re-edit does no better | Speed was never the problem | Look for picture–word misalignment |

### 2.11 Retention audit checklist (p99) — maps to QA checks/human checkpoints
- Frame 0: subject visible and moving; on-screen text in first 3 s ≤ 60 characters and inside safe area.
- First words: state or imply a specific, answerable question.
- Big loop: question written at top of plan; payoff segment in final 20–30%.
- Small loop: at least one opens and closes in the middle third.
- Payoff: one idea, visually rhyming with frame 0.
- Rate: every segment 130–170 wpm (questions and sign-offs may be slower).
- Density and rest: no segment > 5 units/10 s; a rest beat (≤ 1 unit) at least every 15 s after the hook.
- Alignment: scene changes on sentence ends; every animation start and SFX keyed to a word (±3 frames); captions never lag the voice.
- Holds: each on-screen number held ≥ 1.0 s; last word ends ≥ 0.3 s before the end.
- SFX: ≤ 4/s, none on sensitive scenes, none carrying meaning the picture lacks.
- Music: none unless you've written down a reason (studio: reason goes in spec.json notes).
- Facts: every on-screen number maps to a claim approved at Checkpoint 1; sources and caveats on screen with their claim.
Studio: big question saved in hooks.json → selected; music reason in spec.json notes.

### 2.12 Exercise 2.1 — Build a pacing timeline (p100–101), 15 steps (budget before writing)
1 one question; 2 one-sentence payoff; 3 causal chain 3–6 links; 4 length = chain + payoff + end card ≤ 2.5 s; 5 divide into **6–10 segments** with start/end; 6 purpose per segment from **{hook, turn, mechanism, evidence, counterfactual, honesty, payoff, sign-off}**; 7 W_max = t × 160 ÷ 60 rounded down; 8 mark big loop open/close; 9 mark one smaller loop; 10 planned idea units; 11 D = U ÷ t × 10; 12 fix any D > 5 (split, move unit into picture, cut); 13 each segment's single visual event + the word it lands on; 14 only now draft narration to each budget; 15 read aloud against stopwatch, fill Pacing Audit Sheet. Expected output row: id, start, end, purpose, word budget, words used, wpm, idea units, density, visual event, key word, narration text (≈ the script.json schema). Quality: within budget, 130–170 wpm, big loop closes in final 30%, rest ≥ every 15 s, every visual event names key word, D ≤ 5. Typical mistakes: writing first, budgeting later; payoff in the middle; visual events on a fixed interval; **counting digits instead of spoken words**. Studio: saved as `videos/<slug>/script.json`, qa.ts runs pacing checks automatically.

---

## 4. Consolidated studio artefacts named in this part (all UNTESTED/ILLUSTRATIVE unless noted; built in Ch8–10)

Folder/file layout implied (Fulcrum):
- `CLAUDE.md` (rulebook), `brand/brand.md` (voice rules, banned phrases, colour roles, Hooks section with promise rule).
- `.claude/skills/<name>/SKILL.md` (+ `references/…`): `research-fact-check` (→ research.json), `hook-writer` (→ hooks.json; references/hook-types.md holds 13 T + 14 VH + rubric), `scriptwriter` (→ script.json; hook words become S01–S02; writes payoff; self-checks pacing; tags idea units), `visual-director` (→ storyboard.json; expands chosen visual hook; enforces frame-0 rule), `audio-director` (re-times SFX/animation frames in spec.json from narration/words.json), `quality-reviewer` (runs qa.ts, judges only non-measurable items; `references/qa-thresholds.md` §Pacing), `experiment-designer` (optional; → experiments/<id>.json).
- Subagents: `script-reviewer` (independent context; gets hooks.json + script.json, not writer's conversation; checks every promiseCheck at Gate 2); `qa-reviewer` helper scoring the frame-0 still (Gate 3). Research subagent mentioned generically.
- Per-video data: `videos/<slug>/research.json` (approved claims F01…, learning objective, misconception), `hooks.json`, `script.json` (segments: text, words, start, end, wpm, purpose, emphasis/units), `storyboard.json` (frames[].motion keyed to words; first frame = frame 0), `spec.json` (scenes[] with type, durationInFrames, sfx[].atFrame, sensitive flag, notes incl. music reason; narrationTimeline), `narration/words.json` (word timings), `gates.json` (gate1..gate4 `.approved`, notes for warn justifications), `qa/qa-report.json` (checks[] id/category/status/measured/threshold/note).
- `scripts/qa.ts` with check ids: pace.segmentWpm, pace.overallWpm, pace.density, pace.rest, pace.loop, timing.boundaries, timing.hold, timing.minScene, timing.total, timing.lastWord, timing.sfxDensity, sync.keyedEvents, sync.captions, sync.transitionWhoosh, sync.music.
- `npm run validate -- <slug>` — zod schemas for each contract (hooks, qaReport, etc.).
- `analytics/snapshots/<slug>/<platform>_7d.json` (and 24h/72h snapshots), `experiments/<id>.json` {hypothesis, variants[2], primaryMetric, decisionRule, confounds}.
- Design tokens: colours with fixed meanings (amber = demand/emphasis, teal = supply, alert colour, ink); motion.base 15f, motion.slow 24f, motion.stagger 4f, signalWipe 15f, springPop; hook text ≥ 96 px; on-screen text ≤ 60 chars; captions ≤ 2 lines.
- Scene components: diagram, kineticType, comparison, dataOverlay (StatBar), photoAnnotation, endCard; source-line element; priceTag.
- Gates: Gate 1 facts → Gate 2 hook + script (before paid voice/render) → Gate 3 look/frame-0 still (before audio + full render) → Gate 4 final cut on a phone. Publishing manual.
- Rule texts verbatim (for CLAUDE.md/skills): promise rule (p38), frame-0 rule (p54), word-keyed events rule (p85), measure-in-code rule (p98).
- Only TESTED item in this part: none. (Book says the Ch8 21 s prototype is TESTED on Remotion 4.0.539.)

## 5. Topic index for this part
- **Voice:** narration starts 00:00.2; 150–165 wpm house range, ≤170 ceiling, ≥120 questions; numbers spelled as spoken; word budget before paying for voice; timings shift after voice generation → re-key SFX from words.json; clean audio = credibility (0.60 pt drop); cut filler/pauses rather than speed up; 0.3–0.5 s silences 2–3× per 45 s; ~0.4 s gap before payoff; last word ≥ 0.3 s before end.
- **Music:** none by default; optional bed ducked under voice; written reason required; meta-analysis shows no benefit, small cost for reading/memory.
- **SFX:** tick (per element/label, ≤4/s), thud (~120 ms low tone, key numbers; used only twice), whoosh 4 frames before each wipe, sting at end card/sign-off sound, soft hum/crack/paper slide/knife as hook options; one per new idea; none on elaborations; none on sensitive/harm/emergency scenes; never carry meaning alone; habituation risk.
- **Captions:** non-optional; ≤ 2 lines, digits allowed; appear no later than first word, stay until last word ends; a caption change is a visual event; Ch4 §4.3.1 sets size/rate.
- **Colour/branding:** fixed-meaning palette (amber demand/emphasis, teal supply, alert outline); brand constant while hook techniques rotate; no logo sting at open; sign-off "Fulcrum. How things actually work." end card ≤ 2.5 s; no real brands, app interfaces or identifiable people; label simplifications "Simplified".
- **3D:** only mentioned as "simple 3D" in animated approach (p16); nothing else in this part.
- **Automation/publishing:** publishing always manual; Trial Reels or separate posts a week apart for hook tests; snapshots 24h/72h/7d; skip rate primary; sends per reach secondary; Instagram retention chart (Aug 2025); Shorts view definition change 31 Mar 2025; Instagram uses sends as ranking signal.
- **Overstated claims flagged:** 1.7 s, 63%/3 s, 8 s goldfish, "cut every 2 s", 83% muted (unaudited), "69% in public" (not in source), Lillard & Peterson "fast editing rots brains", "TikTok brain", Mayer medians overstate feed effects, question headlines +175% (confounded), Kuaishou 18 s median (production not performance), self-reference "use you" (unchecked).
