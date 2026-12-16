# Why popcorn pops (sci-popcorn-pop)

Status: brief (2026-12-16). Film 1 of 3 in the Blender science run; read `lab/blender-science-run/README.md` first
(voice, style, budget, checks, delivery). Made unsupervised: every decision is logged here with its reason.

## Goal and format
- Reach. Reel 1080×1920, 30 fps, about 60 s, captions on. Voice Kokoro am_michael, directed line by line.
- Third-grade reading level.

## The idea (one sentence)
Every popcorn kernel is a tiny pressure cooker: the water inside turns to steam, the hard shell holds it until it
can't, and then the soft inside puffs out into foam that sets as it cools.

## Seed angle (the script step decides; check every fact first)
- Hook direction: start mid-pop in extreme slow motion, a kernel tearing open. The surprise: there is water inside a
  "dry" seed, and the shell is what makes the pop possible (kernels with a cracked shell don't pop).
- Chain to verify in research: a drop of water in the starchy middle → heat turns it to steam → the tough, waterproof
  hull traps the steam, pressure climbs → at about the bursting temperature the hull fails → the pressure drops at
  once, the soft starch puffs into foam → it cools and sets crunchy. "But": an old kernel that dried out stays an
  "old maid". "That's why" ends on the verified fact, back on the same view of the pan.
- Numbers only from approved claims (moisture share, bursting temperature and pressure, how much bigger the puff is).

## Blender technique to push (log what it took)
- **Cutaway kernel** opened in place: hull, starchy middle, a glowing water drop; Cycles subsurface on the starch.
- **Steam pressure inside**: a volume or particle cloud that fills and presses on the hull (hull bulges slightly).
- **The burst**: rigid-body fracture of the hull (Cell Fracture or geometry nodes), and the starch foam growing out of
  it (geometry-nodes growth / displacement), in slow motion with motion blur.
- The pan wide shot at the end with dozens of pops (instancing, baked once).

---

## Decisions (made unsupervised, 2026-12-16, each with its reason)
| Decision | Chosen | Why |
|---|---|---|
| Hook | "This popcorn seed looks dry. But hidden water is about to blow it apart." over one trembling kernel | A fresh judge scored three hooks (10, 6, 8) and picked this pair; the surprise is inside something everyone has held. |
| Pictures | Water as blue glints that turn orange as they heat; the locked pot; starch grains that melt into jelly; bubbles that press into a foam; the starch "leg" | Picked by me from a fresh brainstorm agent's list, not by a separate picker agent (a deviation). The glints carry one thread through the whole film. |
| Temperature | Voice says "about three hundred fifty-six degrees"; the dial shows "356°F" | "Fahrenheit" cost a second and a long word. The unit has to be somewhere, so it is on the dial. |
| Not said | Burst pressure, "14–20 times bigger", water in milligrams, "cracked kernels never pop" | Sources disagree or only estimate them; cracked kernels often still pop, only smaller. |
| Camera | Whips and matches at cuts, not the house "brand wipe / push only" rule | README asks for the 3D-shorts kit's transitions in this run. |
| Engine | Cycles on Metal for every shot, 32 samples + denoiser | Skin-like shell and starch need light passing through them. EEVEE was 3x faster in the test scene but looked flatter. |
| Steam | Layered soft shells, not volumes | Volumes cost 5–10 s a frame at one-third size and read as grey dirt in front of the kernel. |
| Burst | A hull cut into 13 pieces that ride on a growing geometry-nodes foam; no physics simulation | Every frame is a function of time, so a new voice take re-times it with nothing to re-bake. |
| Assembly | Our own `lab/blender-science-run/assemble.py` (Pillow + FFmpeg) | The Remotion template forces the brand wipe and scene families; the kit's `edit.py` puts captions at 69 % and has no gold words. |
| Music | Floating Cities, Kevin MacLeod, CC BY 4.0 | The one track on the profile's allowed list. Credit is in `caption.md`. |
| Second script review | Not run | Round one had no blocking finding; its 4 major and 5 minor points were acted on. |

## Guidance read (2026-12-16)
- Script: video-script SKILL, research, plan, structures.json, hook-types (.md, .json), order, ear-rules, pacing, explainers, picture-first, script-review.
- Style: the 3D shorts kit's SKILL, look, story_format, moves, procedural, edit; `projects/sci-giraffe-drinks/brief.md` (its open faults: still opening, plastic-looking section, static shot).
- Film: animated-video SKILL, direct, motion-principles, styles/README, realistic-3d, look-pass, sourcing, ai-voiceover, studio-sound, assembly, remotion-pipeline, families, parts/README, review; `lab/blender-test/scene.py`.
- Voice: tones.json, sample-script.json, the am_michael entry. Profiles: animated-video, video-script, video-edit.

## Direction, line by line
Voice: Kokoro am_michael (free, local). "Heard right" is a speech-to-text check, not a listen.
<!--direction-->
| # | Tone | Role | Line | Stress | Direction | Speed | Pause before / after (s) | Length (s) | wpm | Heard right |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | hook | hook | This popcorn seed looks dry. But hidden water is about to blow it apart. | hidden water | Quick and close, a stop after "dry", then land hard on "hidden water". | 0.915 | 0.0 / 0.2 | 4.88 | 172 | yes |
| 2 | question | rest | How does a little water make popcorn pop? | little water | A real question: slower, lift on "pop", let it hang. | 0.82 | 0.08 / 0.4 | 3.13 | 153 | yes |
| 3 | explain | parts | Open a kernel up. The outside is a hard, tight shell. | shell | Two short beats; knock on "hard" and "tight". | 0.82 | 0.0 / 0.24 | 3.94 | 168 | yes |
| 4 | explain | parts | The middle is starch, and water hides all through it. | water hides | Soft and curious, like pointing at something small. | 0.82 | 0.0 / 0.24 | 3.62 | 166 | yes |
| 5 | explain | mechanism | Now add heat. The water gets hotter than boiling, but it can't get out. | can't get out | Brisk start, then build; hit "can't get out". | 0.82 | 0.0 / 0.24 | 4.96 | 169 | yes |
| 6 | explain | mechanism | A little turns to steam, and pushes on the shell. | pushes | Steady, lean your weight on "pushes". | 0.82 | 0.0 / 0.24 | 3.62 | 166 | yes |
| 7 | explain | mechanism | The shell holds, like a locked lid. | holds | Firm on "holds", lighter on the picture after it. | 0.82 | 0.0 / 0.24 | 2.54 | 166 | yes |
| 8 | explain | mechanism | Inside, the starch goes soft, like jelly. | soft | Ease off, warm and slow on "soft". | 1.047 | 0.0 / 0.24 | 2.62 | 161 | yes |
| 9 | question | rest | More heat, more push. How much can it take? | more push, take | Two quick steps up, then slow and tense, lift at the end, hold the silence. | 0.82 | 0.08 / 0.4 | 3.6 | 150 | yes |
| 10 | explain | evidence | At about three hundred fifty-six degrees, it rips! | it rips | Climb through the number, a tiny stop, then snap "it rips". | 1.029 | 0.0 / 0.24 | 3.04 | 158 | yes |
| 11 | explain | mechanism | Steam puffs the starch into bubbly foam. | bubbly foam | Bright and quick, a grin on "bubbly foam". | 0.906 | 0.0 / 0.24 | 2.62 | 161 | yes |
| 12 | explain | evidence | Then the starch kicks the pan like a leg, and the popcorn jumps! | kicks, jumps | Like sharing a secret; punch "kicks", spring up on "jumps". | 0.82 | 0.0 / 0.24 | 4.72 | 165 | yes |
| 13 | explain | mechanism | The steam escapes, and the foam turns firm. | firm | Let the air out on the first half, then flat and certain on "firm". | 0.866 | 0.0 / 0.24 | 2.97 | 162 | yes |
| 14 | explain | limit | But some kernels never pop. If one gets too dry, the push stays weak. | too dry | Drop the energy, plain and a bit sorry for it. | 0.82 | 0.0 / 0.24 | 5.02 | 167 | yes |
| 15 | payoff | payoff | Every pop is trapped water, in a shell that won't let go. Until it does. | won't let go, Until it does | A beat before it, slow and sure; stop, then drop "Until it does". | 0.82 | 0.36 / 0.32 | 5.72 | 157 | yes |
<!--/direction-->

## Render times (Mac mini, M5 Pro, 16 GPU cores)
<!--times-->

<!--/times-->
