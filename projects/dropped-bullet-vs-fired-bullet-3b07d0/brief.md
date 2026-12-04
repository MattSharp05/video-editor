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
