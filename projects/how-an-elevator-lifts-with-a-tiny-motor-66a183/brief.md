# How an elevator lifts with a tiny motor

Broadcast video 66a18349-0f8b-4db4-85cf-86d8cde015db, routine "Routine Test Dec2nd - Dec5th" (slot 36, post_at
2026-12-04 23:00 UTC, approval auto, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: explainer. Length ~30 s (planner: 20-45 s).
- Idea: the car hangs from cables over a wheel at the top to a counterweight of about the car's weight plus 40-50 %
  of a full load. The two nearly balance, so the motor only lifts the small difference, like a seesaw with a friend
  on the other end. Concrete numbers: car 1,000 kg, full load 1,000 kg, counterweight 1,500 kg; six people (450 kg)
  -> 1,450 vs 1,500: the motor moves a ~50 kg difference instead of 1,450 kg.
- Hook (planner): "An elevator barely lifts anything. Here's the trick." -> "An elevator's motor barely lifts
  anything. Here's the trick." (the car lifts people; it's the motor that barely works).
- Audience: curious scrollers; grade-3 reading level.
- Style: realistic-3d (three.js in Remotion): a cutaway model of a shaft on a dark stage, glossy graphite car with a
  warm-lit cabin, steel cables over a drive wheel and a small motor at the top, a stack of steel counterweight plates.
  Hero assets: off (routine).
- Voice: r3-m02, credit "Voice: AI (Qwen3-TTS)". Music: "Inspired" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References: three Instagram reels (style, graphics, animations, colours); planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": glow/lift on the key word instead, as the sibling routine films did).

## Guidance read
- 2026-12-04: broadcast-factory SKILL.md (main), animated-video SKILL.md, styles/realistic-3d/README.md,
  references/motion-principles.md, references/look-pass.md, ~/.animated-video/profile.md; ai-voiceover.md (setup
  line). Infrastructure (captions, chunked render, mux, mix, sheets) reused from
  factory/how-an-induction-stove-heats-only-the-pa-a29952 (same routine, style and voice). Not read (slot deadline
  23:00 UTC, session started 20:03): direct.md, remotion-pipeline.md, three.md, studio-sound.md, sourcing.md (shaft,
  car and weights are simple procedural boxes and lathes).

## Visual language
amber = the car and its load (the lead); steel blue = the counterweight; green = the motor's work (the difference).
Gold = trim only.

## Steps and checks (2026-12-04, one session)
- idea, script v1 (fact-checked: l01 and l07 reworded before voicing), style, visuals posted: all auto-approved.
- VO: r3-m02 cloned per line (say.py); 31.9 s; whisper "1" ",450" merged (fix_words.py).
- Stills: 3 rounds (hook hid the motor under the caption band -> close on the motor from the side; seesaw tilted the
  wrong way and cut off at the frame edge; plates washed white -> colour + emissive; people too close and white).
- Skipped before v1 (deadline): the captionless stills mute pass and the quarter-scale motion preview. motion_check on
  the full v1 cut: PASS (no bar: holds only).
- Sound: film/sound/mix.py, 21 CC0 cues (6.7 per 10 s), Inspired at -1.5 dB: music stem -21.8 LUFS vs voice -11.9.
- v1 full render (render_chunks.sh, concurrency 4, ~17 min, 939 frames), -14.2 LUFS, -2.3 dBTP, 28 MB.
- Mute test v1 (fresh judge, caption band blacked out): followed the whole chain. Fixed for v2: seesaw balanced with an
  empty car against a small counterweight (now larger and settles slightly toward the counterweight); 1,450 vs 1,500
  never framed together and the car never seen rising (now one wide shot from "Now it's" to the end: both weights
  tagged, the car rises while the motor works); MOTOR tags pointed into the caption band (wide frames the motor below
  it); CAR label held ~1 s (now to "wheel").
- v2 full render (~17 min), 939/939 frames, 31.300000 s, 23 MB, -14.2 LUFS, -2.3 dBTP; motion_check PASS. Cover t=2.7 s
  (hook: MOTOR glowing on the drive wheel). Left: the wide shaft from 20 s is narrow at phone size; a figure is
  briefly outside the car as it steps in (18 s); mute test not re-run on v2 (contact sheet read instead).
- Render checkpoint posted 20:54 UTC: review passed with 3 notes, cover t=2.7 s, caption in caption.md, 6 hashtags. Broadcast answered approved, next_step null.
