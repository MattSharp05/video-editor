# How a microwave heats food (sci-microwave-heat)

Status: in production (2026-12-18), not posted. Blender science run 5, film 1 of 10; read `lab/blender-science-run/run5.md`
and `run4.md` first. Made unsupervised: every decision is logged here with its reason; fresh judge agents stand in for Matthew.

## Goal and format
- Reel 1080×1920, 30 fps, 55–62 s, captions on. Voice Kokoro am_michael, directed line by line. Music "Floating Cities"
  (Kevin MacLeod, CC BY 4.0, credit in `caption.md`).
- A 3rd grader can follow it: complete sentences, no questions after the hook, about 10 words a sentence, 14 at most.
- Matthew (run4.md): bright engaging colours, push Blender hard, go deep inside like the keyboard film, as few flaws as possible.
- Explains how it works; never suggests opening an oven. No brand names or logos.

## The idea (one sentence)
A tube makes invisible waves, the metal box and the door's holey sheet keep them in, and the waves twist the water in food
back and forth until it is hot.

## Showpiece shots (named 2026-12-18, before the build)
| Shot | What |
|---|---|
| s03 the slice | A cutting plane sweeps through the closed oven in place; the camera falls toward the tube in its bay. |
| s05 the pinwheel | The tube cut along its axis: gold electrons whirl in five curved spokes inside the copper block, between the vanes. |
| s07 the bounce | The cut oven: pink wave fronts pour from the duct and bounce off every metal wall over the soup. |
| s09 the mesh | Macro of the door's holes: a pink wave far wider than a hole strikes the sheet and turns back while warm light streams out. |
| s11-s14 inside the soup | Through the surface to the water bits: the pink push flips, every bit rocks to follow, bumps its neighbours and glows orange. |
| s15-s16 the half bowl | The bowl cut in half: pink only in the outer inch, orange heat creeping to the middle. |

## Decisions (each with its reason)
| Decision | Chosen | Why |
|---|---|---|
| Structure | `unexpected-fact-cause-implication` | The hook is a true fact that upsets a guess (no burner, yet it heats); the chain is the cause; the outer inch is the implication. |
| Hook | H1 × V1 (see Hooks) | Fresh hook judge. |
| Hook wording | "no hot burner", not the judge's "no hot coils" | The tube has a heated filament, which an expert would call a hot coil; a burner is the heating part of a stove or oven. |
| Misconception | none named | "Inside out" is answered by the limit lines (the waves reach about an inch, the middle warms as heat spreads) without saying the myth. |
| Colours | mint oven; silver metal; magenta-pink waves; gold electrons; copper block; cobalt minus end and white plus ends; orange heat; green soup; yellow bowl; peach and cream kitchen | One colour per part, all film. Pink stands for the invisible waves (card "WAVES DRAWN PINK"). Orange is kept for heat only. |
| The number | "billions of times every second", card "2.45 BILLION FLIPS A SECOND" | F05 (2,450 MHz) and F45 (McGill: "flipping back and forth some 2.45 billion times a second"). "Over two billion" had no quote with that number. |
| Not said | hot spots and the turning plate, other molecules (fat, sugar, protein), not radioactive, no waves left after it stops, the inventor story | Post caption (true, off the chain), except the inventor story, which rests on secondary sources only. |
| Sources | Fact checks in the main session on FDA, HyperPhysics, NASA, TU Delft and McGill pages; the UF course PDF and Health NZ pages couldn't be opened here, so their claims rest on the researcher | `research.json` → `checked` on each claim. |

## Hooks
| Id | Line | Technique | Judge |
|---|---|---|---|
| H1 | Your microwave has no hot burner inside. It heats your soup by shaking the water in it. | `counter-intuitive` | 10 as first written ("no fire": a straw man), 12 reworded; **picked** |
| H2 | Your microwave's window is full of holes. But the waves inside can't get out. | `contradiction` | 10: its payoff is a side point |
| H3 | Press start, and a tube behind the buttons makes waves. They flip over two billion times a second. | `hidden-mechanism` | 8: the long number card can't be read in a second |

Opening picture V1 `subject-alive`: inside the lit oven at the plate, the soup surface shimmering, the first wisp of steam on
"shaking", no pink yet, the door's holes soft in the foreground, card in the upper third.

## Guidance read (2026-12-18)
- Run: run5.md, run4.md, run2.md, README, PARALLEL, results.md (run 1-3, and the run 4 section pushed after the start), CLAUDE.md;
  the keyboard film's brief, parts.py (helpers), look.py, bloom.py, full.sh and the start of scenes.py; the watch film's brief.
- Script: video-script SKILL, research, plan, structures.json, explainers, picture-first, hook-types (.md, .json), order,
  ear-rules, pacing, script-review, all before their steps.
- Style and film: the 3D science shorts kit SKILL, look, story_format, moves; animated-video SKILL; bsci.py, voice.py and the other shared tools' headers.
- Voice: lab/voice-picker tones.json.

## For Matthew
- Nothing yet.
