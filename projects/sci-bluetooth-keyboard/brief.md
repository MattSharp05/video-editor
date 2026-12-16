# How a Bluetooth keyboard sends a letter (sci-bluetooth-keyboard)

Status: in production (2026-12-16). Blender science run 2; read `lab/blender-science-run/run2.md` first. Made
unsupervised: every decision is logged here with its reason.

## Goal and format
- Reach. Reel 1080×1920, 30 fps, about 60 s, captions on. Voice Kokoro am_michael, directed line by line.
- A 12-year-old can follow it. Matthew's words: "I want really detailed keyboard and keys. Zoom in, go into the circuit
  board. Show the Bluetooth signals going across to the computer. Choose a different color keyboard though, maybe one
  with a backlight. Really push the blender again on all three videos. Use the same voice."

## The idea (one sentence)
The letter never leaves the keyboard: a key press becomes a number, the number crosses the desk as radio, and the
computer looks up which letter it stands for.

## Showpiece shots
| Shot | Time | What goes past run 1 |
|---|---|---|
| s03 the slice | 4.0 s | A cutting plane sweeps through the lit keyboard while the camera falls from above into one key. |
| s09 gold meets gold | 15.2 s | Macro inside the switch: the springy strip snaps over, the first green light hits metal. |
| s07 the wire grid | 12.7 s | Copper rows and columns under the keys; A's row and column light and cross. |
| s19 the desk | 33.3 s | Green waves wash over keys, mug, plant and laptop, lighting each surface as they pass. |

The four were picked with the shot list, before the build; this table was written down after the first board.

## Decisions (made unsupervised, 2026-12-16 and 17, each with its reason)
| Decision | Chosen | Why |
|---|---|---|
| Structure | `unexpected-fact-cause-implication` | The hook is a true fact that upsets the viewer's guess (the letter never leaves). |
| Hook | "You press A. But the letter A never leaves your keyboard." with a finger landing on the glowing A | See Hooks. |
| Colours | Berry keys, coral accents, amber backlight; signal green from first contact to screen; other gadgets pink, gold and violet; cream marks "this spot" | The reference keyboard is blue, ours had to differ. Green means only the signal family, so the eye can follow it. |
| Carrying picture | The same 4, then the same eight tiles 00000100, from chip to screen | One thing to follow. In the code shot, scrambled plus code really gives 00000100 tile by tile. |
| End word | HELLO as 11, 8, 15, 15, 18 | The real numbers for those keys in the USB key table, checked in the document. |
| Not said | "1,600 hops a second", channel counts | The first is true of Classic Bluetooth only; neither helps a 12-year-old. |
| Pictures | Picked by me from a fresh brainstorm agent's list, not by a separate picker agent | Deviation from the skill, to save a round. |
| Cuts | Short camera whips at some cuts, no brand wipe | Same as run 1. |
| Glow | Our own pass over the finished frames (`film/bloom.py`) | Adds the soft halo a lens gives bright lights, with nothing to re-render when it changes. |
| Length | 63.5 s, against the README's 55–62 s | The voice would have had to lose a whole step. |
| Music | Floating Cities, Kevin MacLeod, CC BY 4.0 | The one track on the allowed list. Credit is in `caption.md`. |

## Hooks
| Id | Line | Technique | Judge |
|---|---|---|---|
| H1 | You press A. But the letter A never leaves your keyboard. | `counter-intuitive` | 11/12, **picked** |
| H2 | You tap keys all day with no wire. So how does your computer know which key? | `almost-know` | 8, sent back |
| H3 | Press one key. A tiny radio inside starts calling out a number. | `hidden-mechanism` | 7, sent back |

Opening picture: `extreme-close-up`. A fresh judge picked the pair: the finger presses A on the words, then the twist
breaks the viewer's guess and leads into line 2. The judge's one change is in the film: the key springs back with its A
still glowing while a green spark drops away under it.

## Guidance read (2026-12-16)
- Run: run2.md, README, PARALLEL, results, CLAUDE.md; the giraffe and popcorn briefs, the geyser and lake lessons; popcorn's scenes, mix and caption.
- Script: video-script SKILL, research, plan, structures.json, explainers, picture-first, hook-types (.md, .json), order, ear-rules, pacing, script-review.
- Style and film: the 3D shorts kit's SKILL, look, story_format, moves, procedural (start); animated-video SKILL, direct, motion-principles, realistic-3d, look-pass, sourcing, review (most), assembly (start).
- Voice and sound: tones.json, studio-sound (before the mix). Profiles: video-script, animated-video.
- Not read: ai-voiceover, remotion-pipeline, styles/README.

## Direction, line by line
Voice: Kokoro am_michael (free, local). "Heard right" is a speech-to-text check, not a listen.
<!--direction-->
<!--/direction-->

## Render times (Mac mini, M5 Pro, 16 GPU cores; GPU shared with two other films)
<!--times-->
<!--/times-->
