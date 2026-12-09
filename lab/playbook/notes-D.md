# Notes D — The Explainer Playbook, Ch 7 "Anatomy of an AI Explainer Studio" & Ch 8 "Building Your Own AI Explainer Studio"
Source: book.txt lines 14514–20958. Page numbers are the book's running footers (p.263 = Ch7 opener).
Example brand throughout: **Fulcrum** (fictional, "How things actually work."). Master video: "Why does Uber surge pricing happen?" slug `why-surge-pricing`, 49.2 s. Second test video: `how-gps-works`. Book marks items TESTED (book's "v2 test", Claude Code 2.1.316, Nov 2026; Remotion 4.0.539 prototype) vs ILLUSTRATIVE / UNTESTED.

---------------------------------------------------------------------
## CHAPTER 7 — Anatomy of an AI Explainer Studio (pp.263–308)

### Core argument (p.263–265, 301)
- A studio is "a well-organised folder, not a robot": you are director, Claude Code the fast assistant; rules, recipes, building blocks, videos all live in one folder. Claude starts every conversation fresh, so anything to remember must be written where it will be read.
- One giant mega-prompt fails three ways (p.265): (1) **crowds the desk** — read every turn, relevant or not; Anthropic: longer instruction files "consume more context and reduce adherence"; (2) **can't enforce** — "never render before facts are approved" is a request, not a lock; (3) **drifts** — "our amber at the usual size" gives #FFB020/48px Monday and #FFA500/52px Thursday.
- Fix = an *architecture*: where each kind of knowledge lives, when it loads, and whether it is a suggestion, a lock or a calculation.
- Core design rule (p.273): **put each rule in the most reliable layer that can express it. Move each rule as far right (advisory → enforced → deterministic) as it can go; leave only judgement in prose.** Studio phrasing (p.305): "If a rule can be computed, it goes in the schema or a script. If it must never be skipped, it goes in a hook or a gate. Prose holds only judgement."
- Pattern (p.289): judgement in skills and subagents, arithmetic in scripts, non-negotiables in hooks and checkpoints, **files between stages so any stage can be rerun on its own after /clear**.
- Architecture raises the floor (fewer factual errors, off-brand frames, broken renders) but does NOT cause views (p.300 myth check). It gives a fair test: hold everything constant, change one hook.
- Golden rule (p.287): make one great video step by step before automating anything; then turn the smooth steps into skills.

### The cast — "every part of the studio" (pp.265–268) — the "kinds of thing"
Claude-facing half:
| Part | Picture | Used when | Reliability |
|---|---|---|---|
| Rulebook `CLAUDE.md` | house rules on wall | every session | Advisory |
| Rules files `.claude/rules/` | sign on one door | when matching files in play | Advisory |
| Auto memory (`MEMORY.md`) | Claude's sticky notes | first 200 lines / 25 KB at start | Advisory |
| Skill `SKILL.md` | recipe card for one job | label always; card when used | Advisory |
| Subagent | helper at own desk | when job handed over | Advisory; tool list enforced |
| Hook | bouncer at door | when its event fires | Enforced (some events) |
| Permission rule | key you hand over or not | before each tool use | Enforced |
| Tool | Claude's hands | during loop | gated by permissions |
| MCP server | adapter plug | names first, details on use | gated |
| Plugin | boxed kit | installed once | mixed |
| Plan mode | sketch before build | when switched on | edits blocked |
Code/file half ("what makes a studio dependable"):
| Script | machine doing one job same way | run by you/Claude/hook | Deterministic |
| Schema | form with required fields | by scripts and hooks | Deterministic |
| Design token | labelled paint pot | at render | Deterministic |
| Component / scene template | reusable set/prop | at render | Deterministic |
| Design system | tokens + components + guide | every video | Mostly deterministic |
| Structured data file (.json) | form one stage fills for the next ("data contract") | between stages | Validated |
| Asset library | prop store with receipt (licence) per item | by scenes and QA | Validated |
| Renderer (Remotion) | camera | by scripts | Deterministic |
| Test / QA check | measuring tape with pass mark | after edits & renders | Deterministic |
| Checkpoint (human approval) | director says "go" | by you | Enforced by a hook |
- Design system = tokens (named values e.g. `color.signal`) + components (e.g. `SafeArea`) + written brand guide `brand/brand.md` for what code can't express. "Template" = a **scene family** (reusable layout filled per video).
- Fig 7.1 (p.268) three layers: INSTRUCTIONS (advisory: CLAUDE.md, rules, 3 subagents, 8 starter + 4 optional skills) / ENFORCEMENT (permission allow·ask·deny; hooks validate-on-edit · guard-bash · gate-check; checkpoints 1–4) / DETERMINISTIC CODE (scripts, zod schemas, tokens, QA checks, components & scene families, Remotion). Joined by the video's files: research.json → hooks.json → script.json → storyboard.json → spec.json → renders/ → qa/. "YOU approve each checkpoint by editing gates.json — only a human does this."
- "Eleven kinds of thing" — the book's decision ladder has 11 homes (see §7.7 below): hook/permission, script/schema, token, component/scene family, per-video files, skill(+refs), subagent, CLAUDE.md, .claude/rules/, CLAUDE.local.md, script behind adapter.
- Claude Code vs Claude Projects (p.266): Projects = planning room in claude.ai chat (can't run render scripts or edit components); Claude Code = the workshop floor where the studio runs. Cloud sessions read only the project's own `.claude/settings.json`.

### The loop (p.269–270, Fig 7.2)
Read context → choose action → request tool (Edit/Write/Bash) → [PreToolUse hooks guard-bash, gate-check can BLOCK exit 2; permission rules checked before every tool use] → observe result → [PostToolUse validate-on-edit: can't undo, feeds errors back] → repeat until done or a checkpoint needs a human. Two levers: what's on the desk (context) and what Claude may do (tools/permissions). Errors compound → put checks *inside* the loop (validator after each edit, block before expensive render). Diagnostic: Claude didn't know rule = context problem; knew but did it anyway = permissions/hooks problem.

### Context is the scarce resource (pp.270–272)
| Source | Loads | Cost |
|---|---|---|
| All CLAUDE.md root→working folder + CLAUDE.local.md | every session, in full | every turn |
| CLAUDE.md in subfolders | when Claude works there | from then on |
| Auto memory MEMORY.md | first 200 lines / 25 KB | every turn |
| Skill descriptions (+ `when_to_use`; cut at 1,536 chars) | every session | small every turn |
| Skill body | when used; then stays | from then on |
| Skill reference files | only when skill says read | only if read |
| MCP tool names + server instructions | every session; defs deferred | small until used |
| Subagent descriptions | every session (warning >15,000 tokens) | small |
| Subagent's work | own context | only result returns |
- Progressive disclosure: general rules always-loaded, procedures on demand (skills), bulky reference read when needed. Anthropic: move workflow instructions out of CLAUDE.md into skills.
- Commands: `/context`, `/clear` ("costs nothing"), `/compact <focus>`, `/memory`, `/usage`, `/init`, `/plan` (Shift+Tab), `/rewind` (Esc Esc), `/mcp`, `/plugin`. TIP: **keep each video's progress in files, then /clear between stages.** ~$13/dev/active day enterprise average. Walkthrough with /memory,/context UNTESTED (p.272).

### Notes, locks, machines (pp.272–274, Fig 7.3)
- ADVISORY "note on the fridge": CLAUDE.md, rules files, skills, subagent instructions — Anthropic: Claude "treats them as context, not enforced configuration".
- ENFORCED "lock on the door": permission rules + hooks (+ checkpoints). Deny `Read(./.env)` keeps keys unread however phrased. "To block an action regardless of what Claude decides, use a PreToolUse hook."
- DETERMINISTIC "vending machine": scripts, schemas, tokens, components, renderer. `totalFrames(spec)` returns 1,476 for master spec every time.
- Examples: "calm, specific voice" → advisory only; "name the misconception once" → skill rule + script-reviewer checks; "never read .env" → deny rule; "no render before Checkpoint 3" → gate-check hook exit 2; "on-screen text ≤ 60 chars" → one schema line.
- Why code beats prompts for consistency (p.273): a component importing `color.signal` from `brand/tokens.ts` gives #FFB020 every time. Layout (SafeArea), motion (`motion.base = 15` frames), timing by frame number. Rulebook: frame-based motion only, no `Math.random()`. "Stored values can't drift. Described values can."

### Parts up close (pp.274–283)
- **CLAUDE.md** locations: managed policy; project `./CLAUDE.md` or `./.claude/CLAUDE.md`; user `~/.claude/CLAUDE.md`; local `./CLAUDE.local.md` (gitignored); subfolder `videos/<slug>/CLAUDE.md` loaded when Claude works there. **Nothing overrides anything — all concatenated** (user "US spelling" + project "UK spelling" = conflict, not winner). Keep <200 lines, "a map, not a manual". `@path` imports up to 4 hops but don't reduce context cost. Root first; CLAUDE.local.md appended after CLAUDE.md.
- **Skills**: `.claude/skills/<name>/SKILL.md` (personal `~/.claude/skills/`). Frontmatter all optional, `description` recommended (decides when used). Studio-relevant fields: `disable-model-invocation: true` = user-only (TESTED caveat: in v2 test, asked to "use" such a skill, Claude read the file and followed it by hand — it doesn't hide the file); `allowed-tools` pre-approves, does NOT restrict; `model`, `effort`; `context: fork` runs in separate subagent context. SKILL.md < 500 lines, detail in sibling reference files. `.claude/commands/x.md` and `.claude/skills/x/SKILL.md` both create `/x`. Agent Skills open standard (agentskills.io). Failure: not picked up → description doesn't match how you asked; rewrite description to say when to use it.
  Example skill (p.276–277, illustrative): name hook-writer; description "Writes three different opening hooks for a short explainer. Use when a script needs an opening."; steps: read topic + checked fact list; 3 hooks each a different technique; never use a fact not on list; for each hook say what video must deliver to keep promise.
- **Subagents** (p.277–278): `.claude/agents/*.md` (or `~/.claude/agents/`). Required `name`, `description`; optional `tools`, `model`, `permissionMode`, `maxTurns`. Nest up to 3 levels, max 20 at once. Invoke in plain language, `@"name (agent)"`, or `claude --agent name`. Receives rulebook, git status and handover message, NOT conversation → brief must name files to read and the standard to check against. Use only for (1) messy reading, (2) fresh eyes. Requests count toward same usage limits. Fulcrum has 3.
- **Hooks** (p.278–280): rule form "this must always (or never) happen". Fulcrum's 3: validate-on-edit (checks every data file after edit, hands errors back), guard-bash (risky commands before run), gate-check (blocks render until Checkpoints 1–3 approved). Exit 0 = ok (JSON on stdout applied); **exit 2 = STOP** (on blockable events; stderr shown to Claude); anything else incl. 1 = non-blocking error, action goes ahead. A script that can't start counts the same — TESTED: in v2 test a non-executable hook script let a render through. Config in settings.json `"hooks"`: event → matcher → handler; 33 events; 5 handler types (command, http, mcp_tool, prompt, agent). PreToolUse can block; PostToolUse cannot (already ran) but can return `{"decision":"block","reason":"…"}` to put the problem in front of Claude. Hook failure checklist: wrong exit code, not registered in settings, can't start (chmod +x; jq installed).
- **Permissions** (p.280): allow/ask/deny in settings files, checked before every tool use. First rule: deny `.env`. TESTED (CC 2.1.316): deny rule blocked `.env`, `.env.local`, and `cat .env` typed as shell. Precedence highest first: managed, command line, `.claude/settings.local.json`, `.claude/settings.json`, `~/.claude/settings.json`; list keys like `permissions.allow` merge. Syntax `Bash(npm run validate *)`, `Read(./.env)`. TESTED: project **allow rules wait until folder trusted** (warning printed); deny and ask apply immediately; `hooks:` blocks inside subagent files also wait for trust. JSON strict (no comments/trailing commas). Claude Code asks permission before writing its own settings file even if edits are allowed.
- **Plan mode** (p.281): plan first for any studio change. Example prompt: "I want every chart in the studio to show a source line. Plan where this rule should live (rulebook, schema, component or hook) and list the files you would change. Don't edit anything yet." Correct answer: schema-required source. (UNTESTED.)
- **MCP & plugins** (p.282): Fulcrum ships no MCP; outside services (TTS) via small readable scripts. Prefer CLI tools. Plugin = boxed kit (skills, subagents, hooks, MCP) via `/plugin`.

### §7.7 Where should each rule live? — THE DECISION TOOL (p.283–284)
Ladder: start at top, stop at first "yes":
1. Must it never be broken, and can it be checked as it happens? → **Hook or permission rule**
2. Does it have one computable answer? → **Script or schema**
3. Is it a design value (colour, size, timing)? → **Design token**
4. Is it a visual pattern used in several videos? → **Component / scene family**
5. Does it belong to one video only? → **Files in videos/<slug>/**
6. Is it a stage procedure that needs judgement? → **Skill (+ reference files)**
7. Would it flood the chat, or need a fresh reviewer? → **Subagent**
8. Is it short and true for every session? → **CLAUDE.md**
9. Does it only apply to certain files? → **.claude/rules/ with paths:**
10. Is it just your personal preference? → **CLAUDE.local.md**
11. Is it an external service? → **Script behind an adapter**
Full table (knowledge → home → because → Fulcrum example):
- never broken & checkable at moment of action → hook/permission → enforced whatever model reads → `gate-check.sh` blocks renders until Checkpoints 1–3
- one computable answer → script/schema → deterministic, free, testable → `totalFrames()`; `onScreenText.max(60)`
- design value → token → one source of truth → `motion.base = 15`
- visual pattern in several videos → component/scene family → built & reviewed once → `DiagramScene`
- belongs to one video (facts, words, timings) → JSON in `videos/<slug>/` → studio clean; resumable after /clear → `script.json`
- stage procedure needing judgement → skill → loads only when stage runs → `hook-writer`
- bulky reference for a skill → reference file in skill folder → read only on request → `references/hook-types.md`
- would flood desk / needs reviewer who didn't build it → subagent → only result returns → `qa-reviewer`
- every session & short → project CLAUDE.md → always loaded → ten rules, the checkpoints
- only certain files → `.claude/rules/` with `paths:` → loads for matching files → rules for `scenes/**`
- personal preference → CLAUDE.local.md → not shared → "Explain shell commands first"
- external service → script behind adapter (MCP only without CLI route) → readable, swappable → `scripts/tts/`
Three more decisions (p.284–285): subagent only when verbose or independence improves judgement (Ch 9 evaluates 22 candidate roles, §9.4.2); auto memory — keep lasting prefs in files you control (`brand/brand.md`, `docs/decisions.md`), turn off with `"autoMemoryEnabled": false` if it collects per-video details; plan: Pro $20 (1×), Max $100 (5×), Ultra $200 (10× weekly, formerly Max 20x), Console pay per token; start on Pro, move up when `/usage` shows limit.

### §7.8 One video through the studio (pp.285–289)
Beginner 6 steps: Research → Hooks (3) → Script (30–60 s) [CP1 facts after research; CP2 hook & script] → Storyboard [CP3 look] → Build → Render & review [CP4 final cut]. 
Full 10 stages / 4 checkpoints (Fig 7.4, ILLUSTRATIVE):
| Stage | Who | Reads → writes | Safeguard |
|---|---|---|---|
| Research | research-fact-check skill → researcher subagent | brief → research.json (claims F01–F16, excluded list) | schema check on edit; CP1 you approve every claim |
| Hooks | hook-writer skill | research.json → hooks.json (H1–H3, V1–V3, matrix) | approved claims only; schema |
| Script | scriptwriter skill | + hooks.json → script.json (S01–S10) | scripts/validate.ts computes wpm per segment |
| Explanation Review | script-reviewer subagent | script.json, research.json → qa/explanation-review.json | fresh context; CP2 |
| Visual Direction | visual-director skill | script.json, brand/brand.md → family per segment | 7 scene families limit options |
| Storyboard | visual-director | → storyboard.json, key stills | CP3: frame 0, on-screen text, rights |
| Scenes | scene-builder skill | storyboard.json, components/, tokens → spec.json | schema; npm run typecheck; stills |
| Audio | audio-director skill | script.json → narration/*, re-timed spec.json | cost announced first; read-back report |
| Render | `npm run render -- why-surge-pricing` (scripts/render.ts) — a script, not a skill | spec.json, public/videos/<slug>/ → renders/final.mp4 | gate-check.sh blocks unless CP1–3 approved |
| QA | quality-reviewer skill → qa-reviewer subagent; scripts/qa.ts | render → qa/qa-report.json, contact sheet | can't run = FAIL never PASS/SKIP; CP4 watch on a phone |
Gate effects: CP1 blocks hooks & script citing unapproved claims; CP2 blocks any paid voice or render spend; CP3 blocks audio generation and full render; CP4 blocks publication. Publication is manual.
- **Gates file**: `videos/<slug>/gates.json` holds Gates 1–4 (`approved: false` until you change it); `.claude/hooks/gate-check.sh` exits 2 unless Gates 1–3 approved. Gate = Checkpoint.
- "2.1× badge caught three times" (p.288): prototype showed a "2.1×" surge multiplier badge (research rules it out as today's rider UI — most riders now see one upfront price). In full studio: advisory (CLAUDE.md rule 9), deterministic (`facts.claims` QA check fails render), enforced human (CP4).
- GPS generalisation test (p.289, ILLUSTRATIVE): researcher returns six claim rows; research-fact-check moves "24 operating satellites" (2002 source, date-sensitive) to excluded; hook "Your phone has never measured a distance. So how does it know where you are?" with promise check payoff; visual-director reuses kineticType, diagram, comparison — no new component; validate-on-edit rejects 70-char on-screen text, Claude shortens to 40; gate-check blocks first render until CP3. "The topic changed; the architecture didn't."

### §7.9 Studio blueprint (pp.289–292, Fig 7.5) — reproduce
Principle: global things change rarely and are shared; per-video things change every time and are kept apart. New video = one folder. New scene family/component = studio change, reviewed like code.
```
fulcrum-studio/
├── CLAUDE.md              # studio-level, < 200 lines: folder map, commands, 10 rules, gates
├── CLAUDE.local.md        # personal prefs (gitignored)
├── .claude/
│   ├── settings.json      # permissions + hooks (committed)
│   ├── settings.local.json# personal allow rules (gitignored)
│   ├── hooks/             # validate-on-edit.sh · guard-bash.sh · gate-check.sh
│   ├── skills/
│   │   ├── produce-video/SKILL.md        # user-only router through the pipeline
│   │   ├── research-fact-check/SKILL.md  (+ references/source-types.md)
│   │   ├── hook-writer/SKILL.md          (+ references/hook-types.md)
│   │   ├── scriptwriter/SKILL.md         (+ references/ear-rules.md)
│   │   ├── visual-director/SKILL.md      (+ references/scene-families.md)
│   │   ├── scene-builder/SKILL.md        # extends the tested prototype skill
│   │   ├── audio-director/SKILL.md
│   │   ├── quality-reviewer/SKILL.md     (+ references/qa-thresholds.md)
│   │   ├── analytics-interpreter/SKILL.md   # optional
│   │   ├── experiment-designer/SKILL.md     # optional
│   │   ├── publishing-prep/SKILL.md         # optional
│   │   └── cost-auditor/SKILL.md            # optional
│   └── agents/  researcher.md · script-reviewer.md · qa-reviewer.md
├── brand/        tokens.ts · fonts.ts · brand.md · logo/ · audio/ (sfx specs + generated wavs)
├── components/   SafeArea · Captions · signalWipe · SourceLine · PriceTag · MapGrid · StatBar · Callout · LeaderLine (.tsx)
├── scenes/       TitleCard · KineticType · DiagramScene · DataOverlayScene · PhotoAnnotationScene · ComparisonScene · EndCard (.tsx)  = 7 families
├── src/          index.ts · Root.tsx · Explainer.tsx (generic composer) · spec/schema.ts (+ research/hooks/script/qa schemas)
├── public/       fonts/ · sfx/ · videos/<slug>/ (synced copies; gitignored; generated — never edit)
├── videos/<slug>/
│   ├── research.json hooks.json script.json storyboard.json spec.json gates.json
│   ├── narration/  narration.wav · words.json · readback.json · tts.json
│   ├── assets/     images/ · licences.json
│   ├── renders/    stills/ · draft.mp4 · final.mp4 · variants/<H?V?>.mp4
│   └── qa/         explanation-review.json · visual-review.json · contact-sheet.png · qa-report.json
├── analytics/    snapshots/<slug>/<platform>_<age>.json · analytics-log.csv
├── experiments/  experiment-log.csv · <exp-id>.json
├── scripts/      doctor.sh · new-video.ts · validate.ts · sync-assets.ts · stills.ts · render.ts · qa.ts · contact-sheet.sh · make-assets.sh · tts/ · fixtures/
├── docs/         setup-log.md (per-machine fixes) · decisions.md · licences.md (global ledger)
├── .env.example  # TTS_PROVIDER=, TTS_API_KEY= (real .env gitignored, never read by Claude)
└── package.json tsconfig.json remotion.config.ts .gitignore
```
Layer/changes table: CLAUDE.md advisory/rarely; .claude/settings.json enforced/rarely; hooks enforced; skills advisory on demand/"when a method improves"; agents advisory + tool limits; brand/ deterministic+advisory/per brand version; components/scenes deterministic/when one added (one component per scene family, takes props only); src/ deterministic/rarely (one composition `Explainer` renders every video); public/ generated every render; videos/<slug>/ per-video; analytics/experiments per-video after publishing; scripts deterministic "when a job is automated"; docs/.env.example reference ("secret names, never values"). Verify with `scripts/doctor.sh` (ILLUSTRATIVE, v1.0).

### §7.10 How a new video inherits the studio (pp.292–295)
`scripts/new-video.ts how-gps-works` creates `videos/how-gps-works/` with empty, valid files and all four checkpoints "not approved". Four inheritance routes:
1. **Instructions by joining** — studio CLAUDE.md + optional short per-video `videos/<slug>/CLAUDE.md` (adds, never relaxes). Example (illustrative): audience misconception to name once (S03) and replace; keep clock-error idea, no relativity; allowed scene families kineticType, diagram, comparison, endCard, no new components without asking; target 40–50 s.
2. **Path rules by location** — `.claude/rules/scenes.md`:
```
---
paths:
  - "scenes/**/*.tsx"
  - "components/**/*.tsx"
---
# Rules for scene and component code
- Import every colour, size, duration and easing from `brand/tokens.ts`. No hex codes, no pixel literals except 0.
- Wrap all text in `<SafeArea>`.
- Animate only from `useCurrentFrame()` with `interpolate`/`spring`. No CSS animation, no `Math.random()`.
- A scene reads its props. It never imports a video's research or script files.
```
3. **Code by import** — every scene imports same tokens + SafeArea. SafeArea (TESTED, Remotion 4.0.539): `React.FC<{children; debug?: boolean}>` → `<AbsoluteFill style={{top: safe.top, bottom: safe.bottom, left: safe.left, right: safe.right, width:'auto', height:'auto', outline: debug ? \`4px dashed ${color.alert}\` : undefined}}>`; imports `{color, safe}` from `../brand/tokens`. No margin prop — "No scene can ask for different margins."
4. **Data per video; composition shared** — single `Explainer` composition receives `{ spec, slug }`. Shared schema limits (TESTED excerpt `src/spec/schema.ts`):
```ts
const base = {
  id: z.string().min(1),
  durationInFrames: z.number().int().min(30), // at least 1 s per scene
  narration: z.string(),
  onScreenText: z.string().max(60),
};
```
+ scene types limited to seven families. Debug map: wrong facts → research.json; wrong colour → component bypassed tokens; rule ignored once → was advisory, move to hook/schema.

### §7.11 Visual consistency system — 7 layers (pp.295–298, Fig 7.6)
| Layer | Fixes | Mechanism | Can't catch |
|---|---|---|---|
| 1 Design tokens | colour, type, spacing, duration, easing | brand/tokens.ts imported never hardcoded | component ignoring rule |
| 2 Constraints | text length, scene duration, scene types | zod schema; validate-on-edit.sh | whether content is good |
| 3 Component interfaces | how blocks may be used | typed props: SafeArea, Captions, signalWipe | misuse inside new component |
| 4 Scene families | repertoire of layouts/motions | 7 families in scenes/ | whether right family chosen |
| 5 Reference scenes | what "on brand" looks like | frozen master + its stills at fixed frames | situations not shown |
| 6 Visual comparison QA | drift from reference | stills at each scene midpoint and each text change; contact sheet; qa-reviewer | taste a written bar can't express |
| 7 Human review | everything else | CP3 (stills), CP4 (full render on phone) | nothing beyond attention |
- Lower = cheaper/stronger/automatic; upper = richer judgement/costlier. Scene families = vocabulary; when none fits, visual director proposes a new family as a *studio change*, never a one-off scene hidden in a spec. Ch 4 §4.6 covers W3C token format alternative.
- Reference freeze: after master passes CP4, freeze 4 stills: frame 0 of first segment, diagram mid-motion, data overlay with source line, end card. New video's equivalent stills sit beside them on a contact sheet; qa-reviewer (didn't build scenes) compares. (ILLUSTRATIVE)
- Visual check 3 steps: (1) stills at midpoint of every scene + one each time on-screen text changes; (2) check each vs Ch 4 rules: key text in safe zone, text ≥ min size, contrast, brand tokens only, one highlighted element, matches approved storyboard and checked fact list; (3) **up to two fixes per failing item, then stop and list remaining for CP4**.
- Colour-role lesson (Fig 7.7): GPS draft drew signal rings amber and phone teal — all token values, layers 1–3 passed, but roles wrong. Fulcrum colour roles: signal amber = the one element the viewer must notice now; white/cream = objects; grey = context; teal = secondary data colour only (second series/category), always directly labelled. "Roles are meaning, and meaning needs a reviewer."
- Pixel-diff check: narrow job — only catching accidental change when an unchanged spec is re-rendered (e.g. after Remotion update); can't judge a new video.

### §7.12 What good studios have in common (pp.298–300, Fig 7.8)
1 Separation of responsibilities (one owner + one output file per stage; scenes never read research) — advisory. 2 Reusability (7 families, shared blocks, one composition) — det. 3 Clear interfaces (research.json → hooks.json → script.json → storyboard.json → spec.json, each schema-checked, §9.7.5) — det. 4 Consistent design (7-layer stack) — det. 5 Predictable rendering (frame-based, seeded randomness only, exact pinned versions: all remotion/@remotion/* = 4.0.539) — det. 6 Testing (schema validation every edit, typecheck, qa-report checks; can't run = FAIL) — enforced. 7 Efficient regeneration (stills before full renders; re-time spec.json from words.json; new voice recording only if words change after CP2) — det. 8 Systematic creative review (fresh-context reviewers; 4 human CPs) — human. 9 Evidence-based improvement (docs/decisions.md, experiment log, fixed-age analytics snapshots) — human. Often implicit: 10 A budget (cost + cheaper draft mode per video, Ch 12) — enforced. 11 Vendor abstraction (voice only via scripts/tts/) — det. 12 Rights & accessibility (licences, no logos/likenesses, contrast, caption reading speed, flashing) — human. 13 Transparency (nothing runs when folder opens; nothing posts automatically) — human.

### §7.13 Mega-prompt → constitution (pp.301–303)
Diagnosis of mega-prompt: values described not stored ("warm amber", "big"); enforceable rule left as note; checkable rules left to judgement ("keep text off bottom", "sources on charts"); one video's sample script loads every turn; vendor hard-wired; nothing records progress.
**Studio CLAUDE.md v1.0 (~40 lines, ILLUSTRATIVE; rules 1–5,7,8 keep tested prototype wording):**
```
# Fulcrum Studio
Short-form (9:16) explainers rendered with Remotion. Brand: **Fulcrum**, "How things actually work."
Voice, colour roles and taste: `brand/brand.md`. Values: `brand/tokens.ts`.
## Folder map
- `videos/<slug>/` — everything for one video: research, hooks, script, storyboard, spec, gates, narration, assets, renders, qa.
- `scenes/` one component per scene family · `components/` shared primitives · `src/` the `Explainer` composition and all schemas.
- `scripts/` deterministic jobs · `docs/` setup log, decisions, licence ledger.
## Commands
- `npx tsx scripts/new-video.ts <slug>` — scaffold a video folder.
- `npm run validate -- videos/<slug>/spec.json` — must pass before any still or render.
- `npm run stills -- <slug>` · `npm run render -- <slug>` · `npm run qa -- <slug>` · `npm run typecheck`
## Pipeline (run with /produce-video <slug>)
Research → Hooks → Script → Explanation Review → Visual Direction → Storyboard → Scenes → Audio → Render → QA.
Gates in `videos/<slug>/gates.json`: 1 Facts · 2 Hook + script · 3 Storyboard/visual · 4 Final render.
## Rules
1. Never hardcode colours, fonts, sizes or durations. Import from `brand/tokens.ts`.
2. Key text stays inside `<SafeArea>` (top 224, bottom 424, left 64, right 160 px).
3. Validate the spec before rendering. Never loosen the schema to make a bad spec pass.
4. New scene type = new schema branch + new component + new `case` in `renderScene`.
5. Keep all motion frame-based (`useCurrentFrame`, `interpolate`, `spring`). No CSS animations or `Math.random()`; use `random(seed)`.
6. No third-party logos, wordmarks, brand colours, app-interface replicas or likenesses on screen. On-screen text says "ride app" (or another generic noun). A company may be named only in narration or a source line, when the claim is about that company's own statements or data.
7. Charts show a source line. Made-up numbers say "Illustrative data".
8. Pin every `remotion` / `@remotion/*` package to the same exact version, and pin `zod` to the version Remotion asks for.
9. Every on-screen number or claim cites a `claimId` from `research.json` that Gate 1 approved. Never show a rider-facing price multiplier as today's interface.
10. Stop at each gate in `gates.json`. Never mark a gate approved yourself.
```
Where the rest went: colours → brand/tokens.ts (`#0E1726` navy, `#F4EFE6` cream, `#FFB020` amber signal, `#1FB5A8` teal); "captions big" → `type.body = 48` + Captions component; "check facts" → research-fact-check + researcher + CP1 + `facts.claims`; "never render until approve" → gate-check.sh reading gates.json; "scenes 3–5 s" → **deleted** (no evidence, Ch 2), only min duration in schema; "nice wipe" → `signalWipe`, 15 frames; "calm voice ~160 wpm" → brand.md + scriptwriter + wpm computed in script.json; "text off bottom" → SafeArea + `layout.safeArea` check; "sources on charts" → required `source` on dataOverlay + rule 7; "no logos" → rule 6 + `rights.logos` + CP3; voice settings → scripts/tts/ adapter + narration/tts.json; sample script/past mistakes → docs/decisions.md, master as reference, skill references. Lesson: moving rules out of prose exposes rules that shouldn't exist.

### §7.14 Starter skill interfaces (pp.303–305, ILLUSTRATIVE)
| Skill | Started by | Reads → writes | Done when |
|---|---|---|---|
| produce-video | You only | videos/<slug>/ → gates.json (status only) | next stage has run, or stopped at a checkpoint |
| research-fact-check | Claude or you | brief → research.json | every claim has quote, key, URL, date, confidence; exclusions listed |
| hook-writer | " | research.json → hooks.json | ≥3 verbal + 3 visual hooks; promise check; matrix |
| scriptwriter | " | research.json, hooks.json → script.json | words, timing, 150–165 wpm; payoff resolves hook |
| visual-director | " | script.json → storyboard.json | a family, frame-0 plan and stills per segment |
| scene-builder | " | storyboard.json → spec.json, approved components | validates, type-checks, stills render |
| audio-director | " | script.json → narration/*, re-timed spec.json | no unresolved read-back mismatch; re-validates |
| quality-reviewer | " | render → qa/qa-report.json, contact sheet | every item passes, or 2 fixes tried per failing item and rest listed for CP4 |
Hand-overs: produce-video → stage skill; research-fact-check → you (CP1); hook-writer → scriptwriter; scriptwriter → script-reviewer + you (CP2); visual-director → you (CP3); scene-builder → audio-director; audio-director → render; quality-reviewer → you (CP4).
**Router that remembers nothing**: produce-video holds no memory; looks at video folder — first missing or invalid file, or first unapproved checkpoint = next step. E.g. research.json valid but CP1 unapproved → reports CP1 waiting and lists claims. Crash, /clear, two-week holiday cost nothing. User-only (`disable-model-invocation: true`) because starting a production run is your decision.

### §7.15 When studios go wrong (pp.305–306) — failure → cause → fix
- Claude "forgets" brand rule → only in long CLAUDE.md or deep in chat → CLAUDE.md < 200 lines; move rule to token/schema/hook; /clear between stages.
- Render ran before approval → rule advisory, or hook exited 1 → gate-check.sh exit 2; test it with `approved: false`.
- Validation errors only at render → no after-edit validation or nothing returned to Claude → validate-on-edit.sh on `Edit|Write`, returning `{"decision":"block","reason":…}`.
- Usage limit mid-video → one long session; many subagents; bulky references → progress in files; /clear per stage; skill reference files; check /context.
- Videos drift visually → hardcoded values / improvised one-off scenes → .claude/rules/scenes.md; review new components; compare reference stills.
- Personal pref changes studio for everyone → in shared files → CLAUDE.local.md / settings.local.json.
- Conflicting instructions → user & project rulebooks joined not ranked → studio rules in project file only; check /memory.
- Shallow subagent review → thin hand-over → name files and marking rubric in subagent definition.
- Secrets in transcript → keys pasted / readable .env → deny `Read(./.env)` and `Read(./.env.*)`; keys only in shell or .env.
- Studio breaks after update → unpinned deps or Claude Code change → exact-pin Remotion and zod; log versions in docs/setup-log.md; check `claude --version` + changelog before `claude update`.
Beginner rule: "a rule Claude ignored once was in the wrong layer. Don't shout it louder."

### §7.16 Checklist (p.306): CLAUDE.md <200 lines, map not manual; every look value a token, no hex in scenes; every computable rule in schema/script; every never-break rule in hook (exit 2) or deny; each stage one skill/script owner + one output file; subagents only for verbose work or independent review; new video = one folder under videos/ unless reviewed studio change; state of any video readable from files; 4 reference stills frozen; secrets denied, nothing runs on open, nothing posts automatically.
### §7.17 Exercise 7.1 placement audit (pp.306–307): list 25–40 rules; tag (value, constraint, procedure, judgement, non-negotiable, per-video fact, personal pref); assign home via ladder; strike unevidenced (e.g. fixed scene length); draft CLAUDE.md ≤60 lines, ≤10 rules; one sentence per hook + exit code; fill 10-stage table for own topic. Quality: no value/constraint in prose; ≤3 subagents each justified; per-video facts only in videos/<slug>/. Saved later as docs/architecture-audit.md.
- Typical mistakes (p.307): every stage a subagent; brand values in CLAUDE.md prose; hooks exiting 1; personal prefs in shared files. Second-opinion prompt: "Here is my list of studio rules, each tagged and given a home. For each line, tell me if you would put it somewhere more reliable (token, schema, script, hook) and why. Don't create or edit any files."

---------------------------------------------------------------------
## CHAPTER 8 — Building Your Own AI Explainer Studio (pp.309–371)

### Core argument (pp.310–311, 366–370)
Install Claude Code + Node 22 + git + ffmpeg, build the smallest working studio (**Fulcrum prototype: 554 lines of code+data**, 3 scene types, tokens, a zod-checked spec, validator, 1 skill) and render a measured **21-s 1080×1920 30 fps H.264+AAC** MP4 (`out/surge.mp4`) — "a video is now data". Deliberate lesson: the prototype renders whatever the spec says, true or not — tested spec hook "Why did my ride just cost 2×?" + diagram multiplier 2.1 are false (US riders see upfront prices since June 2016). "Shape is not truth": schema checks shape; eyes check layout; only a fact check checks truth. Ch 9 adds the fact gate first.
Testing basis (pp.311–312): Linux only (Ubuntu 24.04, Node 22.23.4, Claude Code 2.1.316). TESTED blocks = byte-identical to files type-checked & rendered 2 Nov 2026 with Remotion 4.0.539. "TESTED IN V2 BEGINNER RUN" = second test, Remotion 4.0.540 + zod 4.6.7.
Test matrix: npm install of Claude Code PASS; native curl installer UNTESTED (blocked by network); macOS/Windows UNTESTED; studio folder + CLAUDE.md prompts PASS (v2); deny rules lock .env PASS (settings saved by hand both times, E12); project set-up prompt PASS; tokens & scene prompts PASS; spec/schema/validator PASS; live preview PASS; stills & render PASS (needed browser fix E2 offline); ffprobe/loudness PASS; espeak-ng test narration PASS (cut off at spec length); ElevenLabs narration UNTESTED.
**Headless/automation note (p.312, 371 note 2):** the v2 re-test pasted prompts word-for-word into **headless Claude Code with tools pre-approved** (no permission questions), ~32 min total; one step needed a hand-saved settings.json, one a follow-up prompt (validate script) — both fixed; a second re-run from empty folder completed stages 6–15 with no follow-up prompt (settings.json still hand-saved; still/render still needed E2 browser fix). Beginner should allow 1.5–3 h.

### Vocabulary/chain (pp.312–315, Fig 8.1)
Five programs: You+Claude Code (edits) → project folder → Node+npm (runs, installs) → Remotion (draws every frame with React via Chrome Headless Shell, encodes MP4) ; ffmpeg helper makes placeholder SFX/image, measures loudness, extracts stills. Debug first question: which program complained? Deterministic rendering = every frame a pure function of inputs + `useCurrentFrame()`. Composition = id, size, fps, length, component (prototype: `SurgeExplainer` 1080×1920 30 fps). First render downloads Chrome Headless Shell into node_modules. ffmpeg 6.1.1.
Pay: API Sonnet 5.5 $2/MTok in, $10/MTok out; subscription caps cost not work; Console caps nothing unless you set `--max-budget-usd`. /usage session cost "isn't relevant for billing" on subscription.

### Five rules of thumb (pp.315–316)
1 One great video first. 2 Video from data — change what video says by editing a data file, never a component; check it before render (a mistake costs one second, not a 71-s render). 3 Pin every version (`4.0.539` not `^4.0.539`); keep remotion, every @remotion/* and zod matched to each other (Remotion 4.0.539 needs zod 4.5.4; 4.0.540 needs zod 4.6.7); `npx remotion versions` reports mismatches. 4 Say what was tested — label Tested/Illustrative, same habit in `docs/decisions.md`. 5 Secrets never enter chat — `.env` gitignored + deny `Read(./.env)`, `Read(./.env.*)` (deny applies immediately even before trust).
Validator caught six kinds of mistake in testing, each plain English, exit code 1.

### Decisions (p.317): account Pro to start; install native (auto-update; Homebrew/WinGet no auto-update); work in VS Code with terminal; OS — WSL 2 on Windows for sandboxing; Node 22 LTS; **project creation manual** (`npx create-video@latest` stops at interactive questions — E1); render browser default, or `--browser-executable` if network blocks download; Remotion licence free ≤3 people (incl. contractors; Company Licence: "Creators" $25/mo per person writing Remotion code incl. "using agentic coding tools", or "Automators" $0.01/render, $100/mo minimum).

### Stages 1–5 (setup, pp.318–325)
Stage 1 accounts (Pro+ or Console; optional GitHub; buy nothing else). Stage 2 terminal basics (pwd, ls, mkdir, cd). Stage 3 install: `curl -fsSL https://claude.ai/install.sh | bash` (UNTESTED), PowerShell `irm https://claude.ai/install.ps1 | iex`, CMD variant; `| bash -s stable` for stable channel; verify `claude --version`, `claude doctor`, `which claude`. Fallback npm route TESTED (v2): `npm install -g @anthropic-ai/claude-code` (never sudo; Node 22+) — installed in 6 s. Requirements: macOS 13+, Win10 1809+, Ubuntu 20.04+/Debian 10+/Alpine 3.19+, 4 GB RAM, x64/ARM64. Stage 4 `claude`, `/status`, `/usage`. Stage 5 Node 22, git, ffmpeg (prompt: check versions; if missing, explain one step at a time and wait).

### Stage 6 — studio folder (pp.325–327). Prototype layout (Fig 8.3, REAL DATA):
```
fulcrum-studio/
├─ CLAUDE.md
├─ .claude/skills/scene-builder/
├─ package.json, package-lock.json   (exact versions)
├─ tsconfig.json, remotion.config.ts
├─ public/ fonts/ img/ sfx/          (generated, not hand-made)
├─ scripts/ validate.ts, make-assets.sh, fixtures/ (broken specs kept on purpose)
├─ src/brand/tokens.ts, fonts.ts
├─ src/spec/surge.spec.json (edit to change a video), schema.ts
├─ src/components/ TitleCard, DiagramScene, DataOverlayScene, SafeArea, Captions, signalWipe
├─ src/SurgeExplainer.tsx, Root.tsx (+ index.ts registerRoot)
└─ out/surge.mp4 (not in git)
```
Prompt: git init; .gitignore node_modules, out, .env; create src/brand, src/spec, src/components, scripts/fixtures, public, docs; `docs/setup-log.md` with date + versions; commit "Empty studio"; explain each step before running.

### Stage 7 — CLAUDE.md (pp.327–329)
Prompt: under 60 lines; sections one-line description, folder map, exact npm commands (validate, studio, render, still, typecheck), numbered rules, QA checklist; listed rules; "No persona text, no aspirations like 'make it beautiful'." Check: every rule checkable by a file or command. Later: "Update the Commands section of CLAUDE.md to match package.json exactly." Tested prototype file 35 lines (TESTED = existed during build; effect in session not separately tested):
- Folder map key sentence: "**Edit JSON, not components, to change a video.**" `public/` = generated placeholder media (`npm run sfx`), only licensed or self-made files.
- Commands: `npm run validate [-- file.json]` must pass before any render; `npm run studio`; `npm run render` (validate + render out/surge.mp4); `npx remotion still SurgeExplainer out/f.png --frame=N`; `npm run typecheck`; "No internet for Chrome? `export REMOTION_BROWSER=/path/to/chrome-headless-shell` first."
- Rules 1–8 (as constitution in Ch7 but rule 6 shorter: "No third-party logos or trademarks on screen. Say 'ride app', not a company name."). Rule 3 "Never loosen the schema" stops an agent told to "make the render work" from deleting the check. Ch 9 revises rule 6, adds rule 9.
- QA before sharing: validate + typecheck pass; stills at hook, mid-diagram, each transition and last second (text legible, in safe area, captions not covering visuals); `ffprobe out/surge.mp4` 1080x1920, 30 fps, h264+aac; loudness `ffmpeg -i out/surge.mp4 -af loudnorm=print_format=summary -f null -` (aim near −14 LUFS once voice exists); claims generic and checked; no logos.

### Stage 8 — lock secrets (pp.329–332) — TESTED IN V2
```json
{
  "$schema": "https://json.schemastore.org/claude-code-settings.json",
  "permissions": {
    "allow": ["Bash(npm run validate *)", "Bash(npm run typecheck)"],
    "deny":  ["Read(./.env)", "Read(./.env.*)"]
  }
}
```
Two locks: deny rule (Claude) + .gitignore (git). Claude printed exactly this; tester saved by hand (E12: Claude asks before writing own settings; unapproved → just prints). Until folder trusted, allow rules ignored (warning) but deny obeyed. Check: `/status` "Setting sources" lists project settings; create empty .env, ask Claude to read → refuses (also .env.local and `cat .env`). "Yes, and don't ask again" writes allow rules into personal `.claude/settings.local.json`. Rotate any key seen in chat/commit.

### Stage 9 — Remotion project (pp.332–336)
Route A (book's exact versions: Remotion 4.0.539 + zod 4.5.4) or Route B (latest + matching zod); never mix. Set-up prompt (PASS v2) essentials: set up by hand, NOT `npx create-video`; `npm view remotion version`, use everywhere; `--save-exact`: remotion, @remotion/cli, @remotion/transitions, @remotion/media, @remotion/fonts (same version), react + react-dom 19, zod at the version that release requires (`npm view @remotion/studio@VERSION dependencies.zod`), @fontsource/space-grotesk, @fontsource/inter; dev typescript, @types/react, tsx. Exact npm scripts:
```json
"studio": "remotion studio",
"validate": "tsx scripts/validate.ts",
"render": "npm run validate && remotion render SurgeExplainer out/surge.mp4",
"still": "remotion still SurgeExplainer",
"sfx": "bash scripts/make-assets.sh",
"typecheck": "tsc --noEmit"
```
Strict tsconfig allowing JSON imports (resolveJsonModule). package.json TESTED: `"type": "module"`, deps @fontsource/inter 5.3.0, @fontsource/space-grotesk 5.3.0, @remotion/cli|fonts|media|transitions 4.0.539, react/react-dom 19.3.1, remotion 4.0.539, zod 4.5.4; dev @types/react 19.3.0, tsx 4.23.15, typescript 7.0.2. Note `render` runs validate first so a bad spec never reaches the renderer. Finish with `npx remotion versions` → "All packages have the correct version." (~60–90 s).
`remotion.config.ts` (TESTED):
```ts
import { Config } from '@remotion/cli/config';
Config.setVideoImageFormat('jpeg');
Config.setCodec('h264');
if (process.env.REMOTION_BROWSER) Config.setBrowserExecutable(process.env.REMOTION_BROWSER);
```
REMOTION_BROWSER works ONLY because of the last line (in beginner re-test Claude omitted it and setting the var did nothing). Remotion docs: leave browser unset for normal rendering.

### Stage 10 — brand tokens (pp.336–340) — TESTED `src/brand/tokens.ts`
```ts
export const color = { ink:'#0E1726' /*bg navy*/, paper:'#F4EFE6' /*text 15.7:1*/, signal:'#FFB020' /*amber highlight, riders, key words 9.8:1*/, flow:'#1FB5A8' /*teal drivers/supply 7.0:1*/, alert:'#E5484D' /*red surge; large text/shapes only 4.6:1*/, muted:'#8A94A6' /*labels, gridlines 5.9:1*/ } as const;
export const font = { display:'"Space Grotesk", sans-serif', body:'"Inter", sans-serif' } as const;
export const type = { hero:128, h1:96, h2:64, body:48, label:36, small:28 } as const;  // px on 1080-wide canvas (~1/3 on phone)
export const space = (steps:number) => steps*8;   // space(3)===24
export const canvas = { width:1080, height:1920, fps:30 } as const;
export const safe = { top:224, bottom:424, left:64, right:160 } as const; // top status bar; bottom ~22% captions/desc/CTA; right like/share rail
export const motion = { fast:8, base:15, slow:24, stagger:4, ease:Easing.bezier(0.2,0,0,1), spring:{damping:200} /*no overshoot*/, springPop:{damping:12, stiffness:160, mass:0.6} /*small bounce*/ } as const;
```
Colours named by job not look; contrast ratios vs ink in comments (WCAG 4.5:1 body). `as const` makes `color.sigal` a type error. Remotion default spring damping 10. Prompt asks for all of this + fonts.ts loading from public/fonts so renders never need internet.
`fonts.ts` (TESTED): `loadBrandFonts = () => Promise.all([loadFont({family:'Space Grotesk', url: staticFile('fonts/space-grotesk-latin-700-normal.woff2'), weight:'700'}), loadFont({family:'Inter', url: staticFile('fonts/inter-latin-500-normal.woff2'), weight:'500'}), loadFont({family:'Inter', url: staticFile('fonts/inter-latin-700-normal.woff2'), weight:'700'})])` from `@remotion/fonts`. `scripts/make-assets.sh` copies fonts into public/fonts + generates placeholder image and SFX.
Check prompt: "Search src/components for any hex colour or px value that is not imported from tokens.ts." → "none".
Captions before/after (p.340): bad = bottom:120 (under platform UI; safe reserves 424), right:40 (under rail), Arial, white on 60% black, 52px off-scale. Good (TESTED Captions.tsx 21–27 of 30): `<AbsoluteFill style={{top:'auto', bottom:safe.bottom, left:safe.left, right:safe.right, width:'auto', height:'auto'}}>` box with `padding: space(1) space(2)`, `borderRadius: space(1)`, `backgroundColor: ${color.ink}D9` (85%), `font.body` 700, `type.body`, lineHeight 1.3; each word coloured `paper` once `now >= line.start + i*perWord` else `muted` (evenly divided placeholder timing — drifts from real speech; Ch 6 word timings).

### Stage 11 — scenes (pp.341–345)
One scene at a time; `npm run typecheck` after each; commit each passing scene. Prompts:
- SafeArea + TitleCard (props onScreenText, kicker, highlight; kicker fades in; words spring up 4 frames apart; highlight lands last in signal colour with small bounce; tokens + frame-based only).
- DiagramScene: SVG street grid, amber request dots + teal driver squares spring in, counter doubling as legend, price badge counting to `multiplier` prop; props riders, drivers, multiplier; dots placed with `random(seed)`.
- DataOverlayScene: placeholder street image slow push-in (105%→115%), dark gradient scrim, two-line self-drawing SVG chart, callout, source line (also carries sign-off; no separate end card).
- signalWipe: custom TransitionSeries presentation revealing next scene bottom-up led by 24-px signal bar.
TitleCard (TESTED) structure: `useCurrentFrame`, `useVideoConfig().fps`; `kickerIn = interpolate(frame,[0,motion.base],[0,1],{easing:motion.ease, extrapolateRight:'clamp'})`; kicker in `font.body` 700 `type.label` `color.flow` uppercase letterSpacing 4, marginTop space(30); words flex-wrap gap `0 space(3)`; each word `spring({frame: frame - 8 - i*motion.stagger, fps, config: isHot ? motion.springPop : motion.spring})`, `font.display` 700 `type.hero` lineHeight 1.05, colour signal if highlight else paper, `opacity:p`, `translateY((1-p)*60px)`. Without clamp, interpolate overshoots.
DiagramScene (70 lines) key lines: `const clamp = {extrapolateLeft:'clamp', extrapolateRight:'clamp'} as const; const pos = (seed:string) => 40 + random(seed)*(MAP-80);` Badge pops with springPop, counts to multiplier, then extra drivers glide in, a third of requests fade, badge eases down.
signalWipe (TESTED): `TransitionPresentationComponentProps<{barHeight}>`; exiting scene returned untouched; `edge = (1 - presentationProgress)*100`; incoming `clipPath: inset(${edge}% 0 0 0)`; bar `top: edge%`, height barHeight, `color.signal`, translateY(-50%), hidden at progress 1; `export const signalWipe = (props = {barHeight:24}) => ({component: SignalWipe, props})`. Built-ins: fade(), slide(), wipe().
Failure: scene differs every render → random/CSS animation → random(seed) + frame-based.

### §8.8 Stage 12 — THE SPEC FILE AND VALIDATION (pp.345–355)
Spec = the video as data; schema = what valid looks like; validator checks in < 1 s. Flow (Fig 8.4): surge.spec.json → schema.ts valid? → (no: readable errors, exit 1, no render) → Root.tsx calculateMetadata (660 − 2×15 = 630) → SurgeExplainer renderScene per scene → overlays (captions on top, whoosh at each cut) → out/surge.mp4; tokens feed every component.
Prompts (three): (1) schema.ts with zod — fields below + cross-checks (unique ids, no caption ends after video) + exported `totalFrames` subtracting overlaps; (2) surge.spec.json (21 s, 3 scenes hook/mechanism/busy night) + SurgeExplainer.tsx (TransitionSeries + signalWipe, whoosh just before each cut, captions on top) + Root.tsx (registers id SurgeExplainer, validates again before rendering) + index.ts (registerRoot); (3) scripts/validate.ts (friendly errors, exit 1; default file src/spec/surge.spec.json) + two broken fixtures named exactly `scripts/fixtures/bad.spec.json`, `scripts/fixtures/bad-timing.spec.json`; run on all three.
Commands: `npm run validate`; `npm run validate -- scripts/fixtures/bad.spec.json`; `npm run validate -- scripts/fixtures/bad-timing.spec.json`.
Expected: "✓ src/spec/surge.spec.json is valid: 3 scenes, 630 frames (21s)". bad.spec.json → 4 problems (duration < 30, onScreenText > 60, missing props.highlight, unknown type "chart"). bad-timing → "Scene ids must be unique" and "narrationTimeline.8: ends after the video (21s)". "Keep the broken fixtures forever. They are the simplest automated test a studio can have." If Claude "fixes" an error by editing schema.ts — stop it (rule 3).
**Schema (TESTED `src/spec/schema.ts`)**:
```ts
const base = { id: z.string().min(1), durationInFrames: z.number().int().min(30), narration: z.string(), onScreenText: z.string().max(60) };
const Scene = z.discriminatedUnion('type', [
  z.object({ ...base, type: z.literal('title'), props: z.object({ kicker: z.string(), highlight: z.string() }) }),
  z.object({ ...base, type: z.literal('diagram'), props: z.object({ riders: z.number().int().max(40), drivers: z.number().int().max(20), multiplier: z.number().min(1) }) }),
  z.object({ ...base, type: z.literal('dataOverlay'), props: z.object({ requests: z.array(z.number()).min(2), drivers: z.array(z.number()).min(2), callout: z.string(), source: z.string() }) }),
]);
const Line = z.object({ start: z.number().min(0), end: z.number(), text: z.string().min(1) }); // seconds
export const SpecSchema = z.object({
  meta: z.object({ title: z.string(), fps: z.literal(30), transitionFrames: z.number().int().min(0) }),
  scenes: z.array(Scene).min(1),
  narrationTimeline: z.array(Line),
}).superRefine((spec, ctx) => {
  // unique scene ids -> 'Scene ids must be unique'
  // per line: end <= start -> 'end must be after start'; end > totalFrames/fps -> `ends after the video (${seconds}s)` (path ['narrationTimeline', i])
});
export type Spec = z.infer<typeof SpecSchema>; export type SceneSpec = Spec['scenes'][number];
export function totalFrames(spec) { return sum(durationInFrames) - (scenes.length - 1) * meta.transitionFrames; }
```
Zod 4 skips superRefine cross-checks while shape errors exist (E7) — fix shape errors first.
**Length formula** (p.350): F = Σdᵢ − (n − 1)×T. Prototype 150 + 270 + 240 = 660; 660 − 2×15 = 630 frames = 21.0 s. Plan each scene as "visible time + transition". Fig 8.5: cuts at 135 and 390; whooshes at 131 and 386 (4 frames early — sound arriving with picture feels late, Ch 6).
**WATCH OUT (E13)**: the spec sets the length, not the voice — longer narration is cut off at last frame without warning (53-s espeak voice on 21-s prototype chopped). Make scene durations = narration length + transition overlaps; Ch 9 re-times spec to the voice.
Spec excerpt (TESTED lines 1–11 of 44): `{"meta":{"title":"Why do ride prices surge?","fps":30,"transitionFrames":15},"scenes":[{"id":"hook","type":"title","durationInFrames":150,"narration":"Ever seen your ride price suddenly jump? That's surge pricing. Here's why.","onScreenText":"Why did my ride just cost 2×?","props":{"kicker":"Surge pricing, explained","highlight":"2×?"}}, …` diagram props riders 18, drivers 5, multiplier 2.1; dataOverlay two ten-point series, callout "Show ends", source "Illustrative data, not from any real app"; 8 narrationTimeline lines, last ends 20.8 s. FACT FLAG: multiplier may appear only as labelled, dated historical data. Beginner re-tests produced "the price has doubled"/2.4 and "Why did your ride cost double?"/2.5× — search spec and stills for "×", "double", multiplier.
**SurgeExplainer.tsx (TESTED)**: `renderScene(s)` switch on `s.type` → `<TitleCard onScreenText={s.onScreenText} {...s.props}/>` etc. (discriminated union gives typed props). Component `React.FC<{spec: Spec}>`: `T = spec.meta.transitionFrames`; `cuts = scenes.slice(0,-1).map(s => (at += s.durationInFrames - T))` (135, 390); `<AbsoluteFill bg color.ink><TransitionSeries>{scenes.map((s,i)=> <Fragment key={s.id}>{i>0 && <TransitionSeries.Transition presentation={signalWipe()} timing={linearTiming({durationInFrames:T})}/>}<TransitionSeries.Sequence durationInFrames={s.durationInFrames}>{renderScene(s)}</TransitionSeries.Sequence></Fragment>)}</TransitionSeries>`; whoosh: `<Sequence from={Math.max(0,f-4)} durationInFrames={20}><Audio src={staticFile('sfx/whoosh.wav')} volume={0.7}/></Sequence>`; TTS plug-in point comment `<Audio src={staticFile('voice/narration.mp3')}/>` with word timings feeding Captions; `<Captions lines={spec.narrationTimeline}/>` on top. **`Audio` from `@remotion/media`, not `remotion`** (E4: core version renamed `Html5Audio`).
**Root.tsx (TESTED)**: `calculateMetadata: CalculateMetadataFunction<{spec}> = ({props}) => { const spec = SpecSchema.parse(props.spec); return { durationInFrames: totalFrames(spec), props: {spec} }; }`; `<Composition id="SurgeExplainer" component={SurgeExplainer} width={canvas.width} height={canvas.height} fps={canvas.fps} durationInFrames={1} /*placeholder*/ defaultProps={{spec: specJson as Spec}} calculateMetadata={calculateMetadata}/>`. A bad spec can't render even if validator skipped; duration never typed twice. Broken spec to still render → ZodError, exit 1.
**validate.ts (TESTED)**: `file = process.argv[2] ?? 'src/spec/surge.spec.json'`; `SpecSchema.safeParse(JSON.parse(readFileSync(file,'utf8')))`; on failure `✗ ${file} has N problem(s):` then `- ${issue.path.join('.') || '(root)'}: ${issue.message}` and `process.exit(1)`; success `✓ ${file} is valid: ${scenes.length} scenes, ${frames} frames (${frames/30}s)`.
**scene-builder skill (TESTED structure — YAML parses, NOT invoked in a session)** `.claude/skills/scene-builder/SKILL.md`:
```
---
name: scene-builder
description: Adds a new scene to a Fulcrum explainer spec or creates a new scene type. Use when the user asks to add, change or reorder scenes in a *.spec.json file, or to build a new kind of scene component.
---
# Scene builder
## Adding a scene to an existing video
1. Open the spec in src/spec/ and read src/spec/schema.ts for allowed type values and props.
2. Add the scene object with unique id, durationInFrames (30 = 1 s), narration, onScreenText (≤60).
3. Update narrationTimeline so caption lines still fit the new total length (transitions overlap by meta.transitionFrames).
4. Run npm run validate -- <spec file> and fix every reported problem.
5. Render stills at the new scene's first, middle and last frames; check against CLAUDE.md QA list.
## Creating a new scene type
1. Add a branch to the discriminatedUnion in schema.ts with typed props.
2. Create src/components/<Name>Scene.tsx; wrap text in <SafeArea>; every colour/size/duration from tokens.
3. Add a case in renderScene in src/SurgeExplainer.tsx.
4. npm run typecheck, then npm run validate, then render stills.
Never edit tokens.ts to fix one scene. Raise brand changes with the user.
```
Description "says what it does and when, in the words a user would type". Remotion publishes optional agent skills `npx skills add remotion-dev/skills` (captions, rendering) — Fulcrum's are original; check licence before redistributing.

### §8.9 Preview, render, check (pp.355–363)
- **Stage 13 Preview**: `npm run studio` in a normal terminal → "Server ready - Local: http://localhost:3000"; Ctrl+C. Stills prompt: "Render review stills of SurgeExplainer with npx remotion still into out/: one at frame 60, one in the middle of each transition, one in the middle of the diagram scene, and one 30 frames before the end. Work out the frame numbers from my spec and tell me which still shows which moment. Use --frame=N…" `npx remotion still SurgeExplainer out/f60.png --frame=60` (`--frame=` required; bare number read as filename). ~18 s per still incl. bundling. Prototype frames 60, 142, 340, 470, 600. Check: key text in safe area, brand fonts/colours, captions clear of visuals, search stills for "×"/"double". Harmless: "Can't save default props: Could not find or extract defaultProps". Browser blocked → `--browser-executable=/path/to/chrome` (TESTED v2 with Playwright Chromium path) or REMOTION_BROWSER (needs config line).
- **Stage 14 Render**: prompt "Run npm run validate, then npm run typecheck, then npm run render. Stop at the first failure and show me the exact error." 2 CPUs/7 GB: 71 s for 630 frames, 2.5 MB (~3.4 s render per s of video); re-test 61 s, 1.6 MB. Prototype rendered at concurrency 1; `--concurrency` takes thread count or %. `npm run render -- --browser-executable=<path>` works.
- **Stage 15 Check the output** — measurement QA: prompt "Measure out/surge.mp4 with ffprobe (codec, profile, size, frame rate, pixel format, audio sample rate and channels, duration, bit rate) and with ffmpeg's loudnorm summary. Explain each reading in one plain sentence, compare it with the CLAUDE.md QA list, and add the results to docs/setup-log.md."
  Commands: `ffprobe -v error -show_entries format=duration,bit_rate:stream=index,codec_type,codec_name,profile,width,height,r_frame_rate,pix_fmt,sample_rate,channels -of default=nw=1 out/surge.mp4` and `ffmpeg -i out/surge.mp4 -af loudnorm=print_format=summary -f null -`.
  Readings: H.264 High 1080×1920 30 fps, AAC LC 48 kHz stereo ~935 kb/s; duration 21.013 s (within hundredths of spec); pix_fmt **yuvj420p** (full-range variant — platform acceptance unverified until test upload); loudness −39.2 LUFS, TP −26.9 dBTP (quiet: no voice). Target with narration: **−14 LUFS integrated, true peak ≤ −1 dBTP**; AAC encode can nudge TP up (re-test voice normalised to −14 measured −0.9 dBTP) → always re-measure after normalising; if TP > −1, renormalise aiming −1.5 (two-pass in Ch 6). Pass bar: 1080×1920, 30 fps, H.264+AAC, duration within a few hundredths of spec.
  Eye review: 12 stills reviewed, 3 faults fixed that no validator catches: request counter stayed at 18 after requests faded (now counts down to 12); "Show ends" label overlapped falling line (moved left of point); photo scrim too dark (middle stop 60%→50% ink).
- **Voice** (p.360–361, ILLUSTRATIVE reconstruction; steps ran): free test voice `sudo apt-get install -y espeak-ng; espeak-ng -v en-us -s 160 -f script.txt -w voice-raw.wav; ffmpeg -i voice-raw.wav -ar 48000 -ac 1 public/voice/narration.wav`, then `<Audio src={staticFile('voice/narration.wav')}/>` at the TTS comment. 131 words = 53 s → cut off; use ~50 words or lengthen scenes. ElevenLabs UNTESTED. Full studio: voice only via `scripts/tts/` adapter, `narration/tts.json`, `words.json` word timings, `readback.json` read-back report, audio-director announces cost first.

### §8.10 Error catalogue (pp.363–365)
Two debugging rules: read the last error, not the first noise (E8); give Claude the exact error text + command ("npm run render exits 1 with 'ZodError at src/Root.tsx:14'").
- E9 EBADENGINE on npm install (Node < 22) → native installer or Node 22.
- E10 permission errors after `sudo npm install -g` → never sudo.
- E11 `curl: (22) … 403` then prompt, claude not found → network blocked downloads.claude.ai; check `claude --version`/`which claude`; npm route.
- E12 Claude prints settings.json instead of saving → approve write or paste yourself.
- E1 `npx create-video@latest --blank` stops at "Directory to create…" / "Add agent skills?" → interactive; set up by hand.
- E3 "Version mismatch… zod" banner → `npx remotion add zod` or `npm install --save-exact zod@<named>`; `npx remotion versions`.
- E4 `Audio` from remotion deprecated → `import { Audio } from '@remotion/media'`.
- E6 generated placeholder image wrong (pattern, purple wash, blank) → ffmpeg pixel-format mismatch in blend / noise threshold → final recipe in make-assets.sh: random dots as transparency mask over gradient.
- E2 first still/render fails "Downloading Chrome Headless Shell" `getaddrinfo ENOTFOUND remotion.media` → `--browser-executable=<path>` (render: `npm run render -- --browser-executable=<path>`); REMOTION_BROWSER only with config line.
- E5 "Detected differing memory amounts… CGroup" → harmless.
- E7 bad spec shows shape errors but not duplicate id → expected (zod 4).
- E8 long "Was not able to close puppeteer page ProtocolError" → scroll to "An error occurred: ZodError"; exit 1 = correctly blocked.
- E13 voice stops mid-sentence at end → spec sets length; fit durations to narration.
- Two renders of same spec differ → Math.random/CSS animations/network font failing once → random(seed), frame-based, local fonts.
- Last caption never appears → durations without subtracting transitions → formula; schema timeline rule catches.
- Off-brand video → literal colours/fonts/sizes in component → search components for `#` and `px` literals.
- Claude edits schema.ts to "fix" validation → request said "make it render" → keep rule 3; fix the spec not the validator.
- Renders that worked last month now differ → unpinned → exact versions, committed package-lock.json, `npx remotion versions`.
- Secret in chat/commit → deny rules, .gitignore, rotate key.
- Technically perfect, factually wrong → no fact check → Ch 9 checkpoints; never render a claim without approved source.
- Sessions slow/burn limits → one session all day → /clear between tasks, /context, read single files.

### §8.11 Cost (p.365): apart from Claude plan, everything free (OSS tools, OFL fonts, Remotion free ≤3 people, self-generated placeholders). Allowance used was not recorded; $13/dev/active-day enterprise average not a creator benchmark; Ch 12 measures with /usage.

### §8.12 Prototype → production: build ladder (pp.365–367, Fig 8.9) — order = practitioner rule
PROTECT: 1 Fact checkpoint + claim ids (research.json, gates.json, rule 9, QA check `facts.claims`) — where 2.1× is caught; 2 Enforcement hooks (settings.json: validate-on-edit, guard-bash, gate-check). REPEAT: 3 Per-video folders videos/<slug>/ (one spec in src/ would collide); 4 More scene families & parts (7 families; components SourceLine, PriceTag, StatBar…; sign-off currently buried in data scene); 5 Real voice + word timings (narration/words.json; audio-director); 6 Automated QA + contact sheets (scripts/qa.ts, contact-sheet.sh, qa-report.json, qa-reviewer). ACCELERATE: 7 Skills per stage (8 starter); 8 Subagents where isolation pays (researcher, script-reviewer, qa-reviewer); 9 Asset & licence records (assets/licences.json, docs/licences.md); 10 Analytics & experiment logs (Ch 10). "Add safety before speed"; encode a method only after running it by hand.
Studio rule: "Edit JSON, not components, to change a video. Validate before every still or render. Never loosen the schema to make a bad spec pass." Enforced by `npm run validate`, the calculateMetadata check, and (Ch 9) a validate-on-every-edit hook.

### §8.13 Portability (pp.367–368): Claude Code CLAUDE.md (falls back to AGENTS.md if no CLAUDE.md); Codex AGENTS.md (nearer wins), skills in `.agents/skills/<name>/SKILL.md` progressively loaded; hooks only verified for Claude Code (33 events, PreToolUse can block). Skills partly portable (frontmatter & hooks differ). `/init` can offer `/import` of Codex/Gemini config.

### §8.14 Checklist (p.369) & exercise (pp.369–370)
Checklist: claude --version/doctor ok, /status right account; Node 22+, ffmpeg, git; all remotion pkgs same exact version + matching zod, `npx remotion versions` clean; REMOTION_BROWSER line or known --browser-executable; deny .env + .gitignore; validate passes real spec and fails ≥1 fixture readably; typecheck 0 errors; still per scene in safe area/brand; render 1080×1920 30 fps H.264+AAC duration matches spec; every on-screen number sourced or "Illustrative"; setup-log records versions & errors.
Exercise "bread goes stale": copy spec to bread.spec.json, point Root defaultProps (or `--props '{"spec":…}'`); 3 scenes with existing types only; compute F before running; last caption ends ≥0.3 s before end; validate, then break a rule on purpose; stills first/middle/last of each scene; `npx remotion render SurgeExplainer out/bread.mp4` (npm run render always writes surge.mp4); ask Claude to add 4th scene via scene-builder and note whether it validated before reporting success. Quality bar: zero edits to schema.ts or components; duration within 0.1 s of calculation; unverified claim sourced or removed (record in docs/decisions.md). Typical mistakes: forgetting overlap; reusing surge diagram props; keeping unverified claim for a better hook; editing a component "just this once". Becomes `videos/why-bread-goes-stale/spec.json` in Ch 9, must pass fact checkpoint.

---------------------------------------------------------------------
## ARTEFACT REGISTER (Ch 7–8) with TESTED/UNTESTED status
| Artefact | Kind | Inputs → outputs | Status (page) |
|---|---|---|---|
| CLAUDE.md (prototype, 35 lines, rules 1–8 + QA list) | rulebook | — | TESTED as file existing; in-session effect not separately tested (p.328) |
| CLAUDE.md v1.0 studio constitution (10 rules, gates) | rulebook | — | ILLUSTRATIVE; rules 1–5,7,8 = tested wording (p.302) |
| videos/<slug>/CLAUDE.md per-video note | rulebook | — | ILLUSTRATIVE (p.293) |
| .claude/rules/scenes.md (paths scenes/**, components/**) | path rule | — | ILLUSTRATIVE (p.294) |
| .claude/settings.json allow validate/typecheck, deny .env/.env.* | permissions | — | TESTED v2 (saved by hand) (p.331) |
| validate-on-edit.sh (PostToolUse on Edit\|Write; validates data files; returns {"decision":"block","reason"}) | hook | edited file → errors to Claude | designed Ch7, built Ch9 (§9.7.4) — not tested in Ch7/8 |
| guard-bash.sh (PreToolUse Bash; blocks risky commands, exit 2) | hook | command → allow/block | Ch9 |
| gate-check.sh (PreToolUse; exit 2 unless gates 1–3 approved in videos/<slug>/gates.json) | hook | gates.json → allow/block render | Ch9; v2 test showed non-executable hook let render through (p.279) |
| produce-video (user-only router, disable-model-invocation) | skill | videos/<slug>/ → next stage / gate status | ILLUSTRATIVE (p.304) |
| research-fact-check (+references/source-types.md) | skill | brief → research.json (claims F01–F16 with quote, key, URL, date, confidence; excluded list) | ILLUSTRATIVE |
| hook-writer (+references/hook-types.md) | skill | research.json → hooks.json (H1–H3 verbal, V1–V3 visual, matrix, promise check) | ILLUSTRATIVE |
| scriptwriter (+references/ear-rules.md) | skill | research+hooks → script.json (S01–S10; 150–165 wpm computed by validate.ts) | ILLUSTRATIVE |
| visual-director (+references/scene-families.md) | skill | script.json, brand.md → storyboard.json (family, frame-0 plan, stills per segment) | ILLUSTRATIVE |
| scene-builder | skill | storyboard.json → spec.json; validate+typecheck+stills | TESTED structure (prototype version; not invoked) (p.354) |
| audio-director | skill | script.json → narration/* (narration.wav, words.json, readback.json, tts.json), re-timed spec | ILLUSTRATIVE |
| quality-reviewer (+references/qa-thresholds.md) | skill | render → qa/qa-report.json, contact sheet; ≤2 fixes/item | ILLUSTRATIVE |
| analytics-interpreter, experiment-designer, publishing-prep, cost-auditor | optional skills | — | named only |
| researcher, script-reviewer, qa-reviewer | subagents (.claude/agents/*.md) | fresh context; return short report | ILLUSTRATIVE |
| scripts/validate.ts | script | spec path → ✓/✗ + exit 0/1 | TESTED (p.353) |
| src/spec/schema.ts + totalFrames | schema | — | TESTED |
| Root.tsx calculateMetadata (re-validates, sets length) | code | — | TESTED |
| SurgeExplainer.tsx / renderScene | composition | spec → video | TESTED; studio version = generic `Explainer` receiving {spec, slug} (ILLUSTRATIVE) |
| tokens.ts, fonts.ts, SafeArea, Captions, TitleCard, DiagramScene, DataOverlayScene, signalWipe | tokens/components | — | TESTED (Remotion 4.0.539) |
| scripts/make-assets.sh (fonts copy + placeholder image/SFX via ffmpeg) | script | — | TESTED (E6 recipe) |
| scripts/fixtures/bad.spec.json, bad-timing.spec.json | tests | — | TESTED |
| scripts/new-video.ts <slug> (scaffold empty valid files + gates all false) | script | — | ILLUSTRATIVE |
| scripts/doctor.sh, sync-assets.ts (→ public/videos/<slug>/), stills.ts, render.ts (`npm run render -- <slug>`), qa.ts (can't run = FAIL), contact-sheet.sh, tts/ adapter | scripts | — | ILLUSTRATIVE (Ch9) |
| /memory, /context walkthrough; plan-mode walkthrough | habits | — | UNTESTED (pp.272, 282) |
| ffprobe/loudnorm measurement | QA | mp4 → readings | TESTED v2 |
| espeak-ng narration | voice | script.txt → narration.wav | steps ran; wording ILLUSTRATIVE |
| ElevenLabs TTS | voice | — | UNTESTED |
QA check ids mentioned: `facts.claims` (on-screen numbers cite approved claims), `layout.safeArea`, `rights.logos`; qa-report rule: a check that can't run = FAIL, never PASS/SKIP.

## 3D / VOICE / AUTOMATION summary
- 3D: nothing in Ch 7–8 (only SVG + React; no three.js).
- Voice: vendor abstraction via `scripts/tts/` + `.env` (TTS_PROVIDER, TTS_API_KEY), narration/tts.json settings; read-back report (readback.json) to verify TTS said the script; words.json word timings drive captions and re-time spec.json; new recording only if words change after CP2; cost announced before generation; CP2 blocks paid voice; CP3 blocks audio generation; loudness −14 LUFS / TP ≤ −1 dBTP.
- Automation/headless: book's own tests ran Claude Code headless with prompts pasted verbatim and tools pre-approved; `--max-budget-usd` caps API spend; `claude --agent name` starts a subagent session; "nothing runs automatically when the folder opens, nothing posts automatically"; golden rule — automate only after one great manual video; router skill derives state from files so any run is resumable after /clear or crash.
