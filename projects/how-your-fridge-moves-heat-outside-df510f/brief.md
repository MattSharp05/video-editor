# How your fridge moves heat outside

Broadcast video df510f47-f91b-4ba6-b842-7fb8ec8a927d, routine "Routine Test Dec2nd - Dec5th" (slot 17, post_at
2026-12-03 20:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: explainer. Length ~36 s (planner: 20-45 s).
- Idea: a fridge doesn't make cold; it carries heat out. Refrigerant boils in the inside coils and soaks up heat, the
  compressor squeezes the gas hot, the outside coils dump that heat into the kitchen, a tiny tube makes the liquid cold
  again. Payoff: the outside is warm while milk sits at about 4 °C; an open door warms the kitchen.
- Hook (planner): "Your fridge doesn't make cold. It moves heat."
- Audience: curious scrollers; grade-3 reading level.
- Style: realistic-3d (three.js in Remotion): glossy graphite fridge with a clear door and side on a dark stage, gold
  trim, copper loop. Hero assets: off (routine).
- Voice: r3-m02, credit "Voice: AI (Qwen3-TTS)". Music: "Inspired" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References: three Instagram reels (style, graphics, animations, colours); planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": glow/lift on the key word instead, as the sibling routine films did).

## Guidance read
- 2026-12-03 steps 1-5: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, styles/realistic-3d/README.md, references/look-pass.md. Not read (slot deadline,
  infrastructure reused from factory/how-a-pin-lock-knows-your-key-8639a8, same routine/style/voice): ai-voiceover.md,
  remotion-pipeline.md, three.md, studio-sound.md, sourcing.md (fridge is procedural), review.md beyond the fact-check
  section (the fact-check agent read it).

## Steps (2026-12-03, one session)
- Pictures: no separate brainstorm/picker agents (slot at 20:00 UTC, session started 17:02). One cutaway fridge for the
  whole film; the refrigerant as beads coloured by temperature (blue cold, white cool, orange hot) moving round one
  closed copper loop; amber motes = heat, from the food into the inside coils and out of the outside coils into the
  room; compressor squeezes; door open -> cold mist out, kitchen thermometer climbs a little.
- Fact-check (fresh agent, before the VO): l05 "coils on the back" -> "coils outside the fridge" (many fridges have
  condensers underneath or in the side walls); l07 "milk stays at four degrees" -> "stays cold, about four degrees
  Celsius"; label "ABOUT 4 °C"; thermometer climb kept small.
- VO: r3-m02 cloned per line (say.py run from the local HF snapshot: the hub id hit 429/partial-download errors);
  vo/assemble.py -> 36.4 s; whisper "4" -> "four".
- Sound: film/sound/mix.py, 16 CC0 cues (4.4 per 10 s), Inspired at -3 dB: music stem -23.3 LUFS vs voice -12.1.
- Stills: 2 rounds (interior blown out white, heat motes too faint, labels in the caption band / off the left edge,
  compressor read as a red ball, door handle across the middle).
- 2026-12-03 step 6: references/review.md (full), after v1 had started (so the stills mute pass and the quarter-scale
  motion preview were skipped before v1; both checks were run on the v1 render instead).

## Checks (2026-12-03)
- v1 full render (render_chunks.sh, concurrency 4, ~37 min for 1085 frames, ~2 s/frame), muxed: -14.0 LUFS, -2.2 dBTP,
  37.7 MB.
- Flicker scan v1: steps only in the closing fade (35.9-36.1 s).
- Motion readout v1 (mc_readout, no bar on disk): median 26 movers/s, p25 21, no second under 6 (lowest 0-2 s at 8-10).
- Mute test v1 (fresh judge, caption band blacked out): recovered heat leaving food into the inside coils, compressor,
  outside coils shedding heat into the room, tiny tube making the fluid cold, ABOUT 4 °C, open door -> kitchen warmer.
  Missed / broken, fixed for v2: amber motes unexplained (HEAT tag on the hook stream); fast disorienting swing at 11 s
  (now a hard cut on "Then a pump", whoosh peaking on the cut); compressor's heat read as lighting (orange glow behind it
  instead of a red body); WARM label over the shelves at 30 s (now only while the back is in view); TINY TUBE cut at
  the right edge (moved); labels hard to read over the bottle (dark pill behind every label); stray gold handle
  (removed); door swung out of frame (opens less); thermometer tight to the right edge (moved in); fridge top under the
  caption band in the hook (framed lower).
- Left: the refrigerant's direction round the loop is shown only by the moving beads; outside coils pass partly off the
  frame edges in the close back shots (deliberate close-ups).
- v2 full render (~31 min) with the mute-test fixes: 36.17 s, 1085/1085 frames, 37.8 MB, -14.0 LUFS, -2.2 dBTP (proxy
  7.1 MB). Flicker: the hard cut at 11.67 s (seam strip clean) and the closing fade only. Cover t=1.2 s (hook with the
  HEAT tag). Mute test not re-run on v2 (fixes checked on stills and the v2 contact sheet).
- Render checkpoint posted 18:39 UTC: review passed with 3 notes, cover t=1.2 s, caption in caption.md, 6 hashtags. Broadcast answered approved, next_step null.
