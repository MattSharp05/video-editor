# The farthest thing we ever built

Broadcast video 7ea1fbc9-a1bf-4e51-aeb1-6b5744066b5b, routine "Routine Test Dec2nd - Dec5th" (slot 23,
post_at 2026-12-04 05:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: story. Length target 30-38 s (planner: 20-45 s).
- Idea: Voyager 1 launched in 1977 to visit Jupiter and Saturn and never stopped. It is now more than 25 billion km
  away, in interstellar space, and its radio signal takes nearly a full day to reach us. It carries a golden record of
  Earth's sounds in case anyone finds it.
- Hook (planner): "It left Earth in 1977. It's still talking to us."
- Audience: curious scrollers, general public; grade-3 reading level.
- Style: luminous-3d (three.js in Remotion). Hero assets: off (routine, nobody to approve).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Floating Cities" by Kevin MacLeod, credit: Music: "Floating Cities" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": glow/lift on the key word instead, as in the precedent films).
- Lean on what worked: one surprising claim with a concrete number, payoff shown on screen.

## Guidance read
- 2026-12-04 step 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, references/look-pass.md, styles/luminous-3d/README.md; ~/.animated-video/profile.md.
  Precedent scaffold: factory/fold-paper-to-the-moon-bdd894 (same routine, luminous-3d, space).
- Skipped for time (slot at 05:00 UTC, session started 02:00): the fresh brainstorm + picker agents of direct.md.
- Fact-check (fresh agent, web, 2026-12-04): hook "It's still talking to us" -> "We can still hear it." (since 2026-11-14 NASA
  receives only the carrier signal); "almost a whole day" -> "a whole day" (one light-day passed 2026-11-18); 25.9 billion km.
- 2026-12-04 step 3-5: references/ai-voiceover.md, references/three.md; remotion-pipeline.md, parts README and studio-sound.md
  not re-read (precedent scaffold reused). Step 6: references/review.md.

## Steps (2026-12-04, one session)
- idea, script v1 (fact-checked), style (hook frame), visuals (7 stills) posted.
- VO: r3-m02 cloned per line (`vo/l01..l10.wav`, `vo/assemble.py` -> 30.5 s), aligned to `film/src/words.json` (transcript
  matched the script word for word).
- Picture: two worlds, hard cuts on line starts (`src/rig.ts`): probe (Voyager 1 modelled in metres: dish, ten-sided bus,
  RTG boom, science platform, magnetometer boom, whips, golden record) and system (AU: orbits, Jupiter, Saturn, the path,
  the heliopause shell at 121.6 AU, the signal pulse home with a 00 h -> 24 h clock).
- Visual language: amber = Voyager and its signal (the lead); blue = Earth and the Sun's bubble; gold = the record.
- Sound: `film/sound/mix.py` (CC0 cstack library + one synthesized rain hiss + VO + Floating Cities at +6 dB pre-duck), 25 cues.

## Checks (2026-12-04)
- Skipped for time: the brainstorm/picker agents, the stills mute pass and the quarter-scale motion preview before the
  first full render (the stills contact sheets were read twice and fixed: framing, clipped tags, signal shot).
- Flicker (v1): luma steps only at the four CUT times (5.70, 12.67, 15.67, 20.17 s).
- Motion readout (v1, mc_readout, no bar film): median 7 movers/s, under the 11-24 of accepted films; stillest 15-21 s
  -> signal shot now orbits, the pulse trails particles, rings leave Voyager. Record shot (21-25 s) still low: open note.
- Mute test on v1 (fresh judge, caption band blacked): recovered every claim (1977, Jupiter/Saturn flybys, left the Sun's
  bubble 2012, ~26 billion km, 22 W radio, a one-day signal, golden record with rain/heartbeat/55 languages, still going).
  Fixed: path start unlabelled (EARTH · START 1977 tag), bubble too faint, JUPITER tag clipped. Left: small sub-labels,
  the unlabelled ring in the hook, the record's light flare at 26 s.
- Delivered (v1 + partial re-render of frames 168-242, 290-382, 466-610; seams checked): 30.6 s, 1080x1920 30 fps,
  24 MB, -14.1 LUFS, -2.1 dBTP. Cover t=4.8 s.
