# sci-gecko-grip: how a gecko walks up glass with no glue and no suction

**Goal:** a finished 60 s 3D science short, pictures rendered in Blender. Vertical 1080x1920, 30 fps. Run brief: `lab/blender-science-run/run2.md`.
**Status:** script and voice done; building pictures. Never posted or queued.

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

## Render times
<!--times-->

<!--/times-->
