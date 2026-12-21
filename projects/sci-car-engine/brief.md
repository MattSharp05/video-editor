# How a car engine makes a car go (sci-car-engine)

Status: delivered 2026-12-21 as `renders/sci-car-engine_v1.mp4` (62.00 s, 42.1 MB). Blender science run 5, film 3 of 10; read `lab/blender-science-run/run5.md` and `run4.md` first.
Made unsupervised: every decision is logged here with its reason; fresh judge agents stand in for Matthew.
Started in one session on 2026-12-20, stopped when the Mac restarted at 16:53, finished in a second session from 2026-12-21.

## Goal and format
- Reel 1080×1920, 30 fps, 55–62 s, captions on. Voice Kokoro am_michael, directed line by line. Music "Floating Cities"
  (Kevin MacLeod, CC BY 4.0, credit in `caption.md`).
- A 3rd grader can follow it: complete sentences, no questions after the hook, about 10 words a sentence, 14 at most.
- Matthew (run4.md): bright engaging colours, push Blender hard, go deep inside like the keyboard film, as few flaws as possible.
- No brand names or logos on the car or the engine. No outside models: everything was built in Blender.

## The idea (one sentence)
Burning fuel shoves a piston straight down a tube, and a bent bar turns each push into the spin that turns the wheels.

## Showpiece shots (named before the full render)
| Shot | What |
|---|---|
| s04 the slice | The front half of the closed engine, really cut in two, slides away; the piston, arm, crank, cams and doors stay whole and keep moving. |
| s07 under the doors | From inside the tube, looking up: light shows through the open door, which swings up and shuts on the word. |
| s09-s12 the fire | Arcs in the plug's gap, a flame front that spreads from the spark and eats the dots, then a body of fire that fills the space over the piston as it is slammed down. |
| s21 the gears | Three gears with real tooth shapes, phased so a tooth always meets a gap. |
| s22 the x-ray car | The rolling car turns to red glass; gold parts carry the spin from the engine to the back wheels. |

Every engine part, dot, flame and puff is placed from one number, the crank angle, with real proportions (bore 8.8, stroke 8.6, arm 14)
and cams that touch their valves by the real follower rule.

## Decisions (each with its reason)
| Decision | Chosen | Why |
|---|---|---|
| Structure | `mystery-explanation-payoff` | The viewer has seen the effect (a car rolls) and never the cause. |
| Hook | H1 × V1 (see Hooks) | Fresh hook judge, 12/12. |
| "Fuel", never "gas" for it | "hot gas" and "burned gas" only for what the fire makes | Two readers heard "gas" as gasoline; "The fire makes hot gas" says where it comes from. |
| Line 8 | "But pistons push straight, so they can't spin a wheel." | "…on its own" ran at 185 words a minute even at the voice's slowest; the new line also says why. |
| Doors | valves are "a little door" and "a second door" | 3rd-grade words; the caption names them valves. |
| What lifts the piston | shown (the turning crank), not said | The script is at its length limit; three readers asked, so the crank stays in frame in the lifting shots. |
| Moving parts | kept whole; only the block is sliced | The sliced piston read as flat (first session's look test). The piston is sliced only in s17, where the arm joins it. |
| Colour view | Khronos PBR Neutral, not AgX | AgX washed the toy colours pale. |
| The number | "can push each piston ten times a second" | F29: at 1,200 turns a minute, ten rounds a second. |
| Valve lift | 1.35 cm, a little more than real | The opening has to read on a phone. |
| Not used | claim F17 (heat and volume of the burned gas) | Not approved. |
| Speed | the engine is shown slowed down and labelled | At real speed the crank would turn 240° a frame. |

## Hooks
| Id | Line | Technique | Judge |
|---|---|---|---|
| H1 | An engine's pistons only go up and down. But a car's wheels spin around! | `contradiction` | 12, **picked** |
| H2 | Inside a running car engine, fuel burns in tiny flames. Each flame shoves a metal piston down. | `hidden-mechanism` | 8-9 |
| H3 | The spark in a car engine doesn't push the car. The burning fuel does the pushing. | `counter-intuitive` | 7 |

Opening picture V1 `subject-alive`: the cut-open red car already rolling, pistons already pumping. The first sentence ends at 2.8 s in
the recorded voice (the checker's estimate was 3.2 s).

## Script reviews
- Two fresh script-review rounds: round 1 found 0 blocking, 2 major, 6 minor; round 2 found 0 blocking, 0 major, 3 minor. All fixed in words or, for "what
  lifts the piston", in the picture. Three 3rd-grade reader passes; the last found no fragments, no questions and one gap (what lifts
  the piston), handled in the picture.
- Changed after the last reader, by the main session only: line 2 "in a tube", line 5 "and it burns super fast", line 8 (above).
- `qa.py --stage script`: 23 pass, 4 warn, 0 fail; reading level 3.0. Left: no "limit" line (nothing to be fair about), sentences of 13-14 words (his limit is 14).

## Direction (voice, line by line)
<!--direction-->
| # | Tone | Role | Line | Stress | Direction | Speed | Pause before / after (s) | Length (s) | wpm | Heard right |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | hook | hook | An engine's pistons only go up and down. But a car's wheels spin around! | up and down, spin around | Bright and puzzled, like spotting a magic trick. Bob your voice on "up and down", a tiny stop after "down", then open wide and roll "spin around" with a grin. | 0.88 | 0.0 / 0.1 | 5.13 | 164 | yes |
| 2 | explain | parts | Each piston is a metal plug that slides in a tube. | piston, slides | Friendly and clear, showing a toy: name "piston" crisply, then let "slides in a tube" glide smoothly. | 0.82 | 0.0 / 0.11 | 4.12 | 160 | yes |
| 3 | explain | mechanism | First, a little door opens, and the falling piston pulls in air and fuel. | door opens, falling, air and fuel | Light and curious: a small lift on "door opens", let your voice sink on "falling", then breathe in on "pulls in" and name "air and fuel" evenly. | 0.82 | 0.0 / 0.11 | 5.14 | 163 | yes |
| 4 | explain | mechanism | Then the door shuts, and the rising piston squeezes the mix. | shuts, rising, squeezes | Firmer: a quick tap on "shuts", then tighten your voice and lean slowly into "squeezes". | 0.852 | 0.0 / 0.11 | 4.16 | 159 | yes |
| 5 | explain | mechanism | A spark lights the fuel, and it burns super fast. | spark, super fast | A small snap on "spark", then speed up and get excited on "burns super fast". | 0.823 | 0.0 / 0.11 | 3.82 | 157 | yes |
| 6 | explain | mechanism | The fire makes hot gas that swells up and shoves the piston down hard! | hot gas, swells up, shoves | The big moment: swell on "swells up", hit "shoves" hard, and drop low and strong on "down hard". | 0.82 | 0.0 / 0.11 | 5.25 | 160 | yes |
| 7 | explain | mechanism | Then a second door opens, and the rising piston pushes the burned gas out. | second door, burned gas out | Calmer, tidying up: easy on "second door", then sweep it away on "burned gas out". | 0.841 | 0.0 / 0.11 | 5.24 | 160 | yes |
| 8 | explain | rest | But pistons push straight, so they can't spin a wheel. | straight, can't spin | Slow down and lower your voice, like noticing a problem; draw a straight line with "straight", then lean on "can't spin" and let it hang. | 0.82 | 0.0 / 0.11 | 3.75 | 160 | yes |
| 9 | explain | mechanism | So a metal arm joins the piston to a bent bar called a crank. | metal arm, crank | Back up to speed, like showing the answer: point at "metal arm", then name "crank" clearly and proudly. | 0.82 | 0.0 / 0.11 | 5.25 | 160 | yes |
| 10 | explain | mechanism | Each push turns the crank, like feet pushing bike pedals. | turns the crank, bike pedals | Warm and easy, like everyone knows this: a round, rolling feel on "turns", and a smile on "bike pedals". | 0.95 | 0.0 / 0.11 | 3.76 | 160 | yes |
| 11 | explain | mechanism | The spinning crank turns gears, and the gears turn the wheels. | gears, wheels | Moving along, one thing handing on to the next: step up on "gears", then land on "wheels". | 0.82 | 0.0 / 0.11 | 4.2 | 157 | yes |
| 12 | explain | evidence | A running engine can push each piston ten times a second! | ten times a second | Amazed and quick: hurry "ten times a second" a little, like it's hard to keep up. | 0.82 | 0.0 / 0.11 | 4.12 | 160 | yes |
| 13 | payoff | payoff | So burning fuel pushes pistons, and the crank changes each push into a spin! | burning fuel, changes, spin | A beat before it. Slow, sure and happy, the whole trick in one line: press "burning fuel", then roll it out and land bright on "spin". | 0.857 | 0.17 / 0.15 | 5.54 | 151 | yes |
<!--/direction-->

## Render times (full size, Cycles on the GPU with the denoiser)
<!--times-->
| Shot | Engine | Samples | Frames rendered | s/frame | Scene build (s) | Minutes |
|---|---|---|---|---|---|---|
| s01 | cycles | 16 | 92 | 1.35 | 1.9 | 2.1 |
| s02 | cycles | 16 | 130 | 1.44 | 1.9 | 3.1 |
| s03 | cycles | 16 | 69 | 1.09 | 0.0 | 1.3 |
| s04 | cycles | 16 | 177 | 2.07 | 0.9 | 6.1 |
| s05 | cycles | 16 | 132 | 2.74 | 0.6 | 6.0 |
| s06 | cycles | 16 | 93 | 2.23 | 0.6 | 3.5 |
| s07 | cycles | 16 | 153 | 2.11 | 0.5 | 5.4 |
| s08 | cycles | 16 | 78 | 2.26 | 0.6 | 2.9 |
| s09 | cycles | 16 | 236 | 4.98 | 0.6 | 19.6 |
| s10 | cycles | 16 | 300 | 3.22 | 0.6 | 16.1 |
| s11 | cycles | 16 | 279 | 2.36 | 0.5 | 11.0 |
| s12 | cycles | 16 | 345 | 2.40 | 0.6 | 13.8 |
| s13 | cycles | 16 | 128 | 3.65 | 0.6 | 7.8 |
| s14 | cycles | 16 | 196 | 2.42 | 0.7 | 7.9 |
| s15 | cycles | 16 | 51 | 1.19 | 0.1 | 1.0 |
| s16 | cycles | 16 | 66 | 1.18 | 0.1 | 1.3 |
| s17 | cycles | 16 | 78 | 2.58 | 0.5 | 3.4 |
| s18 | cycles | 16 | 252 | 1.28 | 0.0 | 5.4 |
| s19 | cycles | 16 | 122 | 2.55 | 0.6 | 5.2 |
| s20 | cycles | 16 | 56 | 1.00 | 0.6 | 0.9 |
| s21 | cycles | 16 | 118 | 1.03 | 1.1 | 2.1 |
| s22 | cycles | 16 | 142 | 2.91 | 2.9 | 6.9 |
| s23 | cycles | 16 | 79 | 1.32 | 0.2 | 1.7 |
| s24 | cycles | 16 | 106 | 1.47 | 0.2 | 2.6 |
| s25 | cycles | 16 | 249 | 2.53 | 0.7 | 10.5 |
| s26 | cycles | 16 | 412 | 1.45 | 1.9 | 10.0 |
| **All** | | | 4139 | 2.28 | | **158** |
<!--/times-->

## Guidance read (2026-12-21)
- Run: run5.md, run4.md, run2.md, README, PARALLEL, results.md (runs 1-5), CLAUDE.md; the microwave film's brief; the toilet film's scenes, mix, bloom and render scripts.
- Script: script-review, ear-rules, order, pacing. Research, plan and hooks were done by the first session.
- Style and film: the kit's look, moves and machines pages; realistic-3d README; the shared tools in full.
- Not opened: `origin/claude/sci-bluetooth-keyboard` directly (its helpers came through kit.py), animated-video SKILL.md and its other step pages.

## Checks on the final file
- 62.00 s, 1080x1920, 30 fps, 1,860 frames, 42.1 MB. Mix -14.1 LUFS, peak -2.0 dBFS in the MP4; voice 13.8 dB over the music while speaking (the music gap was widened from 11 to 13 dB so it stopped masking words).
- Lines 1 and 10 were retaken at the same length, each with a tiny pause ("wheels, spin", "pushing, bike"), because speech recognition misheard "wheels" and "bike". Now 0 differences in 158 words. Lines run 151-164 words a minute.
- `qa.py --stage render`: 17 pass, 5 warn, 2 fail, both explained:
  - `sync.captions` is false: it matched "a" to an earlier "a"; both captions start on their own word.
  - `render.flicker`: the brightness steps are the one spark flash (up to +7 of 255 at 19.6 s), the engine opening (8.2 s) and the small fires in the four-cylinder shots (about 3 of 255). The spark's wobble and the four-cylinder flashing were reduced; one real flash stays because it is the spark.
  - Warnings: seven cuts fall mid-sentence but on a change of picture; ten or so labels are on screen under 1.5 s; the squeeze sound starts 6 frames early; whoosh leads; no key words listed for the checker.
- Four fresh viewers on the final frames, over three fix rounds plus a last look: no must-fix flaw from any. Viewers 1-3 each gave the film 8/10; the last viewer scored the three re-rendered passages 8, 7 and 9.
- Nobody has listened to the film: sound was measured and speech-recognized only.
- Shared tool changed on this branch: `lab/blender-science-run/assemble.py` takes caption `"breaks"` (from the microwave branch) and no longer leaves a card up one frame past its cut.

## For Matthew
- Please listen once with sound: "bike" at about 46 s, "wheels" at about 4 s, and whether the music (13.8 dB under the voice) is loud enough.
- Three flaws a viewer may notice were left when the fix rounds ran out: the smoke looks like lumpy puffs, not gas (28-31 s); a small jump in size at the 26.2 s cut; the view up the tube takes a moment to place (14.8-16.5 s). Smoke made as a real cloud is the one worth asking for in a v2.
- STRAIGHT PUSH (0.88 s) and GEARS (0.82 s) are short for a card; longer needs a slower film, and it is already at 62 s.
- The toy car's gear ratio is not worked out: its shaft and axle speeds are for show.
- Claim F17 (heat and volume of the burned gas) was not used.
