# How a phone camera sees color

Broadcast video c6f1b301-6a78-46bc-b723-25faa68af093, routine "Routine Test Dec2nd - Dec5th" (slot 25,
post_at 2026-12-04 08:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: explainer. Length target 30-40 s (planner: 20-45 s).
- Idea: each pixel on a camera sensor only measures brightness. A mosaic of red, green and blue filters (the Bayer
  pattern: half green, a quarter red, a quarter blue, because our eyes are most sensitive to green) sits on top, so each
  pixel sees one colour, and the phone fills in the other two from its neighbours (demosaicing). Concrete number: a
  12-megapixel photo has 36 million colour values; 12 million are measured, 24 million are guessed (2 of every 3).
- Hook (planner): "Your camera is colorblind. It guesses every color."
- Audience: curious scrollers, general public; grade-3 reading level.
- Style: luminous-3d (three.js in Remotion). Hero assets: off (routine, nobody to approve).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Half Mystery" by Kevin MacLeod, credit: Music: "Half Mystery" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": glow/lift/colour on the key word instead, as in earlier films of this
  routine).

## Guidance read
- 2026-12-04 steps 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, references/look-pass.md, styles/luminous-3d/README.md; ~/.animated-video/profile.md.
  Scaffold copied from factory/fall-through-the-earth-60e692 (same routine, luminous-3d): kit, render/snap/mux, mix.py.
- Skipped for time (one unattended session, slot at 08:00 UTC): direct.md's fresh brainstorm + picker agents.
- Fact-check (fresh agent): l01 "guesses every color" -> "guesses most of every color"; l03 "Bright, or dark. No color
  at all." -> "How much, not what color." (re-voiced both; table in script.md). Script v1 posted to Broadcast before
  the fix; the film uses v2.
- Steps 3-5: references/ai-voiceover.md (setup section), the precedent's three.js scaffold; three.md, pipeline and
  studio-sound not re-read (precedent scaffold reused).
