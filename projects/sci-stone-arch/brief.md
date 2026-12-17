# How a stone arch stands with no glue (sci-stone-arch)

Status: **building v1** (2026-12-17). Not posted or queued. Run 3 of the Blender science films, the first with Physika; read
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
- **Not read:** ai-voiceover, studio-sound, remotion-pipeline, families, `lab/blender-test/scene.py`, the animated-video and video-edit profiles.

## Direction, line by line
Voice: Kokoro am_michael (free, local). "Heard right" is a speech-to-text check, not a listen.
<!--direction-->
<!--/direction-->

## Render times
<!--times-->
<!--/times-->
