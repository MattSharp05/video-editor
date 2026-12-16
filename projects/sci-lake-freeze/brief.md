# Why a lake freezes from the top (sci-lake-freeze)

Status: v1 delivered 2026-12-16, waiting for Matthew to watch and listen (`renders/sci-lake-freeze_v1.mp4`, not in git). Film 2 of 3 in the Blender science run; read `lab/blender-science-run/README.md` first.
Made unsupervised: every decision is logged here with its reason.

## Goal and format
- Reach. Reel 1080×1920, 30 fps, about 60 s, captions on. Voice Kokoro am_michael, directed line by line.
- Third-grade reading level.

## The idea (one sentence)
Water is strange: it gets heaviest just before it freezes, so the coldest water stays on top and turns to ice, and
that floating lid keeps the water underneath liquid all winter, so the fish live.

## Seed angle (the script step decides; check every fact first)
- Hook direction: a fish swimming calmly under thick ice in midwinter. The surprise: almost everything shrinks and
  sinks when it freezes; if water did that, lakes would freeze from the bottom up.
- Chain to verify in research: water cools at the top and sinks → until about four degrees Celsius, where water is
  heaviest → colder water now stays on top → it freezes into ice, which is lighter and floats → the ice lid slows the
  cold getting in → the bottom stays near four degrees, liquid, and the fish live. A "what if" comparison (the same
  lake frozen bottom-up) is a strong second picture; keep it clearly labelled as "if".
- Every number from approved claims (the four degrees, how much lighter ice is).

## Blender technique to push (log what it took)
- **Light transport in Cycles**: ice and water with real refraction, caustics dancing on the lake bed, underwater
  volumetric light shafts through the ice; EEVEE elsewhere.
- **Ice growth**: geometry-nodes crystals spreading across the surface.
- **A cutaway of the lake** opened in place (side section: ice lid, water layers coloured by temperature, the fish
  at the bottom), and the same view returning at the end in a "frozen solid" what-if beside it.

---

## Decisions (made unsupervised, 2026-12-16, each with its reason)
| Decision | Chosen | Why |
|---|---|---|
| Hook | "This lake is frozen. But under the ice, the fish are still alive." over a split view: snow and wind above, one slab of ice, a perch below | A fresh judge scored three hooks (10, 10, 8) and picked this pair. It asked for "still alive" instead of "just fine", because fish in winter are resting, not thriving. |
| Pictures | Chosen by a fresh picker from a fresh brainstorm's list | The lake block is home base, one perch is the character, coloured drops of water carry the cause. |
| Colour code | Amber = warm, deep blue = 39°F and heaviest, pale blue = colder and lighter, white = ice | One code from the fall shots to the end. Only the "what if" world leaves it (violet), so it can't be taken for fact. |
| "39 degrees" | Spoken without a scale; the label reads "39°F (4°C)" | Both script reviews asked for the scale; saying it costs a second. |
| Oil test | Label: "Home test: frozen oil" | The result is one informal Open University home experiment; the general point ("most liquids") rests on OpenStax. |
| What if | "What if the coldest water sank? Lakes *could* freeze from the bottom up." | This is the USGS premise. The reviewer caught an earlier line that mixed it up with ice floating. |
| Limit | Very cold, shallow lakes do freeze solid, shown beside the deep one | Otherwise the film says lakes never freeze solid, which is false. |
| Lid, not roof | One name for the ice | Second script review: one name per thing. |
| Not said | Oxygen running low, hydrogen bonds, "about 9 percent", "always 4°C at the bottom" | Off the chain, or not true of every lake. The oxygen limit is in `caption.md`. |
| Not to scale | The seesaw's tilt and the molecules' spread are far bigger than in nature | Water at 39°F is only about 1 part in 10,000 heavier than water at freezing, and ice takes about 9 percent more room; neither can be seen at phone size. Said in `caption.md`. |
| Engine | Cycles on Metal for every shot, 16 samples + denoiser at full size | Refraction, caustics and light through ice are the test. 16 samples looked clean in full-size crops and kept the render near the 3 h budget. |
| Water | No volumes: haze by distance in each material, and caustics from a sheet only shadow rays meet | Costs almost nothing; the sunlight on the bed still moves like light through water. |
| Assembly, music | `assemble.py`; Floating Cities (Kevin MacLeod, CC BY 4.0) | As popcorn. |
| Shared tools | Took the popcorn session's fix to `mixlib.py`; no other change | Its message, checked against the diff. |

## Guidance read (2026-12-16)
- Script: video-script SKILL, research, plan, structures.json, hook-types (.md, .json), order, ear-rules, pacing, explainers, picture-first, script-review.
- Style: the 3D shorts kit's SKILL, look, story_format, moves, procedural; `projects/sci-giraffe-drinks/brief.md`; popcorn's brief, scenes, look, mix and captions.
- Film: animated-video SKILL, direct, motion-principles, styles/README, realistic-3d, look-pass, water, sourcing, ai-voiceover, review, assembly; `lab/blender-test/scene.py`; real-sfx studio-sound (first 150 lines).
- Voice: tones.json, the am_michael entry. Profiles: animated-video, video-script, video-edit.
- **Not read:** remotion-pipeline, families, parts/README and the kit's `edit.md` (this film uses neither Remotion nor the kit's editor), `sample-script.json`.

## Direction, line by line
Voice: Kokoro am_michael (free, local). "Heard right" is a speech-to-text check, not a listen.
<!--direction-->
| # | Tone | Role | Line | Stress | Direction | Speed | Pause before / after (s) | Length (s) | wpm | Heard right |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | hook | hook | This lake is frozen. But under the ice, the fish are still alive. | still alive | Flat and cold on "frozen", a stop, then warm and surprised on "still alive". | 0.842 | 0.0 / 0.14 | 4.5 | 173 | yes |
| 2 | question | rest | Why doesn't all the water freeze? | all | A real question: lean on "all", lift at the end, let it hang. | 0.82 | 0.06 / 0.28 | 2.29 | 157 | yes |
| 3 | explain | parts | Slice it open. Ice on top, water below, and fish down deep. | Ice, water, fish | Crisp on "slice", then point at each thing in turn, stepping down. | 0.948 | 0.0 / 0.17 | 4.31 | 167 | yes |
| 4 | explain | mechanism | In fall, cold air chills the top water. That water gets heavier, and sinks. | heavier, sinks | Easy and steady; let the voice sink with the last word. | 0.918 | 0.0 / 0.17 | 5.02 | 167 | yes |
| 5 | question | rest | But then water does something odd. | odd | Slow down, lower, like spotting something strange; hang on "odd". | 0.82 | 0.06 / 0.28 | 2.48 | 145 | yes |
| 6 | explain | mechanism | At about thirty-nine degrees, it's as heavy as it gets. | as heavy as it gets | Plain on the number, then weight on every word of "as heavy as it gets". | 0.909 | 0.0 / 0.17 | 3.67 | 164 | NO |
| 7 | explain | mechanism | Any colder, it gets a little lighter. So the coldest water stays on top, and turns to ice. | lighter, on top | Lift on "lighter"; then click the logic into place: coldest, on top, ice. | 0.859 | 0.0 / 0.17 | 6.46 | 167 | yes |
| 8 | explain | mechanism | Freezing pushes water's tiny pieces apart. So ice is lighter, and floats. | apart, lighter, floats | Spread "apart" out a little; light and sure on "floats". | 1.155 | 0.0 / 0.17 | 4.51 | 160 | NO |
| 9 | explain | evidence | Most liquids don't do that. Frozen oil sinks in oil. | sinks | An aside to a friend; drop "sinks" like a stone. | 0.975 | 0.0 / 0.17 | 3.65 | 164 | yes |
| 10 | explain | mechanism | Now the ice is a lid. It slows heat leaving the water. | lid | Close "lid" firmly, then calm and slow. | 0.82 | 0.0 / 0.17 | 4.36 | 165 | yes |
| 11 | explain | evidence | The heavier, slightly warmer water can stay deep. Most fish rest there. | slightly warmer | Soft and cosy, almost a bedtime voice. | 0.96 | 0.0 / 0.17 | 4.34 | 166 | yes |
| 12 | explain | mechanism | What if the coldest water sank? Lakes could freeze from the bottom up. | from the bottom up | Raise the what-if, then let it darken, climbing on "from the bottom up". | 0.82 | 0.0 / 0.17 | 4.72 | 165 | yes |
| 13 | explain | limit | In very cold places, some shallow lakes freeze solid. | freeze solid | Honest and plain, a small nod. | 1.087 | 0.0 / 0.17 | 3.37 | 160 | yes |
| 14 | payoff | payoff | So the ice is a floating lid. It helps fish reach spring. | floating lid | A beat before it, slow and certain; warm and settling on "spring". | 0.82 | 0.25 / 0.22 | 4.74 | 152 | yes |
<!--/direction-->

## Render times (Mac mini, M5 Pro, 16 GPU cores)
No simulations, so no bake times. EEVEE was not timed for this film.
<!--times-->
| Shot | Engine | Samples | Frames rendered | s/frame | Scene build (s) | Minutes |
|---|---|---|---|---|---|---|
| s01 | cycles | 16 | 108 | 2.38 | 0.3 | 4.3 |
| s02 | cycles | 16 | 86 | 3.98 | 0.3 | 5.7 |
| s03 | cycles | 16 | 77 | 1.81 | 0.2 | 2.3 |
| s04 | cycles | 16 | 47 | 2.14 | 0.2 | 1.7 |
| s05 | cycles | 16 | 87 | 3.72 | 0.2 | 5.4 |
| s06 | cycles | 16 | 40 | 2.91 | 0.2 | 1.9 |
| s07 | cycles | 16 | 35 | 3.08 | 0.1 | 1.8 |
| s08 | cycles | 16 | 83 | 2.15 | 0.2 | 3.0 |
| s10 | cycles | 16 | 82 | 2.87 | 0.2 | 3.9 |
| s11 | cycles | 16 | 136 | 1.03 | 0.1 | 2.3 |
| s12 | cycles | 16 | 94 | 0.95 | 0.1 | 1.5 |
| s13 | cycles | 16 | 162 | 1.04 | 0.1 | 2.8 |
| s14 | cycles | 16 | 73 | 3.13 | 0.2 | 3.8 |
| s15 | cycles | 16 | 45 | 1.20 | 0.1 | 0.9 |
| s16 | cycles | 16 | 86 | 0.71 | 0.1 | 1.0 |
| s18 | cycles | 16 | 55 | 2.63 | 0.1 | 2.4 |
| s19 | cycles | 16 | 61 | 1.76 | 0.1 | 1.8 |
| s20 | cycles | 16 | 53 | 1.96 | 0.1 | 1.7 |
| s21 | cycles | 16 | 74 | 2.24 | 0.2 | 2.8 |
| s22 | cycles | 16 | 124 | 3.51 | 0.1 | 7.3 |
| s23 | cycles | 16 | 69 | 3.91 | 0.2 | 4.5 |
| s24 | cycles | 16 | 67 | 1.49 | 0.3 | 1.7 |
| s25 | cycles | 16 | 84 | 2.16 | 0.2 | 3.0 |
| s26 | cycles | 16 | 62 | 3.53 | 0.2 | 3.6 |
| s27 | cycles | 16 | 58 | 1.71 | 0.2 | 1.7 |
| s28 | cycles | 16 | 56 | 1.06 | 0.1 | 1.0 |
| s29 | cycles | 16 | 85 | 2.52 | 0.2 | 3.6 |
| s30 | cycles | 16 | 77 | 4.63 | 0.4 | 5.9 |
| **All** | | | 2166 | 2.31 | | **83** |
<!--/times-->

Included above: s01, s11, s12, s13 and s22 were rendered twice (fixes after the full-cut review).

## Checks on v1
**Measured on the MP4:** 61.80 s, 1080×1920, 30 fps, H.264/AAC, 41.8 MB; -14.1 LUFS, true peak -1.6 dBTP; music 11.9 dB
under the voice while it speaks; 156 words a minute; decodes without errors; motion check passed (median 10 moving things,
2 or fewer in 7% of samples).
**Never listened to:** Claude can't hear. Please listen to line 8 (about 30-34 s: the speech check hears "water's tiny
pieces" as "water as tiny pieces"), the slice (7.3-8 s), the lid closing (40.3 s), the drone in the "what if" (47.7-52 s)
and the chime on "spring" (60.6 s).

| Check | Result |
|---|---|
| Fact check | 32 claims researched, 25 approved, 19 cited by a line. The main quotes were opened and matched; the rest rest on the researcher's reading. The sinking oil is one home experiment, and is labelled so. |
| Script reviews | Two rounds, no blocking findings; all major and minor points acted on. |
| Script `qa.py` | 24 pass, 3 warnings, 0 fails: density 4.1 per 10 s, 15.9 s without a rest line, one "all" (it is in the question). |
| Voice check | 12 of 14 lines heard back word for word. Line 6 differs only by "39" for "thirty-nine"; line 8 as above. |
| Board judge, mute test 1 (drafts) | Four must-fix points each; all acted on. |
| Mute test 2 (stills after the fixes), mute test 3 (full cut) | Nothing marked must fix, and the whole argument was recovered without sound. After test 3: gold stems on the scale (the steel ones vanished at phone size), heat no longer crosses the ice (s22), and a new cut face on the ice in the first shot (seam, brown smudges, light streaks on the bed). These last fixes were checked by me on stills, not by a new mute test. |
| Render `qa.py` | 17 pass, 4 warnings, 3 fails, not fixed. `sync.captions`: false match; it ties three captions to an earlier "the" or "as", and all 72 start exactly on a spoken word. `render.flicker`: two steps at 29.4-29.5 s are the ice sheet filling in, seen frame by frame. `sync.keyedEvents`: six sounds sit up to 17 frames from their word because they are timed to the movement in the picture; worth a listen. |

**Left as is:** the ice branches at 4.7-6.5 s look a bit like roots; the scale gives a temperature only for the blue drop;
the heat streaks are stylised; the shallow lake block hangs in the air; snow falls in front of the water at 50 s; the ice
cube has a yellowish edge beside the oil; the small fish is partly hidden or cropped at 1.5 s and 59 s.

## Blender lessons
No three.js version of this film exists, so the comparison is a judgement, not a test.

**What Blender gave that would be hard in three.js:** light bending through ice and glass, moving sunlight on the lake
bed, soft shadows and real motion blur, all from one renderer with no per-shot tricks.

**What it cost:** 83 minutes of rendering at 2.3 s a frame (including the five shots done twice), far under the 3 h
budget. Most of the work went on making clear things readable.
- Real refraction is honest but often ugly: glass edges went black and the ice's cut edge showed seams and smudges. Thin
  non-refracting glass and a painted cut face read better than the physical version.
- Volumes weren't needed: haze by distance in each material gave depth underwater for almost nothing.
- Objects that cut through a water surface show as a disc; keep them just behind it.
- Check joints at phone size: parts that touch can still look detached when their colour matches the background.
- Look at the first shot at full size before the full render. Its flaws were only "minor" on small contact sheets.

**Keep:** 16 samples plus the denoiser; animation as functions of time cued by spoken words, so one shot can be
re-rendered alone; the draft of every frame before the full render; one reusable lake block for every cutaway.
