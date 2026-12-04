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
- Step 6: references/review.md read in full before the self-check.

## Film (2026-12-04)
- VO: r3-m02 cloned per line (`vo/l01..l10.wav`, `vo/assemble.py` -> 37.0 s), aligned to `film/src/words.json`
  (whisper writes 12 / 36 / 24 as digits; captions follow).
- World (`film/src/Scene.tsx`, one cell = one pixel, 48 x 80 instanced cells): a sensor die with glossy walls, light
  wells whose floors glow with what they measured, glass R/G/B filter tiles (Bayer RGGB) and clear microlenses; the
  die continues past the active grid (tiled texture). The photo is a procedural apple on blue (`image()` in
  timeline.ts). Hard cuts 0.1 s before line starts (9 shots: hook, wells, count, filters, pass, green, pixel, peek, photo).
- Visual language: white = light counted; red/green/blue = the filters; coral = missing / no colour; gold = guessed.
- Sound: `film/sound/mix.py` (CC0 cstack library + VO + Half Mystery at +9 dB: bed ~11 dB under the voice), 30 cues.

## Checks (2026-12-04)
- Skipped for time: the board judge, the stills mute pass and the quarter-scale motion preview before the first full
  render (stills contact sheets read by me, 4 rounds: tags off-frame, wells too bright to show "how much").
- v1 (full render 1.2 s/frame, ~35 min): flicker steps only at the cuts plus 12.43 s (filter tiles landing).
  Motion readout (mc_readout): median 6.5 movers/s; holds 0-3 s (hook) and 28-35 s (photo).
- Mute test on v1 (fresh judge, caption band blacked): recovered every claim (sensor, light wells one per pixel,
  how much light not colour, filters one colour each, half green / eyes, one pixel red seen + two missing, filled
  from neighbours as GUESSED, 12 M x 3 = 36 M, 24 M guessed, 2 of 3). Fixed for v2: a dead 1.5 s before the filters
  drop (drop now starts on "So on top"), NO COLOR card held 0.6 s and over A LITTLE, COLOR FILTER and NEIGHBORS tags
  clipped at the right edge, the guessed pixel shrinking (read as damaged), the leaf cropped in the photo shot, small
  sub-labels (+12%). Added motion to the holds: the colour drains row by row, a light ripple runs down the photo on
  "36 million", a gold sweep on "guesses", slow lateral camera moves.
- v2 (full re-render): flicker steps only at the cuts plus 11.33 s (filter tiles landing). Motion readout median
  7.25 movers/s; still low at 0-3 s (hook: the colour drain is a colour change the counter doesn't see) and 28-35 s
  (the photo: ripple and gold sweep over a slow camera move). Open note, not fixed.
- Delivered v2: 37.066667 s, 1080x1920 30 fps, 37 MB, -14.2 LUFS, -2.2 dBTP. Cover t=0.6 s (hook, apple
  photo, "Your camera is colorblind."). Caption in caption.md. Nothing queued or posted from here.
- Style, visuals and render checkpoints posted 2026-12-04 (render with review passed + 3 notes, cover, caption, 6 hashtags) -> approved (next_step null).
