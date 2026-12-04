# You have way more than five senses (brief)

Broadcast routine video (routine "Routine Test Dec2nd - Dec5th", slot 38, post 2026-12-05 02:00 UTC, auto
approval). One session for the whole video (STEP=all). Video id bee02f5a-fc49-48bd-8327-f3e2a45c2ca6.

## Facts
- Account @storytimescroll.ai, genre myth-buster, no avatar. Style pack `luminous-3d`.
- Format: Instagram Reel 1080x1920, 30 fps, 20-45 s, captions at the top, cover chosen.
- Voice: `r3-m02` (bright curious American man, late 20s), every line cloned from its reference clip
  (`lab/voice-picker/library/say.py`, branch claude/voice-music-picker). Credit: "Voice: AI (Qwen3-TTS)".
- Music: "Envision" by Kevin MacLeod (incompetech.com), CC BY 4.0, baked in and ducked under the voice.
  Credit line goes in the caption exactly as written.
- Script at a 3rd-grade reading level.
- Planner notes: refs show a dark stage, amber-gold highlights on glossy objects, word-by-word captions at the
  top with the key word emphasised. Lean on what worked: one surprising claim with a concrete number, payoff
  shown on screen.

## Idea
**Myth: you have five senses. Fact: scientists count at least nine, some more than twenty.**
- Audience: anyone scrolling; everyone learned "five senses" in school.
- Hook (slot's): "Close your eyes and touch your nose. That's sense six." The viewer can try it at once.
- Payoff on screen: a running sense counter that climbs past 5 to 20+.
- Senses shown: proprioception (muscle sensors: the nose trick), balance (inner-ear fluid), heat / cold / pain
  (separate skin sensors), hunger and thirst (interoception).

## Claims to verify
- "At least nine; some count more than twenty": commonly cited ranges are 9-21 (some up to 33). Holds.
- Proprioception: muscle spindles and tendon organs report limb position; finger-to-nose test is the clinical
  test of it (with eyes closed). Holds.
- Balance: fluid in the semicircular canals moves when the head turns or tilts (otoliths for tilt). Holds as
  worded ("fluid sloshes when you tilt" is a simplification; kept).
- Separate receptors for heat, cold (thermoreceptors) and pain (nociceptors). Holds.
- Hunger / thirst are interoceptive senses. Holds.

## Decisions
- Not a repeat: no earlier project covers senses (checked projects/*/brief.md).
- Emphasis: key caption words take the amber accent with a glow (the skill's "emphasis without boxes" rule,
  which is Matthew's), not a boxed word as the planner note suggested.

## Guidance read
- 2026-12-04 steps 1-3: animated-video SKILL.md, styles/luminous-3d/README.md, direct.md, motion-principles.md,
  ai-voiceover.md, remotion-pipeline.md; broadcast-factory SKILL.md (branch claude/broadcast-routines).

## Film (style, visuals, render: 2026-12-04)
- `film/src/Film.tsx` (`film` composition, 1080x1920, 30 fps, 1036 frames = 34.5 s), timed from `src/beats.json`
  (VO words). VO: 9 lines cloned in r3-m02 (`vo/raw`, `vo/assemble.py`), transcript matched the script word for
  word (whisper wrote "6"/"20" as digits; fixed in words.json).
- Linking device (fresh brainstorm + picker agent): a ring of 24 sockets round a pedestal; each sense is an amber
  gem that flies out of what senses it and lands lit; the counter counts lit gems (6 on the hook, 5 on the myth,
  "of at least 9" / "of 20+", 20+ at the end). Counter moves to the top-right corner during l4-l7.
- Colours: amber = a sense, found/lit; red = myth stamps; blue = cold only (l6). All 3D procedural, no sourced
  imagery.
- Sound: `film/sound/mix.py`. Music "Envision" ~16 dB under the voice (stems: voice -12.6, ducked music -28.5 LUFS),
  30 CC0 cues (pops on gem landings rising in pitch, stamps, whoosh, slosh, needle, bubbles), 8.7 per 10 s.
  Measured, not heard.

## Checks
- Stills at every line's key word read at 0.5 and full scale (out/c1-c3, full): fixed camera too close, counter
  6/5 logic, l3 ring hold, counter crowding the subject.
- Skipped before the full render (time; scheduled post 02:00 UTC): the mute-test stills pass and the quarter-scale
  motion check. Both run on the full cut instead.

## Guidance read (render)
- 2026-12-04: three.md, look-pass.md, review.md, styles/luminous-3d README (again).

## v1 cut checks and v2 fixes (2026-12-04)
- Mute test (fresh judge, frames only, caption band blacked): recovered the myth stamp, 5 → at least 9 → 20+,
  heat / cold / pain and hunger / thirst. Missed: the hook gesture (too small, dark), the arm sensors (l4) and the
  balance ring (l5); flagged a tiny corner badge, the film too dark, the torus top cropped, stray streaks, side crop of
  the ring in top views.
- Flicker scan: one bump at 29.3-29.5 s = the camera rising through a background nerve strand.
- motion_check vs s3-jet-engine bar: movers median 10 vs 50 (accepted Grand Canyon 01 ran 11); flagged seconds
  are the figure beats. Not redesigned (time); noted for review.
- v2: a name tag per sense as its gem lands (SENSE 6: BODY POSITION, SIGHT…THIRST, POSITION SENSE, BALANCE) at
  y 1300; hook closer with a fingertip glow; exposure 1.25 and lighter body; web strands kept >3 m from the camera
  path; ear ring lower and smaller; wider top views; bigger corner badge; skin sensors ping in turn before the
  flame (no idle hold); longer strike on the 5.

## Delivered (2026-12-05 00:00 UTC)
- v1 to Broadcast: 34.5 s, 1080x1920, 30 fps, -14.5 LUFS, -2.2 dBTP, 16.4 MB; film git_sha 9394b98. Fuel needle
  direction and tag clipping fixed by a partial re-render (frames 745-880) spliced into the v2 picture; seams checked.
- Cover: 3.0 s (counter 6, SENSE 6: BODY POSITION). Caption with music and voice credits; 6 hashtags.
- Self-review passed with notes: lower motion density than a dense bar, the hook gesture reads as "hand at face",
  sound measured not heard.
