# How a geyser blasts (sci-geyser-blast)

Status: v1 delivered (2026-12-16). Film 3 of 3 in the Blender science run; read `lab/blender-science-run/README.md` first.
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
| # | Tone | Role | Line | Stress | Direction | Speed | Pause before / after (s) | Length (s) | wpm | Heard right |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | hook | hook | This blast starts with hot water that can't boil yet. Something is holding it down. | can't boil yet, holding it down | Quick and wide-eyed; land on "can't boil yet", then drop close and low for "holding it down". | 0.923 | 0.0 / 0.12 | 5.25 | 171 | yes |
| 2 | question | rest | What could hold down water that hot? | that hot | A real question: slow, lift on "that hot", let it hang. | 0.82 | 0.05 / 0.25 | 2.65 | 158 | yes |
| 3 | explain | parts | Look under this geyser. There's a narrow pipe, full of water. | narrow pipe | Two beats, like lifting a lid; small voice on "narrow". | 0.828 | 0.0 / 0.15 | 4.04 | 164 | yes |
| 4 | explain | mechanism | Far below, hot rocks heat the water. | hot rocks | Low and steady, warm on "hot rocks". | 0.882 | 0.0 / 0.15 | 2.6 | 161 | yes |
| 5 | explain | mechanism | But the water above is heavy. It squashes bubbles, like books on a balloon. | heavy, books on a balloon | Lean on "heavy"; a small smile on "books on a balloon". | 0.845 | 0.0 / 0.15 | 5.09 | 165 | yes |
| 6 | explain | mechanism | The deep water gets hotter than boiling, but doesn't boil yet. | hotter than boiling | Climb through "hotter than boiling", then flat and stubborn on "doesn't boil yet". | 0.875 | 0.0 / 0.15 | 3.92 | 168 | yes |
| 7 | explain | evidence | Inside Old Faithful, it can hit two hundred forty-four degrees. | two hundred forty-four | Slow down for the number and give each part its own weight. | 1.164 | 0.0 / 0.15 | 3.77 | 159 | yes |
| 8 | question | rest | So what sets it off? | sets it off | Hushed and quick, then hold the silence. | 0.82 | 0.05 / 0.25 | 1.61 | 186 | yes |
| 9 | explain | mechanism | A few bubbles rise, and push some water out. | push some water out | Light and playful; a shove on "push some water out". | 0.82 | 0.0 / 0.15 | 3.27 | 165 | yes |
| 10 | explain | mechanism | Now there's less weight pressing down. | less weight | Let go, like setting down a heavy bag. | 0.831 | 0.0 / 0.15 | 2.25 | 160 | yes |
| 11 | explain | mechanism | So some hot water turns to steam, deeper and deeper. | steam, deeper and deeper | Snap "turns", then step down and down on "deeper and deeper". | 0.853 | 0.0 / 0.15 | 3.69 | 163 | yes |
| 12 | explain | mechanism | Steam needs hundreds of times more room. So up goes the water! | hundreds of times, up | Swell through "hundreds of times"; a tiny stop, then launch "up". | 0.858 | 0.0 / 0.15 | 4.36 | 165 | yes |
| 13 | explain | evidence | Old Faithful shoots up about a hundred thirty feet. | hundred thirty feet | Proud, head back, looking up at it. | 0.866 | 0.0 / 0.15 | 3.37 | 160 | yes |
| 14 | explain | limit | Soon it runs low on water or heat, and stops. | and stops | Let the energy drain out; full stop on "stops". | 0.824 | 0.0 / 0.15 | 3.77 | 159 | yes |
| 15 | explain | limit | Then the pipe refills, and heats up again. | heats up again | Calm, a slow breath in, a hint of trouble on "again". | 0.82 | 0.0 / 0.15 | 2.9 | 166 | yes |
| 16 | payoff | payoff | A geyser is water, held down by water. Until a little spills out. | held down by water, a little spills out | Slow and certain; stop; then quiet and sly on "Until a little spills out". | 0.82 | 0.23 / 0.2 | 5.59 | 140 | yes |
<!--/direction-->

## Render times (Mac mini, M5 Pro)
<!--times-->
| Shot | Engine | Samples | Frames rendered | s/frame | Scene build (s) | Minutes |
|---|---|---|---|---|---|---|
| s01 | cycles | 16 | 50 | 18.77 | 1.0 | 15.7 |
| s02 | cycles | 32 | 63 | 3.81 | 0.2 | 4.0 |
| s03 | cycles | 32 | 48 | 2.48 | 0.8 | 2.0 |
| s04 | cycles | 32 | 87 | 2.48 | 1.1 | 3.6 |
| s05 | cycles | 32 | 57 | 1.65 | 1.0 | 1.6 |
| s06 | cycles | 32 | 69 | 3.01 | 0.8 | 3.5 |
| s07 | cycles | 32 | 82 | 2.64 | 0.3 | 3.6 |
| s08 | cycles | 32 | 69 | 2.69 | 0.2 | 3.1 |
| s09 | cycles | 32 | 89 | 1.97 | 0.2 | 2.9 |
| s10 | cycles | 32 | 81 | 2.67 | 0.3 | 3.6 |
| s11 | cycles | 32 | 41 | 3.25 | 0.2 | 2.2 |
| s12 | cycles | 32 | 50 | 2.77 | 0.3 | 2.3 |
| s12b | cycles | 32 | 69 | 2.71 | 0.2 | 3.1 |
| s13 | cycles | 32 | 56 | 4.02 | 1.1 | 3.8 |
| s14 | cycles | 32 | 49 | 3.14 | 0.3 | 2.6 |
| s15 | cycles | 32 | 53 | 2.73 | 1.1 | 2.4 |
| s16 | cycles | 32 | 31 | 2.01 | 0.2 | 1.0 |
| s16b | cycles | 32 | 41 | 2.80 | 0.2 | 1.9 |
| s17 | cycles | 32 | 84 | 2.89 | 0.4 | 4.1 |
| s18 | cycles | 32 | 31 | 3.02 | 1.0 | 1.6 |
| s19 | cycles | 16 | 92 | 2.18 | 0.1 | 3.4 |
| s20 | cycles | 16 | 44 | 1.70 | 1.2 | 1.3 |
| s21 | cycles | 16 | 54 | 4.36 | 1.0 | 3.9 |
| s22 | cycles | 16 | 102 | 4.34 | 1.1 | 7.4 |
| s23 | cycles | 16 | 79 | 3.44 | 1.1 | 4.5 |
| s24 | cycles | 16 | 39 | 5.00 | 1.0 | 3.3 |
| s25 | cycles | 32 | 94 | 2.70 | 0.9 | 4.2 |
| s26 | cycles | 32 | 51 | 2.39 | 0.3 | 2.0 |
| s27 | cycles | 32 | 56 | 1.92 | 1.0 | 1.8 |
| s28 | cycles | 32 | 49 | 2.77 | 0.2 | 2.3 |
| s29 | cycles | 16 | 82 | 1.47 | 1.3 | 2.0 |
| **All** | | | 1942 | 3.23 | | **105** |
<!--/times-->

Simulation bakes (Mantaflow gas, once each, seeded): eruption column, resolution 200, 330 frames: 568 s and 4.6 GB of
cache; one drop turning to steam, resolution 120, 110 frames: 17 s, 65 MB. Trial columns at resolution 112 took 72–105 s.
Steam close-ups, one full-size frame at 16 samples: 24–26 s with motion blur, about 9 s without (profiled while another
session was also using the GPU). s01 kept its blur; the other steam shots have none.

## Checks on v1
**Measured on the MP4:** 61.47 s, 1080×1920, 30 fps, H.264/AAC, 45.4 MB; −14.1 LUFS, true peak −1.8 dBTP; music 11.9 dB
under the voice while it speaks; 155 words a minute; every line transcribed back word for word; no flicker away from a
cut; motion check passed.
**Never listened to:** Claude can't hear. Please listen for the opening roar (0 s), the cork and boulder (5.6–7 s), the
water blocks and books (15.4–19.6 s), the glass lid (41 s) and the launch (43.3 s).

| Check | Result |
|---|---|
| Fact check | 35 claims researched, 22 approved. The 244°F and 130 ft figures were opened at the National Park Service by me; other quotes rest on the researcher. Two script lines were reworded as asked; small later trims to lines 4, 9, 11 and 13–15 were not re-checked by an agent. Scientists still debate the trigger (in the caption). |
| Board judge (before the fixes) | 8/14, not passed. Blocking: hot rock read as lava. Fixed that and most other points (trigger shown in the pipe, smaller first splash, a real shut-down, clearer drop demo, framing clear of captions). Not scored again. |
| Mute test, draft | Whole explanation recovered. Must-fix: the cork and boulder read as the cause; each now gets a red cross. |
| Mute test, full cut | Whole explanation recovered, no must-fix. Then fixed: the 130 FEET card sits at the pole's top, and the leftover hot water cools as the pipe refills. Those two shots (s22, s25) were checked by me on stills, not by a fresh viewer. |
| Render `qa.py` | 17 pass, 5 warnings, 2 fails, both explained. `sync.captions`: "down" and "deeper" are matched to the same word spoken just before; captions start on their own word by construction. `pace.segmentWpm`: the short question "So what sets it off?" measures 190 wpm. Warnings: first sentence ends at 3.4 s (aim 3), density 4.7 per 10 s at its peak, some cuts inside a clause, one early whoosh, no key words named. |

**Left as is:** the "NORMAL BOILING" label (20.5–23 s) is small and pale; a brighter version was queued but the lake film's
render had the GPU. The steam drop (40 s) can look like a flame at first. The side streams (52 s) look a little like tubes
on the rock. The spill and the lost weight are split by the balloon shot.

s22 and s25 were rendered twice; the table counts both.

## Blender lessons
**What Blender gave that three.js couldn't:** a steam cloud that really billows, lit and shadowed by the same sun as the
land; a cutaway with real rock relief, soft shadow and depth; thousands of water drops placed by one node group.

**What it cost and what went wrong**
- A wind force field, even a weak one, stopped the simulated jet dead. Tilting gravity gives the same lean and works.
- Mantaflow's VDB files start at the box's corner, not its centre: move the volume object back by half the box.
- Camera motion blur through a volume about triples the render. Turn blur off in steam shots and stretch the drops instead.
- `volume_step_rate` 5 and 2 volume bounces are enough for a big cloud. A little of the steam's own light (emission) keeps its shaded side from going grey.
- Set motion blur in any timing test the way the film does. Mine left it off and predicted 4 s a frame for shots that took 18.
- AgX turns bright red-orange emission into coral pink. For "hot" water use amber with little emission.
- Glowing veined rock reads as lava at once. Dark rock with a dull red glow, and a plain band around the pipe, doesn't.
- When one mesh is split in two for an opening, show a single uncut surface in the shots where it stays shut, or the seam shows.

**Keep:** one diorama class with time functions for water level, heat and foam, so 31 shots share one set; droplets on
closed-form paths (no bake, any frame renders alone); a quarter-size draft and a sound-off test before the full render.
