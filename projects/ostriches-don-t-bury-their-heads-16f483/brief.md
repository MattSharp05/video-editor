# Ostriches don't bury their heads

Broadcast video 16f483a7-842a-434f-afb7-663703c75d53, routine "Routine Test Dec2nd - Dec5th" (slot 19, post_at
2026-12-03 23:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: myth-buster. Length target 20-45 s.
- Idea: Myth: scared ostriches bury their heads in the sand. Fact: they would suffocate. Ostriches dig shallow nests
  in the ground and lower their heads to turn their eggs with their beaks; from far away it looks like the head is
  underground. A scared ostrich runs, at up to 70 km/h.
- Hook (planner): "No ostrich has ever hidden its head in sand."
- Audience: general scrollers who like animal facts; grade-3 reading level.
- Payoff on screen: the head comes up out of the nest hole with an egg turned; the speed counter climbs to 70 KM/H.
- Style: realistic-3d (three.js route in Remotion): glossy figurines on a dark stage, amber-gold highlights (as the
  sibling routine films). Hero assets: off (routine). Everything procedural (ostrich, nest, eggs, sand).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Envision" by Kevin MacLeod, credit: Music: "Envision" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights, word-by-word captions at top with the key word lifted/glowing (no boxes, as the sibling films).
- Base: copied from factory/the-dog-who-waited-10-years-cf88b6 (kit, render scripts, captions, mix.py).

## Guidance read
- 2026-12-03: broadcast-factory SKILL.md (main), styles/realistic-3d/README.md (first 80 lines), the sibling films'
  brief.md (dog, velcro) for render timings and open issues, references/ai-voiceover.md (setup line), references/review.md
  (full). Not read: direct.md, motion-principles.md, look-pass.md (film started from the sibling routine film's kit,
  render scripts, captions and mix.py; the look follows the sibling films).

## Pictures
- One stage, one bird: a glossy black-and-cream figurine ostrich (procedural, src/ostrich.ts: ellipsoid body, tube neck
  rebuilt per frame, 2-bone legs with the ankle bending backward, gait from the run phase) over a sand lathe that morphs
  mound (myth) -> flat -> nest bowl (src/world.ts groundH).
- Beats: head in a sand mound (MYTH) -> the sand goes see-through, the head pulls out (NO AIR DOWN THERE) -> pull back,
  the mound sinks, a gold ring marks the spot (THE NEST) -> a foot scrapes, sand sprays, the bowl forms (A SHALLOW HOLE)
  -> 7 eggs appear -> head dips in, one egg rolls over and glints (TURNING THE EGGS) -> CUT far and low: the rim hides
  the head (FROM FAR AWAY... / ...LOOKS BURIED) -> a predator's shadow sweeps over, head snaps up -> CUT on "It runs":
  tracking shot, pebbles and amber dashes stream past, dust, counter 0 -> 70 KM/H -> camera brakes, the bird runs into
  the dark ("and gone").

## Steps (2026-12-03, one session)
- idea, script v1, style, visuals posted (all auto-approved).
- VO: r3-m02 cloned per line (vo/l01..l09.wav, vo/assemble.py -> vo/vo.wav, 27.4 s incl. tail), aligned to
  film/src/words.json (transcript matched the script word for word; "70" as digits).
- Sound: film/sound/mix.py, CC0 cstack library + VO + Envision at -5 dB (music stem -25.2 LUFS vs voice -12.7), 23 cues.
- Stills: 5 rounds (eggs invisible: an orange emissive matched the sand, then hidden under the stage floor disc, which
  now has a hole for the nest; nest too big for the frame; close egg shot blocked by the neck; run framed off-left).
- Checks before the render: no fresh-agent board or mute stills pass and no quarter-scale motion check (the 3D canvas
  renders at full size regardless, as the sibling films measured); the mute test and motion readout run on the full cut.

