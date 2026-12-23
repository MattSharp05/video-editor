---
name: broadcast-factory
description: >-
  Run one step of a Broadcast Content Factory video: read the brief from Broadcast, do only that step
  (idea brief, script, style frame, stills, avatar-clip quote, render, or revise: answer Matthew's notes on a
  version with a new version) with the existing skills, post the result back, and stop. For a Broadcast
  routine, also make a whole video in one session, self-checked with its cover and caption (STEP=all),
  or plan every video of a routine (STEP=plan), or write the daily Insights readings (STEP=insights). Use when a prompt or a <routine-fire-payload> says
  "Broadcast Content Factory step" or "Broadcast routine plan" or "Broadcast insights readings", or carries BROADCAST_URL /
  BROADCAST_TOKEN / BROADCAST_VIDEO_ID / BROADCAST_ROUTINE_ID / STEP lines. Never posts or queues
  anything: the dashboard and the scheduler do.
---

# Broadcast Content Factory step

Broadcast's dashboard (MattSharp05/broadcast) starts one Claude session per step of a video. The
session is stateless: the brief and every earlier output live in Broadcast, and the files live in
`projects/<project_slug>/` on the branch `factory/<project_slug>`. The full contract is Broadcast's
`docs/factory-api.md`; this is the working summary.

## 1. Read the payload
The prompt (or the `<routine-fire-payload>` block) has these lines:

```
BROADCAST_URL=https://…          BROADCAST_TOKEN=bcf_live_…
BROADCAST_VIDEO_ID=<uuid>        STEP=idea|script|style|visuals|face_quote|render|revise|all
NOTE=…                            (only on a redo: what Matthew wants changed)
BATCH=<review batch id>           (only on STEP=revise: the notes to answer)
```

`STEP=all` is a routine's video: every step in this one session (section 8). A payload with
`BROADCAST_ROUTINE_ID` and `STEP=plan` (no video id) is a routine's planner (section 9). `STEP=insights`
(no video or routine id) is the daily Insights readings session (section 10).

Export them as environment variables. **Never print, log, commit or write the token to a file.**
It is scoped to this one video and expires in 24 hours. It is not the content API key, and you never
get a provider key (fal and others stay in Broadcast).

```bash
export BROADCAST_URL=… BROADCAST_TOKEN=… BROADCAST_VIDEO_ID=… STEP=… BATCH=…   # BATCH on revise only
api() { curl -sS -H "Authorization: Bearer $BROADCAST_TOKEN" -H 'Content-Type: application/json' "$@"; }
api "$BROADCAST_URL/api/factory/$BROADCAST_VIDEO_ID/brief" > /tmp/brief.json
```

The brief has `video` (idea, style, project_slug, account, voice, music, avatar profile and version,
face model, script), `step` (name, attempt, note), `outputs` of earlier steps, `reworks`, `face_clips`
(paid clips already made), `budget`, `versions` (every kept render, newest first: `number`, `url` signed
for 2 hours, `duration_s`, `fps`, `git_sha`, `made_by`) and, on `STEP=revise`, `batch` (the notes to
answer; section 5).

**Intent on every call.** Every `progress`, `checkpoint`, `fail` and `versions` call carries `intent`:
one line, at most 160 characters, saying what you are doing and why ("Re-timing the title to land on the
drum hit (note 1)"). Matthew reads them in the video's activity feed; longer is cut. Write it for him,
not for a log.

## 2. The project folder
- Branch `factory/<project_slug>`: `git fetch origin factory/<slug>` and check it out if it exists, else
  create it from `main`. Work in `projects/<slug>/`. Commit and push at the end of every step so the
  next session (a new container) finds the files.
- On the `idea` step create `projects/<slug>/brief.md` from the brief (facts, audience, hook, voice,
  music with its credit, avatar and version if any).
- Do **only** `STEP`. If `NOTE` is set, it is a redo: change what it asks and keep the rest.

## 3. The steps
Post progress on anything longer than a minute or two:
`api -X POST "$BROADCAST_URL/api/factory/$BROADCAST_VIDEO_ID/progress" -d '{"step":"render","progress":40,"message":"Rendering scene 2 of 5.","intent":"Rendering scene 2 of 5: the tide diagram, slowed so the label reads."}'`

| STEP | Do | Checkpoint `output` |
|---|---|---|
| `idea` | A short brief from the idea (the `video-script` skill's brief stage). | `{"title","brief","audience","hook"}` |
| `script` | `video-script`: the lines in plain words (the profile's grade-3 aim, inside the [ear rules](../video-script/references/ear-rules.md): 12 words soft, 20 hard), and the hooks: 3 verbal × 3 visual, the matrix, a promise each, and a fresh judge's pick, in `hooks.json` ([hook-types](../video-script/references/hook-types.md); avatar accounts use the creator formulas). In order ([factory notes](../../../lab/playbook/factory-notes-script.md)): `research.json` from a fresh researcher subagent, every quote checked ([research](../video-script/references/research.md)); `plan.json`: objective, misconception, 3–6 link chain, word budget, every claim SAY/SHOW/LABEL/POST CAPTION/CUT, analogy cards, and the `structure` (an id from [structures.json](../video-script/references/structures.json); the slot's on a routine) ([plan](../video-script/references/plan.md)); the lines in the structure's [order](../video-script/references/order.md), each with a spoken `text` and a `caption`, claim ids on every factual line, to the [ear rules](../video-script/references/ear-rules.md), lexicon words in `lexicon.json`. Then `pace.json` (roles, claims, idea units, loops; `"avatar": true` when `video.use_avatar`, so `avatar.faceLine` checks every line; [pacing](../video-script/references/pacing.md)), `qa.py --stage script --plan plan.json --research research.json` with no fail (at most two fix passes), and the fresh [script reviewer](../video-script/references/script-review.md) (two rounds at most; a blocker still there means a **new script**, once, as the page says; a second failed script's blocker goes in `intent`). Put the qa summary in `intent` too. With an avatar, mark the cut-in lines (`avatar-cutins` FACE lines) with `slot` (`hook`, `mid`, `cta`…). | `{"version","hook","hook_technique","structure","visual_hook","promise","lines":[{"id","text","caption"?,"role"?,"claims"?,"slot"?}]}` (`text` is the spoken form) (bump `version` on a redo; `promise` is the id of the line that pays the hook off) |
| `style` | `animated-video`: one frame of the hook beat in the chosen style pack (`styles/<style>/README.md`). JPEG, 9:16. | `{"frames":[{"url","caption"}]}` |
| `visuals` | Key stills, one per scene, ids `s1`, `s2`… (Matthew can redo one scene). | `{"stills":[{"url","scene","caption"}]}` |
| `face_quote` | Avatar videos only. `avatar-cutins`: face slots, then `gen_face.py quote` with the brief's `face_model.key`. Nothing is paid here. | `{"model","slots":[{"slot","seconds"}],"quote":{"model","seconds","baseUsd","rerollUsd","totalUsd","free"}}` |
| `render` | VO (paced per line), music, avatar clips, Remotion render, measured checks, upload (below). | `{"upload","proxy","git_sha","duration_s","fps","loudness_lufs","true_peak_db","face_share","imagery_credits":[…],"caption_options"?:[…],"qa":[…],"visual_score","stills":[…],"contact_sheet","revisions"}` (`qa`: the `checks` of `qa-render.json`; the rest: "Reports" in section 4) |
| `revise` | Answer the batch of notes with a new version (section 5). Not a checkpoint: `POST /versions`. | — |

Images and the final video go through Broadcast's storage, not git:
```bash
r=$(api -X POST "$BROADCAST_URL/api/factory/$BROADCAST_VIDEO_ID/assets" -d '{"name":"s1.jpg","content_type":"image/jpeg"}')
curl -sS -X PUT -H 'Content-Type: image/jpeg' --data-binary @stills/s1.jpg "$(jq -r .upload_url <<<"$r")"
jq -r .path <<<"$r"     # storage:factory/… → use as "url" in the checkpoint
```
Types: `image/jpeg`, `image/png`, `audio/wav`, `audio/mpeg`, `video/mp4` (the render).

Then post the checkpoint and stop:
```bash
api -X POST "$BROADCAST_URL/api/factory/$BROADCAST_VIDEO_ID/checkpoint" -d @/tmp/checkpoint.json
# {"step":"$STEP","intent":"One line: what this output is and why.","output":{…}}
#   →  {"status":"waiting"|"approved","next_step":…}
```
Approval starts the next step in a new session; never run it yourself (except on `STEP=all`,
section 8, where this session goes on with `next_step`).

## 4. The render
- **Music only** (`video.voiceover` is `false`): see section 4b; skip the voice.
- **Voice:** the brief's `voice.key` is a voice in `lab/voice-picker/library/voices.json`: render the
  lines with `lab/voice-picker/library/say.py --voice <key> --lines lines.json --out vo/`, which clones
  every line from that voice's reference clip (never design per line: it drifts). A key that isn't in
  the library: fail the step and say which voice is missing. Credit: `voice.credit`. Pass the lexicons
  (`--lexicon projects/<slug>/lexicon.json`, plus the brand's when there is one) so names and abbreviations are
  read as respelled; captions use each line's `caption`. Then pace every line
  with `fit_pace.py --lines pace.json` before assembling ([AI voiceover](../animated-video/references/ai-voiceover.md#assemble-time-check)):
  each line is paced to the tone its role picks (tones.json) and `vo/tone_pauses.json` gives the gaps to assemble
  with; a line still too fast at the floor gets shortened (keep the meaning; update `pace.json`) or regenerated.
  The brief's voice is never swapped for a Chatterbox "directed" take unless Matthew asked for one.
- **Music:** the brief's track, baked into the mix (Instagram's library can't be used through the API),
  ducked under speech. Keep its exact credit for the caption.
- **Avatar clips** (`video.use_avatar`): `avatar-cutins` with `FACE_VIA=broadcast` so every paid call
  goes through Broadcast's proxy (`/api/gen/face-jobs`), never with a local `FAL_KEY`:
  ```bash
  FACE_VIA=broadcast BROADCAST_URL=… BROADCAST_TOKEN=… BROADCAST_VIDEO_ID=… \
    python3 .claude/skills/avatar-cutins/scripts/gen_face.py run --avatar ../avatar/avatar.json \
      --model "$MODEL" --budget "$(jq .budget.remaining_usd /tmp/brief.json)"
  ```
  Write `avatar/avatar.json` from `video.avatar.profile` (its refs are URLs: download them to
  `avatar/refs/`). Keep the master ref under ~2 MB (a JPEG) so the request stays under Broadcast's 4 MB
  body limit.
- **Kept clips:** `face_clips` lists paid clips that already exist. On any rework that isn't an avatar
  slot (voice, music, script lines, a scene, the caption), **keep each avatar slot's audio exactly as it
  was** and reuse the kept clip (download `output_url`). The proxy returns the kept clip for a slot
  whatever key you send (`"reused":"slot_kept"`), so nothing is generated or charged again. Only a slot
  Matthew asked to redo (a `reworks` entry with `target: avatar_slot`) gets a new clip.
- **Budget:** a `402 {"error":"budget","remaining_usd"}` means nothing started. Stop and fail the step
  with the amount; don't try a cheaper model on your own.
- **Disclosure:** avatar videos are AI and say so (the `avatar-cutins` disclosure rules). The avatar
  never claims to be human, to have used a product, or to be a real person.
- **Upload:** render the MP4 (9:16, 1080×1920, ≤ 50 MB), then make the 720p proxy, measure loudness,
  commit and push the film, and upload both files (see "Deliver a version" below). Post the `render`
  checkpoint with `upload` and `proxy` = the returned paths, `git_sha`, `duration_s`, `fps`,
  `loudness_lufs`, `true_peak_db`, `face_share` (avatar seconds ÷ duration, or null), `imagery_credits`
  (NASA, Wikimedia CC BY-SA…) and, optionally, 2–3 `caption_options` that end with every credit line.
  Broadcast keeps every render as a numbered version (v1, v2…) with its recipe; `git_sha` is required
  (422 `missing_git_sha` without it).
- **The film is data** ([film notes](../../../lab/playbook/factory-notes-film.md); animated-video
  `references/remotion-pipeline.md`, `references/families.md`). Save the brief's `video.brand` kit as
  `film/src/brand.json` unchanged (brand over style: its colours, fonts and never-list win over the pack), write
  `film/src/spec.json` from the script (one family per beat; numbers as `{text, value, claim, word}` with claim ids;
  a beat no family fits gets a picture, never a new layout), and `npm ci && npm run build && npm run versions` must
  print ✓ (fix the spec, never the schema). Transitions are the one brand wipe; the camera only pushes or pans
  1.05→1.10. Then `node scripts/stills.mts --masks` (review stills + `sheet.jpg`), render, and after `qa.py` run
  `python3 visual_check.py --video ../renders/final.mp4 --merge ../qa-render.json`; a fresh agent scores the stills
  into `film/visual-score.json`.
- **Measured checks:** `film/qa-facts.json` and `sound/cues.json` are written by the build; run `qa.py --stage render` on the final render
  ([review: measured checks](../animated-video/references/review.md#measured-checks-qapy)). Fix every `fail`
  and render again (a partial re-render where it allows). Send the records as `qa` (the `checks` array of
  `qa-render.json`) with the render checkpoint and with every `/versions` post; Broadcast shows them on the version.
- **Reports** (Matthew, 2026-12-13: the reports open from the video on the Factory and Posts pages). With the render
  checkpoint and every `/versions` post, also send:
  - `visual_score`: the fresh visual reviewer's scores ([review](../animated-video/references/review.md)): seven
    criteria `frame0`, `safe_area`, `contrast`, `tokens`, `highlight`, `script`, `facts`, each 0–2, `total`,
    `passed` (total ≥ 12 and no 0) and `notes`. A failed score is fixed like a `qa` fail, within the same two passes.
  - `stills`: the review stills (frame 0, each scene's key frame, anything a note mentions; at most 40), each
    uploaded through `/assets` as `image/jpeg`: `{"url","t_s","caption"}`. `contact_sheet`: the uploaded sheet.
  - `revisions`: what this version took, counted as you go: `voice_takes`, `renders`, `sessions` (1 unless the
    brief shows an earlier attempt), `fix_passes`, `minutes` (wall clock of this session) and `notes`
    (`[{"stage","reason"}]`: one line per redo, naming the check or note that sent you back). Keep it honest:
    Tracking sums it into revision share and cost per published video.
  ```bash
  up_jpg() { local r; r=$(api -X POST "$BROADCAST_URL/api/factory/$BROADCAST_VIDEO_ID/assets" -d '{"name":"'"$(basename "$1")"'","content_type":"image/jpeg"}')
    curl -sS -X PUT -H 'Content-Type: image/jpeg' --data-binary @"$1" "$(jq -r .upload_url <<<"$r")" > /dev/null; jq -r .path <<<"$r"; }
  ```
- **A carousel instead of a video** (`video.format` is `"carousel"`): see section 4a.
- **Never queue or post it.** No `/api/content`, no upload script: Matthew schedules it on the page.

### Deliver a version (render and revise)
```bash
cd projects/$SLUG
OUT=renders/final.mp4                                  # 1080×1920 H.264, ≤ 50 MB
ffmpeg -y -i "$OUT" -vf scale=720:-2 -c:v libx264 -b:v 1.5M -maxrate 2M -bufsize 3M \
  -c:a aac -b:a 128k -movflags +faststart renders/proxy.mp4          # must be ≤ 15 MB
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")
FPS=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$OUT" | awk -F/ '{print $1/$2}')
ffmpeg -nostats -i "$OUT" -filter_complex ebur128=peak=true -f null - 2> /tmp/ebur.txt
LUFS=$(grep -A20 Summary /tmp/ebur.txt | awk '/I:/ {print $2; exit}')
PEAK=$(grep -A20 Summary /tmp/ebur.txt | awk '/Peak:/ {print $2; exit}')
git add -A . ':!renders' && git commit -m "factory($SLUG): $STEP" && git push origin "factory/$SLUG"
SHA=$(git rev-parse HEAD)                              # after the commit: the film this file came from
up() {  # up <file> → storage:… path
  local r; r=$(api -X POST "$BROADCAST_URL/api/factory/$BROADCAST_VIDEO_ID/assets" -d '{"name":"'"$(basename "$1")"'","content_type":"video/mp4"}')
  curl -sS -X PUT -H 'Content-Type: video/mp4' --data-binary @"$1" "$(jq -r .upload_url <<<"$r")" > /dev/null
  jq -r .path <<<"$r"
}
UPLOAD=$(up "$OUT"); PROXY=$(up renders/proxy.mp4)
```
Broadcast aims for −16…−12 LUFS integrated and a true peak ≤ −1 dBTP (its ready-to-post checks); fix
the mix before uploading if the numbers are outside that.

## 4a. An image carousel (`video.format` = `"carousel"`)
A post people swipe through: 2 to 20 pictures, no video. The steps are the same with these differences:
- **Script:** one line per slide, 5 to 8 slides unless the brief says otherwise. Slide 1 is the hook and has to
  work alone in the feed; one idea per slide; the last one pays the hook off. Few words, large enough to read on a
  phone. No voice, music, pacing, avatar or face slots, and no cover: slide 1 is the cover.
- **Pictures:** the brief's style at `video.carousel.width` × `height` (1080 × 1350). Render them as stills of the
  same film project (`npx remotion still`), JPEG, all the same size, each under `max_bytes`. Look at every one at
  full size: text cut off, contrast, spelling, facts, order. The visual reviewer still scores them; `qa.py`'s
  video checks (pacing, sync, sound) don't apply.
- **Render checkpoint** (and `/versions` on a revise): commit and push, upload each picture with `up_jpg`, and send
  `slides` in posting order in place of `upload`, `proxy`, `duration_s`, `fps` and the loudness fields:
  ```json
  {"step":"render","output":{"slides":[{"url":"storage:…","alt":"What the picture shows, for people who can't see it"}],
   "git_sha":"…","imagery_credits":[],"visual_score":{},"revisions":{},"caption":"…","hashtags":["…"],"review":{"passed":true,"notes":[]}}}
  ```
  `422` names the slide that breaks a rule. `caption`, `hashtags` and `review` are for a routine's `STEP=all`.

## 4b. Music only (`video.voiceover` is `false`, `video.format` is `"video"`)
A video with music and no one speaking (broadcast ADR 0015); `video.voice` is null. Most people read it, so the
on-screen text is the script. The steps are the same with these differences:
- **Script:** each line is one card the viewer reads, 8 words or fewer, 4 to 7 cards; one idea per card. The hook
  card is up at frame 0. `text` and `caption` are the same words. The ear rules, tones and lexicon don't apply.
- **Timing:** hold each card for at least 1 s plus 0.3 s a word, and never under 1.5 s; put changes on the music's
  beat (`video.music.bpm`). Aim for 8 to 20 s in all.
- **Render:** skip `say.py`, `fit_pace.py` and the burned-in captions (the cards are the text). The music plays at full
  level, not ducked: -14 LUFS, under -1.5 dBTP, measured on the MP4. Fade it out at the end.
- **Checks:** checks that need a voice (pace, tone, voice sync) are reported as not applicable, never as passed.
  Everything about the picture, text, safe area, music and loudness still applies.
- **Caption:** the music credit, and no voice credit.
- An avatar can't be used: Broadcast refuses it.

## 5. Revise (STEP=revise, BATCH=…)
Matthew watched a version, pinned notes to it and sent them as one batch. Answer **every** note with a
new version. Only one batch per video is open at a time.

1. Read the batch: `jq .batch /tmp/brief.json`. It has `id` (= `$BATCH`), `version_number` (the version
   the notes are on) and `notes`: `{id, number, kind, t_s, frame, box, text, crop_url}`. `kind` is
   `moment` (a time), `region` (a time and a box `{x,y,w,h}`, 0–1 from the top left) or `general`
   (no time). `crop_url` is what Matthew saw in his browser.
2. Check out `factory/<slug>` and confirm `git log` contains that version's `git_sha` (from
   `versions`); build from it, not from older work.
3. Look at each timed note on the exact frame, from the version it is on:
   ```bash
   URL=$(jq -r --argjson v "$(jq .batch.version_number /tmp/brief.json)" '.versions[] | select(.number==$v) | .url' /tmp/brief.json)
   jq -c '.batch.notes[] | select(.t_s != null)' /tmp/brief.json | while read -r n; do
     N=$(jq .number <<<"$n"); T=$(jq .t_s <<<"$n")
     ffmpeg -loglevel error -y -ss "$T" -i "$URL" -frames:v 1 "/tmp/note-$N.png"
     # region: crop the box (w,h,x,y as fractions of the frame)
     jq -e .box <<<"$n" > /dev/null && ffmpeg -loglevel error -y -i "/tmp/note-$N.png" \
       -vf "crop=iw*$(jq .box.w <<<"$n"):ih*$(jq .box.h <<<"$n"):iw*$(jq .box.x <<<"$n"):ih*$(jq .box.y <<<"$n")" "/tmp/note-$N-box.png"
   done
   ```
   Read the images (and `crop_url`) before changing anything.
4. Change **only** what the notes ask; keep everything else as it was (same voice audio, same kept avatar
   clips, same music; see "Kept clips"). In an animated film use the `animated-video` handoff and
   partial re-render pages to touch only the scenes involved.
5. Render, then follow "Deliver a version" (proxy, loudness, commit + push, uploads).
6. Post the new version with one answer per note:
   ```bash
   jq -n --arg batch "$BATCH" --arg up "$UPLOAD" --arg px "$PROXY" --arg sha "$SHA" \
     --argjson dur "$DUR" --argjson fps "$FPS" --argjson lufs "$LUFS" --argjson peak "$PEAK" \
     --arg intent "Moved the title in 6 frames and enlarged the label; music left as is." \
     --slurpfile answers /tmp/answers.json \
     --slurpfile qa qa-render.json --slurpfile rep /tmp/reports.json \
     '{batch_id:$batch, upload:$up, proxy:$px, git_sha:$sha, duration_s:$dur, fps:$fps,
       loudness_lufs:$lufs, true_peak_db:$peak, intent:$intent, answers:$answers[0], qa:$qa[0].checks}
      + $rep[0]' > /tmp/version.json     # /tmp/reports.json: {visual_score, stills, contact_sheet, revisions}
   api -X POST "$BROADCAST_URL/api/factory/$BROADCAST_VIDEO_ID/versions" -d @/tmp/version.json
   # → 201 {"version":"<id>","number":3}
   ```
   `/tmp/answers.json` is one entry per note:
   `[{"note_id":"…","verdict":"answered","reply":"The title now lands on the drum hit (frame 90)."},
     {"note_id":"…","verdict":"not_changed","reply":"Left the music: it already sits 11 dB under the voice, within the house range of 10–12 dB."}]`
   - `answered`: you changed it; the reply says what and where (frame or scene).
   - `not_changed`: you can't or shouldn't (it would break a rule, a credit, the disclosure, or contradict
     another note); the reply gives the reason. Never skip a note.
   - `422 answers_incomplete`: a note is missing, doubled or unknown; nothing was saved. Fix the list and
     post again (re-upload is not needed: the same paths work).
   - `403 wrong_batch` / `409 batch_closed`: the batch belongs to another video or is already answered.
     Stop and say so with `/fail`.
7. Stop. Matthew reads the replies on the Versions tab and resolves or reopens each note.

Still never queue or post anything: the new version waits on the page like any render.

## 6. Import an existing project (no STEP)
For a project made before the factory, Matthew asks a session to bring it into Broadcast's studio as
a video with v1, so it can be reviewed and posted there. No payload lines: the prompt names the
projects and gives `BROADCAST_URL` and the **content API key** as `BROADCAST_API_KEY` (from Matthew's
environment; never print or commit it). Free only: render with what the project already has; no paid
generation. A project that doesn't render is reported and skipped.

For each `projects/<slug>/`:
1. Render the film as it is on `main` (or use an existing `renders/` file of the latest version if
   it's 1080×1920 and matches `brief.md`). Then make the proxy and measure loudness as in "Deliver a
   version" (section 4), without committing anything new: `SHA=$(git rev-parse HEAD)`.
2. Create the video (title and a one-paragraph summary from `brief.md`; `style` only if the brief
   names one of Broadcast's style packs):
   ```bash
   r=$(curl -sS -X POST "$BROADCAST_URL/api/factory/import" \
     -H "Authorization: Bearer $BROADCAST_API_KEY" -H 'Content-Type: application/json' \
     -d "$(jq -n --arg slug "$SLUG" --arg title "$TITLE" --arg idea "$SUMMARY" \
           '{project_slug:$slug, title:$title, idea:$idea}')")
   export BROADCAST_VIDEO_ID=$(jq -r .video_id <<<"$r") BROADCAST_TOKEN=$(jq -r .token <<<"$r")
   ```
   `409 already_imported` means it is in the studio already: skip it.
3. Upload the render and the proxy (`up` from "Deliver a version"), then post v1 with **no**
   `batch_id`:
   ```bash
   api -X POST "$BROADCAST_URL/api/factory/$BROADCAST_VIDEO_ID/versions" -d "$(jq -n \
     --arg up "$UPLOAD" --arg px "$PROXY" --arg sha "$SHA" --argjson fps "$FPS" \
     --argjson lufs "$LUFS" --argjson peak "$PEAK" \
     '{upload:$up, proxy:$px, git_sha:$sha, fps:$fps, loudness_lufs:$lufs, true_peak_db:$peak,
       intent:"Imported the current film as v1."}')"
   # → 201 {"version":"…","number":1}
   ```
4. Report per project: imported (video id) or skipped with the reason. The videos have no account
   yet; Matthew picks one and schedules them in the studio. Never queue or post.

## 7. When stuck
```bash
api -X POST "$BROADCAST_URL/api/factory/$BROADCAST_VIDEO_ID/fail" \
  -d '{"step":"render","message":"What went wrong and what would fix it.","intent":"Stopped: Remotion could not load the paper texture."}'
```
Then stop. The page shows the message with a Redo button.

On `STEP=revise` don't call `/fail` or `/progress`: they only take the pipeline steps, and failing
`render` would mark the finished video failed. Stop instead, and say in your final message which notes
are blocked and why; the batch stays open on the page. Don't post a partial version that skips notes.

## 8. A routine's video (STEP=all)
A Broadcast **routine** (broadcast ADR 0009) makes many videos over a time frame with no one
approving steps. Each video gets **one session for the whole video**: the payload says `STEP=all`.
Nobody watches, so you also check the result and prepare it for posting.

1. Read the brief as usual. `routine` is set: `name`, `rules` (Matthew's words: tone, topics,
   experiments), `references` (`[{url, note}]`: what to take from each), `slot.brief` (the planner's
   title, idea, genre, hook, style, voice, music, notes) and `slot.post_at`. `video.genre` and
   `video.tags` are set; `video.style`, `voice` and `music` are already the slot's.
   `hero_assets` is false: **don't** propose hero 3D assets (no one can approve them).
2. Run the steps in order, `idea → script → style → visuals → (face_quote) → render`, exactly as in
   section 3, posting each step's checkpoint. The slot's hook and `hook_technique` are H1 of the three verbal
   hooks; the other two use other techniques, and the fresh judge picks. Keep the slot's hook when it survives the
   facts and the judge; otherwise say why in the checkpoint's `intent`. Follow `rules`.
   - The checkpoint answers `{"status":"approved","next_step":"script"}`: go straight on with
     `next_step` in this same session. No new session comes.
   - `{"status":"waiting"}` (for example an avatar quote over the caps): stop. The routine page shows
     what it waits for. Don't call `/fail` for that.
   - Keep `STEP` in your progress and checkpoint calls set to the step you're on, not `all`.
   - Commit and push `factory/<slug>` after each step, as usual, so a retry in a new session can
     continue.
   - **One subagent per stage** (Matthew, 2026-12-13). Run each of `script`, `style`/`visuals` and `render` in a
     fresh subagent: brief it with the step, the project folder, the brief's fields it needs and the skill pages
     that step lists (it reads them first), and have it return the checkpoint `output` and the files it wrote. You
     post the checkpoint, keep the token (never put it in a subagent's prompt or files) and keep the `revisions`
     counts. The judges (hook judge, script reviewer, visual reviewer) stay separate fresh subagents that see only
     the output, never the maker's reasoning.
3. **Check your own render** before the render checkpoint, as Matthew would. Make a contact sheet
   (one frame every 2 s), read it, and watch for text cut off or overlapping, scenes out of order, a
   frame that breaks the style pack, black or frozen frames, silence, a voice that drifts, a missing
   credit, and length (3–90 s; the planner's genre usually wants 20–45 s). Score the first frame against the
   [frame-0 rules](../video-script/references/hook-types.md#the-frame-0-rules) (subject on screen and already
   moving, one point of change, one card read in under a second, words and picture on the same thing); a frame 0
   that fails is fixed before the render checkpoint. Read and run
   `animated-video/references/review.md` (measured checks, motion, judges, fact-check, mute test) on the render. Fix
   what you can, with a partial re-render where it allows, and render again. Then report honestly:
   `review: {"passed": true|false, "notes": ["what is still wrong, with the time"]}`. `false` makes
   Broadcast redo the render once with your notes as `NOTE`; a second `false` fails the slot.
   **Measured checks get at most two fix passes** (Matthew, 2026-12-13): run `qa.py --stage render`, fix the fails,
   render, run it again; fix once more if needed. If a `fail` is still there after the second pass, stop fixing:
   post the render checkpoint with `qa` (the fails in it) and `review.passed: false`. Broadcast then skips the slot
   and the routine goes on with its next video; it never posts a video with a failed measured check, and doesn't
   redo it.
4. **Cover:** pick the frame that reads best as a still (the hook's key visual, big text, no motion
   blur), export it as a 1080×1920 JPEG, and upload it through `/assets` (`image/jpeg`):
   ```bash
   ffmpeg -loglevel error -y -ss "$COVER_T" -i "$OUT" -frames:v 1 -q:v 2 renders/cover.jpg
   r=$(api -X POST "$BROADCAST_URL/api/factory/$BROADCAST_VIDEO_ID/assets" -d '{"name":"cover.jpg","content_type":"image/jpeg"}')
   curl -sS -X PUT -H 'Content-Type: image/jpeg' --data-binary @renders/cover.jpg "$(jq -r .upload_url <<<"$r")"
   COVER=$(jq -r .path <<<"$r")
   ```
   Required: without a cover the video can't be posted.
5. **Caption and hashtags:** write the caption for the account (the hook's promise in the first
   line, one line of value, the plan's POST CAPTION facts and the caveats the video couldn't say, the company
   named for any company-authored claim it used, a short call to action, then every credit line: music `credit`, voice
   `credit`, imagery, and the AI disclosure for avatar videos), at most 2200 characters with the
   hashtags; **2–5** relevant hashtags (Broadcast refuses more than 5 for Instagram), without `#` duplicates of
   words in the caption.
6. Post the render checkpoint with the usual fields plus:
   ```json
   "review": {"passed": true, "notes": []},
   "cover": "storage:factory/…/cover.jpg", "cover_t_s": 2.4,
   "caption": "…", "hashtags": ["brainteaser", "puzzle"],
   "qa": […], "visual_score": {…}, "stills": […], "contact_sheet": "storage:…", "revisions": {…}
   ```
   Then stop. Broadcast saves the pack, runs the ready-to-post checks (9:16, ≤ 50 MB, 3–90 s,
   −16…−12 LUFS, true peak ≤ −1 dBTP, credits in the caption, cover chosen) and, depending on the
   routine, schedules the video at its slot or leaves it for Matthew's approval. **You never queue or
   post it.**
7. Stuck on a step: `/fail` with that step, as in section 7. The routine retries the failed step once
   in a new session (that one gets `STEP=<the step>` and a `NOTE`, and runs that step only; later steps
   are then fired one by one). Whenever the brief has `routine` set, a `render` (first or redo) still
   sends `review`, `cover`, `cover_t_s`, `caption` and `hashtags`.

## 9. Plan a routine (STEP=plan)
The routine's planner. The payload is different:

```
Broadcast routine plan. Follow .claude/skills/broadcast-factory/SKILL.md (Routines: plan).
BROADCAST_URL=…   BROADCAST_TOKEN=bcf_live_…   (scoped to this routine)
BROADCAST_ROUTINE_ID=<uuid>   STEP=plan
```

```bash
export BROADCAST_URL=… BROADCAST_TOKEN=… BROADCAST_ROUTINE_ID=…
api "$BROADCAST_URL/api/routines/$BROADCAST_ROUTINE_ID/brief" > /tmp/plan-brief.json
```

The brief has `routine` (name, time frame, timezone, cadence, approval, tags, `references`, `rules`,
`use_avatar`, `genre_mix` and `genre_targets`: how many videos of each genre), `accounts` (handle,
description, tags), `slots` (`id`, `position`, `account`, `post_at`, and the slot's own rule: `post_of_day`,
`format`, `styles`, `genre`, `note`), `allowed` (the styles, voices
and music you may use, with what each suits, plus `hook_techniques` and `structures`), `past_videos` (every idea
already used: made in Broadcast or planned by another routine, with `views_24h` when known) and `insights`
(`readings`: the latest dated observations and hypotheses; `stats`: median watch %, skip rate and sends per reach at
7 d by technique, structure, style and routine, with counts).

1. **Know what's been done.** Read `past_videos` and also every `projects/*/brief.md` in this repo
   (some films were never imported into Broadcast). Never plan an idea that repeats one of them or
   another slot of this plan: a new angle on the same topic is a repeat too. Broadcast checks titles
   and ideas for repeats and refuses the whole plan if one slips through.
2. **Learn from what worked.** Past videos with high `views_24h`: what genre, hook shape, length,
   style and voice did they have? Lean on those patterns without copying the ideas. Watch the
   `references` (download with `yt-dlp` where it works; otherwise read the page) and take what each
   note says to take. Read `insights`: lean towards the techniques, structures and styles the stats favour where
   the count is at least 3, keep rotating, and treat a hypothesis as a hypothesis (a house rule changes only on
   repeated evidence, and that's Matthew's call: suggest it in `notes`, don't apply it).
3. **Write one brief per slot**, in posting order:
   - `genre` from `genre_mix`, meeting `genre_targets`, spread out so the same genre doesn't post twice
     in a row on one account.
   - `title` (short, the video's promise), `idea` (what the video shows and explains, 2–4 sentences,
     facts checked), `hook` (the first spoken line, at most 12 words: Broadcast refuses longer) and `hook_technique`: an id from
     `allowed.hook_techniques` (the explainer set in `video-script/references/hook-types.json`; the creator
     formulas when the routine uses an avatar). Write the hook in that technique and from checked facts only
     ([hook-types](../video-script/references/hook-types.md#facts-first)).
   - Rotate techniques like genres: never the same `hook_technique` twice in a row on one account, and no technique
     on more than about a third of the plan.
   - `structure`: an id from `allowed.structures` ([structures](../video-script/references/structures.json)) that
     fits the idea's facts (a wrong belief → misconception-correction-demo, a surprising number →
     unexpected-fact-cause-implication…). Rotate like techniques: never twice in a row on one account, none on more
     than about a third of a plan of 4 or more. Choose each from the facts the idea has (a wrong belief → refutation,
     an everyday experience → everyday-explained or gap-question, a dated number → dated-number…).
   - `style`, `voice_key`, `music_key` from `allowed` only, matched to the idea (`suits`, mood, bpm).
   - **A slot's own rule comes first.** Matthew can say what each post of the day is ("the second is 2D"): use one of
     the slot's `styles`, its `genre` when it has one, and its `note`. A `format` of `carousel` is a set of pictures
     (section 4a): plan an idea that works as slides, say what each slide shows in `idea`, and leave `voice_key` and
     `music_key` empty. Broadcast refuses a plan that breaks a slot's rule.
   - Follow `rules`. When they ask for an experiment (rotate voices, compare hook styles, A/B a
     length), assign it evenly and on comparable slots, and say in `notes` which arm a slot is
     ("Voice test: r3-f03", "Hook style: question"). That is how the Posts tab compares them later.
   - Fit the account (`accounts[].description`): its audience, its topics.
4. Post the whole plan:
   ```bash
   api -X POST "$BROADCAST_URL/api/routines/$BROADCAST_ROUTINE_ID/plan" -d @/tmp/plan.json
   # {"slots":[{"slot_id","title","idea","genre","hook","hook_technique","structure","style","voice_key","music_key","notes"}, …]}
   # → 200 {"status":"planned","slots":20}
   # → 422 {"error":"plan_issues","issues":[{"slot_id","message"}]}: nothing saved
   ```
   On 422, fix every issue listed (a repeat → a genuinely different idea; a key that isn't allowed → one
   from `allowed`; a missing slot → add it) and post the **whole** plan again.
5. Stop. Matthew reviews the plan on the routine's page and approves it; the videos are made later,
   each in its own `STEP=all` session. Don't create projects or branches for them now.

Stuck (no allowed voice fits, the references can't be read and the rules depend on them…):
```bash
api -X POST "$BROADCAST_URL/api/routines/$BROADCAST_ROUTINE_ID/fail" -d '{"message":"What is wrong and what would fix it."}'
```
The routine goes back to draft with your message.

## 10. Insights readings (STEP=insights)
Broadcast freezes each post's stats at 24 h, 72 h, 7 d and 28 d (the Insights tab) and fires one session a day to
read the new snapshots. The payload:

```
Broadcast insights readings. Follow .claude/skills/broadcast-factory/SKILL.md (Insights readings).
BROADCAST_URL=…   BROADCAST_TOKEN=bcf_live_…   (scoped to insights)
STEP=insights
```

```bash
export BROADCAST_URL=… BROADCAST_TOKEN=…
api "$BROADCAST_URL/api/insights/due" > /tmp/due.json
```

Each due item has the post, its video's recipe (genre, hook, `hook_technique`, `structure`, style, voice, music,
length), the script lines, the snapshot (`age`, raw counts and rates: watch %, skip rate, sends per reach, likes per
reach, follows per 1,000 views, views per viewer; `null` where the platform gave no denominator) and the same-age
medians for the account.

For each item write a reading and post it:
```bash
api -X POST "$BROADCAST_URL/api/insights/readings" -d '{"post_id":"…","age":"7d","observed":["Watch 61% vs the account median 48% at 7 d."],"hypotheses":["The misconception-correction structure may hold viewers past the turn at 6 s; test it on two more posts."]}'
```
- `observed`: what the numbers show against the account's same-age medians, with the numbers. At most 6, ≤ 300
  characters each.
- `hypotheses`: what might explain it and how a later video could test it. At most 6. No causal verbs ("caused",
  "drove", "because of", "made it go viral"): one post proves nothing, and Broadcast refuses them.
- Too few views to say anything (under ~200): one observation saying so, no hypotheses.
- Don't change any profile, skill or rule from a reading. The planner reads them (section 9); Matthew decides house
  rules.

Then stop; there is nothing to commit. If the endpoints or the token fail, end with the error in your final message.
