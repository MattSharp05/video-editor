# How a game controller feels your thumb and shakes back (sci-game-controller)

Status: v1 in progress (2026-12-18), not posted. Blender science run 4; `lab/blender-science-run/run4.md` wins over older pages.
Made unsupervised: every decision is logged here with its reason; fresh judge agents stand in for Matthew.

## Goal and format
- Reach. Reel 1080×1920, 30 fps, 55-62 s, captions on. Voice Kokoro `am_michael`, directed line by line. Music "Floating Cities"
  (Kevin MacLeod, CC BY 4.0). Same 3D style as the earlier science films; bright, rich colours; a 3rd grader can follow it.
- Go deep inside: follow the thumb's message from the stick to the chip and out to the game, then the game's message back to the
  motors and the weights, and out again to the hands.

## The idea (one sentence)
The controller never feels the crash: your push goes in as numbers, and the game sends a message back that spins a lopsided weight.

## Colour language (one colour per part, all film)
Yellow shell; blue sticks; coral buttons; lime arm = left and right; cyan arm = up and down; violet board; gold metal fingers;
copper weights; PINK light = the thumb's message (and the player's pink car); ORANGE light = the game's message back (and the
orange blocks it crashes into). Sets: aqua room, lilac inside the controller.

## Showpiece shots (named with the shot list, before the build)
| Shot | Time | What goes past the keyboard film |
|---|---|---|
| s04 under the stick | 8.5 s | The cap lifts off a working gimbal: two crossed yokes with exact slots, both turned by one push. |
| s09 the sliding finger | 20.3 s | Macro: a sprung gold finger on a resistive strip; its glow is computed from where it stands on the strip. |
| s10 the number | 23.0 s | Pink light runs over the board into the chip; a glowing number counts 128 to 255 and leaves as rings. |
| s15/s16 the lopsided weight | 37.9 s | The copper half-moon weight spinning; end on, an arrow shows the heavy side tugging the handle round. |
| s12 inside the game | 31.0 s | The camera flies into the TV: a real little 3D world behind the screen, where the toy car smashes the blocks. |

## Decisions (made unsupervised, 2026-12-17 and 18, each with its reason)
| Decision | Chosen | Why |
|---|---|---|
| Structure | `mystery-explanation-payoff` | The hook's contradiction (it shakes but never feels) is the mystery; the payoff line answers it in one breath. |
| Hook | H1 "Your controller shakes when you crash in a game. But it never feels the crash." with V1 (hands, TV, crash) | Hook judge: H1 10/12; H2 scored 11 but gives the answer away in the first line. |
| Crash on a TV | A toy car on a TV, not a car in the room | Hook judge: a car in the room reads as a remote-control car. |
| Game world | Built in 3D in a box behind the screen, ground tilted back 17° | Lets the camera fly into the game (s12); the tilt makes the track face the player like a game camera. |
| Sensors | Sliding-finger strips (potentiometers), magnets mentioned in the caption | Most controllers in the research use them; line 12 covers other parts honestly. |
| Motors | Short wide cans, shaft down the handle, big weight left, small right | Matches the teardowns in research (F25-F29). |
| Hands | Blender Studio CC0 hand, grip found by a scored search (`hopt.py`), not by eye | Two hand-posed attempts put the palms on top; the search scores skin inside the plastic, fingers under, thumb on top. |
| Line 12 picture | The motor slides out; a flat buzzer with a sliding bar takes its place | Shows "other parts" without naming brands. |
| Script length | Cut 9 words (lines 3, 6, 10, 12) | First take 63.7 s; run4: over 62 s, cut words, not pauses. Now 60.8 s. |

## Hooks
| Id | Technique | Spoken | Score |
|---|---|---|---|
| H1 (picked) | contradiction | Your controller shakes when you crash in a game. But it never feels the crash. | 10/12 |
| H2 | hidden mechanism | When your game controller shakes, two lopsided weights are spinning inside its handles. | 11/12, gives the answer away |
| H3 | counter-intuitive | Your game controller is made lopsided on purpose. That is how it shakes your hands. | 8/12, fails |

Pictures: V1 subject alive (hands, TV, crash; picked), V2 shell turning see-through, V3 macro on the weight. All nine pairs in `hooks.json`.

## Guidance read (2026-12-17 and 18)
`lab/blender-science-run/run4.md`, `run2.md`, `README.md`, `PARALLEL.md`, `results.md`; the keyboard film's `brief.md` and code (reference copy);
`~/.video-script/profile.md`; video-script `SKILL.md`, `references/research.md`, `plan.md`, `hook-types.md`, `order.md`, `ear-rules.md`,
`pacing.md`, `script-review.md`, `explainers.md`, `picture-first.md`, `direct.md`; animated-video `SKILL.md`, `references/ai-voiceover.md`,
`motion-principles.md`, `sourcing.md`, `review.md`, `characters.md`, `look-pass.md`, `styles/realistic-3d/README.md` and its `reference/`
pages (`look.md`, `moves.md`, `procedural.md`, `story_format.md`).

## Direction, line by line
<!--direction-->
<!--/direction-->

## Render times
<!--times-->
<!--/times-->

## Checks
Contact, measured on the built scenes with no render (`film/contact.py`: BVH gap, crossing faces, ray-parity inside test;
results in `film/out/contact/`). A single "inside" vertex with zero crossing faces is a ray artifact and is ignored.
| Where | Pair | Measured | Change |
|---|---|---|---|
| s03 5.4-8.5 s | left thumb / stick cap | gap 0.35-0.44 (hovering), never inside | Hand drop `RIDE_DROP` → gap 0.09-0.11 all shot, nothing inside |
| s03 | left hand / shell | 455-460 vertices up to 0.13 deep | The grip's squeeze where fingers wrap the handle (was 580 before the thumb drop); left |
| s09 20-23 s | metal finger / strip (open surface, unsigned) | gap 0.014 every frame, 0 crossing | none needed |
| s12 31-32 s | car body / blocks | 0.37 short of the blocks when they burst | wall moved 0.36 toward the car → 0.012 on the hit frame |
| s15 38-40 s | weight / shaft; weight / motor body | 0.0017 (mounted); clears the motor by 0.12 | none needed |
(further checks filled in as they run)

## Blender lessons
- Pose a rigged hand by scoring, not by eye: evaluate the posed mesh against the object's own distance function (skin inside the
  plastic, fingertips touching, palm under, thumb on top) and random-search the grip; a 10 000-step search took seconds. `hopt.py`,
  and `handplot.py` draws shaded point views of the result with no render at all.
- A "world inside a TV" needs a closed box behind the screen, normals in, sky emission inside and the room's colour on the back faces;
  and the room's back wall must sit behind the box, or the screen shows the wall.
- See-through plastic over a coloured set takes the set's colour: yellow over teal reads green, over peach reads orange. A lilac set
  keeps the yellow shell and the copper weight apart. Reflections of the big key light in a curved clear shell read as a white rod:
  let only the fill show in glossy rays for those shots.

## Shared-tool changes
None so far.
