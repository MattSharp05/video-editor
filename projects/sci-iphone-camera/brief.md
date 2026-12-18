# How an iPhone camera catches a picture (sci-iphone-camera)

Run 4 of the Blender science films (`lab/blender-science-run/run4.md`, which wins over older pages). Matthew's idea:
"I'd love to see the inner workings of an iPhone camera." Made unsupervised on 2026-12-18; fresh judge agents stand in
for him.

## Goal and format

- Reach, 1080x1920, 30 fps, 55–62 s, Reels/TikTok/Shorts. Under 50 MB.
- Same look and sound as the earlier films: Blender 3D (Cycles), Kokoro `am_michael`, music "Floating Cities"
  (Kevin MacLeod, CC BY 4.0, credited in the caption). Bright colours, no black sets.
- 3rd-grade wording, complete sentences, no rhetorical questions after the hook; no line over 170 wpm.

## The idea (one sentence)

An iPhone's camera chip only measures how much light lands on each of millions of tiny buckets; lenses moved by a
magnet motor make the picture, and tiny red, green and blue windows let the phone work out the colours.

## Showpiece shots (named before the build)

1. **s03, the exploded camera**: the whole camera module drifts apart into its real layers (sapphire cover, seven
   lenses in their barrel, leaf spring, copper coil, pink magnets, base, filter, chip, flex cable); each part lights
   up as it is named.
2. **s05, the seven-lens cutaway**: the barrel is cut in half; yellow and green light from the duck bends at every
   lens surface. The rays are traced with Snell's law through a seven-element design (`film/optics.py`,
   `film/design_lens.py`), so the bends and the crossing are real optics, not drawn curves.
3. **s10, the voice-coil motor**: power runs into a 66-turn copper coil, the coil glows, and the lens stack rides up
   between the pink magnets on its spring; the rays' meeting point slides onto the chip (s11).
4. **s13, the dive into the chip**: from the whole chip down to a field of tiny buckets (pixels), each a white cup
   under a microlens dome.
5. **s17, the colored windows**: red, green and blue glass windows drop onto the buckets in 2x2 blocks (twice as many
   green), and the light through each one is filtered.

## Decisions (made unsupervised, each with its reason)

- Hook H1 x V1 (judge's pick, `film/hook_pick.json`): "Your iPhone takes color photos. But its camera chip can't see
  color!" over the garden phone that whips into a gray duck on the chip. The judge warned the chip duck must be upside
  down to agree with line 4, so it is.
- Subject: the Poly Haven rubber duck (CC0) on a lawn, because a yellow duck on green grass makes the colour story
  obvious, and the photo the phone "takes" is a real render from the main lens's position (`photo` shot).
- Grass: the Poly Haven grass clumps read black in the sun (dark seed spikes), so the lawn is our own 70,000 bright
  blades (`models.lawn_blades`); the Poly Haven flowers stay as the backdrop.
- No evidence or limit line (qa.py warn order.required): the film is at 61.3 s with the voice; a limit line would push
  it over 62 s. The limits (guessing makes colour errors; real phones blend several frames) go in the caption.
- Lens: Apple publishes no prescription, so the seven elements are ours, optimised until a duck 300 mm away focuses to
  a ~0.1–0.2 mm spot with no surfaces touching. Shown as "like" an iPhone 14 Pro main camera, not a copy.

## Hooks

See `hooks.json` (3 verbal x 3 visual, scores, promises) and `film/hook_pick.json`.

| id | technique | line | score |
|---|---|---|---|
| H1 | contradiction | Your iPhone takes color photos. But its camera chip can't see color! | 10 (picked) |
| H2 | counter-intuitive | Inside your iPhone's camera, every picture lands upside down. | 9 |
| H3 | gap question | Why does your iPhone's camera need millions of tiny colored windows? | 9 (sent back: a question) |

Visual: V1 (picked) garden phone, tap, whip inside to the gray duck; V2 extreme lens close-up; V3 exploded view.

## Guidance read (2026-12-18)

- `lab/blender-science-run/run4.md` (in full), `README.md`, `PARALLEL.md`; the keyboard film's `brief.md` (lessons).
- video-script: `SKILL.md`, references `research.md`, `plan.md`, `structures.json`, `hook-types.md` and
  `hook-types.json`, `order.md`, `ear-rules.md`, `pacing.md`, `explainers.md`, `script-review.md`, `picture-first.md`.

## Direction, line by line

<!--direction-->
<!--/direction-->

## Render times

<!--times-->
<!--/times-->

## Checks on v1

(filled in at the checks phase)

## Blender lessons

(filled in as they come)
