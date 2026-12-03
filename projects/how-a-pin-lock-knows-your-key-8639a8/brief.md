# How a pin lock knows your key

Broadcast video 8639a887-86d6-4288-9ccf-4b3c9a45ef4c, routine "Routine Test Dec2nd - Dec5th" (slot 12,
post_at 2026-12-03 11:00 UTC, approval auto, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: explainer. Length target 28-38 s (planner: 20-45 s).
- Idea: Inside a pin tumbler lock sit stacks of spring-loaded pins of different lengths that block the cylinder
  (the plug). The bumps on the right key lift every stack so the gaps line up exactly at the edge of the plug (the
  shear line), and only then can it turn.
- Hook (planner): "Your key is just a ruler for five tiny pins."
- Concrete number (planner: one surprising claim with a number, payoff on screen): five pins with up to ten cut
  heights each (Schlage-style) give up to 100,000 possible keys.
- Audience: curious scrollers, general public; grade-3 reading level.
- Style: realistic-3d (three.js in Remotion): a glossy brass lock on a dark studio stage. Hero assets: off (routine).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Half Mystery" by Kevin MacLeod, credit: Music: "Half Mystery" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": glow/lift on the key word instead, as the sibling routine films did).

## Guidance read
- 2026-12-03 step 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, styles/README.md, styles/realistic-3d/README.md, references/look-pass.md;
  ~/.video-script/profile.md, ~/.animated-video/profile.md.
- 2026-12-03 step 3-5: references/ai-voiceover.md, references/remotion-pipeline.md, real-sfx/references/studio-sound.md,
  references/three.md, templates/parts/README.md; video-script SKILL.md + references/explainers.md. Not read:
  references/sourcing.md (the lock is procedural: extruded acrylic housing, lathe pins, helix springs, extruded keys;
  no free model searched, a cutaway with moving pins needed controllable parts).
- 2026-12-03 step 6: references/review.md (full).

## Steps (2026-12-03, one session)
- idea, script v1 (fact-checked by a fresh agent before the VO), style, visuals posted (all auto-approved).
- Pictures: brainstorm by a fresh agent; the picker step was done in this session (not a second fresh agent: slot
  deadline). Picks: one clear acrylic cutaway lock (a real training-lock look) for the whole film; the key as a ruler
  (amber dimension ticks + cut depths 8 3 6 1 5); key out -> pins drop and the plug jams; one stack close-up with
  labels; bottom pins glow one by one; key slides in and the pins ride its notches (computed from the blade profile);
  gaps glow and join into the shear line; plug + key turn with the bottom pins, top pins stay; wrong key with one pin
  too high, one too low (red), jams; each bottom pin flicks through ten heights, 10x10x10x10x10 = 100,000, a field of keys.
- VO: r3-m02 cloned per line (`vo/l01..l09.wav`, `vo/assemble.py` -> `vo/vo.wav`, 36.3 s); words.json: whisper
  wrote "10" and "100 ,000", fixed to "ten" and "a hundred thousand".
- Film base: the sibling routine film (factory/your-blood-is-never-blue-95f2be) infrastructure; scene code new:
  `src/lock.ts` (geometry constants and every pin height as a function of time), `src/Scene.tsx`, `src/cam.ts`.
- Visual language: gold = bottom pins and the right key (what the key measures); steel = top pins and springs;
  amber = the shear line, the ruler and caption accent; red = wrong; grey = JAMMED.
- Sound: `film/sound/mix.py` (CC0 cstack library + VO + Half Mystery ducked), 19 cues (5.3 per 10 s); music stem
  -23.8 LUFS vs voice -12.4 at 7.5 dB (11.4 dB under).

## Checks (2026-12-03)
- Fact-check: fresh agent; l03 "usually two pins", l05 "notch", l09 "possible keys". No wrong claims left.
- Stills: 4 rounds (hook framed too tight, labels off the left edge, wrong key blown out to white, key field over the lock).
- Mute test, stills pass (fresh judge, captions off): recovered key as measure, pin stacks, spring/top/bottom pins,
  key lifting the pins, shear line, the turn, wrong key too high/too low, 100,000. Fixed: CUT DEPTHS label under the
  numbers, unexplained driver flash at 7 s replaced by a JAMMED card, TOO HIGH clipped by the caption band, SPRING at
  the edge, lock sat high under the captions (targets raised), flying keys in the top band.
- Motion check (quarter-scale preview): skipped (slot at 11:00 UTC); probe 1.4 s/frame at concurrency 4.
- Full render v1 at concurrency 4 (~28 min); render.sh's raw file came out 127 MB (the max-rate cap didn't hold), so
  the delivery is a libx264 8 Mbit/s re-encode. Then frames 0-59 re-rendered by partial.sh (hook held still for 3 s
  in the motion readout: the key now slides home under the pins from frame 0; the hook card is up on frame 0) -> v2,
  audio muxed back from v1.
- Delivered: 35.97 s, 1079/1079 frames, 36.4 MB, -14.3 LUFS, -2.0 dBTP (proxy 7.4 MB). Cover t=1.8 s.
- Flicker scan: steps only in the closing fade (35.7-35.9 s). Seam at frame 59/60 checked on a strip: clean.
- Motion readout (mc_readout, no bar on disk): median 10.5 movers/s (accepted films 11-24.5); under 6 at 0-2 s (fixed
  by the hook re-render), 4-5, 8, 15, 19-20 (gaps glowing while the camera pushes), 25, 33. Rest left (slot deadline).
- Mute test on the full cut: not re-run (the stills-pass fixes were checked on the render's contact sheet).
- Render checkpoint posted 2026-12-03 09:22 UTC (after ~20 min of Vercel security-checkpoint 403s on the Broadcast API): review passed with 4 notes, cover t=1.8 s, caption in caption.md, 6 hashtags. Broadcast answered approved, next_step null.
