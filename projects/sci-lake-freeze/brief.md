# Why a lake freezes from the top (sci-lake-freeze)

Status: rendering v1 (2026-12-16). Film 2 of 3 in the Blender science run; read `lab/blender-science-run/README.md` first.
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
| 4 | explain | mechanism | In fall, cold air chills the top water. That water gets heavier, and sinks. | heavier, sinks | Easy and steady; let the voice sink with the last word. | 0.862 | 0.0 / 0.17 | 5.02 | 167 | NO |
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

<!--/times-->
