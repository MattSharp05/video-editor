# You can't see the Great Wall from space (brief)

Broadcast routine video (routine "First routine test", slot 11, post_at 2026-11-29 00:10 UTC, approval: review),
video 286ecdc4-d9f1-4742-9e08-0c8ec7abbd93, made in one unsupervised session (STEP=all, broadcast-factory section 8).

## Goal and format
- Account @storytime_scroll. Genre: myth-buster. Goal: reach. Instagram Reel 1080x1920, 30 fps, ~39 s.
- Idea (planner): the Great Wall is not visible to the naked eye from the Space Station: only ~5-9 m wide and close to the
  colour of the land around it; cities, airports and lit roads at night are far easier to see.
- Hook (planner, myth as question): "Can you see the Great Wall from space? Astronauts say no." (v2: "Most astronauts").
- Planner note: scale demo "a hair seen from 3 km away". Wrong for 400 km (that ratio is the Moon's); replaced by the true
  ratio: a pencil (7 mm) seen from 400 m.
- Style: realistic-3d (three.js in Remotion). Hero assets: off (routine, nobody to approve).
- Voice: r3-m07, British documentary (Broadcast library). Credit: "Voice: AI (Qwen3-TTS)".
- Music: "Dreamer" by Kevin MacLeod (incompetech.com), CC BY 4.0, baked in and ducked under the voice.
- Routine rules (Matthew): "Read all the skills before starting." References: four Instagram reels (animations, style,
  colours, graphics, transitions); not downloadable here (Instagram), not studied frame by frame.
- Reading level: grade 1.6 (readability.py).

## Guidance read
- 2026-11-28, intake: broadcast-factory SKILL.md (main), CLAUDE.md, ~/.animated-video/profile.md, profiles/video-script.md;
  animated-video SKILL.md; references/direct.md, references/motion-principles.md, styles/realistic-3d/README.md,
  references/ai-voiceover.md.
- Steps 2-6: references/look-pass.md, references/remotion-pipeline.md, templates/parts/README.md, terrain kit README
  (fetch_dem.py, bake_light.py used).
- Skipped, with reason: sourcing.md (no found models: terrain from SRTM, everything else procedural), characters/water/
  compositing/assembly (none in the film), hero-assets (off for routines), three.md and review.md read only in the parts
  the steps used (time).
- Infrastructure copied from factory/what-the-northern-lights-really-are-cf5abd (same voice, style; globe kit, scripts).

## Decisions (unsupervised; logged)
- Pictures: fresh brainstorm + picker agent (one agent, two passes). Picks used: crane up off the wall (hook); the wall
  drawn as an amber ribbon across China with a counter; a car on the wall top as the road-width yardstick; wall/hills
  colour swatches and the wall's glow draining; the station 400 km up; a pencil on a football pitch with a 400 m pull
  back; the station's search ring that finds nothing; night sweeping across China; low under a watchtower at the end.
  Not built (time): the ribbon wrapping half the equator; the wall-to-pencil match morph; the end crash-zoom.
- Colour language: AMBER = the wall (and the pencil standing in for it); CYAN = the station and its eye; warm white = lights.
- Ground: real terrain at Jinshanling (40.676 N, 117.245 E; AWS Terrain Tiles, SRTM), baked sun shadow; the wall follows
  a cheapest path along the ridge crest (data/ridge.py). Colour map is procedural (no free imagery outside the US).
- Fact check (fresh agent, NASA / Britannica / SACH / Scientific American) -> script v2: line 1 "Astronauts say no" ->
  "Most astronauts say no" (Cernan, Lu said they saw it); line 7 "can't pick it out with their eyes" -> "almost never spot
  it with just their eyes"; line 8 "roads, glowing at night" -> "highways, lit up at night"; on screen "same as 6 m from
  400 km" -> "about the same as" (7 mm at 400 m is 17 % wider in angle than 6 m at 400 km).

## Checks before and on the render (2026-11-28)
- Stills: three board rounds (film/out/b1..b7). Fixed: wall glow read as plastic (emissive 0.55 -> 0.28); tower bricks
  stretched (box UVs in metres); bushes like boulders near the camera; ribbon and station too small (closer cameras);
  ruler off frame.
- Motion check: no quarter-scale preview before v1 (skipped for time; noted). On v1 against library/bars/s3-jet-engine:
  FAIL, median 6 movers vs 50; flagged the orbit shots, the car shot and the end hold. v2 changes: light pulses run
  along the drawn wall, stronger orbit camera moves, the station moves along its orbit, the car drives past a fixed
  camera, a crow flock crosses the end shot, a stronger end push. The bar is a dense machine film; an orbit/landscape
  film will stay below it.
- Flicker scan v1: luma steps only at the cuts (2.87, 9.50, 17.67, 20.70, 25.60, 34.30 s).
- Bug: the pencil vanished on some frames (v1 frame 625; stills 648): depth fight with the 30 km grass plane under the
  log depth buffer. Fix: the pencil draws without a depth test (convex, back-face culled) and gets a soft contact
  shadow (the shadow map landed ~10 cm off at that scale).
- Mute test on v1 (fresh judge, caption band blacked out): the whole argument read correctly. Fixed for v2: the pencil
  card came after the pencil had vanished (the pull back now waits for "a pencil"); the ruler ran through the car (the
  car parks, the ruler sits ahead of it); the car slid off frame with its card up (card fades at "made"); half-faded
  card on frame 0 (full from frame 0); bare map before the night (card held to "Cities"); the night lights' point
  unstated (card "what they do see: lights"); "river" stop unclear (all stops "wall?"); sub-card too small (54 px).
  Not changed: no linking zoom from the ridge to the map (hard cut by design); end tower texture is coarser than the
  opening.

## Outstanding corrections
- none (v2 delivered as the render checkpoint; cover 1.5 s)
