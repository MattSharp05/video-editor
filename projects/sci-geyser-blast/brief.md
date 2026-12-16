# How a geyser blasts (sci-geyser-blast)

Status: in production (2026-12-16). Film 3 of 3 in the Blender science run; read `lab/blender-science-run/README.md` first.
Made unsupervised: every decision is logged here with its reason.

## Goal and format
- Reach. Reel 1080×1920, 30 fps, about 60 s, captions on. Voice Kokoro am_michael, directed line by line.
- Third-grade reading level. Not the same territory as `s4-sinkhole` (underground rock dissolving): this one is water,
  heat and pressure.

## The idea (one sentence)
Deep underground, the weight of the water above keeps the water below from boiling even when it is hotter than
boiling, until a little steam pushes some water out, the weight drops, and the whole pipe boils at once.

## Seed angle (the script step decides; check every fact first)
- Hook direction: the column already blasting into the sky, tourists tiny at its foot for scale (unbranded, no real
  people). The surprise: the water down there is hotter than boiling and still isn't boiling.
- Chain to verify in research: hot rock heats water in a narrow underground pipe → the water above presses down, so the
  water below can get hotter than boiling without boiling → bubbles near the top push a little water out → the
  pressure drops → the super-hot water turns to steam all at once and blasts out → the pipe refills and the wait
  starts again. An everyday comparison for the pressure idea (a shaken bottle is the cliché; find a better one, and
  check its steps match). "That's why" can end on a famous geyser's real timing, only from approved claims.

## Blender technique to push (log what it took)
- **Simulation**: the eruption column as a liquid sim (Mantaflow) or geometry-nodes particles, with a volumetric steam
  cloud; baked once, seeded; measure bake time and memory on the Mac before committing.
- **The cutaway pipe** opened in place: rock layers, the narrow pipe, water coloured by temperature, the first bubbles,
  the flash-boil travelling down the pipe.
- The same wide view at the end: the pool quiet again, slowly refilling.

---

## Decisions (made unsupervised, 2026-12-16, each with its reason)
| Decision | Chosen | Why |
|---|---|---|
| Hook | "This blast starts with hot water that can't boil yet. Something is holding it down." over a column already roaring | A fresh judge picked this pair of three (10/12). It asked for "yet" and for no card over the column; both done. |
| Thread | Water held down by water: blocks of water stacked in the pipe, matched by books on a balloon. Both come off at the trigger, and the blocks return at the end | Picked by me from a fresh brainstorm agent's list, not by a separate picker agent (a deviation). |
| Colour | Blue = water, amber = hotter than boiling, white = steam, dull red = hot rock | First build had red-orange water over glowing veined rock; the board judge read it as lava. |
| Number | Voice "two hundred forty-four degrees", card "244°F" | "Fahrenheit" costs a second; the unit is on the card. |
| Not said | Minutes between eruptions, steam share, side chambers, 199°F | Qualifications that don't fit the voice: they are in `caption.md`. |
| Wrong guesses | A cork and a boulder land on the vent and are thrown off | Says "no lid does this" before showing what does. |
| Water level in s12 | The probe shot starts below the surface | That line names Old Faithful, whose resting water stands about 7 m below the rim. Showing that low level confused two judges; starting underwater is true and shows no level. |
| Counter | Climbs from 199 to 244°F | 199°F is where water boils at Yellowstone's height, so the count starts at something true. |
| Pipe | Wider than life, smooth and single | Reads on a phone; the real ones are narrow irregular cracks. Noted in the caption. |
| Eruption | Baked Mantaflow steam + geometry-nodes droplets on closed-form paths | The gas sim gives the cloud its billow; droplets need no bake and re-time with the voice. |
| Engine | Cycles on Metal: 32 samples, 16 in the steam shots, denoised | EEVEE was about 4x faster in the steam test but looked blue and flat. |
| Music | Floating Cities, Kevin MacLeod, CC BY 4.0 | The one track on the profile's allowed list. Credit in `caption.md`. |
| Second script review | Not run | Round one had no blocking finding. Of its 3 major and 5 minor points, four were acted on and four minor ones left ("boiling pot", spoken "Fahrenheit", "what often sets it off", "than water"). |

Shared tools: `voice.py` takes extra spoken numbers from `pace.json` (`heardNumbers`, one line, backward compatible);
`mixlib.py` is the popcorn session's version from commit ce659cc.

## Guidance read (2026-12-16)
- Script: video-script SKILL, research, plan, structures.json, hook-types (.md, .json), order, ear-rules, pacing, explainers, picture-first, script-review.
- Style: the 3D shorts kit's SKILL, look, story_format, moves, procedural (first part only); `projects/sci-giraffe-drinks/brief.md`; the popcorn film's source and brief.
- Film: animated-video SKILL, direct, motion-principles, realistic-3d README, look-pass, water, assembly, sourcing (first part), ai-voiceover, review; studio-sound.
- Voice: tones.json, sample-script.json, the am_michael entry. Profiles: animated-video, video-script.
- On the README's list but not read: remotion-pipeline, families, parts README, styles README, `lab/blender-test/scene.py`, the video-edit profile (the shared Blender tools replaced the Remotion route).

## Direction, line by line
Voice: Kokoro am_michael (free, local). "Heard right" is a speech-to-text check, not a listen.
<!--direction-->
<!--/direction-->

## Render times (Mac mini, M5 Pro)
<!--times-->
<!--/times-->
