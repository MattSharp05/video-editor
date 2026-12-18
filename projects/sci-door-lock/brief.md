# How a door lock knows its own key (sci-door-lock)

Status: in build (2026-12-18), not posted. Blender science run 4; read `lab/blender-science-run/run4.md` first. Made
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
| Plug | gold #FFB726 |
| Bottom (key) pins | red #FF2E3E |
| Top (driver) pins | blue #1E63FF |
| Springs | lime #A8E61D |
| Key blade / head | silver #E9EEF5 / orange #FF7A1A |
| Wrong key head / stranger's key head | grey #4A4F5C / sky #2FB7E8 |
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
| Sets | Sunny door outside; warm, sky or pink studio inside, per chapter; coral backdrop for the key alone | Bright, no black; a silver key needs a coloured world to read. |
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
| **All** | | | 69 | 2.17 | | **3** |
<!--/times-->

## Checks
- Script: `qa.py --stage script` 25 pass, 2 warn, 0 fail; `check_script.py --hooks` 0 flags; two fresh script reviews (0 blocking in each,
  majors fixed after round 2); five fresh 3rd-grade readers, the last finding no fragment, question or must-fix.
- Facts: quotes for the claims used were matched by script against downloaded sources (`film/chk.py`).
- Voice: 14 lines, every line heard right by tiny.en; 61.95 s; highest line 169 wpm.
- Board: see `stills/board_v1_*.jpg` and `flaws.json`.
