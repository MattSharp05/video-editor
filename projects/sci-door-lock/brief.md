# How a door lock knows its own key (sci-door-lock)

Status: v1 delivered (2026-12-18), not posted: `renders/sci-door-lock_v1.mp4`, 61.93 s. Blender science run 4; read `lab/blender-science-run/run4.md` first. Made
unsupervised: every decision is logged here with its reason, and fresh judge agents stand in for Matthew.

## Goal and format
- Reel 1080×1920, 30 fps, 55-62 s, captions on. Voice Kokoro am_michael, directed line by line (`script.md`, `pace.json`).
  Music "Floating Cities" (CC BY 4.0, credited in the caption).
- Matthew (run 4): complete sentences, no rhetorical questions after the hook, 3rd-grade reading level (about 10 words a
  sentence, 14 at most), bright colours with one colour per part, push Blender, go inside like the keyboard film, as few flaws as possible.
- Explains how a lock works; gives no advice on opening one without its key.

## The idea (one sentence)
The lock doesn't know you: springs push pins down, and only bumps of the right heights lift every pin gap to the plug's
edge at once, so the plug can turn and pull the bolt.

## Part colours (kept all film)
| Part | Colour |
|---|---|
| Housing (shell) | teal #12A99B |
| Plug | gold #FFC72C |
| Bottom (key) pins | red #FF2E3E |
| Top (driver) pins | blue #1E63FF |
| Springs | lime #A8E61D |
| Key blade / head | silver #BCC6D6 / orange #FF7A1A |
| Wrong key head / stranger's key head | grey #6E7788 (glows red on "wrong") / sky #2FB7E8 |
| Shear line | mint glow (green when every gap is on it, red when a pin blocks it) |
| Door / bolt / bar and arm | yellow #FFC21A / purple #8A35FF / pink #FF4FA3 |

## Showpiece shots (named with the shot list, before the build)
| Shot | Time | What it pushes |
|---|---|---|
| s03 the slice | 3.9 s | A live boolean cut sweeps through the door, rose and lock while the camera swings to the side view. Cut faces take their own colour. |
| s10 ride along the key | 18.0 s | Low macro tracking beside the teeth as the key slides in; each red pin's cone rides the real key outline (heights computed from the profile, not keyed by hand). |
| s12 the line | 22.2 s | Macro along the plug's edge as every pin gap meets the line and it turns green. |
| s16 the bolt from inside | 30.0 s | The door's inside half cut away: the plug's turn drives the pink bar and arm, a scotch-yoke pin slides the purple bolt exactly 5.0 units (a quarter turn). |

## Decisions (made unsupervised, 2026-12-18, each with its reason)
| Decision | Chosen | Why |
|---|---|---|
| Structure | `mystery-explanation-payoff` | The hook's claim ("it knows your key") is overturned by the payoff ("it doesn't know you"). |
| Hook | H1 + V1: "Your lock has no brain, but it knows your key." over an extreme close-up of the key sliding into the gold keyhole of a yellow door | Fresh hook judge (`film/hook_pick.json`): the only hook the payoff answers; shows lock and key as named without giving away the pins. Technique: contradiction. |
| Colour transform | Khronos PBR Neutral, look None | AgX dulled the toy colours and turned red pink. |
| Cutaways | Real EXACT booleans with material transfer | Cut faces are solid and coloured, so nothing looks hollow. |
| Physics | Pin heights from the key outline; bolt as a scotch yoke | Pins and bolt can't drift from what the key and turn really do. |
| Wrong key | `[2,5,1,3,2]` against right `[2,3,1,5,2]` | Pin 2 too deep (blue pin stays in), pin 4 too shallow (red pin pokes out): both failure cases from line 11. |
| Paper shot | Side view of the key, four sheets filling the lower cut to the next cut's height | A flat key on a white table read as nothing (board v0). The model's step is drawn larger than life so it reads; the sheets are scaled to it. |
| Stranger's key | Two keys one above the other with glowing guides joining matching cuts | Laying one key over the other hid both (board v1). |
| Sets | Sunny door outside; one pale-blue studio inside the lock for the whole film; peach studio inside the door; sky-blue backdrop for the key alone | Bright, no black. Per-chapter tints made the housing, plug and key drift colour between shots (sound-off viewer, draft), and coral tinted the key pink (board v1). |
| Sound effects | CC0 `sfx-29`–`sfx-61` or synthesized only | `sfx-01`–`sfx-28` rights are unverified. |

## Guidance read (2026-12-17 and 18)
- `lab/blender-science-run/run4.md`, `run2.md`, `README.md`, `PARALLEL.md`, `results.md`.
- Keyboard film: `brief.md`, `film/parts.py`, `world.py`, `scenes.py`, `bloom.py`, `sound/mix.py`, `full.sh`.
- video-script: `references/research.md`, `references/hook-types.md`, `references/script-review.md` (and the plan, order, ear-rule and pacing pages named in run2's table).
- animated-video: `references/ai-voiceover.md`.
- Trip `docs/design.md` was not needed (not a product film).

## Direction, line by line

<!--direction-->
| # | Tone | Role | Line | Stress | Direction | Speed | Pause before / after (s) | Length (s) | wpm | Heard right |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | hook | hook | Your lock has no brain, but it knows your key. | no brain, knows | Bright and quick, like a fun riddle. Hit "no brain", wait a blink at the comma, then lean in on "knows". | 0.74 | 0.0 / 0.25 | 3.69 | 163 | yes |
| 2 | explain | rest | We cut one open to look inside. | cut one open | Playful and easy, like lifting the lid off a toy. Let it fall on "inside". | 0.72 | 0.0 / 0.3 | 2.87 | 147 | yes |
| 3 | explain | parts | The gold part that turns is the plug. | gold part, plug | Point at it. A new word comes last, so set "plug" down clearly and leave room after it. | 0.82 | 0.0 / 0.2 | 2.84 | 169 | yes |
| 4 | explain | parts | Springs push blue pins down onto red pins. | blue, red | Bouncy on "push", then name the two colours neatly. | 0.87 | 0.0 / 0.2 | 3.1 | 155 | yes |
| 5 | explain | mechanism | Without a key, blue pins poke into the plug and block it. | poke into, block it | Steady, then a firm stop on "block it", like a hand going up. | 0.82 | 0.0 / 0.28 | 4.34 | 166 | yes |
| 6 | explain | mechanism | As your key slides in, red pins ride over its bumps. | ride, bumps | Smile and let the voice roll along with the pins on "ride over its bumps". | 0.86 | 0.0 / 0.2 | 4.0 | 165 | yes |
| 7 | explain | mechanism | The right bumps push each blue pin just out of the plug. | right bumps, just out | Slow and careful on "just out of the plug", like lining up blocks. Lean on "right bumps": the film's answer starts here. | 0.76 | 0.0 / 0.28 | 4.49 | 160 | yes |
| 8 | explain | mechanism | Now nothing blocks the plug, so it turns. | nothing, turns | Relief. Open up on "nothing" and let "turn" ring. | 0.82 | 0.0 / 0.2 | 2.87 | 168 | yes |
| 9 | explain | mechanism | The plug turns a bar that moves the bolt back. | bar, bolt back | Keep it moving, one thing pushing the next, and land on "back". | 0.82 | 0.0 / 0.35 | 3.62 | 166 | yes |
| 10 | explain | rest | Your lock must stop wrong keys too. | wrong keys | Lower and a bit serious. A new problem walks in. | 0.82 | 0.0 / 0.28 | 2.7 | 156 | yes |
| 11 | explain | mechanism | If one bump is too low, its blue pin stays in. If one is too high, its red pin pokes out. Either way, the plug can't turn. | stays in, pokes out, can't turn | Down on "stays in", up on "pokes out", like a seesaw. Then flat and firm on "can't turn". | 0.82 | 0.0 / 0.25 | 9.81 | 165 | yes |
| 12 | explain | evidence | One bump can be about four sheets of paper taller than the next. | four sheets | Amazed and small. Pinch the words "four sheets of paper". | 0.82 | 0.0 / 0.28 | 4.87 | 160 | yes |
| 13 | explain | limit | Rarely, a stranger's key fits your lock too. | Rarely, fits | Honest and calm, with a raised eyebrow on "fits your lock too". | 0.855 | 0.0 / 0.3 | 2.95 | 163 | yes |
| 14 | payoff | payoff | So your lock doesn't know you. It just feels for the right bumps. | know you, right bumps | Warm and certain. A beat before it, slow, and drop down on "right bumps". | 0.74 | 0.25 / 0.3 | 5.58 | 140 | yes |
<!--/direction-->

## Render times

<!--times-->
| Shot | Engine | Samples | Frames rendered | s/frame | Scene build (s) | Minutes |
|---|---|---|---|---|---|---|
| s01 | cycles | 28 | 69 | 2.17 | 0.7 | 2.5 |
| s02 | cycles | 28 | 48 | 2.31 | 0.6 | 1.9 |
| s03 | cycles | 28 | 95 | 2.73 | 0.8 | 4.3 |
| s04 | cycles | 24 | 40 | 1.16 | 0.5 | 0.8 |
| s05 | cycles | 24 | 51 | 0.98 | 0.5 | 0.8 |
| s06 | cycles | 24 | 49 | 1.10 | 0.5 | 0.9 |
| s07 | cycles | 24 | 50 | 2.43 | 0.5 | 2.0 |
| s08 | cycles | 24 | 54 | 1.39 | 0.5 | 1.3 |
| s09 | cycles | 24 | 84 | 2.41 | 1.1 | 3.4 |
| s10 | cycles | 28 | 65 | 1.77 | 0.6 | 1.9 |
| s11 | cycles | 24 | 61 | 1.15 | 0.6 | 1.2 |
| s12 | cycles | 28 | 90 | 3.63 | 0.6 | 5.5 |
| s13 | cycles | 24 | 53 | 1.94 | 0.6 | 1.7 |
| s14 | cycles | 24 | 55 | 1.21 | 0.6 | 1.1 |
| s15 | cycles | 24 | 37 | 1.20 | 0.5 | 0.7 |
| s16 | cycles | 28 | 80 | 2.98 | 0.5 | 4.0 |
| s17 | cycles | 24 | 39 | 2.01 | 0.6 | 1.3 |
| s18 | cycles | 28 | 90 | 2.40 | 0.6 | 3.6 |
| s19 | cycles | 24 | 63 | 1.25 | 0.6 | 1.3 |
| s20 | cycles | 24 | 56 | 3.59 | 0.5 | 3.4 |
| s21 | cycles | 24 | 109 | 2.52 | 0.7 | 4.6 |
| s22 | cycles | 24 | 74 | 1.44 | 0.6 | 1.8 |
| s23 | cycles | 24 | 66 | 1.31 | 0.1 | 1.4 |
| s24 | cycles | 24 | 88 | 1.66 | 0.1 | 2.4 |
| s25 | cycles | 24 | 48 | 2.79 | 0.1 | 2.2 |
| s26 | cycles | 24 | 59 | 2.09 | 0.5 | 2.1 |
| s27 | cycles | 24 | 89 | 2.30 | 0.7 | 3.4 |
| s28 | cycles | 28 | 98 | 2.57 | 0.7 | 4.2 |
| **All** | | | 1860 | 2.12 | | **66** |
<!--/times-->

## Checks
- Script: `qa.py --stage script` 25 pass, 2 warn, 0 fail; `check_script.py --hooks` 0 flags; two fresh script reviews (0 blocking in each,
  majors fixed after round 2); five fresh 3rd-grade readers, the last finding no fragment, question or must-fix.
- Facts: quotes for the claims used were matched by script against downloaded sources (`film/chk.py`).
- Voice: 14 lines, every line heard right by tiny.en; 61.95 s; highest line 169 wpm.
- Board: see `stills/board_v1_*.jpg`, `stills/board_v2_*.jpg` and `flaws.json`.
- Draft (one-third size): a sound-off viewer and an art judge (both fresh agents); their findings are in `flaws.json`.
- Contact: `film/measure.py` on the right and wrong keys, every 2 frames (`film/out/contact.json`). Right key home: every
  pin's gap on the line (shear 0.000), key gap at least -0.009, no gaps in the stacks. Wrong key: pin 2 -0.28, pin 4 +0.28.
  Left: a 0.021 corner overlap as the plug starts to turn (F28, left).
- Final `renders/sci-door-lock_v1.mp4`: 61.93 s, 1080x1920, 30 fps, 25.7 MB.
- Sound (`film/sound/check.py` → `check.json`): faster-whisper tiny.en on the final mix heard every script word (match 1.0,
  0 differences); -14.1 LUFS integrated, true peak -1.8 dBTP; voice 13.2 dB over the music while speaking, 23.6 dB over the
  effects; music in the pauses 11.0 dB under the voice. 31 cues, all CC0 (`sfx-29`–`sfx-61`) or synthesized.
- `qa.py --stage render`: 18 pass, 5 warn, 1 fail (`qa-render.json`). The fail is render.flicker at 6.03-6.23 s: the
  slice's lit frame sweeping through the door in s03, a real change of picture, not a flicker. Warns: hook sentence ends
  at 3.6 s (all ten words needed), line 3 at 171 wpm (cap 170, kept for the hook), 7 cuts mid-clause (cuts follow the
  picture), the spring sound 6 frames before "red" (synced to the bounce), key words not listed.
- Fresh viewers on the final MP4: round 1 the whole film, then the changed shots to a new viewer three times (rounds 2-4).
  Round 4's must-fix (a flying pin crossing the plug at 10.1 s) was fixed after the re-shows ran out and checked by me,
  frame by frame. 87 flaws logged: 61 fixed, 26 left (23 low, 3 medium), none open, each with its reason.
- Showpieces judged at full size: s03 slice, s10 ride along the key, s12 the line, s16 the bolt from inside.
- GPU (from `.venv/run4/gpu.jsonl`): 84 calls; run time test 10.5 min, draft 8.4, final 65.1, refix 58.7. One test call
  failed. The first full-render loop was stopped at its 2 h background limit after s19; the rest rendered in separate calls.
- Cover `stills/cover.png` (s11, the cut lock with the key home); contact sheet `stills/contact_v1.jpg` (two frames a shot).
