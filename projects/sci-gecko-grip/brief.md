# sci-gecko-grip: how a gecko walks up glass with no glue and no suction

**Goal:** a finished 60 s 3D science short, pictures rendered in Blender. Vertical 1080x1920, 30 fps. Run brief: `lab/blender-science-run/run2.md`.
**Status:** v1 finished 2026-12-17: `renders/sci-gecko-grip_v1.mp4`. Never posted or queued.

## Corrections in force (Matthew, run2.md)
1. A 12-year-old must follow the script, checked by a fresh agent's retelling before voice work. Done twice.
2. Push Blender: at least three showpiece shots past run 1, named before the build, judged at full size by a fresh agent, readable at phone size.
3. Kokoro `am_michael`, directed line by line.
4. Use the skills (Guidance read, below).

## Showpieces (named 2026-12-16, before any world was built)
1. **The dive (s07):** one unbroken camera move from a whole toe, over its ridges, down into a standing forest of tens of thousands of hairs.
2. **The crown (s08-s09):** one hair whose end branches into hundreds of separately modelled flat tips, which then settle on the glass one by one.
3. **The light wave (s14-s15):** thousands of hairs seen through the glass, lighting gold in a wave as the slide lays them flat.
4. **The one-toe hang (s01):** a scanned, rigged tokay hanging from a single lit toe on a window at dusk, every ridge of the pad readable.

## The one visual idea
Gold light = gripping, dark = not gripping. It is computed from contact: a surface glows only where it is within a hair's breadth of the glass.
The glass is always vertical, and in side views always on the right, so "up", "slide" and "peel" never change direction.

## Script decisions
- **Structure:** `question-investigation-mechanism`. The hook is a real question with two everyday wrong answers (glue, suction) that can each be ruled out on screen; the answer then splits into "how it holds" and "how it lets go".
- **Hooks** (three techniques, `hooks.json`):
  - H1 `contradiction`, **chosen, 11/12**: "One toe can hold up this whole gecko. So how does its foot ever let go?"
  - H2 `gap-question`, 9: "How does a gecko walk up smooth glass with no glue and no suction?"
  - H3 `counter-intuitive`, 9: "Press this gecko hair on glass..."
- **Opening picture:** V1 `apparent-impossibility`, chosen over V2 `extreme-close-up` and V3 `unusual-framing`.
- **Judge's reason:** the picture is the first sentence, it works with the sound off, and it opens a question that lines 11, 12 and 14 answer in full.

## Model and licence
- Gecko: "Model 48 - Tokay Gecko Climbing Animation", DigitalLife3D, CC BY-NC 4.0, https://sketchfab.com/3d-models/model-48-tokay-gecko-climbing-animation-74a4ff6e46f94195acbf74b858f9e99a (file taken from the Objaverse mirror). **Non-commercial only: swap or license it before any paid or monetised use.** Credited in `caption.md`. Not committed (`film/out/assets/`).
- Our changes: re-posed bone by bone; the hanging arm is stretched 1.42x so that the hand clears the head; colours deepened.
- Everything else is built in code.

## Deviations
- The visual ideas came from a fresh brainstorm agent, but I picked among them myself; there was no separate picker.
- The second script review's wording fixes were not reviewed a third time (two rounds is the limit).
- Hair tips are drawn about five times too wide so that they read on a phone; the gold light and the beads (s10) are stand-ins for the pull between tip and glass. `caption.md` says so.

## Guidance read (2026-12-16 and 17)
- Run: `lab/blender-science-run/` run2.md, README, PARALLEL, results; the giraffe, popcorn and lake briefs.
- video-script: SKILL, research, plan, structures.json, explainers, picture-first, hook-types (.md and .json), order, ear-rules, pacing, script-review.
- Kit: SKILL, look, story_format, moves, procedural. Tools: bsci, voice, cut, docs, sheet, board, assemble, mixlib; parts of the geyser scenes and the popcorn mix.
- animated-video: SKILL (part of it was cut off when read), direct, motion-principles, look-pass, sourcing, assembly, styles/README, realistic-3d, ai-voiceover, review; tones.json, sample-script.json. Profiles: video-script, animated-video.
- **Not read:** animated-video's remotion-pipeline, families, parts/README and studio-sound; the video-edit profile; `lab/blender-test/scene.py`; the kit's edit.md.

## Reviews and what changed
| Round | Judge | Found | Done |
|---|---|---|---|
| Draft 1, sound off | fresh viewer | story mostly understood; cup, jar, pan and ending misread | all four rebuilt |
| Draft 1, art | fresh agent, stills | 3 blocking: hairs gripping at ~45-50 degrees (against the film's own 30-degree rule), pressing already showing full contact, a severed-looking arm; 7 major, 5 minor | hairs now grip at ~21-22 degrees; pressing touches with a few tips only; foot enters from the side |
| Draft 2, sound off | new viewer | story understood; blocking: jar unreadable, a halo with no foot at 60.5 s | rim-lit bell jar with air leaving by the pipe; halos only on feet in contact |
| Showpieces, full size | fresh agent, 35 stills | dive: yes. Crown, light wave, one-toe hang: partly. Blocking: mangled hind foot in the last shot | source pose was mid-step; s12, s16, s26 now use the frame where all four feet are measured flat. Hook opens closer with the other toes peeled off; s15 seen more face-on with skin behind the hairs; s08 starts nearer the crown; s14 glow shrunk |
| Final cut, sound off | new viewer | whole story followed, nothing blocking; pan not obviously nonstick, 1x and 10x on different subjects | text cards only, no re-render: NONSTICK, PRESS, SLIDE. A fourth viewer rechecked those two passages (not the whole cut) before the last SLIDE card was added at 34.5 s |
| Draft 3, sound off | new viewer | nothing blocking; tail cut by the pan, slip unclear, numbers without units | slip rebuilt with two lost climbs and an X; tail clears the rim; "TINY PULLS", "1x GRIP", "10x GRIP" |

## Checks on v1
**Measured on the MP4:** 61.90 s, 1857 frames, 1080x1920, 30 fps, H.264/AAC, 34 MB; -14.0 LUFS, true peak -1.7 dBTP; no black, frozen or silent stretch; speech recognition heard 12 of 14 lines correctly (one word off in lines 1 and 8, see Voice direction); music 11.8 dB under the voice. Motion check passes (median 18 things moving, no holds).

**`qa.py --stage render`: 13 pass, 7 warn, 4 fail** (`qa-render.json`). The four fails:
- `pace.segmentWpm`: real. Line 1 runs at 179 wpm and line 10 at 200 (limit 180). Kept: both are short questions, and the whole film averages 160.
- `sync.captions`: checker error. It matched "Tips that tiny" to the "tips" that ends the line before; the card starts on its word (20.475 s).
- `sync.keyedEvents`: sounds placed on the action (cup popping off, tips landing), not on the word named beside them. Not listened to.
- `render.flicker`: 11 brightness steps, looked at frame by frame: cup arriving, X slamming in, bonds lighting, light wave. No render flicker.

**Warnings kept:** first sentence ends at 3.1 s; "1,000,000,000 / TINY PULLS" is up for 1.1 s and "AIR" for 1.0 s; the shot at 59.9 s lasts 0.83 s; two cuts fall mid-clause (36.0, 53.4 s); 7.9 effects per 10 s against a guide of 5.

**Never listened to:** the voice, the music, the effects and their balance. Everything about sound above is a measurement.

**Open flaws:**
- 18-20 s and 36-38 s: the split hairs can look like flowers or broccoli with the sound off.
- 38-40 s: little happens beyond the head turn, and the background turns brown.
- 49.7-53 s: the gecko climbs before it slips, so the slip depends on the voice until the X at 54 s.
- 40.7-43 s: the dial has no number until "30 degrees" is spoken.
- 54.5-57 s: gripping feet glow but have no halo, unlike the other window shots.
- 61.3 s: it ends on "it lets go" over four gripping feet.

## Blender lessons
- Contact as a shader (gold where the surface is within a hair's breadth of the glass) keeps the explanation honest by itself: a wrong pose shows up as a dark foot. Halos placed by hand don't, and they were wrong three times.
- Measure the source animation (toe height per frame) before choosing a pose to hold. Frame 24 looked planted from one camera and had a foot in mid-air.
- Instanced hair (geometry nodes, a per-instance `lit` attribute, translate and rotate driven by one wave value) renders thousands of branched hairs in seconds per frame.
- Hair needs its ground in the picture. Without skin behind it, a lit hair field reads as flowers.
- Glass edge-on is invisible. Show it as a slab with a coloured cut edge; show a jar as a rim light on a transparent shell.
- Vertex caches (PC2) let Python pose the hairs per frame without slowing the render.
- Drafts at a third size and 8 samples take about ten minutes for the whole film, so every round of fixes can go through the sound-off test before the full render.

## Voice direction
<!--direction-->
| # | Tone | Role | Line | Stress | Direction | Speed | Pause before / after (s) | Length (s) | wpm | Heard right |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | hook | hook | One toe can hold up this whole gecko. So how does its foot ever let go? | One toe, let go | Quick and amazed, lean on "one toe"; then puzzled, a lift on "let go". | 0.9 | 0.0 / 0.12 | 5.42 | 177 | NO |
| 2 | explain | candidate | What holds it? Not glue. Gecko feet can't make any. | Not glue | Curious lift, then brisk, like crossing it off a list. | 0.885 | 0.0 / 0.15 | 3.69 | 162 | yes |
| 3 | explain | candidate | Not suction. Take away the air, and the foot still holds. | Not suction, still holds | Cross off the second one; slow down and land on "still holds". | 0.82 | 0.0 / 0.15 | 3.9 | 169 | yes |
| 4 | explain | parts | Look closer. Its toes have ridges, packed with tiny hairs. | ridges, tiny hairs | Drop to a hush on "look closer", then point at each thing in turn. | 1.007 | 0.0 / 0.15 | 3.71 | 162 | yes |
| 5 | explain | parts | Each hair splits into hundreds of tinier tips. | hundreds | Going smaller and smaller; wonder on "hundreds". | 0.847 | 0.0 / 0.15 | 3.02 | 159 | yes |
| 6 | explain | mechanism | Tips that tiny get incredibly close to the glass. | incredibly close | Soft and careful, narrowing in on "incredibly close". | 0.82 | 0.0 / 0.15 | 3.29 | 164 | yes |
| 7 | explain | mechanism | That close, tip and glass pull on each other. | pull on each other | Like letting a friend in on it; lean on "pull". | 0.82 | 0.0 / 0.15 | 3.15 | 171 | yes |
| 8 | explain | mechanism | That pull is tiny. But on four feet, about a billion add up. | about a billion | Shrug off the first half, then open up big on "about a billion". | 0.82 | 0.0 / 0.15 | 4.71 | 165 | NO |
| 9 | explain | mechanism | But pressing isn't enough. A tiny slide lines up the tips, for ten times the grip. | tiny slide, ten times the grip | Flat on "isn't enough", then push through "slide" and hit "ten times the grip". | 0.873 | 0.0 / 0.15 | 5.73 | 168 | yes |
| 10 | question | rest | So how does it ever take a step? | ever | A real question: ease off, lift at the end, let it hang. | 0.82 | 0.05 / 0.25 | 2.44 | 197 | yes |
| 11 | explain | mechanism | Tilt one hair up off the glass. Past thirty degrees, its tips peel away. | Tilt, peel away | Simple and clever; a tiny stop, then release on "peel away". | 0.84 | 0.0 / 0.15 | 5.04 | 167 | NO |
| 12 | explain | mechanism | Curling a toe back tilts its hairs, row after row. | Curling | Let the rhythm roll on "row after row". | 0.871 | 0.0 / 0.15 | 3.69 | 163 | yes |
| 13 | explain | limit | One catch. On dry Teflon, the slick stuff on pans, geckos slip. | slip | Honest and a bit amused; let "slip" slide down. | 0.98 | 0.0 / 0.15 | 4.33 | 166 | yes |
| 14 | payoff | payoff | So a gecko's foot is a switch. Slide the hairs, it grips. Tilt them, it lets go. | switch, grips, lets go | A beat before it, slow and sure; two even halves, and drop on "lets go". | 0.82 | 0.23 / 0.2 | 6.86 | 149 | yes |
<!--/direction-->

Heard by speech recognition only. Line 1 came back with "gecko" as "get-go" and line 8 with "pull" as "poll": listen to both. Line 11 is marked NO only because it was written "30".

## Render times
<!--times-->
| Shot | Engine | Samples | Frames rendered | s/frame | Scene build (s) | Minutes |
|---|---|---|---|---|---|---|
| s01 | cycles | 32 | 92 | 2.20 | 0.6 | 3.4 |
| s02 | cycles | 32 | 73 | 2.78 | 0.3 | 3.4 |
| s03 | cycles | 32 | 68 | 1.06 | 0.0 | 1.2 |
| s04 | cycles | 32 | 48 | 2.58 | 0.2 | 2.1 |
| s05 | cycles | 32 | 47 | 1.39 | 0.0 | 1.1 |
| s06 | cycles | 32 | 74 | 1.86 | 0.8 | 2.3 |
| s07 | cycles | 32 | 116 | 4.18 | 0.2 | 8.1 |
| s08 | cycles | 32 | 95 | 2.43 | 0.3 | 3.9 |
| s09 | cycles | 32 | 103 | 1.27 | 0.3 | 2.2 |
| s10 | cycles | 32 | 99 | 2.82 | 0.8 | 4.7 |
| s11 | cycles | 32 | 56 | 1.59 | 0.2 | 1.5 |
| s12 | cycles | 32 | 90 | 2.00 | 0.4 | 3.0 |
| s13 | cycles | 32 | 64 | 1.46 | 0.2 | 1.6 |
| s14 | cycles | 32 | 55 | 1.49 | 0.2 | 1.4 |
| s15 | cycles | 32 | 59 | 12.76 | 0.1 | 12.6 |
| s16 | cycles | 32 | 81 | 1.92 | 0.3 | 2.6 |
| s17 | cycles | 32 | 67 | 0.88 | 0.2 | 1.0 |
| s18 | cycles | 32 | 89 | 0.96 | 0.2 | 1.4 |
| s19 | cycles | 32 | 81 | 1.88 | 0.3 | 2.5 |
| s20 | cycles | 32 | 34 | 3.52 | 0.2 | 2.0 |
| s21 | cycles | 32 | 111 | 2.25 | 0.3 | 4.2 |
| s22 | cycles | 32 | 30 | 2.61 | 0.2 | 1.3 |
| s23 | cycles | 32 | 93 | 1.83 | 0.5 | 2.8 |
| s24 | cycles | 32 | 72 | 2.15 | 0.2 | 2.6 |
| s25 | cycles | 32 | 25 | 2.60 | 0.1 | 1.1 |
| s26 | cycles | 32 | 35 | 1.99 | 0.4 | 1.2 |
| **All** | | | 1857 | 2.42 | | **75** |
<!--/times-->
