# Why lightning makes thunder (sci-thunder-boom)

Status: **v1 delivered** (2026-12-17): `renders/sci-thunder-boom_v1.mp4` (not in git), `stills/cover.png`, `stills/contact_v1.jpg`, `caption.md`, `sources.md`.
Not posted or queued. Run 2 of the Blender science films; read `lab/blender-science-run/run2.md` first.
Made unsupervised: every decision is logged here with its reason.

## Goal and format
- Reach. 1080x1920, 30 fps, about 60 s, captions on. Voice Kokoro am_michael, directed line by line.
- A 12-year-old must be able to follow it (Matthew, 2026-12-16; replaces the third-grade aim).

## The idea (one sentence)
A bolt heats a thin line of air so fast that the air bursts outward, and that push travels on as the sound we call thunder.

## Showpiece shots (named before the build; judged at full size)
1. **s01, the strike in the rain:** an inches-wide bolt beside a fence post, wet grass blade by blade, raindrops hanging, its light in a puddle.
2. **s11-s12, the burst:** thousands of beads of air thrown into a gold wall, from above and then at bead height.
3. **s14, the shock wave:** the gold front crossing a rain-filled valley, pushing drops and trees aside.
4. **s18, the miles-long bolt:** a crooked bolt over a lit valley, lighting real volume cloud from inside.

## Flash safety (set before the build)
The bolt is already lit at frame 0 of a shot or eases up once. No flicker, restrikes or white frames. Beads warm in one smooth sweep.
Measured on the render with `visual_check.py` (at most 3 flashes in any second, WCAG 2.3.1); my own target is at most 1.

(The showpiece list above is as written before the build. As built: s01 has no puddle, because it read as a dark hole in the grass; s18's
cloud is a lit mesh, because the volume cloud looked like a blurry slab.)

---

## Hook
| Id | Technique | Line | Judge |
|---|---|---|---|
| **H1** | contradiction | A lightning bolt is only inches wide. So how can you hear it miles away? | **10, chosen** |
| H2 | hidden-mechanism | This air just got five times hotter than the Sun's surface. It's about to burst. | 9 |
| H3 | everyday-explained | Why does thunder crack when it's close, but rumble when it's far away? | 8 |

Pictures offered: V1 subject-alive, V2 extreme-close-up, V3 dramatic-zoom. A fresh judge picked **H1 with V1**: "Two true facts that seem to clash,
shown as one thin, steady bolt and a wave that reaches a far-off house on 'miles away', without showing why the air booms."
Its fixes were taken: house far from the bolt, the wave lands on "miles away", a fence post for scale, steady brightness, and a payoff that says you can hear it miles away.

**Structure: `mystery-explanation-payoff`.** Everyone has heard thunder but few know the cause, so the question can carry the film. The popcorn film used another structure.

## Decisions (made unsupervised, each with its reason)
| Decision | Chosen | Why |
|---|---|---|
| Air | Blue beads; amber when hot; gold when squeezed | Air is invisible. One thing on screen has to stand for it from start to end. |
| Wave | Gold, everywhere it appears | The same push goes from shock wave to sound; one colour follows it. |
| Width | "Only inches wide" | The source is second-hand and is about the bolt's hot path, so the script gives no number. |
| Temperature | "Five times hotter than the Sun's surface"; card "5× SUN'S SURFACE" | Two sources agree. "Surface" is said every time, since the Sun's core is far hotter. |
| Slow heat | A candle | Our own example. The physics behind it is general gas theory, not a thunder source. |
| Loudness | Gold bars, like a voice message | The first version, a drawn line, looked like a heartbeat monitor. |
| Bolt | Steady light, no flicker | Viewer safety. Real lightning flickers; the silent viewer noticed that ours stays on. |
| Cards | AIR, 5× SUN'S SURFACE, SHOCK WAVE, SOUND WAVE, SLOW, FAST | Cards that only repeated the caption were removed. |
| Left for the caption | Seconds-to-miles rule, safety, echoes, the vacuum myth | Useful, but each would be a second idea. |
| Thunder sound | Synthesized | No recording with clear rights was at hand. |
| Engine | Cycles on Metal, 20-40 samples, denoised | Glow, soft shadows and light between beads. |

## Guidance read (2026-12-16)
- Script: video-script SKILL, research, plan, structures.json, explainers, picture-first, hook-types (.md, .json), order, ear-rules, pacing, script-review.
- Style: the 3D shorts kit's SKILL, look, story_format, moves, procedural; the giraffe, popcorn, lake and geyser briefs (parts).
- Film: animated-video SKILL, direct, motion-principles, look-pass, styles/README, realistic-3d README, assembly, ai-voiceover, review, sourcing; studio-sound; `lab/blender-test/scene.py` (start).
- Voice: tones.json, sample-script.json. Profiles: video-script, animated-video.
- **Not read:** remotion-pipeline, families, parts README, the video-edit profile, the am_michael entry.

## Direction, line by line
Voice: Kokoro am_michael (free, local). "Heard right" is a speech-to-text check, not a listen.
<!--direction-->
| # | Tone | Role | Line | Stress | Direction | Speed | Pause before / after (s) | Length (s) | wpm | Heard right |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | hook | hook | A lightning bolt is only inches wide. So how can you hear it miles away? | inches wide, miles away | Close and quick, shrink on "inches wide", then open right up on "miles away". | 0.82 | 0.0 / 0.12 | 5.23 | 172 | yes |
| 2 | explain | misconception | Thunder isn't clouds bumping together. It's air! | air | Wave the old idea off with a small smile; then pop "air". | 1.168 | 0.0 / 0.15 | 2.66 | 158 | yes |
| 3 | explain | parts | These beads are air, around the bolt. | beads are air | Drop to a hush, like leaning over a magnifying glass. | 0.864 | 0.0 / 0.15 | 2.62 | 161 | yes |
| 4 | explain | mechanism | Air in its path can get five times hotter than the Sun's surface. In millionths of a second! | five times hotter, millionths | Build through "five times hotter"; then a fast, amazed snap on "millionths". | 0.82 | 0.0 / 0.15 | 6.54 | 165 | NO |
| 5 | explain | mechanism | Hot air needs more room. With no time to spread, it pushes hard. | more room, pushes hard | Open up on "more room"; stop dead on "no time"; lean your weight on "pushes hard". | 0.848 | 0.0 / 0.15 | 4.67 | 167 | yes |
| 6 | question | rest | Where does that push go? | push | A real question: slow, hushed, lift on "go", hold the silence. | 0.82 | 0.05 / 0.25 | 1.76 | 170 | yes |
| 7 | explain | mechanism | It bursts out, slamming the air around it. | bursts out | Punch "bursts", then drive straight through "slamming". | 0.82 | 0.0 / 0.15 | 2.9 | 165 | yes |
| 8 | explain | mechanism | That squeezes the next bit, and the next. A shock wave, racing outward! | shock wave | Hand it along, each "next" a step further off; wide-eyed on "shock wave". | 0.871 | 0.0 / 0.15 | 4.63 | 168 | yes |
| 9 | explain | mechanism | Soon, it weakens into a sound wave. Boom! That's thunder. | Boom | Ease down into "sound wave", a beat, a big round "Boom", then plain and pleased. | 0.99 | 0.0 / 0.15 | 3.67 | 163 | yes |
| 10 | question | rest | But why does it rumble on and on? | rumble | Puzzled, stretch "on and on", leave it hanging. | 0.82 | 0.05 / 0.25 | 2.88 | 167 | yes |
| 11 | explain | mechanism | A bolt can be miles long. Every bit booms, and far booms arrive later. | every bit, later | Sweep up through "miles long"; slow a little and place "later" at the end. | 0.889 | 0.0 / 0.15 | 4.96 | 169 | yes |
| 12 | explain | evidence | Up close, the nearest boom can crack. Far away, booms blend into a rumble. | crack, rumble | Snap "crack" short; let "rumble" roll out low. | 0.913 | 0.0 / 0.15 | 5.0 | 168 | yes |
| 13 | explain | limit | Slow heat won't do it. Air just spreads out. No boom. | Slow heat, No boom | Soft and unhurried, a small shake of the head on "won't"; a tiny shrug on "No boom". | 0.82 | 0.0 / 0.15 | 4.0 | 165 | yes |
| 14 | payoff | payoff | Thunder starts when a thin line of air heats up so fast, it bursts. You can hear that huge push miles away. | so fast it bursts, miles away | A beat before it, slow and sure; stop; then let "miles away" roll off. | 0.82 | 0.23 / 0.2 | 8.77 | 151 | yes |
<!--/direction-->

## Render times (Mac mini, M5 Pro, 16 GPU cores)
<!--times-->
| Shot | Engine | Samples | Frames rendered | s/frame | Scene build (s) | Minutes |
|---|---|---|---|---|---|---|
| s01 | cycles | 40 | 186 | 4.36 | 3.4 | 13.6 |
| s02 | cycles | 20 | 67 | 1.81 | 2.9 | 2.1 |
| s03 | cycles | 20 | 71 | 1.00 | 0.1 | 1.2 |
| s04 | cycles | 28 | 96 | 2.79 | 0.3 | 4.5 |
| s05 | cycles | 24 | 35 | 4.45 | 0.0 | 2.6 |
| s06 | cycles | 24 | 200 | 3.75 | 0.5 | 12.5 |
| s07 | cycles | 24 | 132 | 4.03 | 0.1 | 8.9 |
| s08 | cycles | 24 | 64 | 4.14 | 0.0 | 4.4 |
| s09 | cycles | 24 | 82 | 4.17 | 0.1 | 5.7 |
| s10 | cycles | 28 | 60 | 4.87 | 0.0 | 4.9 |
| s11 | cycles | 40 | 43 | 7.25 | 0.1 | 5.2 |
| s12 | cycles | 40 | 49 | 7.63 | 0.1 | 6.2 |
| s13 | cycles | 24 | 77 | 2.62 | 0.0 | 3.4 |
| s14 | cycles | 32 | 66 | 3.02 | 0.5 | 3.3 |
| s15 | cycles | 20 | 76 | 1.94 | 0.4 | 2.5 |
| s16 | cycles | 20 | 80 | 1.65 | 0.2 | 2.2 |
| s17 | cycles | 32 | 188 | 2.04 | 0.5 | 6.4 |
| s18 | cycles | 32 | 92 | 2.30 | 4.6 | 3.6 |
| s19 | cycles | 24 | 124 | 2.40 | 0.4 | 5.0 |
| s20 | cycles | 24 | 162 | 1.70 | 0.5 | 4.6 |
| s21 | cycles | 20 | 146 | 1.96 | 3.4 | 4.8 |
| s22 | cycles | 24 | 64 | 2.18 | 0.1 | 2.3 |
| s23 | cycles | 24 | 67 | 2.56 | 0.0 | 2.9 |
| s24 | cycles | 32 | 231 | 3.87 | 0.3 | 14.9 |
| s25 | cycles | 40 | 384 | 5.99 | 0.3 | 38.3 |
| s26 | cycles | 28 | 110 | 2.35 | 2.9 | 4.4 |
| **All** | | | 2952 | 3.45 | | **170** |
<!--/times-->

The table counts all 39 full-size passes: 26 shots and 13 repeats (s25 three extra, s24 two, eight other shots one each).
That is 170 of the 180 budgeted minutes. Logged drafts and test stills add about 11 minutes, so everything together is right at the limit or just over; earlier drafts overwrote their logs.

## Script checks
| Check | Result |
|---|---|
| Facts | 35 claims researched, 25 approved. I reopened four US weather-service pages myself and their quotes matched; the rest rest on the research agent. |
| Script `qa.py` | 26 pass, 2 warnings (a 14-word sentence; line 7 opens on "It", which answers line 6), 0 fail. |
| Script review | Round 1: 6 major, 2 minor. Round 2: 1 major, 5 minor. No blocking finding in either; all majors fixed. |
| 12-year-old retelling | First try lost the thread in lines 5, 8, 9, 12 and 14; rewritten. The second could retell the whole chain. **Order slip:** a trial voice take was made before this check; the final take came after it. |

## Picture judges (fresh agents)
| Judge | Verdict | What changed |
|---|---|---|
| Silent viewer, draft 1 | Told the whole chain back correctly. Weak: stopwatch, the two bead close-ups, the candle | Stopwatch moved off the stripe; fifth sun uncovered; SLOW and FAST cards; the line of air now sits inside a cloud of beads |
| Full size, round 1 | Only s14 a showpiece. s12 "melted cheese", s18 cloud "a blurry slab", glow detached from every bolt | Glow follows the bolt; beads glow less and are lit from behind; s12 and s18 rebuilt; real rain streaks |
| Full size, round 2 | s11 and s14 showpieces; s12 nearly; s01 and s18 not yet (clouds like rock) | Clouds rebuilt from small puffs; a streak in s12 fixed; lakes cleared |

| Silent viewer, full cut 1 | Whole chain recalled; 15 of 23 shots clear, 7 partly, 1 not. Must fix: stopwatch, blue thread at 54 s | Both rebuilt |
| Silent viewer, full cut 2 | Whole chain recalled. Must fix: hard cloud edge in s01; air glowing before the bolt at 56 s | Cloud underside fades into the sky; the bolt now comes on first and the air heats along it |
| Fresh look at those two | Cause and effect now read correctly; no must-fix in s01. Must fix in s25: little moves under FAST, and nearly all the air turns orange | Hot line widens through the build; blue air stays outside the gold wall; FAST card ends before the burst |

**No fresh agent has seen** the last s25 render, or judged the final s01, s12 and s18 as showpieces. By the judges, s11 and s14 are showpieces;
s12 was "nearly"; s01 and s18 were "not yet" before their clouds were rebuilt. So two of the brief's three showpieces are confirmed.

## Checks on v1
**Measured:** 63.37 s, 1080x1920, 30 fps, H.264/AAC, 45.7 MB; -14.0 LUFS, peak -1.9 dBFS on the MP4; music 11.7 dB under the voice;
158 words a minute overall; motion check passed (median 12 moving things a second).

**Flashing: passed.** At most 1 flash in any second (limit 3). The bolt never flickers; at 55.07 s it comes on once and stays on.

**Render `qa.py`: 20 pass, 3 warnings, 1 fail.**
- Fail, `render.flicker`: 6 brightness steps away from a cut. Five are small (4.1 or less) at 34.97-35.97 s, in the house shot as the gold wave passes; one (6.8) is the bolt coming on at 55.07 s, on purpose. Left as is.
- Warnings: lines 1, 6 and 11 run at 171-174 wpm (aim 170); four cuts fall mid-clause (12.1, 25.9, 42.4, 56.5 s); no key words are listed, so that check could not run.

**Never listened to:** Claude can't hear. Please listen for:
- the strike at 0 s and the far boom at about 5 s;
- "millionths" at about 15.7 s: speech-to-text heard "millions";
- the burst at about 24.9 s, "Boom!" at about 34.9 s, the crack at about 46.2 s, the last burst at about 58.7 s;
- whether the synthesized thunder sounds like thunder, and whether lines 1, 6 and 11 feel rushed.

## Open flaws in v1
| Time (s) | Flaw |
|---|---|
| 0-3 | Side branches at top left leave the frame and don't visibly join the bolt; the rain looks like pellets by 3 s |
| 16-17 | The stopwatch hand barely moves (that is the point), but the dial has no unit |
| 22.5-24 | The orange column close-up repeats an earlier picture |
| 27.5-29.5 | The tube of beads floats in the dark, cut off from the storm; judged the hardest shot to understand |
| 30.5-32 | The sides of the shock wave look like thin ropes; its card crosses the bolt |
| 35-36 | The house shot is short and the vane is edge-on |
| 38.5-39 | Nothing shows the wave reaching the mug; its handle touches the frame edge |
| 42.5-44 | The big circles overlap |
| 44.5-49 | The sound bars have no label; near against far is clear only once both have been seen |
| 54-55 | The air is a hard-edged column of balls |
| Throughout | The bolt stays lit like a neon tube (chosen for viewer safety) |

## Blender lessons
**What Blender gave:** thousands of beads that each catch light from the bolt and from each other; real grass and rain around a bright light; glow that
sits in the scene.

**What it cost:** the table above, plus waiting for the shared GPU. Thirteen of the 39 full-size passes were repeats after judging.
- Clouds were the hardest thing. A volume was a blurry slab; one lumpy mesh looked like rock; many small puffs worked at a distance. Close up, fading the underside by height hid the hard rim.
- Stage cause before effect in every shot, including the recap. The recap heated the air before the bolt came on, and it took a fresh viewer to see it.
- A bolt needs its light and its core to come on together, or it shows as a grey wire for a frame.
- A drawn sound wave reads as a heartbeat monitor; bars read as sound.
- A background job stops at 2 hours, waiting for the lock included. Render in batches with `--resume`.

**Shared tools:** none changed. Two things to know: `assemble.py --still` writes only the still, not the MP4; `visual_check.py` needs `--out`, or it
writes its report outside the project.
