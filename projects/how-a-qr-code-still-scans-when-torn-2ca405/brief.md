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
