# Why popcorn pops (sci-popcorn-pop)

Status: v1 delivered (2026-12-16). Film 1 of 3 in the Blender science run; read `lab/blender-science-run/README.md` first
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
| Shot | Engine | Samples | Frames rendered | s/frame | Scene build (s) | Minutes |
|---|---|---|---|---|---|---|
| s01 | cycles | 32 | 72 | 3.06 | 0.3 | 3.7 |
| s02 | cycles | 32 | 81 | 3.04 | 0.4 | 4.1 |
| s03 | cycles | 32 | 106 | 5.17 | 0.6 | 9.1 |
| s04 | cycles | 32 | 50 | 1.65 | 0.1 | 1.4 |
| s05 | cycles | 32 | 152 | 1.28 | 0.1 | 3.2 |
| s06 | cycles | 32 | 58 | 2.05 | 0.5 | 2.0 |
| s07 | cycles | 32 | 58 | 2.16 | 0.4 | 2.1 |
| s08 | cycles | 32 | 51 | 2.93 | 0.5 | 2.5 |
| s09 | cycles | 32 | 62 | 2.41 | 0.4 | 2.5 |
| s10 | cycles | 32 | 43 | 2.67 | 0.5 | 1.9 |
| s11 | cycles | 32 | 54 | 5.21 | 0.5 | 4.7 |
| s12 | cycles | 32 | 62 | 4.04 | 0.7 | 4.2 |
| s13 | cycles | 32 | 166 | 1.43 | 0.4 | 4.0 |
| s14 | cycles | 32 | 88 | 1.68 | 0.1 | 2.5 |
| s15 | cycles | 32 | 67 | 4.07 | 0.7 | 4.6 |
| s16 | cycles | 32 | 53 | 2.24 | 0.1 | 2.0 |
| s17 | cycles | 32 | 80 | 1.39 | 0.2 | 1.9 |
| s18 | cycles | 32 | 54 | 4.23 | 0.4 | 3.8 |
| s19 | cycles | 32 | 50 | 3.05 | 1.8 | 2.6 |
| s20 | cycles | 32 | 92 | 3.02 | 0.5 | 4.6 |
| s21 | cycles | 32 | 57 | 2.33 | 0.5 | 2.2 |
| s22 | cycles | 32 | 34 | 4.83 | 0.4 | 2.7 |
| s23 | cycles | 32 | 126 | 1.46 | 0.3 | 3.1 |
| s24 | cycles | 32 | 70 | 3.01 | 0.3 | 3.5 |
| s25 | cycles | 32 | 98 | 1.74 | 0.6 | 2.9 |
| s26 | cycles | 32 | 63 | 2.69 | 0.5 | 2.8 |
| s27 | cycles | 32 | 67 | 3.41 | 0.5 | 3.8 |
| s28 | cycles | 32 | 61 | 3.39 | 0.8 | 3.5 |
| **All** | | | 2075 | 2.65 | | **92** |
<!--/times-->

Included above: s05, s13 and s23 were rendered twice (fixes after the full-cut mute test). No simulations were
baked. Test scene at full size, 64 samples: EEVEE about 1.6 s a frame, Cycles about 4.75 s; the first Cycles frame ever
took 109 s (one-time setup).

## Checks on v1
**Measured:** 61.77 s, 1080×1920, 30 fps, H.264/AAC, 41 MB; −14.1 LUFS, true peak −1.9 dBTP on the MP4; music 11.8 dB
under the voice while it speaks; 152 words a minute; every line transcribed back word for word; motion check passed
(median 26 moving things a second, no still stretches).
**Never listened to:** Claude can't hear. Please listen for the hook pop (4.0 s), the two shell knocks (11.5 s), the rip
(38.2 s), the jelly wobble (30.8 s) and the last burst (60.3 s).

| Check | Result |
|---|---|
| Fact check | 24 claims researched, 19 approved. I opened Virot 2015, the Hoseney summary, Missouri IPM and Scientific American myself; the Wu & Schwartzberg and Quinn quotes rest on the researcher (their PDFs gave me no text). The "leg" and jump rest on one study (Virot 2015). |
| Script `qa.py` | No fails; warned on density (4.2 per 10 s) and one 13-word sentence. `check_script.py` leaves 3 flags: no card column (this style has none) and "one" read as a number. |
| Mute test, draft | Every step recovered. Fixed: a floating, pre-cracked kernel, an unreadable hammer shot, steam crossing the shell, green creases in the jelly, a pale patch on the shell, the temperature covering the kernel, stray light discs. |
| Mute test, full cut | Nothing marked must fix. Fixed: hammer framing, pot flames, hammer stopping short of the popcorn. |
| Render `qa.py` | Two fails left, both explained. `sync.captions`: "The shell holds" and "more push" are matched to an earlier "the shell" and "more"; captions start on their own word by construction. `render.flicker`: 36 steps away from cuts, none reverses direction, all inside moving shots (bubbles growing, steam, the kernel closing). Warnings: five cuts fall mid-sentence, at a comma or phrase change. |

**Left as is:** popcorn hovers just above the pan at 41.5–42.3 s before its leg appears; the swollen kernel is smooth again
when it cracks at 38 s; popped pieces overlap in the last second; the film ends mid-burst.

## Blender lessons
**What Blender gave that three.js couldn't:** light passing into the shell and starch, so the cutaway looks like food
rather than plastic; foam that grows as one body (points → volume → mesh); real soft shadows, motion blur and depth of
field without tricks.

**What it cost:** about an hour and a half of rendering, and most of the craft time went on materials and contact.
- Random-walk skin shading made the film an estimated 4.9 h. Switching starch, foam and bubbles to the fast method, fewer light bounces and 32 samples brought the estimate to 1.7 h with no loss I could see.
- Volume steam: slow and grey. Layered soft shells: cheap and white.
- Objects must be dropped onto the floor from their true lowest point, or they float.
- Helper lights show up as patches in shiny surfaces unless hidden from reflections.

**Keep:** animation as functions of time cued by spoken words; the quarter-size draft of every frame before the full
render (it caught the faults that mattered); shared `bsci.py`, `assemble.py` and `mixlib.py`.
