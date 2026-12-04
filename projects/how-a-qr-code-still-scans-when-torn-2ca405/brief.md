# How a QR code still scans when torn

Broadcast video 2ca40542-bd69-4aca-ab97-8ced1cfae681, routine "Routine Test Dec2nd - Dec5th" (slot 33, post_at
2026-12-04 20:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: explainer. Length target 25-35 s (planner: 20-45 s).
- Idea: every QR code carries its message plus error-correction data (Reed-Solomon). At the highest level (H) about
  30% of the code can be torn, smudged or covered by a logo and it still reads. The three big corner squares (finder
  patterns) tell the camera where the code is and which way is up; lose those and it fails.
- Hook (planner): "Rip a third of this QR code off. It still works." Changed to "Tear off almost a third..." because
  level H recovers ~30% of codewords, a bit less than a third, and only if the finder squares survive.
- Concrete numbers: about 30%; in the film's real version-2-H code, 28 of 44 codewords are backup (64%: "most of these
  squares aren't the message").
- Payoff shown on screen: a real, decodable QR code, torn, still scanning (checked with a real decoder offline).
- Audience: curious scrollers, general public; grade-3 reading level.
- Style: motion-graphics (flat infographic, SVG in Remotion). Hero assets: off (routine).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Inspired" by Kevin MacLeod, credit: Music: "Inspired" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": key word gets the accent glow/lift instead, as sibling films did).

## Guidance read
- 2026-12-04 steps 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, styles/README.md, styles/motion-graphics/README.md; ~/.animated-video/profile.md,
  ~/.video-script/profile.md. Film tooling started from the sibling motion-graphics routine film
  (factory/the-bat-and-the-ball-d2d452).
- 2026-12-04 step 3: references/ai-voiceover.md.
- 2026-12-04 steps 3-6: references/remotion-pipeline.md, references/review.md (full, before the first full render).
  2D film: three.md, look-pass.md, sourcing.md not needed (nothing modelled or sourced; the QR code is generated).

## Steps (2026-12-04, one session, STEP=all)
- Pictures: fresh brainstorm agent, fresh picker agent. Pick: one world, the real code on a dark stage; the phone's
  scan bracket + "STILL SCANS" readout as the recurring device (✓ / red ✗). Tear -> x-ray (data amber, backup
  silver) -> backup shimmers in 8-square chunks -> same tear, amber threads rebuild the missing bytes -> L/M/Q/H gauge
  to "up to 30%" -> torn / smudged / logo each lock -> corner torn on "one catch": NO CODE FOUND -> snaps back, the
  three finders rise -> triangle + UP, code spins 20° and upside down, still locks -> bite + smudge + sticker: ✓.
- The code: `film/qr/make_qr.py` (version 2-H, "STILL SCANS", module roles and codeword map from the zigzag placement);
  `film/qr/damage.py` writes every damage shape; `film/qr/tear_test.py` decodes each with OpenCV: tear 13/44 codewords,
  smudge 9, logo 10, beating 13 (also upside down), rotated 30° and 180°: all decode; corner tear: fails.
- Hook changed from the planner's "Rip a third of this QR code off" to "Tear a big chunk off this QR code": the tear
  that decodes is ~30% of codewords but only 16% of the area.
- VO: r3-m02 cloned per line (`vo/l01..l08.wav`, `vo/assemble.py` -> 30.4 s); faster-whisper alignment;
  `film/fix_words.py` merges "30" "%". Sound: `film/sound/mix.py`, 32 CC0 cues, Inspired ducked (~15 dB under the voice
  at 1-4 kHz).

## Checks (2026-12-04)
- Fact-check (fresh agent): lines 3 and 8 overstated ("They're backup" -> "Many are backup": 266 of the non-message
  modules are structure; "take a beating" -> "take a hit": the cap is ~30%); "16 message bytes" -> "16 data bytes"
  (16 data codewords include header/padding); "30% can go" -> "up to 30%". All fixed and re-voiced.
- Mute stills pass skipped as a separate step: a full 2D render costs ~8 min, so the mute test ran on full cuts.
- Mute test v1 (fresh judge, caption band blacked): whole argument recovered (torn still scans, data vs backup, rebuild,
  levels to 30%, logo, finders essential and give orientation). Fixed in v2: gold/silver legend swatches, larger
  labels, logo mark a star (was a ✓ like the readout), code lower and the 30° spin reduced to 20°, thinner ink blur,
  thicker tear fibres. Mute test v2: recovered again; caught the NO CODE FOUND card missing (the re-voice shortened
  "Don't touch" -> "three" so the fail window was empty). v3: the corner tears on "one catch" and the fail holds ~1 s.
  Left open: rebuild threads read as thin scribbles to the judge; data/backup placement looks "one block" (it is the
  real layout of a one-block 2-H code); torn pieces fly off-frame quickly.
- Motion readout (mc_readout, no bar on disk): v2 median 4.5 movers/s, p25 3.5 (2D siblings: 4-4.75).
- Flicker: steps only at the x-ray-to-paper change (15.7 s) and the corner tear/return (21.0, 22.3 s), all explained.
- v3: 1080x1920, 30 fps, 30.5 s, 914 frames, 15 MB, -14.2 LUFS, -2.2 dBTP. Render ~8 min at concurrency 4.
- Cover t=3.0 s (torn code, bracket locked, STILL SCANS). Caption in caption.md.
