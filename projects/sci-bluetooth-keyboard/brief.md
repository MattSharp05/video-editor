# How a Bluetooth keyboard sends a letter (sci-bluetooth-keyboard)

Status: v1 finished (2026-12-17), not posted. Blender science run 2; read `lab/blender-science-run/run2.md` first. Made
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
Finished frames only, from the last pass of each shot. The first full render was stopped by a two-hour limit on background
jobs with 1390 of 1905 frames done; the ten unfinished shots ran as a second, smaller job. s20, s31 and s34 were rendered
again after the sound-off test on the full cut.

## Checks on v1
**Measured:** @@MEASURED@@
**Never listened to:** Claude can't hear. Please listen for the key press (0.65 s), the contacts snapping together (15.5 s),
the wiggle tone (28.5–30.7 s), the message knocked apart (55.3 s) and the rising notes at the end (60.5–62.5 s).

| Check | Result |
|---|---|
| Fact check | 41 claims, 29 with a second source. I matched the quotes for 12 in the originals (F01, F02, F06, F07, F12, F13, F14, F18, F21, F26, F27, F29), and A = 4 and the HELLO numbers in the USB key table. The rest rests on the researcher agent. |
| Script | `qa.py`: no fails, one warning (line 8 has 14 words). Reviewer round 1: 4 major, 6 minor; round 2: 5 major, 4 minor. Acted on both; the final wording had no third review. |
| Board, fresh judge | Story followed, lost at the secret code. Showpieces 4–7 out of 10. Led to the padlock and key, real pads on the grid, finer sparks, and the finger's nail. |
| Sound-off test, draft | Takeaway right. Fixed: crowded message shot, unclear wave sources, hidden tiles. |
| Sound-off test, full cut | Takeaway right: "a keyboard sends numbers, not letters; the computer decides which letter each one means". Showpieces 6–8 out of 10 (detail/light/camera: s03 7/8/6, s07 6/7/7, s09 6/7/8, s19 7/6/7). Fixed afterwards: a pink oval on the speaker (36 s), the broken message turning into a dark smear (56 s), numbers shrinking to specks (61.5 s). I checked those fixes myself; no fresh viewer has seen them. |
| Its one "must fix" | Without sound, 49.5–53 s can look as if moving the key caps changes the list. The viewer called it a "should" if the captions make the cause clear; they say "Swap in a French list. Now four types Q!", so it stays. |
| Motion check | Passed: median 24 moving things a second, no still stretches. |
| Render `qa.py` | Two fails, both explained. `sync.captions`: "A never leaves" is matched to the A in "You press A". `render.flicker`: brightness steps inside moving shots. Four reverse direction; I looked at the three largest frame by frame and all are keys or letters moving. Never more than two large brightness swings in a second. Warnings: cuts inside sentences, two quick lines (172 and 178 words a minute), 4.1 ideas per 10 s at the busiest. |

**Left as is**
- 2.5 s: the green spark dropping out of the key can look like a drip.
- 15.5–16.5 s: the pink arm shows on both sides of the gold strip. It sits behind it, as in the patent drawing, but can look as if it cuts through. The spark burst is bigger than a real switch makes.
- 19.5 s: nothing in the picture says why the key is number four; the voice does.
- 31–37 s: green and pink patches with hard edges on keys and earbuds where waves pass through them.
- 42.5–44 s: how the secret code combines with the message isn't explained, only that it does.
- 49.5–53 s: the key-cap swap, above.
- The bottom quarter is dark in several shots (4 s, 63 s).

## Blender lessons
- See-through waves and cut planes run out of transparent bounces and leave black patches. The shared library sets the render options after the scene function, so raise the limit in the `S.after_engine` hook.
- Close-ups show what drafts hide: faceted bends, flat cut faces, sparks like pills. Look at macro shots at full size before the full render.
- Blur glow in floats; 8-bit blurs leave square steps.
- Pieces of one object that fly apart need the same motion, or they stop reading as that object (the message tray and its edge).
- A material that picks up the waves paints a solid patch where a shell passes through it; turn that off on smooth round objects.
- Split long renders into jobs well under two hours.
- Shared tools were not changed; the glow pass, sound and scenes live in `film/`.
