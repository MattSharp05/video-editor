# How a toilet flushes (sci-toilet-flush)

Status: in production (2026-12-18), not posted. Blender science run 5, film 2 of 10; read `lab/blender-science-run/run5.md`
and `run4.md` first. Made unsupervised: every decision is logged here with its reason; fresh judge agents stand in for Matthew.

## Goal and format
- Reel 1080×1920, 30 fps, 55–62 s, captions on. Voice Kokoro am_michael, directed line by line. Music "Floating Cities"
  (Kevin MacLeod, CC BY 4.0, credit in `caption.md`).
- A 3rd grader can follow it: complete sentences, no questions, about 10 words a sentence, 13 at most.
- Matthew (run4.md, run5.md): same 3D style as the earlier films, bright engaging colours, push Blender hard, go deep inside
  like the keyboard film, as few flaws as possible, no line over 170 wpm. Clean and cheerful: the tank and pipes with clear
  blue water, nothing gross. No brand names or logos.

## The idea (one sentence)
A flush is a fast dump of tank water that fills the bent pipe behind the bowl, so the water falling down its far side pulls
the bowl empty until air gets in; then the float refills the tank and switches itself off.

## Showpiece shots (named 2026-12-18 before the build)
| Shot | What |
|---|---|
| s03 the slice | A cutting plane sweeps through the whole toilet in place; the porcelain becomes a coral section with the blue bent pipe and bowl water inside, and the camera turns side on. |
| s06 inside the tank | The tank's front cut away: chrome handle, gold chain of 34 links with a real sag, red flap lifting on its hinge, purple fill valve with a yellow float riding the water. |
| s08 rim rain | Section through the bowl: water runs round the hidden rim channel and falls from 28 rim holes as blue streams. |
| s10 the pull | Side section: the bent pipe full, streaks running over the hump and down the far side, white arrows showing the pull, the bowl level dropping. |
| s13 the gurgle | The bowl runs low, air bubbles break into the bent pipe and the column falls apart. |

## Decisions (each with its reason)
| Decision | Chosen | Why |
|---|---|---|
| Structure | `unexpected-fact-cause-implication` | The hook is a true surprise (a cup won't flush, a bucket will); the chain explains it; the cup and the tank-as-bucket are the implication. |
| Hook | H1 × V1 (see Hooks) | Fresh hook judge, 12/12. |
| Hook wording | shortened after the pick | First sentence ends by about 3 s and the script fits 60 s; same technique and facts (F31, F32). |
| Misconception | none named | The film never says "it pushes"; the pull is shown and named. |
| Word for the trap | "bent pipe" and "hump" | A 3rd grader knows both; "trapway" and "siphon" go to the post caption. |
| Colours | white porcelain cut in coral; clear blue water; mint floor tiles; lemon wall; red flap; gold chain; chrome handle; purple fill valve; yellow float; teal overflow and refill tube; lime bucket; pink cup | One colour per part, all film. Blue is kept for water only. |
| Look | AgX "Punchy" look, exposure −0.35 | The first board read pale and milky (AgX Medium High Contrast); Punchy brought the colours back without clipping the white porcelain. |
| Speed labels | "SHOWN SLOWED DOWN" (s08–s15), "SHOWN SPED UP" (s16–s20, s24) | The flush clock runs in real seconds (refill about half a minute); shots run it slower or faster and say so. |
| Not said | siphon jets, the trap's sewer-gas seal, water per flush, dual flush, the inventor stories | Post caption (true, off the chain). |
| Bloom | skipped | The microwave film's bloom.py was tried on test frames: in this pale bathroom it washed the whites and the coral out. |
| Shot s18 | cut | The tube-into-pipe close-up couldn't be read at phone size (art judge); s19 now opens on the tube and follows the water down the pipe. |
| Handle arm angle | 22° (was 40°) | At 40° the arm poked through the tank lid; s05 (outside) was rendered before the change and still swings 40°. Nobody sees the arm there. |
| Cutaway parts | tank parts sliced in every X-cut shot (round 3) | Unsliced, the valve and float stood in front of the cut wall in wide shots (fresh viewer 3). |
| Sources | Fact checks in the main session on Kohler and Korky pages and Mental Floss and Roto-Rooter (F31, F32); HowStuffWorks refused the fetch (excluded); the rest rest on the researcher | `research.json` → `checked` on each claim. |

## Hooks
| Id | Line | Technique | Judge |
|---|---|---|---|
| H1 | A cup of water won't flush a toilet. But dump a bucket in fast, and the toilet flushes! | `contradiction` | 12/12, **picked** |
| H2 | Your toilet doesn't just push the water down. A bent pipe pulls the bowl empty! | `counter-intuitive` | 9 |
| H3 | Every flush ends with a gurgle. That sound is air breaking a pull inside a hidden pipe. | `hidden-mechanism` | 7, sent back |

Opening picture V1 `subject-alive`: a bright bathroom, low over the open toilet, a small pink cup already tipping, a thin
stream falling into the still blue bowl water; card "A CUP WON'T FLUSH IT" from frame 0.

## Script reviews
- Two script-review rounds (round 1: 0 blocking, 3 major, 5 minor; round 2: 0 blocking, 2 major, 6 minor), all fixed; three
  3rd-grade reader passes (the last found no must-fix). `qa.py --stage script`: 24 pass, 4 warn, 0 fail (hook first
  sentence 3.2 s; no limit line; one 13-word sentence; F22/F23 have no outcome in plan.json, both post caption).

## Direction (voice, line by line)
<!--direction-->
| # | Tone | Role | Line | Stress | Direction | Speed | Pause before / after (s) | Length (s) | wpm | Heard right |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | hook | hook | A cup of water won't flush a toilet. But dump a bucket in fast, and the toilet flushes! | won't flush, bucket, fast, flushes | Cheeky, like showing a magic trick. Flat and a little let down on "won't flush", then a quick lift and a grin on "bucket", hurry "in fast", and land bright on "flushes". | 0.82 | 0.0 / 0.15 | 6.62 | 163 | yes |
| 2 | explain | parts | Behind the bowl, a bent pipe holds water up to a hump. | bent pipe, hump | Like letting a friend in on a hiding place: lower and slower on "Behind the bowl", then trace the shape with your voice, up on "bent pipe" and over on "hump". | 0.82 | 0.0 / 0.18 | 4.34 | 166 | yes |
| 3 | explain | mechanism | Push the handle, and a little chain lifts a red flap. | chain, red flap | Brisk and clear, one step after another: a small press on "Push", then pull upward on "lifts" and name "red flap" crisply. | 0.82 | 0.0 / 0.18 | 4.08 | 162 | yes |
| 4 | explain | mechanism | The flap floats up, so the tank water rushes into the bowl. | floats up, rushes | Light and easy on "floats up", like something drifting, then speed up and pour out "rushes into the bowl". | 0.82 | 0.0 / 0.18 | 4.5 | 160 | yes |
| 5 | explain | mechanism | The rush fills the bent pipe, all the way over the hump. | rush, over the hump | Rising excitement: push on "rush", build through "fills the bent pipe" and tip over the top on "over the hump". | 0.82 | 0.0 / 0.18 | 4.29 | 168 | yes |
| 6 | explain | mechanism | Then the water falling down the other side pulls the bowl empty. | falling, pulls the bowl empty | The big moment, said with wonder: let "falling down the other side" drop in pitch, then lean hard on "pulls" and finish firm on "empty". | 0.82 | 0.0 / 0.18 | 4.5 | 160 | yes |
| 7 | explain | mechanism | When the bowl gets low, air sneaks in and stops the pulling. | air sneaks in, stops | Playful: a little sneaky on "air sneaks in", with a smile, then set down "stops the pulling" plainly. | 0.82 | 0.0 / 0.18 | 4.46 | 161 | yes |
| 8 | explain | mechanism | As the tank empties, the flap closes and a yellow float sinks. | closes, yellow float, sinks | Calmer now, the tidy-up part: a soft tap on "closes", then let your voice sink with "sinks". | 0.827 | 0.0 / 0.18 | 4.46 | 162 | yes |
| 9 | explain | mechanism | The low float switches the water on, so the tank refills. | switches the water on, refills | Like flipping a light switch: bright on "switches the water on", then rise steadily through "refills". | 0.82 | 0.0 / 0.18 | 4.06 | 163 | yes |
| 10 | explain | mechanism | A thin tube refills the bowl too. | thin tube, bowl | A quick side note, light and friendly; point at "thin tube". | 0.82 | 0.0 / 0.18 | 2.62 | 160 | yes |
| 11 | explain | mechanism | Then the float rises and switches the water off. | float rises, off | Satisfied and neat: rise on "float rises", then a crisp, final "off", like closing a lid. | 0.82 | 0.0 / 0.18 | 3.48 | 155 | yes |
| 12 | explain | evidence | A cup is too small to fill the bent pipe. Its water just trickles over. | too small, trickles over | Back to the trick, a little knowing: shrink your voice on "a cup", lean on "too small", then let it dribble gently on "trickles over". | 0.82 | 0.0 / 0.18 | 5.62 | 160 | yes |
| 13 | payoff | payoff | So your tank is the bucket, and falling water does the pulling! | tank is the bucket, pulling | A beat before it. Slow and sure, the whole trick in one line; smile on "tank is the bucket" and drop the pitch on "pulling". | 0.82 | 0.27 / 0.24 | 4.67 | 154 | yes |
<!--/direction-->

## Render times (full size, Cycles on the GPU with the denoiser)
<!--times-->
| Shot | Engine | Samples | Frames rendered | s/frame | Scene build (s) | Minutes |
|---|---|---|---|---|---|---|
| s01 | cycles | 16 | 88 | 1.96 | 0.7 | 2.9 |
| s02 | cycles | 16 | 342 | 1.75 | 0.8 | 10.0 |
| s03 | cycles | 16 | 162 | 2.51 | 0.7 | 6.8 |
| s04 | cycles | 16 | 243 | 2.63 | 0.7 | 10.7 |
| s05 | cycles | 16 | 53 | 1.73 | 0.6 | 1.5 |
| s06 | cycles | 16 | 300 | 4.20 | 0.6 | 21.0 |
| s07 | cycles | 16 | 228 | 6.08 | 0.6 | 23.1 |
| s08 | cycles | 16 | 332 | 3.13 | 0.7 | 17.4 |
| s09 | cycles | 16 | 540 | 2.82 | 0.8 | 25.4 |
| s10 | cycles | 16 | 348 | 2.78 | 0.8 | 16.1 |
| s11 | cycles | 16 | 159 | 2.81 | 0.6 | 7.5 |
| s12 | cycles | 16 | 128 | 2.99 | 0.6 | 6.4 |
| s13 | cycles | 16 | 152 | 3.59 | 0.7 | 9.1 |
| s14 | cycles | 16 | 252 | 4.15 | 0.7 | 17.4 |
| s15 | cycles | 16 | 55 | 5.33 | 0.6 | 4.9 |
| s16 | cycles | 16 | 170 | 4.47 | 0.8 | 12.7 |
| s17 | cycles | 16 | 84 | 4.21 | 0.7 | 5.9 |
| s19 | cycles | 16 | 336 | 3.63 | 0.8 | 20.4 |
| s20 | cycles | 16 | 220 | 4.45 | 0.9 | 16.3 |
| s21 | cycles | 16 | 243 | 2.84 | 0.7 | 11.5 |
| s22 | cycles | 16 | 303 | 2.81 | 0.7 | 14.2 |
| s23 | cycles | 16 | 156 | 1.86 | 0.7 | 4.8 |
| s24 | cycles | 16 | 324 | 3.06 | 0.9 | 16.5 |
| **All** | | | 5218 | 3.25 | | **283** |
<!--/times-->

## Guidance read (2026-12-18)
- Run: run5.md, run4.md, run2.md, README, PARALLEL, results.md (run 1–4), CLAUDE.md; the keyboard film's brief; the
  microwave film's brief, parts.py, scenes.py, look.py, bloom.py, full.sh and captions.json.
- Script: video-script SKILL, research, plan, structures.json, explainers, picture-first, hook-types (.md, .json), order,
  ear-rules, pacing, script-review, all before their steps.
- Style and film: the 3D science shorts kit SKILL, look, story_format, moves; bsci.py, voice.py, cut.py, assemble.py,
  mixlib.py, docs.py, sheet.py, board.sh and metrics gpu.py / mark.py.
- Voice: lab/voice-picker tones.json.

## Checks on the final
(filled in at delivery)

## Blender lessons (for the next films)
- A water level made by intersecting a cavity with a moving box needs a tall box (here ±30 cm), or the water is a thin skin.
- A stream from a tipped container must start at the container's real lowest lip: compute it from the container's
  rotation (s02) instead of placing it by eye, or the water appears in mid-air.
- A raised toilet lid sits right in front of the tank, so a Y cut through the tank slices it into a grey dish in the
  close-ups; leave the seat out of tank shots.
- Flow streaks (bands moving along a tube) read as water in a pipe, but on a thick falling stream they read as a candy
  stripe; keep them faint on streams (`streak=.12`).
- Kokoro's slowest speed (0.82) still reads 170+ wpm on short lines; give each line a wpm target so voice.py stretches it.
- Check every rig's rotation sign with a motion strip before the full render: the flap's sign was wrong, so it swung DOWN
  into the drain, and three rounds of "the flap looks smashed" notes were spent on that bug's symptoms.
- A shader cut slices only materials that clip: every part inside a cut-open object must use the same clip, or in wide
  shots the parts float in front of the cut wall. Two viewers saw it; the first explanation ("it stands on the floor")
  was wrong.
- An eased camera move (smoothstep) freezes for the last half-second of a shot; with a cut straight after, the move reads
  as a hitch. Use an even move on shots that cut on motion.
- Spiral bands mixed into the water's colour make a swirl read from above; a uniform blue disk reads as a "blue ball".

## For Matthew
(filled in at delivery)
