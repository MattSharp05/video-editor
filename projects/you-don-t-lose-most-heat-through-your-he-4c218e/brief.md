# You don't lose most heat through your head

Broadcast video 4c218ebc-d60b-49c0-b7aa-c9116f9f8b16, routine "Routine Test Dec2nd - Dec5th" (slot 14,
post_at 2026-12-03 14:00 UTC, approval auto, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: myth-buster. Length target 30-40 s (planner: 20-45 s).
- Idea: Myth: you lose most of your body heat through your head. Fact: your head is about 10% of your skin,
  and it loses about that share. The myth came from a 1950s US Army test where people wore warm arctic suits
  but no hats, so of course heat left through their heads.
- Hook (planner): "Your hat isn't saving most of your heat."
- Concrete numbers: the claim (a 1970 US Army field manual: 40-45% through the head) vs the fact (head ~10% of
  skin, ~10% of heat lost; Pretorius et al. 2006). Bare legs: ~35% of skin.
- Audience: curious scrollers, general public; grade-3 reading level.
- Style: realistic-3d (three.js route in Remotion: glossy objects, amber-gold highlights on a dark stage).
  Hero assets: off (routine, nobody to approve).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Half Mystery" by Kevin MacLeod, credit: Music: "Half Mystery" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": glow/lift on the key word instead, as the sibling films did).

## Guidance read
- 2026-12-03 steps 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, styles/realistic-3d/README.md, references/look-pass.md.
- 2026-12-03 steps 3-6: references/ai-voiceover.md, references/review.md (full). Not read: references/remotion-pipeline.md,
  templates/parts/README.md, references/three.md, real-sfx studio-sound.md (film started from the sibling routine film
  factory/your-blood-is-never-blue-95f2be: kit, render scripts, captions, mix.py; nothing sourced: mannequin, garments,
  tiles and particles are procedural primitives).

## Steps (2026-12-03, one session)
- idea, script v1, style, visuals posted (all auto-approved). Script v1 as posted had four lines the fact-check then
  reworded (l03/l04 "about one tenth" -> "less than one tenth", l08 "the heat" -> "most heat", l09 "way more" ->
  "more heat"); the VO, captions and film use the corrected lines (script.md).
- Pictures: brainstorm and picker by fresh agents. Picks: one capsule mannequin on a dark stage shedding amber heat
  particles per body part (counts by real skin share: head 7%), hat on but still leaking, the claim as a swollen head
  plume, the body bursting into 100 tiles (7 gold head tiles), equal heat per tile, the arctic suit inflating with the
  head bare, heat-camera view, coat + shorts with bare legs blazing, hat on + cover up, MYTH BUSTED.
- Visual language: amber-gold = heat leaving bare skin (the lead); grey = the myth/claim; ice blue = cold/1950s test;
  olive = the arctic suit; navy = coat; red knit = the hat.
- VO: r3-m02 cloned per line (vo/l01..l10.wav, vo/assemble.py -> vo/vo.wav, 32.4 s incl. tail), aligned to
  film/src/words.json (transcript matched the script word for word; "nineteen-fifties" -> "1950s").
- Sound: film/sound/mix.py, CC0 cstack library + VO + Half Mystery ducked (7.5 dB, as the sibling), 15 cues (4.6/10 s).

## Checks (2026-12-03)
- Fact-check: fresh agent, before the VO was final (table in script.md).
- Stills: 4 rounds (labels off-frame, translucent body, close-up framing, head under the caption band).
- Probe: ~1 s/frame at CONC=3 (chunks ~5 min each); v1 full render 20 min.
- v1: flicker scan found a 3-frame bounce at 25.0 s (the arctic suit fading translucent over the glowing body) -> suit
  now deflates by scale, no fade. Motion readout v1: median 21.5 movers/s; under 6 at 7-9 s, 12 s, 27 s -> grid
  breathes and head tiles lift, camera orbits during the grid and the legs beat.
- Mute test on v1 (fresh judge, caption band blacked): recovered the hat-still-leaking idea, the 40-45% claim struck,
  head < 10% of skin and of heat, the 1950s test with the suit and bare head, bare legs ~1/3, MYTH BUSTED. Fixed:
  head under the caption band in full shots (camera aims higher), "100 TILES = ALL YOUR SKIN" card, no card gap
  between skin and heat, "HEAT CAMERA VIEW" for the thermal switch, "NOW: COAT, NO HAT, SHORTS" for the shorts beat,
  "HAT ON" / "HAT ON + COVER UP" for the takeaway, tile residue on the re-formed body.
- v2 full render 18 min at CONC=3; 32.4 s, 973/973 frames, 29 MB, -14.1 LUFS, -2.2 dBTP (proxy 5.8 MB).
  Flicker: one step at 25.4 s (suit deflating). Motion readout v2: median 15 movers/s; under 6 at 7, 9, 15, 28, 29 s
  (reported in the review notes, not redesigned: slot deadline 14:00 UTC).
- Render checkpoint posted 2026-12-03 ~12:10 UTC: review passed with 3 notes, cover t=1.5 s (hat on, HAT ON · STILL
  LEAKING), caption in caption.md, 6 hashtags. Broadcast answered approved, next_step null.
- Open: Broadcast's script output still holds the pre-fact-check v1 wording of l03/l04/l08/l09 (the film uses the
  corrected lines).
