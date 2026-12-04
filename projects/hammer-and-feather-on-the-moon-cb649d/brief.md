# Hammer and feather on the Moon

Broadcast video cb649d83-56b7-4497-af8d-5734bb633648, routine "Routine Test Dec2nd - Dec5th" (slot 21, post_at
2026-12-04 02:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: brainteaser. Length ~33 s (planner: 20-45 s), pause-and-guess beat before the answer.
- Idea: a hammer and a feather dropped together on the Moon land together (no air, no drag; gravity speeds everything
  up the same). Apollo 15's David Scott did it on camera in 1971.
- Hook (planner): "On the Moon, a hammer and a feather race. Who wins?"
- Audience: curious scrollers; grade-3 reading level.
- Style: realistic-3d (three.js in Remotion). Hero assets off (routine).
- Voice: r3-m02, credit "Voice: AI (Qwen3-TTS)".
- Music: "Immersed" by Kevin MacLeod, credit: Music: "Immersed" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- Refs (planner notes): dark stage, amber-gold highlights on glossy objects, word-by-word captions at top with the key
  word emphasised (glow/lift, not boxed, per motion-principles).

## Guidance read
- 2026-12-03: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, styles/realistic-3d/README.md, references/ai-voiceover.md; profiles (video-script,
  animated-video). Film infrastructure (kit, render/partial/mux scripts, captions, mix.py) taken from the sibling routine
  film factory/your-blood-is-never-blue-95f2be.
- Skipped for the slot deadline: brainstorm/picker agents (pictures chosen directly), look-pass.md, remotion-pipeline.md,
  studio-sound.md, three.md, sourcing.md (everything procedural).

## Visual language
Gold/amber = the race and its answer (start line, finish line, ghosts, speed bars, TIE); light blue = air (Earth only);
white = labels. Moon: black sky, hard low sun, amber rim light. Earth: grass and blue sky.
- 2026-12-03/04 step 6: references/review.md (sections: before every full render, motion, temporal checks, mute test).

## Steps (2026-12-03/04, one session)
- idea, script v1 (fact-checked by a fresh agent before the VO; l02 reworded), style, visuals posted (all auto-approved).
- Pictures chosen directly (no brainstorm agents: slot deadline): gold start line, freeze + bullet-time orbit for the
  guess, hard cuts Moon -> Earth -> Moon, gold ghosts + equal speed bars for "speeds up the same", touchdown on one
  frame with ballistic dust (no air), crane back to a lunar module.
- VO: r3-m02 cloned per line (vo/l01..l09.wav, vo/assemble.py -> vo/vo.wav, 33.2 s), aligned word for word.
- Sound: film/sound/mix.py, CC0 cstack library + VO + Immersed ducked (music stem -25.2 LUFS vs voice -11.6), 10 cues.

## Checks
- Mute test, stills pass (fresh judge): recovered Earth air drag, equal fall speed, tie, Apollo 15. Fixed: the weight card
  held <1 s, start line kept as the height reference through the freeze, HAMMER WINS / AIR PUSHES UP labels cropped or
  overlapping, fall resumes on "almost no air".
- v1 full render: the lunar module sat behind the racers in the hook and the fall -> hidden in shot A, moved 23 deg off
  axis, revealed by the crane (v2 full render; container restarted mid-render, resumed from chunks).
- Mute test on the full cut (fresh judge, caption band masked): recovered every claim. Fixed: ON EARTH pill under
  HAMMER WINS (moved up). Judge's other notes (ghost trails unlabeled, boxy lander, no astronaut figure) left as is.
- Motion readout v3: median 17 movers/s (bars: Grand Canyon 11, Lightsaber 20); under 6 at 9-10 s (the freeze, on
  purpose), 22-23 s (touchdown), 29-30 s (end card; slow truck added, was 0-2). Flicker: steps only at the two cuts.
- v3 = v2 + partial re-render of frames 305-441 and 863-991. 33.07 s, 992 frames, 1080x1920, 34.3 MB, -14.2 LUFS,
  -2.1 dBTP. Cover t=2.7 s.
- Render checkpoint posted 2026-12-04 00:19 UTC: review passed with 4 notes, cover t=2.7 s (hook: racers at the start line, Earth behind), caption in caption.md, 6 hashtags. Broadcast answered approved, next_step null.
