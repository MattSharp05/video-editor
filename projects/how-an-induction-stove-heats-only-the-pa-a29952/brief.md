# How an induction stove heats only the pan

Broadcast video a29952d5-33d6-4956-9b23-075a3922623a, routine "Routine Test Dec2nd - Dec5th" (slot 28, post_at
2026-12-04 11:00 UTC, approval auto, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: explainer. Length ~35 s (planner: 20-45 s).
- Idea: a coil under the glass makes a field that flips 20,000+ times a second; in an iron pan it drives swirling
  currents that heat the metal itself; an ice cube nearby barely melts; an aluminum pot barely warms. Payoff: the
  magnet test.
- Hook (planner): "This stove can boil water but won't burn your hand." -> fact-checked to "This stove can boil water,
  but its magnet can't heat your hand."
- Audience: curious scrollers; grade-3 reading level.
- Style: realistic-3d (three.js in Remotion): graphite portable hob with black glass and gold trim on a dark stage,
  copper coil, cut-open iron and aluminum pots. Hero assets: off (routine).
- Voice: r3-m02, credit "Voice: AI (Qwen3-TTS)". Music: "Envision" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References: three Instagram reels (style, graphics, animations, colours); planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": glow/lift on the key word instead, as the sibling routine films did).

## Guidance read
- 2026-12-04: broadcast-factory SKILL.md (main), animated-video SKILL.md, styles/realistic-3d/README.md,
  references/motion-principles.md, references/look-pass.md, ~/.animated-video/profile.md; ai-voiceover.md (setup
  line only). Not read (slot deadline 11:00 UTC, session started 08:02; infrastructure reused from
  factory/how-your-fridge-moves-heat-outside-df510f, same routine/style/voice): direct.md, remotion-pipeline.md,
  three.md, studio-sound.md, sourcing.md (hob and pots are procedural). Fact-check agent read review.md "Fact-check".

## Visual language
cyan = electricity and magnetism (coil current, field loops, swirling currents); amber = heat (warm base, rising heat);
pale blue = cold (ice, aluminum). Gold = trim only.

## Steps and checks (2026-12-04, one session)
- idea, script v1 (fact-checked), style, visuals posted: all auto-approved.
- VO: r3-m02 cloned per line (say.py); l01/l07/l08 re-voiced after the fact-check; 35.5 s; whisper "20" ",000" merged.
- Stills: 3 rounds (coil washed white by emissive + bloom; labels off the frame edge -> Tag now clamps inside the frame;
  STICKS = WORKS in the caption band; aluminum pot blown out).
- Sound: film/sound/mix.py, 15 CC0 cues (4.2 per 10 s), Envision at -1.5 dB: music stem -22.9 LUFS vs voice -12.0.
- v1 full render (render_chunks.sh, concurrency 4, 08:15-08:53 UTC, 1059 frames), -14.2 LUFS, -2.1 dBTP.
- Flicker: the pot lift at 3.47 s, the hard cut at 26.27 s, the closing fade only.
- Mute test v1 (fresh judge, caption band blacked out): recovered the whole chain (coil, 20,000+ flips, field, iron
  pan, swirling currents, pan heats itself, ice barely melts, aluminum barely warms, magnet test). Fixed for v2 by
  partial re-render of frames 788-1058: aluminum pot read hot (field dimmed after the swap), second magnet landed away
  from the pot (now slides down its wall), ALUMINUM label held ~1 s (now from the set-down). Left: on-screen "flips"
  shown only as rocking beads; SWIRLING CURRENTS share the cyan of the field (one colour for electricity/magnetism by
  design); the iron pot sits on the stage behind the hob after the swap.
- v2: 35.3 s, 1059/1059 frames, 36.8 MB, -14.2 LUFS, -2.1 dBTP (proxy 6.9 MB). Cover t=1.0 s (hook, BOILING).
- Render checkpoint posted 09:21 UTC (after ~10 min of Vercel security-checkpoint 403s on Broadcast, retried): review passed with 3 notes, cover t=1.0 s, caption in caption.md, 6 hashtags. Broadcast answered approved, next_step null.
