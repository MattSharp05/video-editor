# Your blood is never blue

Broadcast video 95f2be52-19c5-4058-8684-21535f4614a9, routine "Routine Test Dec2nd - Dec5th" (slot 6,
post_at 2026-12-03 02:00 UTC, approval auto, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: myth-buster. Length target 30-38 s (planner: 20-45 s).
- Idea: Myth: blood is blue until it meets air. Fact: blood is always red; blood low on oxygen is just darker
  red. Veins look blue because red light goes deep into skin and gets soaked up by the blood, while blue light
  bounces back from near the surface.
- Hook (planner): "Your veins look blue. Your blood never is."
- Concrete number (planner: lean on what worked): venous blood returning to the heart still holds about three
  quarters of its oxygen.
- Audience: curious scrollers, general public; grade-3 reading level.
- Style: realistic-3d (three.js route in Remotion: glossy glass and liquid on a dark studio stage).
  Hero assets: off (routine, nobody to approve).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Half Mystery" by Kevin MacLeod, credit: Music: "Half Mystery" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": glow/lift on the key word instead).

## Guidance read
- 2026-12-02 step 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, styles/realistic-3d/README.md; ~/.video-script/profile.md, ~/.animated-video/profile.md.
- 2026-12-02 step 3-5: references/look-pass.md, references/ai-voiceover.md, references/remotion-pipeline.md,
  real-sfx/references/studio-sound.md (sections 1-4). Not read: templates/parts/README.md, references/three.md,
  references/sourcing.md (film started from the sibling routine film's kit and parts; no object sourced: the arm,
  cells and photons are procedural).
- 2026-12-02 step 6: references/review.md (full); the mute-test judge got only the sheets.

## Steps (2026-12-02, one session)
- idea, script v1 (fact-checked by a fresh agent before the VO), style, visuals posted (all auto-approved).
- Pictures: brainstorm and picker by fresh agents. Picks: one glass-like forearm world (cut end = cutaway), push
  through the cut face into the vein (cell river), O2 as four gold seats per cell (4 -> 3), photon paths in the cut
  face (red deep and absorbed by the vein, blue shallow), RED/BLUE return meters over skin vs over a vein, payoff
  callback to the opening arm with the vein shown red.
- VO: r3-m02 cloned per line (`vo/l01..l10.wav`, `vo/assemble.py` -> `vo/vo.wav`, 37.1 s), aligned to
  `film/src/words.json` (transcript matched the script word for word).
- Film base: the sibling routine film (factory/you-use-way-more-than-10-of-your-brain-655abc) infrastructure
  (kit, render scripts, captions); scene code new: `src/Scene.tsx` (arm, cut face shader, vein ribbon, cells,
  O2, photons), `src/photons.ts` (seeded random walks), `src/state.ts`, `src/cam.ts`, `src/timeline.ts`.
- Visual language: skin-tone arm; blue-grey = how a vein looks from outside; blood red (bright with O2, darker
  returning); gold spheres = oxygen; red-orange dots = red light, blue dots = blue light; amber = captions accent
  and MYTH BUSTED; grey = the myth.
- Bug found: the skin shader's z-band mask never fired on the arm (y-band did); the vein line is drawn as its own
  ribbon mesh instead (`ribbonGeo`). Cause not found.
- Sound: `film/sound/mix.py` (CC0 cstack library + VO + Half Mystery ducked), 13 cues (3.5 per 10 s); music stem
  -25.2 LUFS vs voice -12.5 at 6 dB, raised to 7.5 dB (~11 dB under).

## Checks (2026-12-02)
- Fact-check: fresh agent; l05 "at rest", l07 "the vein's blood", l08 "some bounces back", l09 "next to your skin it
  looks blue" (Kienle 1996: over a vein a bit more red than blue still returns; blue is contrast). No wrong claims.
- Stills: 4 rounds of contact sheets at beat key words (vein line invisible -> ribbon; cells/O2 too large inside the
  vein; photons too faint; labels into the caption band).
- Mute test, stills pass (fresh judge, captions off): recovered the cut-end red vein, myth drop, inside the vein,
  oxygen 100% -> ~75% darker red, red light deep / blue shallow, less red over the vein, STILL RED, MYTH BUSTED.
  Fixed before the full render: LOOKS BLUE / BLUE INSIDE? labels out of the caption band and on screen, air ring
  removed (read as an atom), glowing far end of the vein tunnel (read as a black hole), SOAKED UP no longer
  brightens the vein, RED LIGHT / BLUE LIGHT as cards (a tag was cropped at the edge), meters as a skin-vs-vein
  panel with swatches and "LESS RED -> LOOKS BLUE".
- Motion check: quarter-scale preview skipped (slot at 02:00 UTC; probe 4.8 s/frame); run on the full cut instead.
- Probe: 4.8 s/frame on the cell river (1100 instanced cells + 4400 O2), concurrency 3.
- Full render v1 at CONC=3 in 4 chunks (~25 min each; the container restarted after chunk 3, resumed from disk),
  then frames 148-186 re-rendered by partial.sh (RED IN AIR? tag had run off the left edge) -> out/v2.mp4.
- Full cut: 36.8 s, 1104/1104 frames, 38.3 MB, -14.1 LUFS, -2.3 dBTP (proxy 6.3 MB).
- Flicker scan: steps only at 6.8-7.3 s (push into the vein) and 17.3-18.6 s (pull back out to the lit arm), both camera events.
- Motion readout (mc_readout, no bar on disk): median 38.5 movers/s; under 6 at 17 s (pull-out) and 32-34 s (closing
  rise + MYTH BUSTED + fade). Left as is (slot deadline); reported in the review notes.
- Mute test on the full cut: not re-run (the stills pass fixes were checked on the render's contact sheets).
- Render checkpoint posted 2026-12-03 01:29 UTC: review passed with 3 notes, cover t=2.7 s (cut end, red vein,
  IS RED), caption in caption.md, 6 hashtags. Broadcast answered approved, next_step null.
