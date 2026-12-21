# How a car engine makes a car go (sci-car-engine)

Status: STATUSLINE. Blender science run 5, film 3 of 10; read `lab/blender-science-run/run5.md` and `run4.md` first.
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
| s04 the slice | A cutting plane sweeps through the closed engine in place; the piston, arm, crank, cams and doors stay whole and keep moving. |
| s07 under the doors | From inside the tube, looking up: the blue door shuts flush with the roof among the dots of air and fuel. |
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

Opening picture V1 `subject-alive`: the cut-open red car already rolling, pistons already pumping. The first sentence ends at 2.9 s in
the recorded voice (the checker's estimate was 3.2 s).

## Script reviews
- Two fresh script-review rounds: round 1 found 0 blocking, 2 major, 6 minor; round 2 found 0 blocking, 0 major, 3 minor. All fixed in words or, for "what
  lifts the piston", in the picture. Three 3rd-grade reader passes; the last found no fragments, no questions and one gap (what lifts
  the piston), handled in the picture.
- Changed after the last reader, by the main session only: line 2 "in a tube", line 5 "and it burns super fast", line 8 (above).
- `qa.py --stage script`: 23 pass, 4 warn, 0 fail; reading level 3.0. Left: no "limit" line (nothing to be fair about), sentences of 13-14 words (his limit is 14).

## Direction (voice, line by line)
<!--direction-->
<!--/direction-->

## Render times (full size, Cycles on the GPU with the denoiser)
<!--times-->
<!--/times-->

## Guidance read (2026-12-21)
- Run: run5.md, run4.md, run2.md, README, PARALLEL, results.md (runs 1-5), CLAUDE.md; the microwave film's brief; the toilet film's scenes, mix, bloom and render scripts.
- Script: script-review, ear-rules, order, pacing. Research, plan and hooks were done by the first session.
- Style and film: the kit's look, moves and machines pages; realistic-3d README; the shared tools in full.
- Not opened: `origin/claude/sci-bluetooth-keyboard` directly (its helpers came through kit.py), animated-video SKILL.md and its other step pages.

CHECKS

## For Matthew
FORMATTHEW
