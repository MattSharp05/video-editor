# How a stone arch stands with no glue (sci-stone-arch)

Status: **v1 done** (2026-12-18), `renders/sci-stone-arch_v1.mp4` (git-ignored), 60.73 s. Not posted or queued. Run 3 of the Blender science films, the first with Physika; read
`lab/blender-science-run/run3.md` first. Made unsupervised: every decision is logged here with its reason.

## Goal and format
- Reach. 1080x1920, 30 fps, about 60 s, captions on. Voice Kokoro am_michael, directed line by line.
- A 12-year-old must be able to follow it.

## The idea (one sentence)
An arch's own weight squeezes its wedge stones together, and heavy blocks at the ends stop it spreading, so it stands with no glue.

## Showpiece shots (named before the build; judged at full size)
1. **s10-s11, the glass arch at dusk:** the squeeze runs from stone to stone as a gold line through smoky glass.
2. **s20, the crash:** the simulated collapse, with chips and dust.
3. **s23, the closing beam:** from below, a shaft of light through the empty slot is pinched out as the halves meet.
4. **s18, through the gap:** we fall through the missing stone into the computer test room.

(As built: s10 follows the glow from just outside. The planned ride inside the stones was muddled and took 12 s a frame.)

---

## Hook
| Id | Technique | Line | Judge |
|---|---|---|---|
| **H3** | gap-question | This stone arch has no glue. So why doesn't it fall down? | **11, chosen** |
| H2 | counter-intuitive | Pull out this arch's top stone. It might not fall! | 10 |
| H1 | - | see `hooks.json` (rewritten after judging, not rejudged) | 7 |

Picture: V1, `familiar-seen-differently`: the stones start apart, shut by "no glue", then stand still.

## Decisions (made unsupervised, each with its reason)
| Decision | Chosen | Why |
|---|---|---|
| Colour | Gold means squeeze, and nothing else is gold | One thing on screen stands for an invisible force. |
| End blocks | Free to slide on the ground, held by weight alone | With fixed blocks, "heavy blocks stop them sliding apart" was only said. Now the same blocks made 40 times lighter really do slide apart. |
| Side stone | Stone 9 | All five stones between top and foot fall when pulled. The foot stone (12) only settles, so the film says "a side stone", not "any stone". |
| Top stone | Shown holding, then failing on a thinner arch | Both happen in the simulation. Saying only one would mislead. |
| Place | Meadow explains; a dark grid room is the computer test | Keeps "this is how it works" apart from "this is what our test did". |
| Puller | A red sink plunger | No hands or characters, and it shows which stone goes. |
| Speed | Pulls and collapses are slowed to land on their words | Order and positions are the simulation's. |
| Engine | Cycles on Metal, 24-32 samples, denoised | Glow, glass and soft shadows. |

## Guidance read (2026-12-17)
- Script: video-script SKILL, research, plan, structures.json, explainers, picture-first, hook-types (.md, .json), order, ear-rules, pacing, script-review.
- Style: the 3D shorts kit's SKILL, look, story_format, moves, procedural.
- Film: animated-video SKILL, direct, motion-principles, look-pass, styles/README, realistic-3d README, assembly, review; sourcing (first part only).
- Run pages: run2, run3, README, PARALLEL, results; the thunder film's brief, world, scenes and mix.
- Voice: tones.json. Profile: video-script.
- Sound (2026-12-18): real-sfx `references/studio-sound.md`, read in full before the final mix.
- **Not read:** ai-voiceover, remotion-pipeline, families, `lab/blender-test/scene.py`, the animated-video and video-edit profiles.

## v1 checks (2026-12-18)

**Physika in this film.** Every fall and break is one seeded Physika bake (13 loose wedge stones, 8 pieces a stone, bond strength 5,
end blocks free to slide on ground friction 0.3). Bakes took 1.9-2.7 s each; the film's final set-up took three tries (fixed piers, blocks on
slippery ground, a gully) before free-sliding blocks showed line 7 honestly. Collapses are cued by time remap of the one bake, never a rebake.
What it gave that Blender's own solver didn't: the arch really stands by itself (Blender's solver, same scene, untuned: it fell by itself, 71 mm in the
first second), the top-stone pull really re-locks, the thin ring really falls, and stones split into chips where they hit. Full log: `film/sim/results.md`.

**Silent viewer** (fresh agent, sheets with captions removed):
- First test: borderline fail. The outcomes read, but not why: the gold was never named, and the side and top pulls looked alike.
- Fixed with in-picture cards: WEDGE, PUSH + PUSH BACK, GOLD = SQUEEZE, PUSHES OUT, HEAVY BLOCKS, PULL ONE OUT?, GAP: NO SQUEEZE,
  SIDE STONE OUT, REWIND then TOP STONE OUT. A second fresh viewer, after the reshoots, passed it (just): "wedge stones squeeze each
  other, pull one out and it falls".
- Still unclear to them: 5-11 s (night glow, lone falling stone, bricks turning into wedges), what "PUSHES OUT" points at (no arrows),
  and whether the top-pull arch held. That last one led to a STILL STANDS! card at 47.4 s, added after this test and not retested.

**Showpieces** (fresh judges at full size):
- First judge: s10 5, s18 4, s20 5, s23 7.
- Fixes: stronger gold fill in s10; less motion blur in s18; s20 framed lower and pushed in, with more dust.
- Second judge: s10 6, s18 6, s20 7, s23 7. **None reached 8**, so the brief's three showpieces are not met.
- Last round, not rejudged: s20's dust is thinner and clears so the landing shows; s23 keeps the beam inside the gap, pushes in, and pulses
  the gold joint.
- Their open notes: the glass interiors overlap in s10; the pier texture looks blotchy at full size; the stones float wide of the piers as
  s18 assembles; s23 ends with a small V-notch at the closed joint. The notch is what the simulation gave, so it was left in.

**Measured.**
- Loudness: -14.1 LUFS, peak -1.8 dBFS. Length: 60.73 s.
- `qa.py --stage render`: 16 pass, 6 warn, 2 fail.
- Caption sync fails are false alarms: all three captions start on their word. The check matched an earlier "the".
- Flicker fails are the planned dimming in s02 (4.7-5.2 s), the joints lighting one by one in s10, the fast camera in s18, and cuts.
- Warnings: 6.8 one-shot effects per 10 s, over the 5 for an explainer. The shortest shot is s24 at 0.87 s. Lines 1, 2 and 12 run at
  171-173 wpm.

**Not done.** Nobody has listened to it. Speech-to-text heard lines 4 and 7 differently from the script. No motion check: Claude sees
frames, not playback.

## Direction, line by line
Voice: Kokoro am_michael (free, local). "Heard right" is a speech-to-text check, not a listen.
<!--direction-->
| # | Tone | Role | Line | Stress | Direction | Speed | Pause before / after (s) | Length (s) | wpm | Heard right |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | hook | hook | This stone arch has no glue. So why doesn't it fall down? | no glue, fall down | Lean in, half a smile, as if daring them to look closer; land both stressed ideas. | 0.82 | 0.0 / 0.12 | 4.19 | 172 | yes |
| 2 | explain | misconception | You might think the top stone holds it up. But no stone does it alone. | top stone, alone | Agree kindly on the first half, then shake your head and set "alone" down firmly. | 0.82 | 0.0 / 0.15 | 5.31 | 169 | yes |
| 3 | explain | parts | Each stone is a wedge. Wide at the top, narrow at the bottom. | wedge | Quieter, as if holding one up between you; draw out "wide", pinch "narrow". | 0.82 | 0.0 / 0.15 | 4.72 | 165 | yes |
| 4 | explain | mechanism | Its weight pulls it down. But it jams between its neighbours. | weight, jams | Sink a little on "down"; stop it dead on "jams". | 0.87 | 0.0 / 0.15 | 3.98 | 166 | NO |
| 5 | explain | mechanism | It pushes on them, and they push back. That's a squeeze! | push back, squeeze | Press into "pushes"; answer it, just as strong, on "push back"; name the squeeze with a grin. | 0.82 | 0.0 / 0.15 | 3.99 | 165 | yes |
| 6 | explain | mechanism | The squeeze passes from stone to stone, down both sides. | stone to stone, both sides | Let it travel: even steps on "stone to stone", then slide down. | 0.964 | 0.0 / 0.15 | 3.73 | 161 | yes |
| 7 | explain | mechanism | At the ends, the squeeze pushes outward. Heavy blocks stop them sliding apart. | outward, heavy blocks | Open out on "outward"; plant "heavy blocks" like setting them down. | 0.946 | 0.0 / 0.15 | 4.66 | 168 | NO |
| 8 | question | rest | So what if one stone goes missing? | missing | Mischievous and slow; lift on "missing", then let it hang. | 0.82 | 0.05 / 0.25 | 2.54 | 165 | yes |
| 9 | explain | mechanism | The squeeze can't cross a gap. We tested this arch on a computer. | gap, computer | Firm on "gap"; then brighten, rolling up your sleeves. | 0.827 | 0.0 / 0.15 | 4.64 | 168 | yes |
| 10 | explain | evidence | First, we pulled a side stone. Crash! | side stone, Crash | Calm set-up, a short held breath, then a big round "Crash". | 0.918 | 0.0 / 0.15 | 2.62 | 161 | yes |
| 11 | explain | evidence | We rebuilt it, and pulled the top one. The sides leaned in, closed the gap, and held! | top one, held | Expect the same again; slow down on "leaned in"; then real surprise on "held". | 0.82 | 0.0 / 0.15 | 6.17 | 165 | yes |
| 12 | explain | limit | That doesn't always work. When the arch was thinner, it fell. | thinner | Honest and level, a small shake of the head, no drama. | 0.82 | 0.0 / 0.15 | 3.9 | 169 | yes |
| 13 | payoff | payoff | So an arch can stand with no glue. Its weight squeezes the stones, and the blocks hold them in. | no glue, weight squeezes, blocks | A beat first. Slow and sure; give each stressed idea its own step, and settle on "hold them in". | 0.82 | 0.23 / 0.2 | 7.51 | 152 | yes |
<!--/direction-->

## Render times
<!--times-->
| Shot | Engine | Samples | Frames rendered | s/frame | Scene build (s) | Minutes |
|---|---|---|---|---|---|---|
| s01 | cycles | 24 | 129 | 1.39 | 0.3 | 3.0 |
| s02 | cycles | 24 | 93 | 1.42 | 0.3 | 2.2 |
| s03 | cycles | 24 | 70 | 1.46 | 0.4 | 1.7 |
| s04 | cycles | 24 | 69 | 1.79 | 0.4 | 2.1 |
| s05 | cycles | 28 | 78 | 1.87 | 0.2 | 2.4 |
| s06 | cycles | 24 | 57 | 1.68 | 0.2 | 1.6 |
| s07 | cycles | 28 | 66 | 2.13 | 0.2 | 2.3 |
| s08 | cycles | 28 | 88 | 2.14 | 0.2 | 3.1 |
| s09 | cycles | 28 | 37 | 1.97 | 0.2 | 1.2 |
| s10 | cycles | 28 | 156 | 4.45 | 0.4 | 11.6 |
| s11 | cycles | 28 | 38 | 1.86 | 0.6 | 1.2 |
| s12 | cycles | 24 | 85 | 1.58 | 0.4 | 2.2 |
| s14 | cycles | 24 | 61 | 1.80 | 0.3 | 1.8 |
| s15 | cycles | 24 | 48 | 1.85 | 0.3 | 1.5 |
| s16 | cycles | 28 | 36 | 1.89 | 0.4 | 1.1 |
| s17 | cycles | 28 | 79 | 2.71 | 0.4 | 3.6 |
| s18 | cycles | 28 | 128 | 1.66 | 0.2 | 3.5 |
| s19 | cycles | 24 | 39 | 1.59 | 0.1 | 1.0 |
| s20 | cycles | 32 | 132 | 3.78 | 0.3 | 8.3 |
| s21 | cycles | 24 | 57 | 1.47 | 0.2 | 1.4 |
| s23 | cycles | 32 | 214 | 1.54 | 0.2 | 5.5 |
| s24 | cycles | 24 | 26 | 1.56 | 0.1 | 0.7 |
| s25 | cycles | 24 | 55 | 1.62 | 0.2 | 1.5 |
| s26 | cycles | 28 | 73 | 2.15 | 0.6 | 2.6 |
| s27 | cycles | 24 | 101 | 1.65 | 0.4 | 2.8 |
| s28 | cycles | 28 | 66 | 1.79 | 0.3 | 2.0 |
| s29 | cycles | 28 | 78 | 1.70 | 0.3 | 2.2 |
| **All** | | | 2159 | 2.06 | | **74** |
<!--/times-->
