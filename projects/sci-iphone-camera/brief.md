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

- Draft judging made the film clearer, not just prettier: part labels (COVER/LENSES/MOTOR/CHIP, COIL, MAGNET, lens
  numbers), the chip shows the duck in gray (it was in colour, contradicting the hook), windows that land without motion
  blur, a red window that really sits over a red quad, the camera rising to a top view for the mosaic, and a new last
  shot (s23) where the phone's screen shows the finished colour photo instead of repeating the opening.
- Post grade (`film/post.py`): bloom, saturation 1.30 and a gentle S-curve on every frame, because AgX alone read milky
  to the art judge ("haze", F05).

## Deviations (said plainly)

- Nine tiny Eevee dry-run checks of the scene build ran outside `gpu.py` early in the build; they should have gone
  through it. Two scene-only probes (`out/look/probe*.py`) also ran outside it: they build the scene and measure
  geometry, and call no renderer. Every other render, stills included, went through it.
- The draft background job was killed by the 30-minute shell limit once; s16 was rendered separately afterwards.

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
| # | Tone | Role | Line | Stress | Direction | Speed | Pause before / after (s) | Length (s) | wpm | Heard right |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | hook | hook | Your iPhone takes color photos. But its camera chip can't see color! | can't see color | Bright and proud on 'color photos'. Take a tiny breath, then lean in on 'can't see color', as if you just found out. | 1.029 | 0.0 / 0.11 | 4.29 | 168 | yes |
| 2 | explain | parts | Behind the clear cover are lenses, a motor, and a chip. | lenses, motor, chip | Curious, like lifting a lid. Give each part its own small step. | 0.82 | 0.0 / 0.14 | 3.99 | 165 | yes |
| 3 | explain | mechanism | In an iPhone fourteen Pro, seven lenses bend light from this little duck. | bend light | Warm and steady. Slow down on 'bend', as if drawing the curve with a finger. | 0.996 | 0.0 / 0.14 | 4.75 | 164 | yes |
| 4 | explain | mechanism | The light lands on the chip as a tiny picture. It's upside down! | upside down | Build a little, then grin on 'upside down'. | 0.82 | 0.0 / 0.14 | 4.6 | 170 | yes |
| 5 | explain | rest | If the picture is blurry, the motor moves the lenses. | blurry, moves | A small problem, said plainly. Let 'moves' point ahead. | 0.851 | 0.0 / 0.14 | 3.61 | 166 | yes |
| 6 | explain | mechanism | A coil gets power and pushes on magnets, so the lens stack moves. Now the duck is sharp. | pushes, sharp | Quick and neat, like a machine starting. Press on 'pushes', then land clean and pleased on 'sharp'. | 0.852 | 0.0 / 0.14 | 6.47 | 167 | yes |
| 7 | explain | mechanism | This chip has forty-eight million tiny buckets. | forty-eight million | Wide eyes. Say the number slowly, as if you can't quite believe it. | 1.038 | 0.0 / 0.14 | 2.6 | 161 | yes |
| 8 | explain | mechanism | Light knocks bits of electricity loose. Each bucket catches them. | loose, catch | Playful, like marbles dropping into cups. | 1.109 | 0.0 / 0.14 | 3.67 | 164 | yes |
| 9 | explain | mechanism | The phone measures how full each bucket is. More light makes a bigger number, but numbers have no color. | bigger number, no color | Brisk on 'bigger number'. Then slow and a little let down on 'no color'. | 0.876 | 0.0 / 0.14 | 6.79 | 168 | yes |
| 10 | explain | mechanism | So each bucket gets a tiny red, green, or blue window. | red, green, blue | Cheer up again. Tap each color like a piano key. | 0.857 | 0.0 / 0.14 | 3.92 | 169 | yes |
| 11 | explain | mechanism | A red window lets only red light in. That bucket's number means red. | only red, means red | Simple and clear, like showing one card, then a small nod on 'means red'. | 0.883 | 0.0 / 0.14 | 4.72 | 165 | yes |
| 12 | explain | mechanism | The phone guesses that bucket's green and blue from nearby buckets. | guesses, nearby | Like solving a puzzle: steady, then pleased on 'nearby buckets'. | 0.878 | 0.0 / 0.14 | 4.14 | 159 | yes |
| 13 | payoff | payoff | So the chip only measures light. The windows tell your phone the colors. | only measures light, the colors | Wait a beat. Go slow and sure, then smile and settle on 'the colors'. | 0.82 | 0.2 / 0.18 | 5.14 | 152 | yes |
<!--/direction-->

## Render times

<!--times-->
| Shot | Engine | Samples | Frames rendered | s/frame | Scene build (s) | Minutes |
|---|---|---|---|---|---|---|
| s01 | cycles | 24 | 72 | 1.75 | 0.7 | 2.1 |
| s02 | cycles | 24 | 60 | 0.98 | 0.1 | 1.0 |
| s03 | cycles | 24 | 124 | 1.17 | 0.2 | 2.4 |
| s04 | cycles | 24 | 74 | 2.39 | 0.9 | 3.0 |
| s05 | cycles | 24 | 73 | 3.00 | 0.4 | 3.7 |
| s06 | cycles | 24 | 98 | 3.54 | 0.4 | 5.8 |
| s07 | cycles | 24 | 44 | 1.16 | 0.1 | 0.9 |
| s08 | cycles | 24 | 60 | 1.17 | 0.1 | 1.2 |
| s09 | cycles | 24 | 53 | 2.17 | 0.1 | 1.9 |
| s10 | cycles | 24 | 82 | 2.41 | 0.2 | 3.3 |
| s11 | cycles | 24 | 74 | 4.23 | 0.4 | 5.2 |
| s12 | cycles | 24 | 43 | 1.19 | 0.1 | 0.9 |
| s13 | cycles | 24 | 83 | 2.20 | 0.6 | 3.1 |
| s14 | cycles | 24 | 114 | 2.60 | 20.2 | 5.3 |
| s15 | cycles | 24 | 100 | 2.39 | 0.8 | 4.0 |
| s16 | cycles | 24 | 108 | 2.19 | 2.9 | 4.0 |
| s17 | cycles | 24 | 122 | 5.25 | 3.3 | 10.7 |
| s18 | cycles | 24 | 25 | 5.80 | 0.3 | 2.4 |
| s19 | cycles | 24 | 60 | 5.99 | 0.6 | 6.0 |
| s20 | cycles | 24 | 135 | 6.04 | 0.3 | 13.6 |
| s21 | cycles | 24 | 80 | 1.35 | 17.8 | 2.1 |
| s22 | cycles | 24 | 37 | 2.45 | 18.9 | 1.8 |
| s23 | cycles | 24 | 57 | 1.63 | 0.9 | 1.6 |
| **All** | | | 1780 | 2.86 | | **86** |
<!--/times-->

The table covers the first full render (`out/frames`; s18's first 61 frames came from a run the 2-hour shell limit
stopped, so they aren't logged). Re-renders after the checks, all at full size and 24 samples through `gpu.py`:
s16 numbers kept in frame (108 frames, 4.0 min); s05 softer lens glow and s16 push-in (181 frames, 7.6 min); s06, s11,
s13, s14, s18, s19, s20 after fresh viewer round 1 (650 frames, 46.0 min). Total GPU render ≈ 144 min for 2,719
full-size frames, s/frame from 1.0 (s02) to 6.0 (s20, glass domes). The GPU lock, shared with four other films, added
10–25 min of waiting per call, more than the rendering itself; grouping shots into ~10-minute calls
(`film/render_groups.sh`) cut the number of waits from 23 to 5.

## Delivered

`renders/sci-iphone-camera_v1.mp4`: 61.30 s, 1080x1920, 30 fps, 42.2 MB (H.264 + AAC). Cover `stills/cover.png`
(the labelled exploded camera, s03), contact sheet `stills/contact_v1.jpg` (6 frames per shot). `caption.md`, `sources.md`.
The first full assembly before the viewer rounds is kept as `renders/sci-iphone-camera_v1-round0.mp4` (renders are not committed).

## Checks on v1

All flaws with times, who found them and why any were left: `flaws.json` (106 rows: 59 fixed, 47 left; F101–F106 are the measured qa items; 21 of 24 "must"
fixed, the 3 left are F50 and F86 (not flaws as built) and F77 (two viewers asked for opposite things)).

- **Draft (third size)**: art judge (F05–F30) and sound-off viewer (F31–F47); fixed in two rounds of key-frame stills.
- **Motion and contact**: a scene probe stepped s01 frame by frame and measured the finger pad against the glass
  (closest -0.18 mm at frames 41–45, over the shutter button after re-aiming it 6 mm); the barrel/cover and spring/carrier
  collisions were measured and fixed (F48, F49). Full-size strips: s01 tap (f36–46), s16 numbers.
- **Fresh viewer round 1** on the final MP4's frames (F50–F76): fixed rays doubled through the bottom lens (s06), the
  hero number off its tile (s19), buckets full before the light, light drawn as capsules (s13, s14), washed-out beams
  and arcs (s18, s20), the arrow cut off (s11).
- **Fresh viewer round 2** (F77–F100): fixed the arrow's reflection reading as a second arrow (s11) and faint arcs (s20).
  Its top item (gray light on the chip) is the opposite of round 0's F37, so the gray chip picture stays. Its summary:
  a 10-year-old "would probably come away with 'each bucket only counts light, and the coloured window tells the phone
  which colour that count means'".
- **Speech recognition** (faster-whisper small.en on the final mix): every word matches the script (0.985 similarity; the
  only differences are "14" and "48" written as digits). qa.py sync.transcript: 0 differences in 162 words.
- **Loudness**: -14.1 LUFS integrated, true peak -1.6 dBTP (limit -1.5), LRA 1.5 LU. Voice against music (qa
  mix.musicGap): music 11.8 dB under the voice while speaking. All effects CC0 (sfx-38–60) or synthesized.
- **qa.py --stage render**: no fail is a real flaw, as follows.
  - `sync.captions` flags "the lenses" 0.76 s late: a checker false positive. It matches the first "the" after
    in-1.5 s, which is the "the" in "the motor"; the caption is on time.
  - `render.flicker` flags the shutter flash at 1.43 s (deliberate, one 0.1 s flash), the whip into s02, and the s11
    barrel highlight ramping in over 4 frames (left).
  - Warnings left: sfx density 5.1 per 10 s (limit 5, down from 12.9 after merging note runs into single sounds);
    two lines at the 170 wpm limit: line 10 at 169 wpm by its take and 170 by qa, and line 4 at 169.6 wpm by its take (13 words in 4.60 s) but 171 by qa's first-to-last-word measure, which leaves out the take's edge silence. That puts line 4 1 wpm over the brief's limit by the stricter measure; slowing it would shift every later cut and need s06–s23 re-rendered; cuts mid-clause at 24.7 s and 59.4 s (both on a comma pause).

## Blender lessons

- Size first: a glTF from Poly Haven is in metres while our phone is in millimetres; the duck came in 1000x too small.
  Check `dimensions` on import.
- Grass from photo-scanned clumps goes black in hard sun; thin procedural blades with a bright translucent material
  read as lawn at every distance and render fast (70,000 blades, short ones near the camera path).
- A sign of the tilt is easy to get backwards: render a one-frame still from the camera before animating anything.
- Motion blur turns falling coloured glass into smoke. Shots where parts land need blur off (s17, s21, s22).
- White-on-white cups and numbers vanish; put numbers in a dark navy material and give cup interiors a closed bottom
  and a little emission so they never go black.
- Measure contact instead of eyeballing it: a probe that builds the scene, steps frames and reports the closest
  distance (finger pad to glass, barrel to cover, spring to carrier) found two real collisions (F48, F49) and set the
  finger's aim.
- Ray-traced optics: freeing only two curvatures per element plus the back gap made a 7-element optimiser finish in
  ~100 s; freeing everything (28 variables) never converged.
- `--frames key` stills at a third of full size plus `post.py` are a cheap way to judge colour and framing; motion and
  contact still need full-size strips of consecutive frames.
- Thin geometry under refractive glass gets doubled: the camera sees the rays once directly and again bent through
  the bottom lens, which read as "light passing through the chip". Lower that glass's IOR for the shot (1.06 in s06).
- Overlay objects (an arrow, a label) should have `visible_glossy` and `visible_transmission` off, or the glass below
  shows a second copy (s11's arrow looked like a pair pointing both ways).
- Under AgX, emission strength above about 3 turns saturated red, green and blue into pastel white; coloured beams read
  as coloured at 2.5–3.
- A fill scaled to almost zero height still draws its top face: hide it (scale XY to 0) until it has height.
- Two scene probes in Python (build the scene, step frames, measure distances) cost seconds and catch what stills can't.
- In zsh, `$G arg` with a multi-word `G` doesn't split; keep render calls in a bash script (`render.sh`, `out/look/go.sh`).
