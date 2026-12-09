# Notes F — The Explainer Playbook, Ch. 10–12, Conclusion, Glossary, Resource Index

Source: /tmp/claude-0/s/632262733184/scratchpad/book/book.txt lines 26646–35944.
Page refs = the book's running-footer page numbers (pp. 470–~640). "Fulcrum" = the book's fictional
teaching studio; its surge-pricing video (`why-surge-pricing`, 49.2 s master) is NEVER published in the
book — no results exist for it. The only real performance data is ONE Spare Thought Studio Reel (§10.9).
Book's code blocks are mostly labelled "ILLUSTRATIVE — not executed"; I mark TESTED/UNTESTED accordingly.

---

## CHAPTER 10 — Growth, Platforms & Recommendation Algorithms (pp. 470–513)

### Core argument (p. 471)
Most growth advice fails three ways: treats IG/TikTok/YouTube as one "algorithm"; presents guesses as
facts ("you need a 10% share rate" — no platform has ever published a weight or threshold); reads one
post as proof. Replace with three habits: (1) know what each company has confirmed, and WHEN (date every
claim); (2) know what every metric counts and what it divides by; (3) publish as a sequence of tests
written down in advance (pre-registration).

### Vocabulary (pp. 471–472)
- Recommender stages: **eligibility** (may it be recommended at all) → **candidate generation** (billions
  → few thousand) → **ranking** (predict this person's response) → personalisation.
- Signal = any clue; weight = how much it counts. Platforms publish some signals, never weights.
- Views = plays incl. replays (IG, YT Shorts; TikTok's official def. unverified). Reach (IG Reel
  "viewers") = unique accounts. Profile visits = visits not people. Follows = accounts. Purchases never in
  app insights (your shop). Sends = shares by DM. Denominator = what you divide by.
- A/B test; Trial Reels = quasi-experiment (you don't control who sees which); pre-registration = write
  guess, measure, decision rule before seeing results.

### How feeds work / what you cannot know (pp. 472–475)
- All three predict per-viewer value. TikTok: predicted actions (watch time, finish, skip, favourite)
  combined into one score. Meta: "how often or how long a person watches". YouTube: clicks, watch time,
  surveys, shares, likes, dislikes → "valued watchtime".
- Consequences: (1) scored per viewer, no single quality score; (2) early viewers' behaviour is evidence
  for the next similar viewer; (3) eligibility before ranking — breaking an originality/safety rule = not
  a candidate at all, not "ranked lower".
- Noise evidence: Boeker & Urman 2022 sock-puppet TikTok audit (Jun–Aug 2021, 39 scenarios, 30,436 posts):
  identical idle accounts saw 66–70% different posts; follow shifted feed 1.59%, watch 0.98%, like 0.92%,
  control 0.59%. Mosnar et al. 2025 (SIGIR): earlier audits hard to reproduce, short-lived. Vombatkere et
  al. 2024 (347 users, 9.2M views): known interests drive ~30–50% of first 1,000 recs; ~50–70% is
  exploration — "how an unknown account reaches strangers".
- Practical: you don't need the formula. Earn watching/finishing/sharing/following from strangers via
  hooks, pacing, explanation, design (Ch 1–4).

### Instagram Reels — confirmed (pp. 475–477), "as of 2 Nov 2026"
- Mosseri, Jan 2025: "top three signals ... watch time, likes and sends." Watch "average watch time, likes
  per reach, and sends per reach". "Likes are slightly more important for connected content, and sends are
  slightly more important for unconnected content" (non-followers). "Slightly" is the only quantity.
- Denominator example: 30 sends/1,000 reach = 3.0% vs 300/50,000 = 0.6% — always divide by reach.
- Meta system cards: "Not interested" temporarily lowers ranking score of similar content.
- Originality (30 Apr 2024): of identical content only the original is recommended, replacing copies;
  repeat reposters without material enhancement not shown in recommendation surfaces; eligible content has
  NO visible watermarks; eligibility restored "after enough time has passed".
- **Account Status** (professional dashboard) shows possibly-ineligible content, delete, appeal. Check it
  whenever a run of Reels stops reaching non-followers — silent eligibility looks like "algorithm stopped
  liking me".
- Studio rules: export masters from own renderer (no other platform's watermark); never re-upload an
  identical render as a "second chance" — variants must genuinely differ.
- Length: 21 Jan 2025 US creators up to 3 min (from 90 s), eligible for non-followers in Reels tab/Explore.
  Limits vary by account — check the selector.
- Views: 7 Aug 2024 "Views" = primary metric across formats, repeat views counted.
- Aug 2025: per-Reel **Retention chart** ("the flatter the line, the more engaged") and **skip rate**
  replaced "view rate": % of VIEWS skipped in first 3 s (denominator = views, not people).
- **Trial Reels** (10 Dec 2024): shown to non-followers first; off followers' Feed/Reels tab and grid
  unless shared; results after ~24 h; share manually or auto-share if it performs well on views in first
  72 h.
- Hashtags: Dec 2025 cap gradually to **five** per reel/post caption. Mosseri Feb 2025 hashtags "don't
  work" for reach; May 2025 they help show what a post is about.
- "Your Algorithm" (US, 10 Dec 2025): viewers see AI summary of their Reels interests and choose topics.
  Consistent topic identity *may* help placement — hypothesis.
- AI labels: 1 Jul 2024 "Made with AI" → "AI info".
- Unknown: weights/thresholds, test-audience size, Reels system card wording; Google indexing of pro
  accounts (reported 10 Jul 2025, unverified); UK/US eligibility for subscriptions/gifts; Facebook Content
  Monetization invite-only beta from 2 Oct 2024.
- Myths: "10% share rate needed" (no threshold published); "hashtags boost reach"; "algorithm stopped
  liking me" (often eligibility).

### TikTok — confirmed (pp. 478–479)
- 18 Jun 2020 newsroom: signal categories "User interactions", "Video information", "Device and account
  settings" (lower weight). Finishing a longer video "would receive greater weight". "Neither follower
  count nor ... previous high-performing videos are direct factors" (2020 — quote with date).
- Current Transparency Center list adds "your follow relationships", recently watched/finished/liked/
  skipped, region, device language, hashtags, video length.
- Support page (only Japanese version retrieved): watch time generally weighted more heavily than other
  factors for many users.
- For You eligibility standards: allowed on platform ≠ recommended. From 17 May 2024 (press) accounts with
  content "problematic if viewed in clusters" may be temporarily FYF-ineligible. Repost/unoriginal wording
  unverified.
- EU users can switch off personalisation (DSA, Aug 2023). May 2024 auto-labels AIGC uploaded from other
  platforms using **C2PA Content Credentials**; creator AI label since Sep 2023. "If any tool in your
  pipeline writes Content Credentials, expect TikTok to read them."
- Analytics: views, play time, avg watch time, full-watch share, retention, new viewers, traffic sources,
  search queries (official defs not retrieved).
- **Creator Rewards Program**: original videos **over 1 minute**; 18+, ≥10,000 followers, ≥100,000 views in
  last 30 days, good standing; weighted by originality, play duration, search value, engagement. No RPM
  published. Subscriptions (beyond LIVE, Sep 2024) same thresholds, 10 markets incl. UK/US.
- A 49-s explainer is simply ineligible — business decision, not reason to pad.
- US ownership: TikTok USDS Joint Venture finalised 22–23 Jan 2026 (Oracle, Silver Lake, MGX 15% each,
  ByteDance 19.9%; algorithm in Oracle US cloud). US FYF may drift; older US audits possibly dated.

### YouTube Shorts — confirmed (pp. 480–482)
- Goodrow 15 Sep 2021: clicks, watch time, surveys, shares, likes, dislikes; optimise "valued watchtime"
  (1–5-star survey; only 4–5 count; model predicts for non-responders). Tip: hook that doesn't pay off can
  keep watch time and lose the survey — "only promise what you pay off" is also a ranking strategy
  (hypothesis).
- 15 Oct 2024: Shorts up to 3 min, square or taller. 31 Mar 2025: view = every start or replay; old count
  now "engaged views" (basis for YPP eligibility and earnings; threshold unpublished). "Viewed vs swiped
  away" in Studio (secondary-source definition).
- 15 Jul 2025: "repetitious" renamed **"inauthentic content"**: must not be "mass-produced, generic,
  repetitive, or manipulative"; example "AI-generated content made with generic or unoriginal templates
  giving the impression of mass production"; applies to the channel as a whole. Templated studios must take
  this seriously.
- 18 Mar 2024: disclose realistic synthetic content ("could easily mistake for a real person, place, scene,
  or event"); scripts/captions/clearly unrealistic/minor edits exempt; YouTube may add label itself.
- Todd Sherman (Shorts lead): no 5- or 10-per-day threshold; reposting underperforming Shorts could be
  flagged as spam.
- Money: YPP 1,000 subs + 4,000 watch hours/12 mo OR 10M qualified Shorts views/90 days; YPP updates
  announced from 1 Feb 2027. Lower tier (500 subs, 3 uploads/90 d, 3,000 h or 3M Shorts views) reported by
  vidIQ, not on official page. Shorts Feed ad revenue pooled monthly; split by creator share of engaged
  views; **creators keep 45%** of allocated revenue.
- Unknown: engaged-view threshold, weights, whether Shorts help/harm long-form, whether pausing penalised.

### Table 10.1 side by side (p. 482) — key "look first at"
- Instagram: **skip rate and sends per reach**. YouTube: swipe-aways and engaged views. TikTok: retention
  and full-watch share.
- Experiment tool: only Instagram Trial Reels; none found for TikTok/Shorts.
- Untested hypotheses row: IG "you have to see this" payoff raises sends/reach; TikTok >60 s explainers
  with spoken keywords earn more search traffic; YT full hook payoff lowers swipe-aways on later Shorts.

### Metric definitions & denominators (pp. 483–486)
- Impressions (times shown; rarely a good denominator) ⊃ reach/viewers (unique accounts; THE denominator
  for likes/sends per reach — on a Reel IG's "Viewers" matches API "reach") ⊃ interactions.
- Five separate counts never slices of one another: views (plays), viewers (accounts), profile visits
  (visits), follows (accounts — from any route incl. Follow button on the Reel), purchases (orders, your
  shop). "Log each count on its own with its unit; name the two counts every time you divide." Rate >100%
  → top and bottom count different things.
- **Table 10.2** Instagram: Views (every play, official Aug 2024); Viewers (unique accounts, = API reach);
  Reach (unique accounts ≥1 view; base for likes/sends per reach; Meta API docs); Skip rate (views skipped
  in first 3 s ÷ views; official); Profile visits (visits, not people); Follows (accounts; where tapped not
  stated); Retention curve (share still watching each second ÷ starters). YouTube: Views (every start or
  replay, Mar 2025); Engaged views (past unpublished threshold; revenue share; YPP counts "qualified Shorts
  views"); Viewed vs swiped (÷ Shorts-feed viewers, assumed). TikTok: watched full video (÷ views,
  unverified); qualified views (rewards, unpublished). All: Avg watch time (total time ÷ views as each app
  defines); Purchases (your shop).
- Meta API (Instagram Media Insights) defines reach = unique users who saw the reel ≥ once; profile_visits
  = times profile visited; follows = users following; **reels_skip_rate** per view (note 38, p. 512).
- **The five derived rates to log for every video** (p. 486):
  1. APV = avg watch time ÷ video length × 100 (24.6/49.2 = 50%). Compare different lengths.
  2. Sends per reach = sends ÷ accounts reached × 100.
  3. Follows per profile visit = follows ÷ profile visits × 100 — rough UPPER-BOUND, ratio of two counts,
     not a conversion rate, can exceed 100%.
  4. Follows per 1,000 views = follows ÷ views × 1,000 (understates per person; per 1,000 viewers is the
     per-person version).
  5. Views per viewer = views ÷ unique viewers (rewatch signal; an average).
- Warnings: platform's own "like rate" may use an unstated denominator — compute your own from raw counts;
  numbers are platform-defined, unaudited; definitions change (IG plays → views Aug 2024 broke every
  cross-date comparison). Annotate the log at the change date; never compare across silently.

### Reading real analytics: one Spare Thought Studio Reel (pp. 487–491)
"How supermarket anti-theft gates work", made with a third-party AI-agent video pipeline. n = 1.
Captured 1 Nov 2026. Split strictly into **Observed** vs **Hypothesis**.
- Observed: views 5,413,109; viewers 4,272,908; avg watch 53 s of 1:36 (APV ≈ 55%); follows 4,140;
  profile visits 6.8K. Likes 245K; saves 33.3K; reposts 3.3K; comments 672; shares field "--". Rates:
  skip 25.8% ("Lower"); like 5.6%, save 0.8%, share 0.8%, repost 0.1%, comment 0.0% (each "Higher") —
  screen says "Rates are listed in order of importance to reach." Non-followers 99.9%. Sources: Reels tab
  89.5%, Explore 9.3% (98.8% together); profile/Stories/Feed ≤0.2% each. Top 5 countries US 26.5%, UK 8.4%,
  DE 8%, AU 5.3%, IN 5% (~47% not broken down). Age 18–24 43.1%, 25–34 38%. Retention drops steeply to
  ~¾ in first seconds, then near-linear, ~½ at ~1 min, steps near 1:15/1:24, sharp final drop. Like-timing
  curve spikes ~1:14–1:16 and ~1:22–1:24 and at the end. Views-over-time chart lagged the summary card
  (4.8M vs 5.41M).
- Readings: views/viewers = 1.27 → ~1.14M repeat plays (estimate). **Denominator forensics**: save rate
  0.8% = saves ÷ viewers (0.78%), not ÷ views (0.62%); like rate 5.6% matches neither ÷ viewers (5.73%) nor
  ÷ views (4.53%) → unknown denominator → compute your own. Share rate shown though count "--" →
  uncheckable. "Lower" skip compares to your typical reel (dashed line), baseline method unpublished.
  Follows ≈ 61% of profile visits — NOT a conversion rate. 0.76 follows/1k views; 0.97/1k viewers.
- Hypotheses only: like spikes coincide with payoff ("why a shopper who has paid can still set the gates
  off"); steep early fall = opening sorted viewers; geography = English explainer travelling. Myth check:
  "the hook made it go viral" — unknowable from one post. Write "consistent with", never "caused".

### Audience geography (pp. 491–493)
- DataReportal Digital 2026 ad reach (late 2025): US YT 254M / IG 182M / TikTok 153M adults; UK 55.5M /
  35.5M / 26.8M; DE 64.7M / 31.3M / 23.7M; India YT 500M / IG 481M / TikTok banned.
- Meta Facebook ARPU Q4 2023 (last regional disclosure): US&Canada $68.44, Europe $23.14, worldwide $13.12,
  APAC $5.52, RoW $4.50 (~12× US vs APAC). Q3 2026 revenue by user geography: US&C 44.7%, Europe 22.4%,
  APAC 18.4%, RoW 14.5%.
- Four separate questions: reach; what advertisers pay; relevance of your product; whether people convert.
- Decisions: if income = platform revenue share, high-ARPU audiences matter more per view — check country
  split monthly (rule of thumb); if income = own products/services, judge by where buyers are; untargeted
  market arriving → check topic/language/posting time, build for who arrived; never project revenue from a
  views-by-country chart.

### Experiments (pp. 493–496)
- Noise: SE of a rate = √(p(1−p)/n). p = 0.30, n = 1,000 → SE 0.0145 → 95% ≈ ±2.8 points. Simulation: 7 of
  40 identical pairs differed by ≥3 points by chance.
- Remedy: **Pair** (variants of the SAME video, change one thing, usually first 2–5 s; renders/variants/
  H1V1.mp4, H3V1.mp4), **Repeat** (same kind of comparison across many videos, count wins),
  **Pre-register** (hypothesis, main metric, read time, what result changes practice).
- **Sign test** (one-sided): P(≥k of n) = Σ C(n,i)·0.5ⁿ. 7 of 8 → 9/256 ≈ 3.5%; 3 of 3 → 12.5% (not
  convincing). Write the n and required k before posting; record win/loss/no difference; persistent
  "no difference" = keep current rule. Crude but robust (works when metric defs unstated); treat as floor.
- **Trial Reels as quasi-experiment**: both versions judged by strangers, but you don't control who/how
  many/when; auto-share at 72 h gives winner extra exposure → read both at the SAME age (e.g. 24 h), before
  auto-share, and record that you did.
- Don't test by re-uploading Shorts (spam). Whether IG treats two own variants as distinct under
  originality rules is unpublished → post variants as Trial Reels, not two public posts.
- Correlation ≠ causation ("Reels with faces get more reach"). When you can't pair, log it, write
  "consistent with", treat as next hypothesis.

### Growth decisions (pp. 496–498) — all rules of thumb/hypotheses unless quoting a platform
- Niche: **broad curiosity, narrow promise** — Fulcrum: every video answers one how/why question about a
  mechanism, one voice and visual system; promise "How things actually work." Decide once, write it in
  `brand/brand.md`, judge topics against it.
- Topic selection: things people meet; common misconception to correct; showable in a few scene families;
  passes fact checkpoint with named sources. Business/finance = high-value audiences but strictest burden:
  source company claims, label company-authored research ON SCREEN, no logos/interface replicas; drifting
  into what-to-buy is no longer an explainer.
- Frequency: Instagram 2025 "post original content consistently". The "two feed posts a week" Mosseri
  2021 line has no original source — not guidance. No platform publishes a minimum frequency.
  **Frame cadence as capacity: pick a rhythm sustainable at your quality bar for twelve weeks** (experiments
  need repeated pairs).
- **Captions**: first line states what the video answers (before the "more" cut-off); name sources where
  claims depend on them. **Keywords**: say searchable words early and show them in captions (TikTok "search
  value"; hypothesis). **Hashtags**: 2–5 descriptive (IG cap 5; master uses 3). **Cover**: reads at grid-
  thumbnail size; hook-scene still with headline visible (rendered by scripts/stills.ts).
- Profile: track follows/profile visit separately (upper bound); avatar reads small; bio states the promise
  in one line; first grid posts = clearest examples.
- Comments: genuine questions → `topicIdea` column of analytics/analytics-log.csv; a comment correcting a
  fact matters more — check, pin a correction if right, record in docs/decisions.md.
- Cross-posting: same render to all three if no watermarks, within length limits, AI disclosures added.
  TikTok <60 s ineligible for rewards → plan some longer cuts deliberately if rewards matter.
- **Table 10.4 Publishing decisions** (p. 498):
  | If | Then | Basis |
  |---|---|---|
  | Starting with no followers | Optimise non-follower discovery: hook, early retention, sends | Rule of thumb + Mosseri |
  | Skip rate high | Test a new opening before changing the body | Hypothesis |
  | Retention flat but sends low | Test a payoff line built for sharing; check caption | Hypothesis |
  | Profile visits high, follows low | Fix profile (bio, avatar, pinned posts), not the video | Rule of thumb |
  | Reels suddenly reach no non-followers | Check Account Status first | Instagram Apr 2024 |
  | Want TikTok rewards | Plan deliberate >60 s versions | Industry report |
  | Topic takes off in untargeted market | Check language/topic; build for who arrived | Rule of thumb |
  | Want to repost a flopped Short | Don't; make a genuinely new variant | YouTube Shorts lead |

### Worked example: preparing the surge video (pp. 498–503) — ILLUSTRATIVE, NOT EXECUTED
- **publish.json** written by `publishing-prep` (reads script.json, hooks.json, research.json, QA report);
  "packing list for upload day"; never uploads. Fields: slug, renderFile, postCaption (first line = the
  question; sources incl. "Uber-authored, not peer-reviewed"; "Not affiliated with any ride app"; 3
  hashtags), hashtags[], coverFrame (96 = 3.2 s, first frame with headline fully on screen and safe-area
  pass), platforms {instagram: format reel, trialReel true, aiLabel "review"; tiktok: aigcLabel "review",
  creatorRewardsEligible false; youtube: short true, alteredContent "review"}, checks[] {id, status, note}:
  `pub.watermark`, `pub.hashtags` (3 of max 5), `pub.sources` (all on-screen numbers map to claims
  F01–F16), `pub.disclosure` (WARN: synthetic narration — human decides per platform; "When in doubt,
  disclose"; recorded in gates.json notes), `pub.length`; `uploadedBy: null` (person fills in). Validate
  with a publish zod schema in src/spec/ (UNTESTED). Any `warn` needs a human decision.
- Disclosure nuance: TTS narration + coded animation. Animated diagram clearly not "realistic"; a
  natural-sounding narrator is a closer call.
- **Upload checklist** (p. 500): render 1080×1920, 30 fps, H.264 + AAC, −14 LUFS integrated. Human:
  1 watch on a phone sound on then off (captions carry meaning); 2 confirm matches qa-report.json
  (tech.format, tech.duration, audio.loudness); 3 note pixel format — tested prototype render used
  **yuvj420p**, platform acceptance untested; 4 if rejected/colour shift re-encode with `-pix_fmt yuv420p`;
  5 re-run QA on re-encoded file; 6 IG version as Trial Reel; 7 TikTok/YouTube as normal posts with AI
  labels decided; 8 record each post URL and time in analytics-log.csv. Official encoding recs unverified —
  prefer platform's help page.
- **Pre-registered hook test** exp-001 (H1 dated outage vs H3 misconception-first; same V1 map, body,
  cover, caption; trial Reels). Experiment JSON template (reproduce):
  ```json
  {
    "id": "exp-001-surge-hook",
    "slug": "why-surge-pricing",
    "hypothesis": "Opening by naming the misconception (H3) lowers skip rate versus opening with the dated outage (H1), with the same visual (V1) and identical body.",
    "variants": ["H1V1", "H3V1"],
    "method": "trial-reels",
    "primaryMetric": "instagram.skipRate (per view, first 3 s)",
    "secondaryMetrics": ["averageWatchTime", "sendsPerReach", "followsPer1000Views"],
    "snapshotAges": ["24h", "72h"],
    "decisionRule": "Read both at 24h, before any auto-share. Record a win for the variant with the lower skip rate only if the difference is ≥ 3 percentage points and both have ≥ 1,000 views; otherwise record 'no difference'. Count wins for 'misconception-first' across ≥ 8 paired videos before changing house hook rules (sign test, one-sided, p ≤ 0.05).",
    "confounds": ["Variants posted 24 h apart: day-of-week effect", "Exploration audiences not controlled or equal", "Auto-share after 72 h changes exposure", "Single topic: result may not generalise", "Platform metric definitions may change mid-test"],
    "result": null
  }
  ```
  3-point threshold from the noise model (±2.8 at 1,000 views); 8-pair rule from sign test. Bigger
  audience could justify higher view floor + lower threshold. "What matters is that the rule comes before
  the data." Timeline: Day 0 write exp; post H1V1, then H3V1 (24 h apart); decide at each 24 h; 72 h
  secondary; after ≥8 pairs sign test → 7–8/8 change house hook rule + decisions.md; else tally only.
- **Snapshots at 24 h, 72 h, 7 d, 28 d.** analytics-log.csv header (denominator in column name):
  `slug, platform, postId, postedAt, snapshotAge, variant, lengthS, views, viewers_or_reach, avgWatchS,
  apvPct, skipRatePct_perView, likes, likesPerReachPct, sends, sendsPerReachPct, saves, follows,
  profileVisits, followsPerProfileVisitPct, followsPer1kViews, followsPer1kViewers, nonFollowerPct,
  topSource, topCountries, experimentId, notes, topicIdea`
- Dashboard (placeholder, untested layout): tiles = videos posted, median APV, median skip % (per view),
  median sends % (per reach); video table (slug, platform, APV, skip, sends, follows/1k views, exp);
  experiments panel ("Pairs: 3 of 8 · wins 1 · losses 0 · no diff 2 · Decision only after 8 pairs");
  topic ideas from comments. "Medians across videos say more than any single post."

### Experiment write-up template — before/after (p. 504)
- BEFORE (bad): "Posted the question-hook version Tuesday and the stat-hook version Wednesday. Question
  hook got 40k views vs 12k! ... switching all hooks to questions."
- AFTER (good, reproduce as template): "exp-007, pair 3 of 8. H2 (question) vs H1 (number), same V1 visual
  and body, both trial Reels. 24-h snapshots, both before auto-share: H2 skip 24.1% (per view, n = 3,940
  views); H1 skip 26.0% (n = 3,610). Difference 1.9 points, below our 3-point rule: recorded as 'no
  difference'. Views not compared (exposure is not controlled). Running tally for 'question first': 1 win,
  0 losses, 2 no-difference. No change to house rules. Possible confound: H2 posted on a Tuesday, H1 on a
  Wednesday."
- Elements: experiment id + pair number; variants & what's held constant; method; snapshot age & before
  auto-share; pre-registered metric with denominator and n; apply the written rule; say what was NOT
  compared; running tally; decision (or no change); confounds.

### In your studio: publish, measure, learn (pp. 504–508) — all ILLUSTRATIVE / UNTESTED
Three rules:
1. **Never post automatically.** "publishing-prep prepares; a human publishes. Never call any upload or
   posting API or CLI." Lives in videos/<slug>/publish.json (uploadedBy) and .claude/hooks/guard-bash.sh
   (blocks upload/posting commands) + final checkpoint in gates.json. [NOTE for our pipeline: Broadcast
   auto-posts via its own scheduler — book's stance is stricter; we can keep the spirit by gating auto-post
   on publish.json checks passing and human approval of disclosure warns.]
2. **Every rate names its denominator.** Column headers + analytics-interpreter output rules; skill refuses
   rate without stated denominator.
3. **Pre-register before posting variants.** "No variant is posted until its experiment file exists.
   Results are read only at the pre-registered snapshot ages." experiments/<id>.json (hypothesis,
   primaryMetric, snapshotAges, decisionRule, confounds) + experiments/experiment-log.csv. publishing-prep
   check `pub.experiment` warns if renders/variants/ exist with no experiment file.
Skills (data contracts):
- **publishing-prep**: in = approved slug; reads script.json, hooks.json, research.json,
  qa/qa-report.json, assets/licences.json (attributions). Out = publish.json (caption, 2–5 hashtags, cover
  frame, per-platform flags, checks) + cover still for approval. Never uploads.
- **experiment-designer**: in = plain-words hypothesis + slug. Checks variants differ in exactly ONE
  element; writes experiments/<id>.json with rule from §10.11; appends experiment-log.csv. If asked for an
  impossible design (randomised test on TikTok), says so and proposes nearest honest design.
- **analytics-interpreter**: in = human-saved snapshots analytics/snapshots/<slug>/<platform>_<age>.json
  (metrics exactly as displayed + capturedAt). Computes rates, appends analytics-log.csv, applies open
  experiment's rule at the right age, writes reading_<age>.md with **Observed** and **Hypothesis** lists;
  no causal verbs about a single post. Never logs in or scrapes (keeps inside platform terms; a person
  looks at the real screen). [Our pipeline pulls stats via the API — the Graph API insights route is the
  legitimate equivalent.]
- Condensed SKILL.md (p. 506–507, UNTESTED): frontmatter name analytics-interpreter, argument-hint
  `<slug> <snapshot-age>`, allowed-tools Read, Write, Glob. Inputs: snapshots/$0/*_$1.json; experiments/*.json
  where slug==$0 and result null; videos/$0/spec.json (length). Steps: 1 copy raw counts, never re-type from
  memory; 2 compute apvPct, sendsPerReachPct, likesPerReachPct, followsPerProfileVisitPct, followsPer1kViews,
  followsPer1kViewers — use reach where shown else viewers and name it in header; 3 never compute a rate
  with missing denominator → "n/a (denominator not shown)"; 4 apply open experiment's decisionRule exactly,
  win/loss/no-difference, do not edit rule; 5 append one row per platform; 6 write reading with Observed /
  Hypothesis (each "testable hypothesis" + the test that would check it). Forbidden: causal verbs (caused,
  drove, because of, made it go viral); comparing headline views between variants as evidence; claims about
  platform weights/thresholds. Check: no "caused/drove/viral" in reading.
- **Learning loop**: closes only when a result changes a rule. Sign test clears threshold → edit
  hook-writer's references/hook-types.md, logged in docs/decisions.md with experiment id, tally, date.
  Anything else changes only the tally. "Asking Claude to 'improve itself' without evidence just produces
  confident edits." Diagram: Checkpoint 4 → publishing-prep → human uploads variants as Trial Reels → human
  saves snapshots 24h/7d/28d → analytics-interpreter → experiment-designer (sign test ≥8 pairs) →
  decisions.md + hook-types.md; topic ideas from comments → next research.json.

### When things go wrong (pp. 508–509)
- Follows/profile visit >100% → ratio of two counts, upper bound.
- "Algorithm hates my last five Reels" → eligibility (watermark, repost rule, guideline strike) or noise →
  Account Status first; then compare medians across ≥10 posts.
- Variant "won" by 30,000 views → compare pre-registered per-view/per-reach metric at same age.
- Rates disagree with spreadsheet → platform's unstated denominator; recompute, note gap.
- Result flips at 72 h → auto-share; decide at 24 h.
- Old comparisons broken → definition change (IG Aug 2024; Shorts Mar 2025): annotate log at change date.
- Shorts revenue < views suggest → money uses engaged views; track separately.
- Reposted Short flagged → make a genuinely new variant.
- Monetisation reviewed "inauthentic" → visibly templated near-identical videos → vary scene families and
  structure per topic; every video carries its own research and explanation.
- Geography chart prompts pivot → exposure ≠ intent; judge by own signups/sales by country.
- Interpreter writes "the hook drove 5M views" → forbidden-verbs rule + human review.

### §10.17 Pre-publish & learning checklist (p. 509) — reproduce
- Account Status checked; no eligibility warnings.
- Render exported from the studio, no other platform's watermark.
- Caption states the question in the first line; names sources where claims depend on them.
- Two to five hashtags (IG cap 5).
- AI-disclosure decision recorded per platform in gates.json notes.
- Watched on a phone, sound on and off.
- Variants posted as Trial Reels, with an experiment file written first.
- Snapshots saved at pre-registered ages, before any auto-share.
- Every rate in the log names its denominator.
- Readings separate Observed from Hypothesis; no causal verbs about single posts.
- House rules changed only when an experiment's threshold was met, with a decisions.md entry.

### Exercise §10.18 (pp. 510–511): second hook test on "why leaves change colour" (misconception
"Autumn doesn't paint leaves yellow" vs question "Where does a leaf's yellow come from?"). Steps: hooks.json
entries with claimIds + promiseCheck; differ only in first 3 s narration + on-screen text; one metric with
denominator; exp file with views floor, justified threshold, ≥4 confounds; publish.json; blank CSV row.
Typical mistakes: views as main metric; changing cover between variants; rule a single pair can satisfy;
claiming seasonality as fact.

### Ch10 key takeaways (p. 511)
Platforms confirm signals and dates, never weights; eligibility first (Account Status); compute every rate
yourself with named denominator; n=1 teaches reading not causes; pre-register, pair, repeat; change house
rule only when tally clears its bar.

---

## CHAPTER 11 — Creator Monetisation & Business Development (pp. 514–553)

### Core argument (p. 515)
Attention is not income; build the bridge. Two framing facts: creator income is very unevenly spread
(plan on the median), and almost every route depends on something you don't control (platform payout
rules, brand budgets, checkout fees, law). Written for UK creators (US/EU notes). "General guidance, not
legal advice", UK law as at 2 Nov 2026.

### Vocabulary (pp. 515–516)
Monetisation route; **owned audience** (email list; follower count = rented audience); CPM; affiliate
marketing; attribution window (last-click vs first-click); VAT (20% UK, never seller income); merchant of
record (MoR); conversion rate (always "out of how many"); CAC (spend ÷ new customers); incrementality
(share of sales that wouldn't have happened without the channel); statutory rights.

### Five principles (pp. 516–523)
1. **Plan on the typical creator (median), not the headline.** Goldman Sachs: creator economy ~$250bn
   (2023) → ~$480bn (2027), ~50M creators, ~4% "professional" >$100k (method unpublished). IAB: US brands
   ~$37bn on creator ads 2025 (+26%). CreatorIQ (14,400 creators): top 10% got 62% of payments; 2025
   direct-payment campaigns mean $11,400 vs **median $3,000**. Roughly 4–11% of creators earn >$100k. "If a
   plan only works when you land a deal far above the typical one, it is a hope, not a plan."
2. **Every route has a dependency — count them.** Cheap-to-start routes (platform payouts) are third-party
   controlled and can shrink overnight; owned routes (email list, own products, direct clients) survive
   recommender changes. Map: effort-before-first-£ (x) vs who controls income (y). Bottom-left (platform
   payments, platform shop/affiliate, third-party affiliate, sponsorships) quick but easy to lose; top-
   right (courses/newsletters, licensing/templates, digital products) slow but hard to take away; email list
   underlies all.
3. **Owned contact outlives any platform.** Email list = most portable asset; needs consent / soft opt-in
   + unsubscribe in every message. Tip: start collecting emails early with a free sample/checklist.
4. **Sell what you made.** Five sellable things: (1) teaching principles (copyright protects expression not
   ideas), (2) original educational material, (3) original reusable tools (check every upstream licence),
   (4) creative services (time + licence to output), (5) someone else's proprietary system — NOT yours to
   resell, renamed or not. **Remotion licence**: commercial use OK "as long as you are not selling Remotion
   as a product itself"; free for individuals and orgs up to **3 people**; Terms silent on selling
   templates/starter kits (apart from Remotion Store) — don't assume silence = permission; tell buyers orgs
   of 4+ need their own paid licence.
5. **Each route has its own economics.** Table (p. 520): platform payments (share on eligible views;
   thresholds, low variable rates, length rules); sponsorships (fee per integration; lumpy; disclosure);
   affiliate (commission; low rates on physical goods, lost tracking); digital products (high margin; needs
   trust, consumer law); courses; newsletters (owned, recurring, slow); client work (uses studio capacity;
   scope creep); licensing videos (needs clean rights); templates (scale; support, upstream licences);
   software (highest ceiling; engineering/support/security); email list & website/checkout (enablers;
   PECR/UK GDPR; fees/tax/legal pages).
- **Platform payments = bonus, not salary** (p. 521): TikTok Rewards 18+/10k/100k-30d/>1 min — 45-s
  explainer doesn't qualify; YouTube Shorts pool, creators keep 45%; Meta FB Content Monetization invite
  beta Oct 2024; UK IG subscriptions/gifts unverified.
- **Sponsorship quote** (p. 521): Modash 2026 NA TikTok $50–$200/video at 1k–10k followers, $10,000+ above
  1M; one brand practitioner caps CPM at $20. Brands pay for expected views, not followers.
  **Fee = (V ÷ 1,000) × CPM + R**, V = median views per post over last 10 posts; R = extras (usage rights,
  paid promotion, exclusivity, revisions). 18,000 views × $20 CPM = $360 + $150 (3 months usage rights) =
  $510. Use median, not best post — brand will check. Price usage rights separately (stops "just a post"
  becoming a 3-month ad campaign).
- Digital products: know whether checkout is **merchant of record**. UK seller = non-EU; no EU VAT
  threshold for digital sales to EU consumers → EU VAT from the first sale unless MoR handles it, else
  register for **Non-Union OSS**. UK VAT registration above £90,000 taxable turnover.
- Courses/newsletters: Substack takes 10% of paid subscription revenue; beehiiv free tier to 2,500 subs.
- Client work: YunoJuno UK avg motion-graphics day rate £385. Price per deliverable; licence (where, how
  long, which countries, exclusive?) as separate line.
- Licensing/templates/software: scale without your hours but make you a support desk; start only once
  your studio runs reliably.

### §11.4 Quick decisions (p. 523)
- Under ~10,000 engaged viewers per post → build an email list and one small product first; sponsors price
  on views you don't have yet.
- Videos under 1 min → don't plan on TikTok Creator Rewards.
- Brand offers payment, gifts or commission → it is an ad; label upfront.
- Selling digital products to EU consumers → MoR checkout or Non-Union OSS from first sale.
- Recommending tools you use → join their programmes, label every link as ad, recommend only what you'd
  recommend unpaid.
- Others will sell your product → terms with refund hold, fraud rules, disclosure.
- Selling Remotion-based templates → read Remotion's Terms; tell buyers about their licence.
- Client wants news photos/logos → licence or replace (UK news fair dealing excludes photographs).
- Tempted to say "this made me £X" → only evidenced, typical claims with context.
- **Realistic AI depictions of real people or events, EU audience → label them; EU AI Act Article 50 has
  applied since 2 Aug 2026.**

### §11.5 Worked funnel: Reel → purchase (pp. 524–530) — ILLUSTRATIVE (invented counts, real rules/fees)
Product: Fulcrum's 30-page PDF "How Your Kitchen Works", £12 ex VAT = £14.40 to UK consumer.
- Eight steps: (1) educational Reel teaches the WHOLE idea, nothing held back; (2) **CTA after the payoff**
  at ~00:40: "If you want the other twenty-nine kitchen mechanisms, comment GUIDE and I'll send you the
  link." On screen: "Comment GUIDE for the £14.40 guide" (state price so nobody expects free); (3) profile
  bio link → same product page; (4) comment-to-DM tool (ManyChat, LinkDM, Inrō, CreatorFlow) sends one
  private message; (5) product page (contents, length, format, total price incl. VAT, who for, refund &
  cancellation terms); (6) checkout (Payhip or similar); (7) delivery after reg-37 cancellation step;
  (8) follow-up: confirmation email, one "getting the most from it" email, marketing only to consenters.
- **Instagram messaging rules** (Meta Private Replies API): ONE private reply per commenter on a post/Reel/
  ad, within **7 days** of the comment; more only if the person replies, within the **24-hour** window
  their reply opens; non-followers get it in Requests. Vendor glossary: outside window only
  non-promotional message tags; a human may reply manually up to 7 days. → The first message must do the
  whole job. Template: "Here's the link to How Your Kitchen Works (30-page PDF, £14.40 including VAT,
  instant download): [link] It covers the 30 most-asked kitchen mechanisms, with diagrams. Want a free
  3-page sample first? Reply SAMPLE and I'll send it." No automation should chase non-repliers.
- Free tier caps: ManyChat free 25 active contacts/month, Pro $39 for 2,500 (Oct 2026 trackers); LinkDM,
  Inrō, CreatorFlow also capped. Automation pausing at cap mid-breakout ignores the likeliest buyers.
- **Funnel formula S = V × c × o × k × b** (views × keyword comments/view × replies opened × openers who
  click × purchases/page visit). 40,000 × 0.8% = 320 comments → 60% open = 192 → 50% click = 96 visits →
  6% = 5.76 ≈ 6 sales. Plus bio path 70 visits → 4 sales. Total 10/166 = 6.0%. Use it to find the leakiest
  stage; each rate's denominator = the stage above.
- **Per-sale waterfall** (Payhip Free + Stripe UK): £12.00 + £2.40 VAT = £14.40; Payhip 5% of pre-tax
  −£0.60; Stripe 1.5% + 20p on £14.40 −£0.42; VAT paid over by Payhip as reseller −£2.40 → seller gets
  **£10.98**. 10 sales = £109.80 — "a single Reel is the wrong thing to judge. The asset that grows is the
  list": +30 consented sample sign-ups, 3 buy within a month (10%) → 13 sales + 30 contacts.
- Stripe UK: standard 1.5% + 20p; premium UK 2.8% + 20p; international 3.15% + 20p; EEA 2.5% + 20p; +2%
  currency conversion. Payhip Free 5% / Plus $29/mo + 2% / Pro $99/mo + 0% (+ processor). PayPal UK
  domestic 2.9% + 30p. Shopify Basic UK 2% + 25p, £25/mo (£19 annual). Fees on £20 / £49 sale: Payhip Free
  £1.50 / £3.39 … Stripe direct UK £0.50 / £0.94. Gumroad, Lemon Squeezy omitted (USD fixed fees).
- **Plan break-even S\* = ΔM ÷ Δp**: Payhip Plus vs Free $29/0.03 ≈ $967/month sales; Pro vs Plus
  $70/0.02 = $3,500. Stay on free tier until monthly sales clearly exceed S\*.
- **Measuring honestly** (p. 530): tag every link per Reel (`utm_campaign=reel-kettle`) or a Reel-specific
  discount code; record denominator and which "views" figure; expect leakage (device switching kills
  links; codes survive); normalise as **sales per 1,000 views** alongside totals.

### §11.6 Affiliates from both sides (pp. 531–537)
- Side A (you promote others): Amazon.co.uk 0–6% (5% books/home/tools, 3% all other, 1% video games);
  software often more (no reliable survey). Last-click inside window typical; Amazon "24-hour" unconfirmed.
  Short-form leaks attribution; discount codes survive. **CMA: tagging a brand or adding a link is not
  enough disclosure; commission is payment → label as ad.**
- Side B (your own programme) eight parts: recruitment (audience fit); tracking (unique link
  `?ref=partnername` + ideally code); attribution window (e.g. 30 days, first/last click); commission (% of a
  precisely defined amount — ex-VAT price clearest); **hold period** (payable only after refund window);
  payouts (schedule, method, minimum, roll-over); fraud rules (self-referral, cookie stuffing, leaked codes,
  brand-name search bidding); disclosure (Oct 2026 ASA/CAP/CMA: everyone in the chain incl. the brand is
  responsible). Tools: Payhip includes affiliate tracking (payouts manual); Rewardful, Tolt, FirstPromoter
  ~$49–$99/month at small scale; a handful of partners needs only built-in tool + spreadsheet.
- Worked beta: 20 creators, 3 months, 25% of ex-VAT price, payable 30 days after sale, monthly, £25 min.
  Commission £3.00 → Fulcrum keeps £7.98 (vs 25% of net receipts £2.75 → keeps £8.23 — "25% of what?"
  write the base and a worked sale into terms). Month 1: 60 referred, 3 refunded in hold → 57 valid;
  commission £171; Fulcrum net £454.86; reversed receipts £32.94; partners under £25 roll over. Without
  hold → £9 clawback, often uncollectable.
- **Cost per incremental sale C_inc = K ÷ (N × (1 − w))**: K £171, N 57: w 0% → £3.00; 30% → £4.29; 60% →
  £7.50. Estimate w via new vs existing emails among referred buyers, "Where did you hear about us?", or
  whether total sales rose vs moved. If C_inc > value of new customer, cut rate or drop partners.
- Planned Spare Thought Studio affiliate programme (pp. 535–537): NOT operating; ~25% illustrative; all
  terms TBC (rate/base, products, window, payout, platform, territory, disclosure, launch date, fraud &
  reversal). Intended: apply + agree to disclosure terms; unique link/code; pay after refund period; no
  commission on refunds, chargebacks, self-referrals, leaked codes, misleading-claim sales; every promotion
  labelled ad; recommend only what used/read; no income/results claims.

### §11.7 Legal basics (pp. 537–546) — UK as at 2 Nov 2026
- **11.7.1 Ads**: DMCCA 2024 Part 4 in force 6 Apr 2025; CMA can fine up to 10% global turnover; hidden
  advertising = misleading practice. CAP Code 2.1 "Marketing communications must be obviously identifiable
  as such"; 2.3 commercial intent clear. CMA creator guidance (updated 3 Sep 2025): label visible
  immediately — not only in bio, not buried in hashtags, not behind "more"; in video, label at the START;
  any follower count. Oct 2026 ASA/CAP/CMA influencer guide: use #Ad, #Advert, #Advertising,
  #Advertisement or #AdvertisementFeature; "Sponsored", "Spon", "Sp" not enough; a platform's
  paid-partnership tool may not be enough alone; gifts/trips/commission = payment; disclosure continues 12
  months after a relationship ends. → Sponsored/affiliate explainer: **"#ad" as the caption's first word,
  on-screen "Ad" label from the moment the product appears, early spoken mention if integration is
  spoken.** US: FTC Endorsement Guides (16 CFR 255, eff. 26 Jul 2023) "clearly and conspicuously".
- 11.7.2 Statutory rights: CRA 2015 ss.33–47 digital content: satisfactory quality (s.34), fit for purpose
  (s.35), as described (s.36), pre-sale info binding (s.37); repair/replace (s.43), price reduction (s.44);
  refunds within 14 days by original method; fault within 6 months presumed original; **s.47 makes
  exclusion terms non-binding** → "no refunds" doesn't work. After-text: "Because you get the download
  immediately, you can't cancel once it starts. If the file is faulty or not as described, email us and
  we'll fix it, replace it or refund you, as the law requires."
- 11.7.3 14-day cancellation (CCRs 2013 regs 29, 30, 37; durable medium regs 12(5), 16(3); reg 13 key info
  incl. total price): unticked checkbox "I want immediate access to the download and I understand that I
  lose my right to cancel once the download starts."; deliver only after ticked; confirmation email
  recording consent, product, price, trader details. Miss a step → buyer can cancel and pay nothing.
- 11.7.4 Misleading claims: DMCCA s.225 unfair practices; s.226 misleading actions, s.227 omissions, s.228
  aggressive; s.230 invitation to purchase must include total price. Earnings claims ("this template made
  me £10,000") must be evidenced and typical. US FTC Jan 2025 proposed extending Business Opportunity Rule
  (no final rule found). Fake reviews banned (Sch 20 para 13) incl. incentivised undisclosed reviews and
  suppressing negatives; must take reasonable steps to prevent/remove; US FTC Consumer Reviews and
  Testimonials Rule eff. 21 Oct 2024. DMCCA subscription contract rules due Jan 2027 (unverified details).
- 11.7.5 Privacy/email: UK GDPR controller once you hold addresses (lawful basis, privacy notice,
  security). PECR: consent or **soft opt-in** (5 ICO conditions: details direct from person; during a
  sale/negotiation; own similar products only; opt-out offered at collection; opt-out in every later
  message). Consent prominent, separate, per channel, freely given, recorded. Data (Use and Access) Act 2025
  raised PECR max fines to £17.5M or 4% global turnover (charity soft opt-in from 5 Feb 2026). **A comment
  or DM is NOT consent to email.** Double opt-in optional but clean record.
- **11.7.6 Copyright & AI**: UK CDPA s.178/s.9(3) computer-generated works ("no human author") — Mar 2026
  government report proposed removing that protection and dropped TDM opt-out exception; no repeal
  passed. US Thaler v Perlmutter (DC Cir 18 Mar 2025; cert denied 2 Mar 2026): copyright requires human
  author; US Copyright Office (29 Jan 2025): prompts alone insufficient; human selection/arrangement/
  modification protectable case by case. → **Keep human creative control and record it** (research.json,
  script.json, storyboard.json, checkpoint approvals document human decisions). Getty v Stability AI (High
  Court Nov 2025): model not an "infringing copy"; appeal permitted Dec 2025 → prefer generation tools with
  clear commercial terms. **EU AI Act Art. 50 applies since 2 Aug 2026**: anyone using AI must disclose
  deepfakes (AI-generated/manipulated depictions of real people, places or events presented as authentic);
  existing generative systems have until **2 Dec 2026** to add machine-readable marking. UK fair dealing
  (s.30) narrower than US fair use: criticism/review, quotation, current-events reporting for any work
  "other than a photograph" → news photos must be licensed or replaced. Rule 6: no logos/app-screen
  replicas. Photo scenes need own photo or stock licence covering commercial social video in
  assets/licences.json (and client/publisher use if sold on).
- 11.7.7 Music & software: **TikTok: businesses can't use the general music library commercially — use the
  Commercial Music Library (~1M pre-cleared tracks)** for organic business content, ads and branded
  content. Any added music needs a licence covering monetised and sponsored social video, recorded in the
  ledger. Selling templates/skills: list every dependency & licence, confirm commercial redistribution,
  keep notices, check Remotion Terms, never include files whose licence forbids redistribution (incl.
  commercial prompt/skill packs). **Rights stack** (8 layers): script/research (yours), storyboard/design/
  scene code (yours), narration TTS (vendor plan granting commercial rights), AI images/video (vendor
  terms; copyright may not exist; record edits; label where required), photos/footage, music/SFX
  (monetised, branded social video), fonts (Fulcrum: SIL OFL), frameworks/packages (Remotion licence above
  3 people). "A finished video is only as sellable as its least-licensed layer."
- 11.7.8 Client brief (Riverside Community Energy Co-op, 45-s solar explainer): deliverables (1080×1920
  video, captioned version, cover; 2 script revision rounds, 1 render round); approvals (client signs all
  four checkpoints, esp. facts); licence (non-exclusive, client's organic social + website, worldwide, 3
  years; paid ads/broadcast separately; studio keeps copyright + portfolio right); third-party assets
  licensed for stated uses or not used; price = time + licence: 3 days × £385 = £1,155 + 20% licence fee =
  £1,386. Posting the paid video on your own channel = commercial content → label.

### §11.8 Sponsored caption before/after (pp. 547–548)
- BEFORE: "The real reason your kettle roars before it boils 🔥 Thanks to @KitchenToolCo for making this
  possible! Link in bio for 20% off. This guide made me £5k last month! #sponsored #science #kitchen";
  spoken CTA at 00:02 "Before I explain, comment GUIDE for my free guide."
- AFTER: "#ad — paid partnership with KitchenToolCo. Why your kettle roars just before it boils. My own
  guide to 30 kitchen mechanisms is £14.40 including VAT: comment GUIDE for the link. #science #kitchen";
  on screen "Ad" label from 00:00 while sponsor product shown; spoken CTA at 00:40 after payoff.
- Four fixes: "#ad" first, "sponsored" gone, visible without "more"; "free guide" → real total price;
  earnings claim deleted; CTA moved after the payoff (asking before explaining breaks the hook's promise).

### §11.9 In your studio — UNTESTED proposals (not part of v2 studio tests) (pp. 548–549)
- **Label paid content upfront**: publishing-prep adds a per-platform "disclosure" item; script.json
  optional `commercial: { sponsor, affiliate, ownProduct }`; if sponsor/affiliate set → caption begins
  "#ad" and first frame showing product carries "Ad" label; never "sponsored"/"spon"; confirmed at Gate 4.
  Self-test: mark a test video sponsored, run publishing prep, confirm caption starts "#ad" and first
  product frame shows "Ad".
- **No unlicensed asset ships**: assets/licences.json entries get `commercialUse` and `clientResale`
  flags; quality-reviewer QA check fails if any asset in spec.json lacks a licence entry; Gate 3 rights.
- **No unevidenced earnings claims**: §Commercial rules in brand/brand.md; script-reviewer flags income/
  results/growth claims without a claimId; Gate 2. Rule text: "No earnings, income or growth claims in
  scripts, captions or product pages unless they cite an approved claim and state whether the result is
  typical."
- Add as optional zod fields so existing files validate; then cost-auditor (Ch 12) can separate
  sponsored / affiliate / own-product videos.

### §11.10 When things go wrong (pp. 549–550)
Sponsor withdraws after checking analytics → quoted best post → median of last 10. DM automation stops
mid-breakout → free-tier cap → know cap, upgrade first or reply manually. Follow-up DMs rejected/account
restricted → outside 24-h window → put everything in the one private reply. "No refunds" challenged → CRA.
EU VAT bill → MoR or Non-Union OSS. Affiliate payouts > new-customer value → high w → estimate
incrementality. Client video taken down over rights → record clientResale. Reported as hidden ad → "#ad"
first, "Ad" label at start.

### §11.11 Checklist (p. 550) — each route listed with its third-party dependency; sponsorship quotes on
recent median views with usage rights separate; every paid/gifted/affiliate post starts "#ad" + "Ad" label
from start; CTA states VAT-inclusive price and comes after payoff; first private reply complete, no
automation messaging non-repliers; checkout collects reg 37 consent + acknowledgement, confirmation email
records both; refund policy states statutory rights; know MoR/EU VAT handling; marketing email only to
consented/soft opt-in with opt-out; every third-party asset in a sold/sponsored video has a licence entry
covering that use; affiliate programme has written terms (base, window, hold, payouts, fraud, disclosure);
no unevidenceable earnings claims.

### §11.12 Exercise (p. 551): funnel-plan.md per video (videos/<slug>/business/funnel-plan.md): product
sentence; spoken + on-screen CTA with total price; single private reply <60 words; reg 37 checkbox; 3-line
confirmation; per-sale waterfall; card-fee base; 25% commission recompute; C_inc at w 0/30/60% with 20
sales; target rate per funnel stage; tag/code; asset licence list. Common mistakes: commission on
VAT-inclusive price; CTA before explanation; calling paid product "free"; forgetting refunds reverse
commission.

---

## CHAPTER 12 — Studio Economics, Efficiency & Scaling (pp. 554–594) — FULL DETAIL

### Core argument (p. 555)
"A video that 'costs three dollars' usually costs a day of your life." The common mistake is counting only
cash, then buying more AI capacity when the real limit is the human checking work at each checkpoint.
Defines 15 cost metrics, shows when a bigger Claude plan buys more videos (rarely), gives eight worksheets
and vendor habits. All vendor prices "as checked Nov 2026", USD ex-VAT (ElevenLabs states prices exclude
taxes); every other number belongs to the invented studio — replace with your own. Keep a currency column.

### Vocabulary (pp. 556–557)
Fixed costs (rent-like; shrink per video as output rises), variable costs (petrol per trip), cost per video
(fixed share + variable), **fully loaded cost** (+ value of human time), production time (topic → Gate 4),
revision time, output capacity, **bottleneck**, contribution margin, breakeven, CAC, **draft mode** (cheap
settings while idea changing: cheaper model, lower effort, stills, no paid voice), **full mode**, **vendor
abstraction** (each outside service behind one adapter file). Illustration: fixed share per video $11.37 at
4/mo, $3.50 at 13/mo, $2.07 at 22/mo; renders $0.15/video constant.

### Six principles (pp. 557–561)
1. **Subscription buys capacity, not a price per video** (Claude plans, checked Nov 2026): Pro $20 ($17
   annual) baseline; Max $100 = 5× Pro + $100 monthly API credits; Ultra (renamed "Max 20x") $200 = 10× Pro
   weekly + $200 API credits, no five-hour limit for verified accounts. **Plan API credits can't be used in
   Claude Code or the Claude apps.** Two windows: five-hour and weekly ("You've hit your session limit" /
   "weekly limit" / "Opus limit"). Anthropic publishes no token quota → measure u (share of weekly
   allowance per video). Extra cash cost of one more video's AI = zero until a limit; then no money buys more
   until reset. `/usage` shows bars; its "Session cost" block "isn't relevant for billing" on Pro/Max.
2. **API charges per token** (per MTok, Nov 2026): Sonnet 5.5 $2 in / $10 out; Opus 5.5 $4 / $20; Haiku 5.5
   $0.10 / $0.50 (requests ≤100K tokens), $0.50 / $2.50 above 100K (tier set per request by total input
   incl. cached — long agentic sessions often in higher tier); Fable 5.1 $10 / $50. Cache read 0.05× input on
   Opus/Sonnet (0.1× Haiku) → $0.10/MTok Sonnet; 5-minute cache write 1.25× input; **Batch API halves
   prices**. API makes per-video cost visible and never stops mid-week, but waste is paid in cash.
3. **You pay for context every turn — "studio cost is mostly session discipline."** Anthropic: "a one-line
   question in a session that has been open all day still draws usage for the whole conversation";
   /compact reads what it summarises; /clear "costs nothing". Subagents run own context and count toward the
   same limits; experimental agent teams ~7× tokens in plan mode. USE IT: one session per stage, /clear
   between stages; hand work between stages through files on disk (data contracts), not a long chat;
   subagents only where isolation saves more context than it spends; move workflow instructions out of
   CLAUDE.md into skills, keep CLAUDE.md under 200 lines; Sonnet for most work, Opus for hard judgements,
   `model: haiku` for simple subagents, lower /effort; prefer CLI tools to MCP servers (tool lists sit in
   context). Scale: Anthropic enterprise avg ~$13 per developer per active day, $150–250/month, 90% under
   $30/active day — outer bound for heavy use.
4. **Your time is usually the real limit.** No published study of creator hours per explainer. Four human
   checkpoints (facts; hook & script; storyboard; final render) can't be automated away without abandoning
   the quality standard; minutes to tens of minutes each. In most solo setups hours run out long before Pro
   allowance (rule of thumb).
5. **Rendering cheap; re-rendering not free.** Tested prototype: **71 s wall-clock for a 21-s video on a
   2-vCPU sandbox; ~18 s per still incl. bundling** (TESTED, one machine). Remotion Lambda: ~$0.017 warm to
   $0.021 cold per 1-minute video; ~$0.001 "Hello World" (excl. storage, egress, logs). Expensive part is
   finding a problem after rendering (more human review) → validate spec + render stills first.
6. **Licences become costs at thresholds.** Remotion free for individuals/orgs ≤3 people incl. contractors;
   4th person → Company Licence: "Remotion for Creators" $25/month per person writing Remotion code
   (including "using agentic coding tools"), no seat minimum; "Remotion for Automators" (server/Lambda
   rendering) $0.01 per render, $100/month minimum (combined spend if both). E.g. 2 coders = $50/mo; + 91
   renders = $50.91 billed as $100. Remotion 5.0 will make telemetry mandatory for Automators (undated).
   ElevenLabs commercial licence starts at Starter ($6/mo), not free tier. Epidemic Sound Creator (~$9.99/mo
   annual) excludes client work and digital ads → Pro (~$16.99/mo annual) (prices tracker-reported).

### Inputs of the illustrative studio (p. 561)
Pro $20; ElevenLabs Creator $22 (121,000 credits); Backblaze B2 0.5 TB at $6.95/TB = $3.475; ManyChat Pro
$39 (business); Remotion $0; output 3/week = 13.0/month; human time 3.5 h first pass + 1.0 h revisions =
4.5 h/video; renders 7 attempts per published video at $0.021; narration 746 characters, 2.5 takes avg.

### The 15 metrics (pp. 561–569) — formulas + worked values
Part A — what a video costs:
1. Monthly fixed F = Σ fᵢ → F_prod = 20 + 22 + 3.475 = **$45.475**; F_all (+ManyChat) = **$84.475**.
2. Variable per video v = Σ vⱼ → renders 7 × $0.021 = **$0.147** (voice inside subscription; no generated
   footage). Generated video changes this: 8 s Veo 3.1 Lite 1080p × 3 takes × $0.08/s = $1.92.
3. Cash cost per video c = F_prod ÷ n + v → 45.475/13 + 0.147 = **$3.65** (falls as n rises).
4. Production time T = Σ tₖ + t_rev → research+fact check 0.75, hooks/script+check 1.0, storyboard+check
   0.75, audio 0.25, render/QA/final 0.5, publishing prep 0.25 = 3.5 h + 1.0 revisions = **4.5 h**.
5. **Revision share** = t_rev ÷ T = 1.0/4.5 = **22%** — "the most useful efficiency number"; rising = something
   upstream (usually research or storyboard) failing.
6. Effective hourly cost H_eff = R + F_prod ÷ (n × T) → $30 + 0.78 = $30.78 (tools add 78¢/hour).
7. Fully loaded c_loaded = c + T × R → 3.65 + 4.5 × 30 = **$138.65** (judge client fees/sponsorships/products
   against this).
Part B — how many videos:
8. **AI usage per production u = (weekly bar after − before) ÷ 100** → 31%→40% = 0.09 (≈0.018 of a Max week).
   Measure ≥3 videos; discard readings where bar reset mid-video.
9. **Output capacity C = min(C_time, C_AI, C_voice, C_render)**: C_time = H_week ÷ T = 15/4.5 = **3.33**;
   C_AI = h ÷ u = 0.8/0.09 = 8.9 (h = headroom share kept for production, 0.8); C_voice: 746 × 2.5 = 1,865
   credits/video vs 121,000 × 12 ÷ 52 ≈ 27,923/week → 15.0; render doesn't bind → **C = 3.33, set by time —
   a bigger Claude plan buys nothing.**
10. Cost per successful render c_render = (A × p) ÷ S = $0.147; 15 attempts $0.315. Track A ÷ S as a
    reliability ratio.
Part C — what a sale earns ($19 fictional guide; Payhip 5%; placeholder processing 2.9% + $0.30 from a
Gumroad example; refund 3%; commission 25%):
11. Deductions: fees 0.95 + 0.851 = $1.80; refund allowance $0.57; commission $4.75.
12. Contribution margin m = P − fees − P·r − s·P·k → direct $16.63; referred $11.88; blended (s = 0.30)
    **$15.20**. 25% commission of price = 29% of margin.
13. **Breakeven Q\* = F ÷ m** → cash 84.475/15.20 = 5.6 → **6 sales**; with time (58.5 h × $30 = $1,755) →
    121 (122 incl. $1.91 renders). Show the second figure to anyone who thinks the studio is "already
    profitable".
14. CAC = S_acq ÷ N_new → ManyChat $39 / 40 = $0.98 direct; loaded (39 + 45.475 + 1.91)/40 = **$2.16**. Count
    commission in m or CAC, never both. CAC above m loses money on every first purchase.
15. Profit π = Q·m − F_all − n·v → Q = 40 (12 referred): revenue $760 − fees $72.04 − refunds $22.80 −
    commissions $57.00 − fixed $84.48 − variable $1.91 = **$521.77**.
Takeaways: cash per video $3.65 vs loaded $138.65; capacity is the smallest limit — buy only that one;
commission from margin; breakeven twice.

### §12.5 Decisions table (pp. 569–570)
- C_time smallest → do NOT upgrade; cut hours: reuse scene families, tighten research briefs, batch
  checkpoints.
- C_AI smallest and weekly limit hit mid-production >1×/month → fix session discipline, re-measure u;
  upgrade to Max only if u stays high.
- Often hit 5-hour limit, rarely weekly → shorter cleared sessions before considering Ultra.
- **Unattended batch work (headless `claude -p`) → price on the API with the Batch discount; plan API
  credits pay for API calls, not Claude Code usage.**
- API-equivalent spend below plan price → subscription simpler but you pay for headroom.
- Team reaches 4 people incl. contractors → $25/month per Remotion coder, ≥$100/mo with Automators.
- Free tier forbids commercial use → count first paid tier as fixed from first monetised video.
- **Revision share > ~30% for three videos running → stop adding automation; find the failing checkpoint.**
- Vendor announces price/licence change → run the vendor review that week (Sora API and PlayHT both closed
  within the past year).

### §12.6 Worked example (pp. 570–578) — ILLUSTRATIVE
- Master (49.2 s, 131 words, 746 chars). Voice per take / 2.5 takes: Google Cloud TTS Chirp 3 HD $30/1M chars,
  first 1M/month free → $0.0224 / $0.056; OpenAI gpt-4o-mini-tts ≈ $0.015/min → $0.0123 / $0.031; ElevenLabs
  Creator 746 × 22/121,000 = $0.136 / $0.34. "At this volume voice is a quality decision, not a cost one."
  Google free tier ≈ 1,340 takes/month.
- Master cash $3.65 = Pro $1.54 + ElevenLabs $1.69 + storage $0.27 + renders $0.147. Ten-video series $36.45
  cash and 45 h; loaded $1,386.45 — **time is 97% of loaded cost**.
- 3 vs 5/week: 5/week → n 21.67, cash $2.25/video, but needs 22.5 h/week vs 15 available. Options: +7.5 h,
  cut T to 3.0 h via reuse, or lower cadence. "Let cadence follow the quality you can sustain." AI side: u
  0.09 × 5 = 0.45 of Pro week (<0.8); at u 0.18 → 0.90, hits limit; on Max ~0.18.
- Upgrade pays only if AI allowance is binding AND extra videos earn more than plan cost. Cash cost/video at
  13/mo: Pro $3.65, Max $9.80, Ultra $17.49. **Required sales per extra video y = ΔF ÷ (m × Δn)**: Pro→Max
  80/(15.20 × 8.67) = 0.61. Table (Δn 8.67): m $8 → 1.15 (Max) / 2.60 (Ultra); $12 → 0.77/1.73; $15.20 →
  0.61/1.37; $20 → 0.46/1.04. Compare with measured sales per video from the learning log.
- Cash cost/video by volume (plan + $25.475 fixed + $0.147): n 4: Pro $11.52 / Max $31.52 / Ultra $56.52;
  8: 5.83/15.83/28.33; 13: 3.65/9.80/17.49; 22: 2.21/5.85/10.40; 30: 1.66/4.33/7.66; 43: 1.20/3.07/5.39.
  Lessons: expensive plan for few videos = costliest config (Ultra at 4/mo = 4.9× Pro per video); beyond
  ~20/month curves nearly flat — further savings from hours, not tools.
- Effective hourly earnings π ÷ (n × T) = 521.77/58.5 = **$8.92/h** (below the $30 value) — studio covers
  tools, pays owner poorly. Ask which lever (price, sales per video, hours per video, volume) moves it most.
- **Subscription vs API**: invented token profile per video: 0.5 MTok uncached input, 0.3 cache writes, 3.0
  cache reads, 0.08 output → Sonnet 5.5 $2.85 (1.00 + 0.75 + 0.30 + 0.80), Opus 5.5 $5.70, Haiku 5.5 $0.16
  (<100K; $0.79 if >100K). Crossover n× = plan price ÷ API cost/video: Pro vs Sonnet 7.0 videos/month; vs
  Opus 3.5. Cache + output = 65% of Sonnet bill → context discipline and output wordiness move the bill as
  much as switching models. Sanity check only.
- **Draft vs full mode** (30-s "Why do we have leap years?"): full = every stage Opus, paid voice and full
  render at every revision, 3 passes = 3 × 5.70 + 3 × 0.136 + 3 × 0.021 = $17.57 API-equivalent; draft =
  Sonnet drafts, Opus one final review, timing from word count (150–165 wpm) instead of generating voice
  before script checkpoint, stills not renders at storyboard checkpoint = 2 × 2.85 + 5.70 + 0.136 + 0.021 =
  $11.56 → saves $6.01 (34%). Bigger saving may be revision time — hypothesis: alternate modes across six
  videos, compare revision shares.

### §12.7 Cost-line before/after (pp. 578–579)
BEFORE: "Tools ≈ $90. Made 11 videos. Roughly $8 a video. Should I go Max?" AFTER fields: month; fixed
production (itemised $45.48); fixed business (ManyChat $39); variable (renders 11 × 7 × $0.021 = $1.62 +
stock photo as invoiced); videos published 11; human hours 52.0 (4.7/video), revision share 26%; u measured
on 3 videos (0.07, 0.11, 0.08 → 0.087); times hit weekly limit 0; bottleneck time (C_time = 14/4.7 =
3.0/week); decision: no upgrade, reduce hours (reuse comparison scene; batch the fact check for two videos).

### §12.8 Efficiency of reusable skills/components (pp. 579–581) — rules of thumb
- Consistency: token-based component renders same style every time; a "style prompt" doesn't. Measure
  storyboard-check minutes before/after a scene family becomes a component.
- Time: reuse moves time from every video into one build (payback).
- Iteration speed: prototype schema rejected two broken specs before any render; still ≈18 s vs 71 s full
  render (TESTED, Fulcrum test log). Stills answer most storyboard questions, not timing.
- Token usage: skill bodies load only when used → moving procedures out of CLAUDE.md cuts every session's
  cost; files on disk let you /clear.
- Reliability: fixed "random" seeds, local fonts → same frames from one spec; measure attempts/success.
- Revision cost: editing script.json/spec.json cheap; rebuilding scenes/voice not → voice follows script
  check, full render follows storyboard check.
- Subagents save main context only when they absorb a lot and return a little; one that reads three files
  and returns a paragraph usually costs more than inline.
- Creative flexibility: keep scene-family list extensible; accept some one-off builds.
- **Payback = B ÷ s** (build hours ÷ hours saved per video): 3.0 h build saving 20 min → 9 videos. Build only
  what you expect to reuse more than the payback count next quarter.
- Automation pays when a step is frequent, well specified and checked; costs more when rare, judgement-
  heavy, vague, slower to debug than to do, or adds an agent hop duplicating context. **Two-video rule**: do
  it by hand on two videos, write down exactly what you did; automate only if the procedure is stable (same
  steps, clear pass/fail); else keep manual and re-specify. Revision share >~30% → stop automating.

### §12.9 Eight operating worksheets (pp. 581–590) — ILLUSTRATIVE templates
Beginner path: start with three (weekly plan, expense tracker, capacity model); fill by hand for a month
before automating.
1. **Weekly production plan** `docs/week-plan.md`: Day · slug | stage target → checkpoint due | hours planned
   | hours actual. E.g. Mon research → Gate 1 (1.0); Tue hooks/script → Gate 2; Wed storyboard/stills → Gate
   3; Thu audio/render/QA → Gate 4; Fri publish by hand + 24 h analytics snapshot of last week's video
   (0.5). Plan from capacity, not ambition (C_time 3.3 → plan three + buffer).
2. **Monthly expense tracker** `analytics/expenses.csv`: columns
   `month,vendor,item,category,amount,currency,vat_included,renewal_date,licence_threshold,notes`.
3. **Capacity model** `analytics/capacity.csv`: week, hours_available, hours_per_video (T), u_measured
   (mean of 3), headroom (h), credits_per_video, credits_available, C_time, C_AI, C_voice, bottleneck.
   Recalculate weekly; act on the bottleneck row.
4. **Vendor review** quarterly `docs/vendors.md`: vendor | plan & price (dated) | licence terms · last change
   · deprecations | adapter · named fallback (e.g. ElevenLabs → scripts/tts/ → fallback Google Cloud TTS;
   Remotion → pin version). Why: OpenAI closed the Sora app 26 Apr 2026 and its API 24 Sep 2026; PlayHT shut
   31 Dec 2025 after Meta acquisition; OpenAI whisper-1 deprecated; Gemini CLI replaced by Antigravity CLI
   for unpaid/Google One users 18 Jun 2026. Adapter: `synthesise(text, voice) → wav, characters, costUsd`.
5. **Revision log** `analytics/revisions.csv`: date · slug | checkpoint · file changed | reason code ·
   minutes | caught by. Reason codes: fact | clarity | timing | visual | audio | rights | technical. Caught
   by: human | validator | qa.ts | qa-reviewer. If humans keep catching at final check what a validator
   could find → new automatic check due.
6. **Video economics** `videos/<slug>/qa/economics.json` (one per video): hours by stage, usage bar before→
   after & u, voice takes & cost (comparison only — voice already in fixed share; don't double count),
   render attempts/successful/cost, fixed share, cash cost, loaded cost. JSON template:
   `{slug, month, hours{research, script, storyboard, audio, renderQa, publishing, revisions}, usage{plan,
   weeklyBarBefore, weeklyBarAfter, u}, voice{provider, takes, costUsd}, renders{attempts, successful,
   costUsd}, assets[{file, costUsd, ledgerRow}], fixedShareUsd, cashCostUsd, loadedCostUsd, notes}` —
   validate with a zod schema + `npm run validate` (UNTESTED).
7. **Studio quality scorecard** (monthly, each 0–2, total /20): (1) every on-screen claim maps to approved
   claim (facts.claims); (2) hook promise paid off (script-reviewer); (3) loudness −14 ± 1 LUFS, true peak ≤
   −1 dBTP; (4) captions ≤180 wpm per line; (5) contrast & flashing checks pass (a11y.*); (6) asset licence
   ledger complete; (7) revision share ≤25%; (8) attempts per successful render ≤8; (9) analytics snapshots
   on schedule; (10) vendor review ≤90 days.
8. **Performance review & roadmap** monthly loop: (1) update expenses & capacity; (2) compute cash & loaded
   cost, revision share, attempts per success; (3) read the Ch-10 learning log; (4) name the bottleneck;
   (5) **choose ONE change and record it in docs/decisions.md with the metric and predicted move**; (6) next
   month check the prediction first. Table: month · bottleneck | one change | metric · predicted move |
   result next month (e.g. 2026-11 · time | reuse comparison scene | hours/video −0.3 h). First-year
   roadmap: Q1 measure (time log, u, revision log on every video; exit: 3 months of complete economics
   files); Q2 reduce hours (build two most-reused missing scene families; exit: hours/video down by predicted
   amount or reason recorded); Q3 reliability (checks for top two human-caught revision reasons; exit: those
   fall to ~0); Q4 scale or diversify (more volume, products or client work; exit: written decision with
   numbers).
- **cost-auditor skill** (§12.9.9, UNTESTED): house rule "After Gate 4, run /cost-auditor. Never estimate a
  field you can measure. Leave unknowns as null and say so." Files: .claude/skills/cost-auditor/SKILL.md,
  videos/<slug>/qa/economics.json, analytics/cost-log.csv. Build only after filling worksheet by hand for ≥2
  videos. Frontmatter: `disable-model-invocation: true` (user-invoked only), argument-hint `<slug>`,
  allowed-tools Read, Write, Bash(npm run validate *). Inputs (read, never invent): narration/tts.json
  (provider, characters, costUsd), renders/ (count + log), assets/licences.json, analytics/expenses.csv +
  capacity.csv, docs/week-plan.md hours; **ASK the user for weekly usage % before/after — never estimate**.
  Steps: fixedShareUsd; cashCostUsd (only pay-as-you-go not already in a subscription); loadedCostUsd only if
  user set an hourly value in docs/decisions.md; write economics.json + append cost-log.csv; report three
  numbers + revision share + attempts-per-success in ≤5 lines, flag nulls. Check: matches hand worksheet to
  the cent; voice counted once.
- **§12.9.10 Alternatives & abstraction**: studio is mostly files → agent replaceable. OpenAI Codex reads
  AGENTS.md, skills in `.agents/skills/<name>/SKILL.md`; plans Free, Go $8, Plus $20, Pro from $100. Claude
  Code reads AGENTS.md when no CLAUDE.md; /init offers to import Codex/Gemini CLI configs. Remotion agent
  skills list Claude Code, Codex, Cursor. Doesn't port: hooks, subagent definitions, permission rules.
  **Four vendor-abstraction habits**: every outside service behind one adapter with a stable interface;
  record the provider in the output file (tts.json); never let a vendor's format become a data contract;
  pin exact versions (prototype: Remotion 4.0.539, zod 4.5.4).
- **Choosing what to grow** after a year (loaded cost/video, effective hourly earnings, bottleneck): grow the
  media brand (when outcomes per video measured and stable, components can buy down time, audience growing;
  volume helps only if each video still passes every checkpoint); sell educational products (healthy margin,
  breakeven incl. time within reach of measured sales); build production software (only after months of
  using components at low revision share; check every licence incl. Remotion's silence on templates).

### §12.10 Failure modes (p. 590)
Upgraded to Max, still 3/week → time was bottleneck → capacity model first; downgrade if u × videos ≪
headroom. Weekly limit hit by Wednesday → long sessions rereading huge context, wordy subagents, unneeded
MCP servers → one session per stage, /clear, check /context, procedures in skills. Tiny cost/video,
exhausted owner → only cash counted. Breakeven "reached", no money left → business costs or commissions
left out. Double-counted voice. Surprise licence bill → licence-threshold column. Studio broken by vendor
change → adapters, provider in outputs, pins, quarterly review. Automation nobody trusts → automated before
manual procedure stable → two-video rule.

### §12.11 Checklist (p. 591)
Fixed vs variable separate, currency charged, VAT noted; production vs business fixed apart; every video
has economics worksheet (hours, measured u, render attempts); capacity model names one bottleneck this
week; no plan upgrade without (a) C_AI bottleneck and (b) required-sales calc; margin includes platform
fees, processing, refunds, commission; breakeven with and without time; licence thresholds listed; draft
mode until script checkpoint, paid voice and full renders after the checkpoints they depend on; vendor
review <90 days, every vendor has adapter + fallback.

### Exercise 12.1 (pp. 592–593): 14 steps → expenses.csv, capacity.csv, three economics.json, dated
decisions.md entry. Typical mistakes: double-counting subscription + per-use; forgetting business tools;
estimating u instead of reading /usage; choosing upgrade before naming bottleneck.

---

## CONCLUSION — Building a Studio That Keeps Getting Better (pp. 595–604)

### Core argument
"Good videos come from craft you can explain and a studio that protects it — and gets a little better every
time you measure." Every craft idea ends up as a field in a file or a check that runs (recipe vs kitchen).

### C.1 Craft → studio mapping (pp. 596–597)
Curiosity gap → promise check in hooks.json, payoff a required part of script.json; 150–165 wpm → wpm per
segment checked by scripts/qa.ts; name the misconception → misconception field in research.json, script
reviewer fails a script without it; safe areas & contrast → brand/tokens.ts + SafeArea component; check facts
before design → Checkpoint 1 + gate-check.sh hook refusing to render until Checkpoints 1–3 approved.
**Mechanism ladder**: instructions (CLAUDE.md, skills, subagent briefs) are ADVISORY; settings/permissions
and hooks/schemas/scripts are ENFORCED (a PreToolUse hook exiting code 2 blocks whatever the model decides).
"When something goes wrong twice, ask: judgement call or must-always? If must-always, move it down the
ladder — out of an instruction and into a check that can fail."

### C.2 The whole loop (pp. 598–599)
1 Research (research.json; Checkpoint 1 facts: quote, source, date, confidence) → 2 Hooks (hook-writer 3×3
verbal × visual matrix → hooks.json) → 3 Script (scriptwriter → script.json; script-reviewer subagent;
Checkpoint 2 hook, words, payoff) → 4 Pictures (visual-director storyboard.json; scene-builder spec.json +
key stills; Checkpoint 3 frame 0, scene types, asset rights) → 5 Voice (audio-director: whole script in one
pass for consistent tone/pace, word-level alignment, re-time spec; re-take only full sentences so joins fall at
natural pauses) → 6 Check (quality-reviewer renders draft; one still mid-scene + one at every on-screen-text
change; up to two fixes per problem then list for human; Checkpoint 4 watch on a phone) → 7 Publish
(publishing-prep; human uploads; nothing posts automatically) → 8 Measure (snapshots at fixed ages, one
pre-written test at a time) → 9 Improve (revision log, cost line, learning log show the weakest point;
**change one file, test it on stored examples, keep it or roll it back**). "The loop is only complete when
step 9 actually changes a file. Skip it and you have a production line, not a studio that learns."
Two limits every turn: analytics tell what happened, rarely why; one comparison proves almost nothing.

### C.3 Fifteen outcomes self-assessment (pp. 600–601)
1 science (curiosity gap, retention, cognitive load, Mayer — and where lab findings only partly carry to
feeds); 2 research (dated, sourced claims with confidence + excluded list); 3 hooks & scripts (3×3 matrix,
promise check, ear script within word budget); 4 visuals (1080×1920 safe areas, type, contrast, position
not area charts); 5 identity (brand.md + tokens across three unrelated subjects); 6 timing/voice/animation/
sound (tie events to words, consistent narration, alignment, SFX, loudness); 7 Claude Code setup (claude
doctor, context window, CLAUDE.md, permissions); 8 skills & agents (SKILL.md with contract, restricted
subagent, blocking hook — proven); 9 reusable components (tokens + props, schema check); 10 structured
workflow (Checkpoints 1–4 via files, not chat); 11 publish on three platforms with AI label where applicable
(upload yourself); 12 read performance honestly (denominators, observed vs suspected, test plan before
posting); 13 control costs (u, cash & loaded cost, bottleneck); 14 earn appropriately (median numbers, label
paid content, UK consumer & copyright law); 15 keep developing (improvement loop, one adapter per service).

### C.4 The 30/60/90-day roadmap (pp. 601–603) — stages end on EXIT CRITERIA, not dates
Spend: Claude Code needs ≥ Pro ($20/mo, $17 annual, checked 2 Nov 2026); Remotion free ≤3 people.
- **Days 1–30 Learn & specify**: read Parts I–II in order; do Ch 01–06 exercises on ONE topic of your own
  (hooks, segment table, brand file, storyboard, audio plan for the same video); install tools (Ch 08),
  render the prototype, Ch 08 three-scene exercise. EXIT: a three-scene render of your own spec + draft
  research, hook, script and storyboard files for one topic.
- **Days 31–60 Build & add checkpoints**: placement audit (Ch 07); move prototype into full studio folder;
  add starter skills in Ch 09 rollout order, then the three subagents and the hooks; rename/restyle Fulcrum;
  Ch 09 exercise. EXIT: one video of your own past Checkpoint 4 with no fail or not-run in qa-report.json,
  watched in full on a phone.
- **Days 61–90 Publish, measure, decide**: publishing-prep + upload yourself; snapshots at fixed ages;
  write one hook test before posting its variant (Ch 10 exercise); start time log + revision log; build the
  economics worksheet (Ch 12 exercise); read Ch 11 legal steps BEFORE first sponsored post/affiliate
  link/sale. EXIT: a short series at the pace your capacity model says you can keep at your quality bar; a
  learning log with complete snapshots; one full improvement cycle (one file changed for a written reason,
  tested on stored examples, kept or rolled back).
- Three traps: building a crowd of agents before one works well; upgrading plan before measuring usage per
  video; reading causes into one video's numbers. After day 90 → Ch 12 quarterly year-one roadmap (Q1
  measure, Q2 reduce hours, Q3 reliability, Q4 scale or diversify).

### C.5 Staying current (pp. 603–604)
Slow-changing (trust): Parts I–II principles (curiosity & promises, pacing & retention, how people learn,
visual clarity, scripts, sound). Fast-changing (re-check): plans/limits/prices; commands & hook events
(`/agents` no longer opens a wizard); Remotion version & licence (`npx remotion versions`; 5.0 telemetry for
Automators); platform rules (length, metric definitions, AI labels, originality, monetisation thresholds —
each with the date stated); UK law. Habit: put a **`checkedOn` date on every fact**, quarterly vendor review,
one adapter per outside service; when vendor docs disagree with the book, follow docs and note in
docs/decisions.md. Run `claude update`, `claude --version`, `claude doctor`.

### C.6 Teaching you to fish (pp. 603–604)
Method: (1) state a principle; (2) find its evidence and limits; (3) show it working; (4) turn it into a file
or a check; (5) measure it; (6) change it when the measurement says so. Nothing guarantees views,
followers or income.

---

## GLOSSARY (pp. 605–~619) — skimmed; entries relevant to the pipeline
- A/B test (rarely truly random on social platforms); quasi-experiment; pre-registration; learning log
  ("running record of experiments, snapshots and plain-language readings that decisions are based on").
- APV = avg watch time ÷ length × 100; AVD/average watch time = total time watched ÷ views (as platform
  counts views). Reach = different accounts shown the content. Sends = DM shares (top IG signal). Skip rate =
  share of views skipped within first 3 s. Engaged views = YT Shorts views past unpublished threshold, used
  for monetisation. Trial Reels = not a properly randomised test.
- Advisory vs enforced; agentic loop; AGENTS.md (Claude Code reads only when no CLAUDE.md); auto memory
  (first 200 lines / 25 KB of MEMORY.md load; advisory); Checkpoint (Claude Code /rewind, Esc twice — not
  the book's gates); Checkpoint (gate) recorded in gates.json; context window (current Claude models list 1M
  tokens); headless (`claude -p "…"`, nobody to click "allow" — book's tests ran this way); jq (hooks need it);
  chmod +x for hook scripts; plugin ("for sharing a studio, not for building one"); MCP (Claude Code ships
  with none by default); data contract; deterministic rendering; design token; version pinning; vendor
  abstraction; output capacity/bottleneck; draft/full mode; subscription vs API billing.
- Contrast ratio (L1 + 0.05)/(L2 + 0.05), WCAG AA ≥ 4.5:1 body text; codec H.264 + AAC; LUFS; true peak dBTP.

---

## RESOURCE INDEX (pp. 619–640) — notable items
Warning in the index itself: everything is ILLUSTRATIVE until you run it, EXCEPT files marked TESTED (Ch 08
prototype files, and Ch 09 studio files that passed the v2 test); Ch 08 §8.1 and Ch 09 §9.1 "What we tested
(Nov 2026)" tables say exactly what ran. Items marked UNTESTED carry a "How to check it yourself" line.
→ **All Ch 10–12 skills (publishing-prep, experiment-designer, analytics-interpreter, cost-auditor) and the
Ch 11 commercial checks are UNTESTED/ILLUSTRATIVE.** TESTED facts in this range: prototype render 71 s for 21
s on 2 vCPU, ~18 s per still; schema rejected two broken specs before render; prototype used yuvj420p pixel
format (platform acceptance untested); Remotion 4.0.539 + zod 4.5.4 pinned.
- Exercises: Ch 10 §10.18 hook experiment + publishing package; Ch 11 §11.12 funnel map/price; Ch 12 §12.12
  economics worksheet + bottleneck.
- Checklists: §10.13 upload checklist; §10.17 before-publish/while-learning; §11.6.4 affiliate TBC list;
  §11.11 business & legal; §12.11 costs; §C.3 fifteen outcomes; §C.5 staying current.
- Worksheets: Ch 12 Worksheets 1–8 (week-plan.md, expenses.csv, capacity.csv, vendors.md, revisions.csv,
  economics.json, quality scorecard, performance review & roadmap).
- Walkthroughs: §10.15 what each skill receives and produces; §12.9.9 cost-auditor skill.
- Skill files: §10.15 publishing-prep, experiment-designer, analytics-interpreter; §12.9.9 cost-auditor.
- Hooks/scripts (Ch 9): gate-check.sh (no render before Checkpoints 1–3); validate-on-edit.sh;
  **guard-bash.sh (refuse destructive or publishing commands)**; scripts/qa.ts; scripts/validate.ts +
  src/spec/files.ts; render.sh/still.sh; contact-sheet.sh; reference files source-types.md, hook-types.md,
  ear-rules.md, scene-families.md, qa-thresholds.md, brand.md.
- Schemas/contracts: §10.13 experiments/<id>.json; §12.9.6 economics.json; §9.7 hand-offs and minimum
  quality checks; qa-report.json timing entries (§2.9.2).
- Templates/decision tools: §10.7 three platforms side by side; §10.8 metric definitions & denominators;
  §10.13 publishing-prep output + analytics dashboard; §11.6.3 affiliate beta worked; §11.7.8 client brief;
  §11.8 sponsored caption before/after; §12.4 the 15 cost metrics; §12.5 decisions table; also §2.8 reading
  retention graphs; §1.8 3×3 hook matrix and "the test plan (not a result)"; §6.7 two-pass loudness recipe
  (true peak −1.5 dBTP); §9.10 revision log.
- Bibliography tools/vendors cited (Production tools & media): Adobe Firefly legal FAQ; Amazon Polly;
  Audacity (GPL v3); Backblaze B2; WhisperX (BSD-2, v3.8.6); Veo pricing via BenchLM; FLUX.1 [dev]
  non-commercial licence; Cartesia (Pro $5/mo 100K credits); Cloudflare R2; Coqui XTTS-v2 (Coqui Public Model
  License — commercial caveats); ElevenLabs pricing + Forced Alignment docs; Epidemic Sound; FFmpeg (loudnorm,
  ebur128, sidechaincompress, subtitles filters); Freesound licences; Getty editorial vs creative; Google Cloud
  TTS; Gemini API image pricing; GSAP "No Charge" licence; Midjourney plans; Motion Canvas, Revideo, Manim,
  lottie-web; NASA brand/media rules; OpenAI gpt-4o-mini-tts, whisper-1 (deprecated); Pexels, Pixabay,
  Unsplash licences; Remotion docs (licence, FAQ, agent skills, Lambda cost example, Terms, CLI render
  options, Chrome Headless Shell, TransitionSeries); Piper TTS (MIT archived / piper1-gpl GPL v3); Runway;
  Stability AI Community License; CapCut ToS concern (TechRadar 2025: wants to use content for free forever);
  Meta Sound Collection; Sora shutdown (The Decoder); PlayHT shutdown (TextToLab); AES TD1008 / YouTube −14
  LUFS loudness refs; Fora Soft LUFS per platform 2026; AdKit universal safe zones (v2026-10-26); billo.app
  Meta ads safe zones; BBC subtitle guidelines v1.2.5.
- Platforms & audiences sources: Instagram Creators (Recommendations & originality 30 Apr 2024; Trial reels
  10 Dec 2024; Finding success on reels in 2025); Meta for Developers Instagram Media Insights reference
  (reach, profile_visits, follows, reels_skip_rate); Meta AI system cards; TikTok Transparency Center
  recommendation system; YouTube Help (Shorts 3 min; Shorts monetization; channel monetization —
  inauthentic content); Goodrow 2021; Boeker & Urman 2022; Vombatkere 2024; Mosnar 2025; DataReportal
  Digital 2026; Buffer Shorts analytics guide; Social Media Today series; TechCrunch series.
- Business & law sources: CAP Code s.2; CMA social media endorsements (updated 3 Sep 2025); CMA fake reviews
  CMA208; CRA 2015; CCRs 2013; DMCCA 2024; FTC 16 CFR 255; ICO e-mail marketing; Meta Private Replies docs;
  Inrō 24-h window glossary; Hyperleap ManyChat pricing; Kanal LinkDM; CreatorFlow pricing; Payhip blog;
  Stripe UK; PayPal UK; Avada Shopify UK; Referly affiliate software comparison; Modash influencer pricing;
  YunoJuno rates; TikTok Commercial Music Library; Lewis Silkin (Oct 2026 ASA/CAP/CMA influencer guidance;
  Feb 2026 data reform); Goodwin (EU AI Act transparency).

---

## SYNTHESIS — what to take into an auto-posting IG Reels (→ TikTok) pipeline with stats tracking

(My mapping of the book onto a scheduler + stats system; the book itself assumes a human uploads.)
1. **Metrics data model**: store raw counts per post per snapshot (views, viewers/reach, avg watch s, skip
   rate as displayed, likes, sends/shares, saves, reposts, comments, follows, profile visits, non-follower
   %, top source, top countries) + `capturedAt` + snapshotAge. Compute the five derived rates yourself (APV,
   sends/reach, likes/reach, follows/profile visit [upper bound], follows per 1k views & viewers, views per
   viewer). Name the denominator in every column (`skipRatePct_perView`, `sendsPerReachPct`). Show
   "n/a (denominator not shown)" rather than guessing. Snapshot at **24 h, 72 h, 7 d, 28 d** (fixed ages,
   so posts are comparable). IG Graph API Media Insights exposes reach, profile_visits, follows,
   reels_skip_rate (p. 512 note 38).
2. **Metric-definition change log**: annotate dates when a platform changes a definition (IG plays → views
   7 Aug 2024; skip rate replaced view rate Aug 2025; YT Shorts views 31 Mar 2025); never compare across
   silently.
3. **Dashboard**: medians over the month (APV, skip % per view, sends % per reach), per-video table,
   experiment progress ("pairs x of 8 · wins · losses · no diff"), topic ideas from comments. Don't rank by
   headline views (exposure uncontrolled). Instagram lens: skip rate + sends per reach; TikTok: retention +
   full-watch share; YouTube: swipe-away + engaged views.
4. **Experiments**: experiment record (id, slug, hypothesis, variants differing in ONE element, method,
   primaryMetric with denominator, secondaryMetrics, snapshotAges, decisionRule with views floor ≥1,000 and
   ≥3-pt threshold, ≥8 pairs sign test p ≤ 0.05 i.e. 7/8, confounds, result). Block posting variants without
   an experiment record (book's `pub.experiment` check). Post IG variants as **Trial Reels** (non-followers
   first; read at 24 h before 72-h auto-share) — never two identical/near-identical public posts; never
   re-upload a flop. Auto-apply the rule at the snapshot age; tally; change a house rule only when the tally
   clears; log in decisions.md with experiment id, tally, date. Write-up template p. 504.
5. **Pre-publish gate** (automatable checks): Account Status/eligibility check if non-follower reach drops;
   no third-party watermark (own renders only); caption first line = the question the video answers, before
   the "more" cut-off; sources named where claims depend on them; 2–5 descriptive hashtags (IG cap 5);
   keywords spoken early and in caption; cover frame readable at grid size (first frame where headline fully
   on screen + safe area passes); per-platform AI-disclosure decision recorded; length within limits (TikTok
   Rewards needs >60 s); H.264/AAC 1080×1920 30 fps, −14 LUFS, yuv420p (re-encode if yuvj420p rejected);
   watched on phone sound on/off (human step).
6. **Disclosure**: IG "AI info" label; TikTok reads C2PA Content Credentials and auto-labels AIGC; YouTube
   requires disclosure of realistic synthetic content (TTS narrator = "closer call"; when in doubt, disclose);
   EU AI Act Art. 50 (since 2 Aug 2026) deepfake disclosure for realistic depictions of real people/places/
   events; machine-readable marking deadline 2 Dec 2026 for existing generative systems. Sponsored/affiliate:
   caption begins "#ad" (never "sponsored"/"spon"), "Ad" label on screen from first product frame, early
   spoken mention; disclosure continues 12 months after the relationship. No unevidenced/untypical earnings
   claims. TikTok business/branded content must use the Commercial Music Library. Every asset has a licence
   entry with commercialUse / clientResale flags.
7. **Originality risk for templated AI studios**: YouTube "inauthentic content" (Jul 2025) explicitly names
   AI content from generic templates giving impression of mass production, channel-wide; IG replaces copies
   with originals and demotes repeat reposters. → vary scene families/structure per topic, each video with its
   own research/explanation; avoid near-identical cross-account reposts.
8. **Cadence**: no platform publishes a minimum frequency; YouTube says no 5/10-per-day threshold; set
   cadence by sustainable capacity at your quality bar for 12 weeks (experiments need repeated pairs).
9. **CTA & DM funnel**: CTA after the payoff (~00:40 of 0:45), price stated; IG Private Replies = one reply
   per commenter within 7 days, follow-ups only inside 24 h after they reply; first DM must be complete; no
   chasing non-repliers; watch automation caps; tag links per Reel (utm_campaign) or per-Reel codes; report
   sales per 1,000 views; a comment/DM is not email consent.
10. **Costs/ops**: per-video economics row (hours by stage, revision share, u from /usage before/after, render
    attempts/success, cash vs loaded cost); capacity = min(time, AI, voice, render); don't upgrade unless AI
    is binding and y = ΔF ÷ (m × Δn) is met by measured sales/video; unattended batch work via headless
    `claude -p` → API Batch discount (plan API credits don't cover Claude Code); one session per stage,
    /clear between, files as contracts, CLAUDE.md < 200 lines; vendor adapters + quarterly vendor review +
    `checkedOn` dates; revision share > 30% for three videos → stop automating, fix the failing checkpoint;
    two-video rule before automating any step; Factory token tracking maps onto u / cost-auditor.
11. **Book stance vs ours**: the book insists "never post automatically" (guard-bash.sh blocks upload
    commands; human uploads; `uploadedBy`) and "Claude never logs in or scrapes" (human types snapshots).
    Our pipeline auto-posts via official APIs and syncs stats via API — consistent with "stay inside platform
    terms", but we should keep the book's protective intent: pre-publish checks + human approval of any
    `warn` (disclosure, rights) before a post is scheduled, and experiments pre-registered before variants
    are queued.
