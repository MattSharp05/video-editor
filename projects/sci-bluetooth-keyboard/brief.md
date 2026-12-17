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
| # | Tone | Role | Line | Stress | Direction | Speed | Pause before / after (s) | Length (s) | wpm | Heard right |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | hook | hook | You press A. But the letter A never leaves your keyboard. | never leaves | Plain and quick on the press, a tiny stop, then lean in on "never leaves" like a secret. | 0.82 | 0.0 / 0.14 | 3.88 | 170 | yes |
| 2 | question | rest | So what does it send instead? | instead | A real question: slower, lift on "instead", let it hang. | 0.82 | 0.06 / 0.28 | 2.17 | 166 | yes |
| 3 | explain | parts | Under this key, a springy bit of metal almost touches another. | almost touches | Curious, like pointing with a pencil; small and careful on "almost touches". | 0.87 | 0.0 / 0.17 | 3.98 | 166 | yes |
| 4 | explain | parts | Each key has its own spot on a wire grid. | own spot | Steady; set it down neatly on "own spot". | 0.82 | 0.0 / 0.17 | 3.4 | 176 | yes |
| 5 | explain | mechanism | Push down, and the metal joins the wires. Electricity flows. | joins, flows | Press on "joins", then let "flows" run. | 1.136 | 0.0 / 0.17 | 3.65 | 164 | yes |
| 6 | explain | mechanism | A chip finds the spot: key number four. | number four | Brisk, like a quick search, then land flat and sure on "number four". | 0.845 | 0.0 / 0.17 | 2.99 | 161 | yes |
| 7 | question | rest | There's no cable. How does a four cross your desk? | no cable, cross your desk | Firm on "no cable", then slow and puzzled, lift at the end. | 0.82 | 0.06 / 0.28 | 3.81 | 157 | yes |
| 8 | explain | mechanism | A tiny radio sends four as ones and zeros, in quicker and slower wiggles. | ones and zeros, quicker, slower | Light; hurry "quicker", stretch "slower". | 0.968 | 0.0 / 0.17 | 5.14 | 163 | yes |
| 9 | explain | mechanism | We made these invisible waves green. They spread at light speed. | green, light speed | A smile on "green", then let it open out to "light speed". | 1.0 | 0.0 / 0.17 | 4.0 | 165 | yes |
| 10 | question | rest | But other gadgets make waves too. Which are yours? | yours | Lower and busier, then a clean question on "yours". | 0.82 | 0.06 / 0.28 | 3.71 | 146 | yes |
| 11 | explain | mechanism | A label marks your keyboard's messages. They're scrambled, but your computer knows the secret code. | label, secret code | Calm and sure; hush a little on "secret code". | 1.122 | 0.0 / 0.17 | 5.51 | 163 | yes |
| 12 | explain | mechanism | Inside is the four. Your computer checks its letter list, then types A. | letter list | Open it like a box, then tap out "types A". | 0.925 | 0.0 / 0.17 | 4.7 | 166 | yes |
| 13 | explain | evidence | In France, that key is Q. Swap in a French list. Now four types Q! | four types Q | Playful, like showing a trick; pop the last "Q". | 0.82 | 0.0 / 0.17 | 5.47 | 164 | yes |
| 14 | explain | limit | Message lost? Your keyboard sends it again. | again | Easy and matter of fact, a small lift on "lost". | 1.071 | 0.0 / 0.17 | 2.62 | 160 | yes |
| 15 | payoff | payoff | So your keyboard sends numbers. Your computer turns them into letters. | numbers, letters | A beat before it, slow and certain; drop on "letters". | 0.845 | 0.25 / 0.22 | 4.72 | 140 | yes |
<!--/direction-->

## Render times (Mac mini, M5 Pro, 16 GPU cores; GPU shared with two other films)
<!--times-->
| Shot | Engine | Samples | Frames rendered | s/frame | Scene build (s) | Minutes |
|---|---|---|---|---|---|---|
| s01 | cycles | 32 | 37 | 2.99 | 0.4 | 1.8 |
| s02 | cycles | 32 | 84 | 5.50 | 0.9 | 7.7 |
| s03 | cycles | 28 | 74 | 4.74 | 1.0 | 5.9 |
| s04 | cycles | 20 | 72 | 2.21 | 0.3 | 2.7 |
| s05 | cycles | 28 | 52 | 5.36 | 0.2 | 4.6 |
| s06 | cycles | 20 | 63 | 1.59 | 0.3 | 1.7 |
| s07 | cycles | 20 | 44 | 1.22 | 0.6 | 0.9 |
| s08 | cycles | 20 | 30 | 2.53 | 0.3 | 1.3 |
| s09 | cycles | 28 | 53 | 5.83 | 0.5 | 5.2 |
| s10 | cycles | 20 | 32 | 1.31 | 0.7 | 0.7 |
| s11 | cycles | 20 | 64 | 1.44 | 0.5 | 1.5 |
| s12 | cycles | 28 | 33 | 1.72 | 0.6 | 1.0 |
| s13 | cycles | 20 | 53 | 1.49 | 0.7 | 1.3 |
| s14 | cycles | 20 | 69 | 1.38 | 0.8 | 1.6 |
| s15 | cycles | 20 | 32 | 1.14 | 0.3 | 0.6 |
| s16 | cycles | 28 | 62 | 1.21 | 0.5 | 1.3 |
| s17 | cycles | 28 | 66 | 1.04 | 0.6 | 1.1 |
| s18 | cycles | 28 | 78 | 4.71 | 1.2 | 6.1 |
| s19 | cycles | 32 | 49 | 4.97 | 1.2 | 4.1 |
| s20 | cycles | 28 | 164 | 7.77 | 1.8 | 21.3 |
| s21 | cycles | 28 | 38 | 3.17 | 1.4 | 2.0 |
| s22 | cycles | 28 | 74 | 1.49 | 1.4 | 1.9 |
| s23 | cycles | 28 | 30 | 1.61 | 0.6 | 0.8 |
| s24 | cycles | 28 | 67 | 1.70 | 1.0 | 1.9 |
| s25 | cycles | 28 | 2 | 1.70 | 0.7 | 0.1 |
| s26 | cycles | 28 | 61 | 1.08 | 0.3 | 1.1 |
| s27 | cycles | 28 | 31 | 1.27 | 0.7 | 0.7 |
| s28 | cycles | 32 | 67 | 2.62 | 0.5 | 2.9 |
| s29 | cycles | 28 | 57 | 1.08 | 0.2 | 1.0 |
| s30 | cycles | 28 | 45 | 1.32 | 0.8 | 1.0 |
| s31 | cycles | 28 | 78 | 3.25 | 1.1 | 4.2 |
| s32 | cycles | 28 | 54 | 1.93 | 0.9 | 1.8 |
| s33 | cycles | 32 | 150 | 2.58 | 0.8 | 6.5 |
| s34 | cycles | 32 | 177 | 1.91 | 0.8 | 5.6 |
| **All** | | | 2142 | 2.90 | | **104** |
<!--/times-->
The table is built from finished jobs, so it counts repeats (s20, s31, s33, s34) but misses most of s25: the first full render was stopped by a
two-hour limit on background jobs with 1390 of 1905 frames done, and never logged that shot. The unfinished shots ran as a
second, smaller job. s20, s31, s33
and s34 were rendered again after the sound-off tests on the full cut.

## Checks on v1
**Measured:** 63.50 s, 1080×1920, 30 fps, H.264/AAC, 43.9 MB; −14.1 LUFS, true peak −1.7 dBTP on the MP4; music 12 dB
under the voice while it speaks; 154 words a minute; every line transcribed back word for word.
**Never listened to:** Claude can't hear. Please listen for the key press (0.65 s), the contacts snapping together (15.5 s),
the wiggle tone (28.5–30.7 s), the message knocked apart (55.3 s) and the rising notes at the end (60.5–62.5 s).

| Check | Result |
|---|---|
| Fact check | 41 claims researched (29 with a second source), 31 approved, 27 used. I matched the quotes for 12 in the originals (F01, F02, F06, F07, F12, F13, F14, F18, F21, F26, F27, F29), and A = 4 and the HELLO numbers in the USB key table. The rest rests on the researcher agent. |
| Script | `qa.py`: no fails, one warning (line 8 has 14 words). Reviewer round 1: 4 major, 6 minor; round 2: 5 major, 4 minor. Acted on both; the final wording had no third review. |
| Board, fresh judge | Story followed, lost at the secret code. Showpieces 4–7 out of 10. Led to the padlock and key, real pads on the grid, finer sparks, and the finger's nail. |
| Sound-off test, draft | Takeaway right. Fixed: crowded message shot, unclear wave sources, hidden tiles. |
| Sound-off test, full cut | Takeaway right: "a keyboard sends numbers, not letters; the computer decides which letter each one means". Showpieces 6–8 out of 10 (detail/light/camera: s03 7/8/6, s07 6/7/7, s09 6/7/8, s19 7/6/7). Fixed afterwards: a pink oval on the speaker (36 s), the broken message turning into a dark smear (56 s), numbers shrinking to specks (61.5 s). |
| Sound-off test again, after those fixes | Another fresh viewer: takeaway right, nothing marked must fix. Fixed afterwards: the 11 and 8 crossing and reading as "811" (60 s). I checked that last fix on stills; no fresh viewer has seen it. |
| Its one "must fix" | Without sound, 49.5–53 s can look as if moving the key caps changes the list. The viewer called it a "should" if the captions make the cause clear; they say "Swap in a French list. Now four types Q!", so it stays. |
| Motion check | Passed on the full cut, before the last four shots were rendered again: median 24 moving things a second, no still stretches. |
| Render `qa.py` | Two fails, both explained. `sync.captions`: "A never leaves" is matched to the A in "You press A". `render.flicker`: brightness steps inside moving shots. Four reverse direction; I looked at the three largest frame by frame and all are keys or letters moving. Never more than two large brightness swings in a second. Warnings: cuts inside sentences, two quick lines (172 and 178 words a minute), 4.1 ideas per 10 s at the busiest. |

**Left as is**
- 2.5 s: the green spark dropping out of the key can look like a drip.
- 15.5–16.5 s: the pink arm shows on both sides of the gold strip. It sits behind it, as in the patent drawing, but can look as if it cuts through. The spark burst is bigger than a real switch makes.
- 19.5 s: nothing in the picture says why the key is number four; the voice does.
- 31–37 s: green and pink patches with hard edges on keys and earbuds where waves pass through them.
- 42.5–44 s: how the secret code combines with the message isn't explained, only that it does.
- 49.5–53 s: the key-cap swap, above.
- 60 s: the 11 and 8 brush past each other for a moment before settling in order.
- The bottom quarter is dark in several shots (4 s, 63 s).

## Blender lessons
- See-through waves and cut planes run out of transparent bounces and leave black patches. The shared library sets the render options after the scene function, so raise the limit in the `S.after_engine` hook.
- Close-ups show what drafts hide: faceted bends, flat cut faces, sparks like pills. Look at macro shots at full size before the full render.
- Blur glow in floats; 8-bit blurs leave square steps.
- Pieces of one object that fly apart need the same motion, or they stop reading as that object (the message tray and its edge).
- A material that picks up the waves paints a solid patch where a shell passes through it; turn that off on smooth round objects.
- Split long renders into jobs well under two hours.
- Shared tools were not changed; the glow pass, sound and scenes live in `film/`.
