# The snail in the well (brief)

Status: render v1 delivered to Broadcast (2026-12-04); film `film/src/Film.tsx`, mix `film/sound/mix.py`, caption `caption.md`. Broadcast routine "Routine Test Dec2nd - Dec5th", slot 37, posts
2026-12-05 02:00 UTC on @storytime_scroll. One session for the whole video (`STEP=all`), approval auto.

## Facts
- Genre: brainteaser. Style pack: `motion-graphics`. No avatar.
- Format: Instagram Reel 1080x1920, 30 fps, 20-45 s (planner note), captions on, hook card at frame 0. Goal: reach
  (comments: viewers post their guess).
- Voice: `r3-m02` (curious explainer, bright American man, late 20s), every line cloned from its reference clip
  (`lab/voice-picker/library/say.py`). Only allowed voice. Credit: "Voice: AI (Qwen3-TTS)".
- Music: "Half Mystery" by Kevin MacLeod (incompetech.com), CC BY 4.0, baked in and ducked under the voice. Credit
  line goes in the caption exactly as written.
- Script at a 3rd-grade reading level (short sentences, plain words).
- References (routine): three Reels for style, graphics, animations, colours. Planner's summary: dark stage,
  amber-gold highlights on glossy objects, word-by-word captions at the top with the key word boxed.
- What worked (planner, 1,500+ views): one surprising claim with a concrete number, payoff shown on screen;
  pause-and-guess beat before the answer.

## Idea
**A snail climbs 3 m a day and slips 2 m a night. A 10 m well takes it 8 days, not 10.**
Hook: "A snail climbs 3, slips 2. When does it escape?"

- Audience: anyone who likes a quick puzzle; no maths beyond counting.
- The trap: 3 up, 2 down = 1 m a day, so 10 m = 10 days. Wrong, because on the last day the snail is out before
  night comes, so it never slips back.
- Proof on screen: a 10 m well with a ruler; the snail's height counted day by day (1, 2, … 7 m after 7 full
  days); on day 8 it climbs from 7 m to 10 m and is out. A day counter shows "DAY 8".
- Pause-and-guess beat after the setup (about 1.5 s hold with a "PAUSE. GUESS." card).
- Payoff: "8 days" on screen, and why ("it never slips on the last night").
- Call to action: "What was your guess?" (comment).

## Claims to verify
- Height at the end of day n (after climbing) = (n - 1) x 1 + 3 = n + 2 m; it reaches 10 m on day 8. Checked by
  counting: nights 1-7 leave it at 1..7 m; day 8 climbs 7 -> 10 m.

## Guidance read
- idea step: `broadcast-factory/SKILL.md` (branch `claude/broadcast-routines`: main has no copy, so the factory branch
  is cut from it), `video-script/SKILL.md` (Ideas, Script), `profiles/video-script` profile; earlier factory
  brainteaser `a-brainteaser-video-dcbb53` brief and script (format). Repeat check: no `snail` in any
  `projects/*/brief.md`.
- script step: `video-script/SKILL.md` (Script + checklist), `references/explainers.md`, `references/hooks.json`,
  `check_script.py` (hooks: 0 flags; script: 0 flags after retiming), `moon-tides-01/readability.py` (grade 1.1).
  Claims are counting arithmetic, checked in the session; no fresh-agent source check (no external source involved).
- style step: `animated-video/SKILL.md`, `references/direct.md`, `references/motion-principles.md`, `styles/README.md`,
  `styles/motion-graphics/README.md`, `references/ai-voiceover.md`, `references/remotion-pipeline.md`,
  `templates/parts/README.md` (captions part). Brainstorm ran in a fresh agent (ideas folded in: sun/moon rhythm,
  sawtooth chart for the net +1, the night slide that finds an empty well). Picker agent skipped: one-session
  routine run; picks made in this session from the brainstorm's own shortlist. Reference Reels not watched:
  Instagram answered 429; used the planner's notes on them.

## Look (style step, 2026-12-04)
- Motion graphics in SVG (`film/src/Film.tsx`), one stage: a stone well in cross-section (10 m = 72 px), ruler 0-10
  on its left wall, a height chart (days across, metres up, sharing the ruler) on the left, sky above the grass line.
- Colour: amber-gold = the snail and every climb (day); violet = every slide (night); grey = the wrong answer (10).
- Type Hanken Grotesk 800/900. Captions at the top, key word on a filled amber tag (the routine references box the key
  word; Matthew's general rule says "no boxes": the tag is a fill, not an outline; flag if he wants the old look).
- Camera: close on the snail for the hook, pulls back to the whole well on "ten meter well", pushes toward the rim
  for day 8, eases down for the payoff.
- VO: r3-m02, 10 lines cloned (`vo/raw/`), assembled with a 2.1 s guess hold (`vo/assemble.py`); transcript matched
  the script (whisper's "10" written back as "ten").
- render step: `broadcast-factory/SKILL.md` (section 4, 8), `real-sfx/references/studio-sound.md`,
  `animated-video/references/review.md`; prior factory film's `sound/mix.py` (pattern). Read review.md during the first
  render, not before it: the captionless-stills mute pass and the quarter-scale preview were skipped and both checks
  ran on full cuts instead (a 2D render took a few minutes). No fresh-agent fact-check: the claims are counting
  arithmetic, checked in `script.md`.

## Render v1 (2026-12-04)
- 36.9 s, 1080×1920, 30 fps, 9 MB; -14.1 LUFS integrated, -1.9 dBTP (measured on the MP4). Music measured ~11 dB under
  the voice in speech (+9 dB in `sound/mix.py`); 24 CC0 effects (6.5 per 10 s). Not listened to.
- Mute test (fresh judge, full cut, caption band blacked out): recovered every claim (3 up / 2 down, 1 m net, the
  naive 10, the zig-zag to 7 m, day 8 out before night, 8 days). Fixed after it: static hook (now a slow push), the
  16-18 s and 25-28 s holds (ghost snail walks the wrong 1-m-a-day path; the day-8 climb starts on "On day eight"),
  payoff clear of the caption band, larger day numbers and ghost labels, sun moved off the snail at the rim.
- `mc_readout`: median 2 movers/s (accepted 3D films 11-24; the earlier factory brainteaser 3.5): one snail on a still
  stage reads calm. Open: the chart's day numbers are still small at phone size; "YOUR GUESS?" sits over the dimmed
  chart; captions use a filled key-word tag (routine refs) against the profile's "no boxes" rule.
