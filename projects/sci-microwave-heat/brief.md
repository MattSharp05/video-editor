# How a microwave heats food (sci-microwave-heat)

Status: finished (2026-12-18), not posted. Blender science run 5, film 1 of 10; read `lab/blender-science-run/run5.md`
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

## Showpiece shots (named 2026-12-18 before the build; numbers are the final 22-shot list)
| Shot | What |
|---|---|
| s03 the slice | A cutting plane sweeps through the closed oven in place; the camera falls toward the tube in its bay. |
| s05-s06 the pinwheel and the gaps | Inside the tube's copper block: gold electrons whirl in five curved spokes; each gap between the vanes glows pink as a spoke tip passes. |
| s08 the bounce | The cut oven: pink wave fronts pour from the duct and bounce off every metal wall over the soup. Echoes are computed from mirror-image sources, not placed by hand. |
| s10 the mesh | Macro of the door's sheet: a pink wave many holes wide meets it and turns back. |
| s13-s19 inside the soup | Through the surface to the water bits: the pink push swings, every bit turns to follow (integrated turn equation), they bump and the plus ends and the soup turn orange. |
| s20-s21 the half bowl | The soup cut in half (a real half mesh with a flat section): pink only in the outer inch, orange heat creeping to the middle. |

## Decisions (each with its reason)
| Decision | Chosen | Why |
|---|---|---|
| Structure | `unexpected-fact-cause-implication` | The hook is a true fact that upsets a guess (no burner, yet it heats); the chain is the cause; the outer inch is the implication. |
| Hook | H1 × V1 (see Hooks) | Fresh hook judge. |
| Hook wording | "no burner", not the judge's "no hot coils" | The tube has a heated filament, which an expert would call a hot coil; a burner is the heating part of a stove or oven. |
| Misconception | none named | "Inside out" is answered by the limit lines (the waves reach about an inch, the middle warms as heat spreads) without saying the myth. |
| Colours | mint oven; silver metal; magenta-pink waves; gold electrons; copper block; cobalt minus end and white plus ends; orange heat; green soup; yellow bowl; peach and cream kitchen | One colour per part, all film. Pink stands for the invisible waves (card "WAVES DRAWN PINK"). Orange is kept for heat only. |
| The number | spoken "billions of times a second", card "2.45 BILLION TIMES A SECOND" | F05 (2,450 MHz) and F45 (McGill: "flipping back and forth some 2.45 billion times a second"). "Over two billion" had no quote with that number. |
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

## Script reviews
- Two script-review rounds (round 1: 1 blocking, 2 major, 8 minor; round 2: 0 blocking, 1 major, 9 minor), all fixed; four
  3rd-grade reader passes (the last found no fragments, no questions, nothing a child couldn't follow; "burner" borderline).
  `qa.py --stage script`: 22 pass, 4 warn, 0 fail.

## Direction (voice, line by line)
<!--direction-->
| # | Tone | Role | Line | Stress | Direction | Speed | Pause before / after (s) | Length (s) | wpm | Heard right |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | hook | hook | Your microwave has no burner. It heats your soup by shaking its water. | no burner, shaking | Friendly and a little sly. Plain on "no burner", a tiny stop, then lean on "shaking" like a surprise. | 0.888 | 0.0 / 0.17 | 4.72 | 165 | yes |
| 2 | explain | parts | Inside is a tube with a magnet. | tube, magnet | Like opening a secret door: hush a little on "Inside", then set "tube" and "magnet" down clearly. | 0.82 | 0.0 / 0.21 | 2.54 | 166 | yes |
| 3 | explain | mechanism | The magnet swings tiny bits of electricity, called electrons, in circles. | electrons, circles | Light and quick, as if tracing a circle in the air; round off "circles". | 1.2 | 0.0 / 0.21 | 4.16 | 159 | yes |
| 4 | explain | mechanism | The electrons whirl past gaps in the metal, making waves you can't see. | gaps, can't see | Curious and careful; point at "gaps", then a small hush on "can't see", as if you wish you could. | 0.867 | 0.0 / 0.21 | 4.74 | 165 | yes |
| 5 | explain | mechanism | The waves bounce off the microwave's metal walls. | bounce, metal walls | Bouncy on "bounce", then firm and solid on "metal walls". | 1.0 | 0.0 / 0.21 | 3.03 | 158 | yes |
| 6 | explain | mechanism | The door has a metal sheet with tiny holes. | tiny holes | Pointing something out: slow a touch and shrink your voice on "tiny holes". | 0.82 | 0.0 / 0.21 | 3.26 | 166 | yes |
| 7 | explain | mechanism | The waves are too big for the holes, so they stay inside. | too big, stay inside | Matter of fact, a little pleased; close the door with your voice on "stay inside". | 0.82 | 0.0 / 0.21 | 4.36 | 165 | yes |
| 8 | explain | rest | Then the waves reach the soup. | soup | A turn in the story: slower, a breath before "soup", as the camera dives in. | 0.82 | 0.0 / 0.21 | 2.14 | 168 | yes |
| 9 | explain | mechanism | The waves push one way, then the other, billions of times a second. | one way, the other, billions | Rock with the push on "one way" and "the other", then open wide and amazed on "billions". | 0.82 | 0.0 / 0.21 | 4.72 | 165 | yes |
| 10 | explain | mechanism | Each water bit has a plus end and a minus end. | plus end, minus end | Clear and even, like naming two sides of a magnet; tap "plus" and "minus". | 0.82 | 0.0 / 0.21 | 3.99 | 165 | yes |
| 11 | explain | mechanism | The push tugs the ends opposite ways, so the bits twist back and forth. | opposite ways, twist | Pull the words apart on "opposite ways", then rock them on "back and forth". | 0.828 | 0.0 / 0.21 | 5.12 | 164 | yes |
| 12 | explain | mechanism | The twisting bits bump their neighbors. All that shaking is heat! | bump, heat | Busy and bumpy on the first sentence, then a happy little reveal on "heat". | 0.858 | 0.0 / 0.21 | 3.94 | 168 | yes |
| 13 | explain | limit | The waves only reach about one inch into the soup. | one inch | Calmer, a small "but" feeling; measure out "one inch" slowly. | 0.82 | 0.0 / 0.21 | 3.63 | 165 | yes |
| 14 | explain | limit | The middle warms later, as heat spreads toward it. | later, spreads | Warm and unhurried, letting "spreads toward it" drift in like the heat. | 0.82 | 0.0 / 0.21 | 3.29 | 164 | yes |
| 15 | payoff | payoff | So a microwave heats food by shaking its water. | shaking its water | A beat before it. Slow and certain, the whole film in one line; drop the pitch on "water". | 0.82 | 0.32 / 0.28 | 3.88 | 139 | yes |
<!--/direction-->

## Render times (full size, Cycles on the GPU with the denoiser)
<!--times-->
| Shot | Engine | Samples | Frames rendered | s/frame | Scene build (s) | Minutes |
|---|---|---|---|---|---|---|
| s01 | cycles | 16 | 71 | 3.53 | 0.2 | 4.2 |
| s02 | cycles | 16 | 74 | 3.79 | 0.3 | 4.7 |
| s03 | cycles | 16 | 83 | 3.39 | 0.8 | 4.7 |
| s04 | cycles | 16 | 320 | 4.70 | 0.7 | 25.1 |
| s05 | cycles | 16 | 51 | 2.33 | 0.3 | 2.0 |
| s06 | cycles | 16 | 94 | 3.01 | 0.4 | 4.7 |
| s07 | cycles | 16 | 54 | 6.45 | 1.0 | 5.8 |
| s08 | cycles | 16 | 97 | 18.29 | 2.6 | 29.6 |
| s09 | cycles | 16 | 208 | 9.84 | 1.9 | 34.1 |
| s10 | cycles | 16 | 348 | 0.74 | 0.1 | 4.3 |
| s11 | cycles | 16 | 50 | 11.17 | 1.7 | 9.3 |
| s12 | cycles | 16 | 71 | 13.29 | 2.6 | 15.8 |
| s13 | cycles | 16 | 85 | 0.67 | 0.7 | 1.0 |
| s14 | cycles | 16 | 63 | 0.66 | 1.2 | 0.7 |
| s15 | cycles | 16 | 126 | 0.67 | 0.2 | 1.4 |
| s16 | cycles | 16 | 288 | 0.53 | 0.2 | 2.5 |
| s17 | cycles | 16 | 63 | 0.68 | 1.3 | 0.7 |
| s18 | cycles | 16 | 71 | 0.78 | 0.6 | 0.9 |
| s19 | cycles | 16 | 54 | 0.79 | 1.1 | 0.7 |
| s20 | cycles | 16 | 115 | 4.41 | 0.8 | 8.5 |
| s21 | cycles | 16 | 114 | 4.56 | 0.7 | 8.7 |
| s22 | cycles | 16 | 136 | 2.02 | 0.4 | 4.6 |
| **All** | | | 2636 | 3.95 | | **174** |
<!--/times-->

## Guidance read (2026-12-18)
- Run: run5.md, run4.md, run2.md, README, PARALLEL, results.md (run 1-3, and the run 4 section pushed after the start), CLAUDE.md;
  the keyboard film's brief, parts.py (helpers), look.py, bloom.py, full.sh and the start of scenes.py; the watch film's brief.
- Script: video-script SKILL, research, plan, structures.json, explainers, picture-first, hook-types (.md, .json), order,
  ear-rules, pacing, script-review, all before their steps.
- Style and film: the 3D science shorts kit SKILL, look, story_format, moves; animated-video SKILL; bsci.py, voice.py and the other shared tools' headers.
- Voice: lab/voice-picker tones.json.

## Checks on the final (renders/sci-microwave-heat_v1.mp4, 1080×1920, 30 fps, 61.3 s)
- Measured: loudness −14.1 LUFS, peak −2.0 dBFS; music 11.8 dB under the voice; 0 word differences from the script
  (qa sync.transcript); every line ≤ 171 wpm (line 8; the rest 141–168).
- qa render: 16 pass, 6 warn, 2 fail. Both fails were checked by hand. `sync.captions` matches a caption's first word
  to an earlier "the" in the transcript; the caption in-times in qa-facts.json equal the word starts in words.json.
  `render.flicker` flags the door being sliced away at 5.33 s (the cut-away's reveal), the gap pulses in s06 and
  cards appearing.
- Speech recognition (faster-whisper base.en) on the full mix: 155 of 156 words. "opposite ways" is heard as "waves"
  under the music; the voice stem alone is heard as "ways".
- Viewers: two sound-off judges and an art judge on the drafts; fresh viewers 1–4 on the final MP4. Viewers 1–3 each
  found must-fixes (MAGNET label, door-sheet bounce, the tug drawn on the water bit); all were fixed and re-rendered.
  Viewer 4 found no must-fix and nothing taught wrong. Its should-fixes are left (flaws.json F60–F64), led by the
  tug arrows at 40–43 s, which are correct but thin.
- Flaws: 64 found, 48 fixed, 16 left with reasons.
- flaws.json lists every flaw with its time, who found it, and the fix or the reason it was left.

## Blender lessons (for the next films)
- A cut-away's flat cut face (finish()) is an emission, so emission keyed on the Principled BSDF never shows on it. To make a cut part glow, key the cut-face Emission colour too (s04's magnet).
- A wave or arrow that approaches a surface the camera sees at a grazing angle crosses that surface on screen. Put the camera just off the surface's plane on the far side, so no line of sight to the wave crosses the surface (s10).
- Scaling an object in from 0 pulls it toward its parent's origin, which can sit behind a wall. Use a clip (clip_y) or a step instead (s10's echo).
- Emission-only glows go dark maroon as they dim. Mix the emission with Transparent so a fading glow goes see-through (glow_add).
- Colour ramps between far hues pass through mud (blue→orange through lilac, green→orange through olive). Route them through a bright middle colour.
- Dozens of transparent shells use up Cycles' transparent bounces and leave black patches. Hide dead shells (scale .001) and raise transparent_max_bounces.
- Re-rendering a shot with full.sh's --resume skips frames already on disk. Move the old frames to out/old/ first.

## For Matthew
- Top candidate for a v2: the tug arrows at 40–43 s (F60). They are right but thin, and the big push arrow competes with them.
- Listen for "opposite ways" at about 41 s: the speech recogniser heard "waves" under the music, though the voice alone reads "ways".
- The bowl's outline in the half-bowl shots (49–57 s) shows its flat facets at full size. It was left because fixing it means re-rendering s20 and s21 (about 17 min) plus another viewer.
- The shared `lab/blender-science-run/assemble.py` gained an optional captions.json `"breaks"` (hand caption breaks per line). Films without it split exactly as before.
- One test render (five frames each of s04 and s10 at 40%, 8 s) ran outside gpu.py by mistake, so it is missing from the GPU log.
