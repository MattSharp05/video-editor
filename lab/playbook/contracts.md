# Playbook build: contracts between video-editor and Broadcast (2026-12-13)

Fixed before the parallel build so both repos build to the same shapes. Decisions: [README](README.md).
Broadcast's own docs (`docs/factory-api.md`) become the source of truth once each part merges.

## Check records (Ch 2, Ch 9)

`qa.py` writes `qa-script.json` / `qa-render.json`: `{"stage", "summary": {"pass","warn","fail"}, "checks": [...]}`.
A record: `{"id", "category", "status": "pass"|"warn"|"fail", "measured", "threshold", "note"?}` (strings; `note` ≤ 300
chars). Categories: `pacing`, `timing`, `sync`, `sound`, `script`, `facts`, `visual`.

`visual` records (animated-video `templates/remotion-film/visual_check.py`, 2026-12-13): `visual.tokenLint` (warn),
`visual.contrastText` (text ≥ 4.5:1, fail), `visual.contrastGraphics` (key graphics ≥ 3:1, fail), `visual.safeArea`
(fail), `visual.textLength` (≤ 60 characters per scene, fail), `visual.flashing` (≤ 3 flashes/s, fail). It writes
`qa-visual.json` in the same report shape (`"stage": "visual"`) and, with `--merge qa-render.json`, replaces the visual
records there and recomputes the summary, so the version's `qa` carries both. Missing inputs are `warn` records
(`qa.py` too: `inputs.qaFacts`, `inputs.cues`).

## Render checkpoint and `POST /versions` (Broadcast)

Both accept these optional fields beside the existing ones. Broadcast stores them **per version**:

```json
"qa": [ {check record}, ... ],                       // the checks of qa-render.json (≤ 80 records)
"visual_score": {                                     // the fresh visual reviewer (Ch 9)
  "scores": {"frame0": 2, "safe_area": 2, "contrast": 1, "tokens": 2, "highlight": 2, "script": 2, "facts": 2},
  "total": 13, "passed": true, "notes": ["…"]         // passed = total ≥ 12 and no 0
},
"stills": [ {"url": "storage:factory/…/s01.jpg", "t_s": 1.2, "caption": "frame 0"} ],   // review stills (≤ 40)
"contact_sheet": "storage:factory/…/sheet.jpg",
"revisions": {                                        // Ch 6 revision log, counted by the session for this version
  "voice_takes": 3, "renders": 2, "sessions": 1, "fix_passes": 1, "minutes": 54,
  "notes": [ {"stage": "render", "reason": "qa timing.lastWord fail: last word 0.1 s before the end"} ]
}
```

- **Skip rule (Ch 2):** a routine video whose render carries any `qa` record with `status: "fail"` and
  `review.passed: false` is **skipped** (slot status `skipped`, message naming the failing check ids); it is never
  redone or posted. Other `review.passed: false` keep today's single redo.
- Missing check inputs are reported by `qa.py` as `warn` records (Ch 9 decision: auto-written inputs, missing = warn).

## Script checkpoint (Broadcast)

Gains `"structure"`: an id from `video-script/references/structures.json` (Ch 5), stored like `hook_technique`
(sliced to 60 chars), shown in the recipe ("Structure") and filterable in Posts.

## Structures (Ch 5)

Source of truth: `video-editor/.claude/skills/video-script/references/structures.json` (6 ids). Broadcast mirrors it
with `node scripts/sync-structures.mjs [../video-editor]` into a generated TS module (not JSON: Playwright can't import
JSON). Planner: `allowed.structures` (`{id, name, about}`), each slot carries `structure`; rotation like hook
techniques (never the same structure twice in a row on an account; at most ~⅓ of a plan once ≥ 4 slots).

## Insights and readings (Ch 10)

- Broadcast freezes each post's stats at **24 h, 72 h, 7 d, 28 d** (`post_snapshots`: raw counts as synced, with
  `captured_at` and `age`). Rates are computed in `src/lib/domain`, never stored: watch % (avg watch ÷ length),
  skip rate (per view), sends per reach, likes per reach, follows per 1,000 views, views per viewer; a missing
  denominator is shown as "n/a".
- **Readings session:** Broadcast fires one session a day through the routines trigger, payload
  `Broadcast insights readings. Follow .claude/skills/broadcast-factory/SKILL.md (Insights readings).` with
  `BROADCAST_URL`, `BROADCAST_TOKEN` (insights-scoped) and `STEP=insights`. It calls `GET /api/insights/due`
  (snapshots without a reading: post, video recipe, script, hook technique, structure, style, the snapshot counts and
  rates, the same-age medians for the account) and posts each with
  `POST /api/insights/readings` `{"post_id", "age": "24h"|"72h"|"7d"|"28d", "observed": ["…"], "hypotheses": ["…"]}`
  (≤ 6 each, ≤ 300 chars each; no causal verbs: caused, drove, because of, made it go viral).
- **Planner:** the plan brief gains `insights`: `{"readings": [latest 20, newest first], "stats": {"by_technique",
  "by_structure", "by_style", "by_routine"}}` (median watch %, skip rate, sends per reach at 7 d, with counts). The
  planner prefers what the stats favour but still rotates; a house rule changes only on repeated evidence.

## Hashtags (Ch 10)

The factory writes 2–5 hashtags. Broadcast's ready-to-post check refuses more than 5 for Instagram.

## Numbering (to avoid the brand epic, BC-47..53)

Broadcast tickets for this build (Notion numbers them itself): BC-54 version QA + skip rule, BC-55 reports page, BC-56 Tracking costs, BC-57 hashtag cap, BC-58 structures, BC-59 Insights tab, BC-60 readings + planner insights. Migrations: `0040_*` upward.
