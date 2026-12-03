# How a tap-to-pay card works with no battery

Broadcast video 2a3b48ca-e603-4246-9869-d09d99c9a44a, routine "Routine Test Dec2nd - Dec5th" (slot 20,
post_at 2026-12-03 23:00 UTC, approval auto, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: explainer. Length target 30-45 s (planner: 20-45 s).
- Idea: a contactless card has no battery. The reader's magnetic field (13.56 MHz) powers the chip through a coil of
  wire round the card's edge, but only within about 4 cm. The chip answers with a one-time code for that payment, so a
  copied code can't be reused.
- Hook (planner): "Your bank card has no battery. So where's the power?"
- Audience: curious scrollers, general public; grade-3 reading level.
- Style: luminous-3d (three.js in Remotion). Hero assets: off (routine, nobody to approve).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Envision" by Kevin MacLeod, credit: Music: "Envision" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": glow/lift/colour on the key word instead, as in earlier films of this
  routine).

## Guidance read
- 2026-12-03 steps 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, references/look-pass.md, styles/luminous-3d/README.md. Scaffold copied from
  factory/how-gps-knows-where-you-are-e3f2d1 (same routine, luminous-3d): kit, render/snap/mux scripts, mix.py shape.
- Skipped for time (one unattended session): the fresh brainstorm + picker agents of direct.md.
- Fact-check (fresh agent): all lines OK; "4 cm" is the EMV reliable range (ISO allows ~10 cm), so the on-screen label
  says "RELIABLE RANGE"; spoken "goes dark" kept. Table in script.md.
- Steps 3-5: references/ai-voiceover.md, references/three.md; remotion-pipeline.md via the scaffold only.
- Step 6: references/review.md read in full while the first full render ran: the stills board was checked by me (3
  rounds), not a fresh judge; the stills mute pass and the quarter-scale motion check were skipped before the full
  render. Mute test and motion readout run on the full cut instead.

## Film (2026-12-03)
- VO: r3-m02 cloned per line (`vo/l01..l11.wav`, `vo/assemble.py` -> `vo/vo.wav`), aligned to `film/src/words.json`
  (whisper "Passed" -> "Past"; "13" kept as digits in captions).
- World (`film/src/Scene.tsx`, cm units): a payment terminal on a dark café counter with out-of-focus lights; a modelled
  card (clearcoat body, gold chip contacts, 4-turn copper coil inside, x-ray reveal); dipole field lines from the
  reader that fade with height; a ring of light and a ruler at 4 cm. Hard cuts 0.1 s before line starts (8 shots:
  hook, reader, field, coil, chip, range, code, end).
- Visual language: amber = energy (reader ring, field, coil current, awake chip); ice blue = the one-time code; coral
  = off / rejected.
- Sound: `film/sound/mix.py` (CC0 cstack library + VO + Envision at 0 dB: bed ~8.5 dB under the voice), 24 cues,
  whooshes peak on cuts, an electrical hum bed while the field is on.

## Checks (2026-12-03)
- First full render restarted once: a white glare on the counter in the field shot (cool rim light grazing a glossy
  counter); counter roughness 0.85, rim light halved, card/terminal reflections lowered; field shot reframed closer.
- Mute test, full cut (fresh judge, caption band blacked): recovered every claim (no battery, the reader powers it, a
  field flipping 13.56 million times a second, loop of wire round the edge, field -> current, chip wakes, ~4 cm range
  with chip on/off, tap close, one-time code approved, copied code rejected, new code for the next payment, recap).
  Fixed by partial re-render (96-148, 345-450, 451-551, 552-610; seams checked, 1247 frames): card cut off at the top
  and a blank white slab at 3.0-3.5 s (tilt now switches on the cut, card starts lower), LOOP OF WIRE label over the
  terminal's TAP HERE, a too-tight blurred push-in on the chip. Left: code characters small (readable on the cards
  below them); "FIELD -> CURRENT" shown as coil glow + racing dots, judge read the glow only.
- Flicker: luma steps only at the 7 cuts.
- Motion readout (mc_readout): median 58 movers/s (accepted films 11-24); seconds 1-2 (hook, card turning) below 6.
- Delivered v1: 41.566667 s, 1080x1920 30 fps, 37 MB, -14.2 LUFS, -2.4 dBTP (measured on the MP4). Cover t=1.6 s.
- Render checkpoint posted 21:22 UTC with review passed, cover, caption, 6 hashtags -> approved (next_step null). Nothing queued or posted from here.
