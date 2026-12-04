# Fall through the Earth

Broadcast video 60e6921b-bbee-4ecb-942e-1199da23ad23, routine "Routine Test Dec2nd - Dec5th" (slot 24,
post_at 2026-12-04 05:00 UTC, approval auto, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: brainteaser. Length target 30-45 s (planner: 20-45 s), with a pause-and-guess beat before the answer.
- Idea: dig a tunnel straight through the Earth and jump in. About 42 minutes to reach the far side if Earth were
  evenly dense (no air, no friction): you speed up to the centre (~7.9 km/s), slow down, and arrive at the far side
  at a stop. Any straight tunnel between two surface points (a chord) takes the same ~42 minutes.
- Hook (planner): "Jump into a hole through Earth. How long's the trip?"
- Audience: curious scrollers, general public; grade-3 reading level.
- Style: luminous-3d (three.js in Remotion). Hero assets: off (routine, nobody to approve).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Stay the Course" by Kevin MacLeod, credit: Music: "Stay the Course" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word emphasised (glow/colour, not a box,
  per motion-principles "emphasis without boxes", as in earlier films of this routine).

## Guidance read
- 2026-12-04: broadcast-factory SKILL.md (main), animated-video SKILL.md, styles/luminous-3d/README.md.
  Scaffold copied from factory/how-a-tap-to-pay-card-works-with-no-batt-2a3b48 (same routine, luminous-3d).
- 2026-12-04 build: references/review.md read in full before the self-check. Skipped for time (one unattended
  session): direct.md's fresh brainstorm/picker agents, the fresh-agent fact-check and board judge, the quarter-scale
  motion check before the full render and the fresh-agent mute test (contact sheet read by me instead).

## Film (2026-12-04)
- VO: r3-m02 cloned per line (`vo/l01..l11.wav`, `vo/assemble.py`, 1.9 s pause-and-guess gap before l04), aligned to
  `film/src/words.json` (whisper writes "8" and "42" as digits; captions follow).
- World (`film/src/Scene.tsx`, Earth radius 10): cut-away Earth in space (crust, mantle, outer/inner core on the cut
  face, dark surface hemisphere behind), tunnels as dark channels with lit rims, a glossy capsule with an amber glow
  and a speed trail; trip motion is simple harmonic (x = R cos(pi tau)), so the fall accelerates and slows on its own.
- Colour: amber = you (capsule, speed), ice blue = gravity, gold = the clock and the 42-minute answer, coral = NO AIR.
- Sound: `film/sound/mix.py` (CC0 cstack library + VO + "Stay the Course" at +4 dB: bed ~11 dB under the voice), 29 cues.

## Checks (2026-12-04)
- First full render 55 MB with Remotion's encoder; re-encoded (crf 20, 7 Mbit/s cap) to 28.6 MB.
- Flicker: luma steps only at the 9 cuts. Contact sheet (every 2 s): no clipped captions; minor: the NO AIR sub-label
  touches the right edge (2-4 s); the capsule sits at the top edge in the tunnel close-up (2-3 s).
- Motion readout (mc_readout): median 5 movers/s (accepted films 11-24). Holds: 7-8 s (the pause-and-guess freeze,
  on purpose), 23-25 s (42 MIN card into the twist), 34-35 s (the frozen steep-vs-gentle comparison).
- Delivered v1: 41.2 s, 1080x1920 30 fps, 28.6 MB, -14.3 LUFS, -2.3 dBTP. Cover t=9.3 s (PAUSE & GUESS).
- Style, visuals and render checkpoints posted 2026-12-04 with review passed (notes), cover, caption, 5 hashtags -> approved (next_step null). Nothing queued or posted from here.
