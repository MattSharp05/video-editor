# Dropped bullet vs fired bullet

Broadcast video 3b07d0da-c95b-4068-b7be-80896185e431, routine "Routine Test Dec2nd - Dec5th" (slot 29, post_at
2026-12-04 14:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: brainteaser. ~36 s (planner: 20-45 s), pause-and-guess beat before the answer.
- Idea: fire a bullet level and drop another from the same height at the same moment: they land together (no air);
  sideways speed doesn't change how fast gravity pulls you down. Numbers: 1.5 m, ~900 m/s, 0.55 s, ~500 m (no air).
- Hook (planner): "Fire one bullet, drop another. Which lands first?"
- Audience: curious scrollers; grade-3 reading level.
- Style: realistic-3d (three.js in Remotion). Hero assets off (routine).
- Voice: r3-m02, credit "Voice: AI (Qwen3-TTS)".
- Music: Music: "Stay the Course" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- Refs (planner notes): dark stage, amber-gold highlights on glossy objects, word-by-word captions at top with the key
  word emphasised (glow/lift, not boxed, per motion-principles).

## Guidance read
- 2026-12-04 step 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, styles/README.md, styles/realistic-3d/README.md, references/look-pass.md; profile
  (animated-video). Film infrastructure (kit, render/partial/mux scripts, captions, mix.py, snap.sh) taken from the
  sibling routine film factory/hammer-and-feather-on-the-moon-cb649d.
- Step 3: references/ai-voiceover.md.
- Skipped for the slot deadline (post 14:00 UTC, fired 11:00): brainstorm/picker agents (pictures chosen directly),
  remotion-pipeline.md, studio-sound.md, three.md, sourcing.md (everything procedural), video-script skill pages.

## Visual language
Gold = the race and its answer (height marker, glows on both bullets, tracer, level line, gravity arrows, TIE); white =
labels and the sideways speed. Copper bullets with amber rim light on a night range (berm, lamp posts every 25 m,
distance boards every 100 m). One look per state: a bullet's glow is always gold; a landing is always a gold ring + sparks.

## Pictures (chosen directly)
Close: test barrel (no shooter) and an electromagnet holding the dropped bullet beside the muzzle; medium: gold 1.5 m
ruler; fire in slow motion; freeze 0.2 s in (fired one 180 m out); hard cut to a split screen whose two cameras share
height, distance and lens (top rides with the fired bullet, bottom with the dropped one) so a height lands on the same
row in both; touchdown on one frame; rewind + replay with equal GRAVITY arrows; rewind + replay with a gold level line
across both panels and matching height readouts; crane view down the whole range drawing the path to ~500 m; end split
with both resting, PERFECT TIE (WITHOUT AIR). Bullets drawn 2x real size (60 mm) so they read at phone size.

## Steps (2026-12-04, one session)
- idea, script v1 (fact-checked by a fresh agent before the VO: l04 "Most" -> "Lots of", l07 "almost half a
  kilometer", l08 air makes the fired one land ~40 ms later), style, visuals posted (all auto-approved).
- VO: r3-m02 cloned per line (vo/l01..l08.wav, vo/assemble.py -> vo/vo.wav, 36.5 s), aligned; "900" split to
  "nine hundred" in words.json.
- Step 6: references/review.md (before every full render, motion, temporal checks, mute test, partial re-render).

## Checks
- Stills boards (3 rounds, self-read): fixed the close-up framing, bullet lathe profile, lamp posts on the set, panel
  framing (bullet in the left third), labels in the caption band, a camera drift that pushed the bullets off panel.
- Mute test, stills pass (fresh judge, 0.5 s stills, captions off): recovered the tie on one frame, gravity the same
  for both with a separate sideways speed, the matching height read-outs, 0.55 s / ~500 m, air making it ~0.04 s
  later. Missed / broken -> fixed: the medium and freeze shots had the bullets under the caption band (cameras
  reframed); the fired bullet was drawn back at the muzzle after firing (two "lamps" in the freeze: position bug);
  the dropped bullet's glow read as a lamp (glow off in shot a, tags "BULLET 1: FIRED" / "BULLET 2: DROPPED");
  "180 m downrange" unexplained ("MEANWHILE THE FIRED ONE IS 180 m AWAY"); "DROPPED" highlight unclear ("MOST COMMON
  PICK"); range shot streak unlabelled (FIRED tag); gravity arrow and 500 board leaving the panel.
- Motion check (quarter-scale preview vs bar s3-taipei-damper): movers median 6 vs 21; holds 30-32 s (end split, both
  resting). Fixed before the full render: dust motes in the lamp light (world-fixed, so the chase panel streams through
  them), muzzle smoke aging in the slow motion, and the ending made an event: a replay WITH air (the fired one lands a
  blink later, lag scaled to the replay's slow motion) then a rewind and a replay WITHOUT air landing both on "tie".
  Bullets stay small at panel scale (2x real, gold glow), which keeps the mover count below the bar; left as is.
- v1 full render stopped after 2 chunks (superseded by the motion fixes); v2 rendering.
- v2 full render (chunks, conc 4: ~4.5 min per 300 frames, 1086 frames). Flicker: steps only at the three cuts
  (13.63, 23.83, 29.00 s). Motion check on v2: no holds (was 30-32 s); movers median 6 vs bar 21, small bullets.
- Mute test on the v2 cut (fresh judge, caption band masked): recovered setup (same height, same moment), ~900 m/s, the
  freeze and guess, the tie on one frame, gravity vs sideways, matching heights, 0.55 s, with-air lag, perfect tie
  without air. Fixed by partial re-render (frames 270-410, 460-870) -> v3: GRAVITY label over SIDEWAYS, replays not
  marked (REPLAY · SLOW MOTION), "0.55 s" real vs slow (timer "s AFTER THE SHOT"), freeze unclear ("FROZEN MID-FALL").
  Left: stars/motes in the masked caption band (part of the sky), tags near the panel top at the start of each fall.
- v3 = v2 + partial re-render (270-410, 460-870), seams checked (frames either side), flicker steps only at the cuts.
  36.2 s, 1086 frames, 1080x1920 30 fps, 19.8 MB, -14.2 LUFS, -2.2 dBTP. Cover t=1.5 s (hook: barrel and hanging bullet,
  BULLET 1: FIRED / BULLET 2: DROPPED). Sound measured only (not listened to): 19 CC0 cues, music ducked under the VO.
- Render checkpoint posted 2026-12-04 12:29 UTC: review passed with 3 notes, cover t=1.5 s, caption in caption.md, 6 hashtags. Broadcast answered approved, next_step null.
