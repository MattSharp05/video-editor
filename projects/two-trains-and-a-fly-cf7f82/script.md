# Script v1: Two trains and a fly

@storytimescroll.ai · Instagram Reel 9:16 · brainteaser · structure `question-investigation-mechanism` · voice r3-m02
(curious explainer) · music "Envision" · style `realistic-3d` (three.js realism kit, no hero assets) · goal: reach · no
avatar. 105 spoken words: qa.py estimate ~43.2 s at the profile's 2.7 words/s (~40-41 s at r3-m02's ~2.8, with the
guess hold), inside the 20-45 s target.

Idea: summing the fly's endless zig-zags looks hopeless, but the trains close 100 km at 100 km/h, so they meet in one
hour, and the fly, flying that whole hour at 75 km/h, covers 75 km.

Hook: H1 (`predict-first`, the slot's hook, kept word for word) with V1 (`subject-alive`), see `hooks.json`. Line ids,
roles, claims and idea units: `pace.json`. Captions = the spoken words with digits; cards may use "km/h" (the voice
says "kilometers an hour", `lexicon.json`).

## Look sheet (starting values; the style step tunes them)

- Style: `realistic-3d` pack + realism kit (sky, sun, grass scatter, haze). Camera only pushes 1.05->1.10 or pans
  slowly; scenes join with the brand wipe.
- World: one straight double-rail track running left-right across a flat grass plain, low hills behind, late-morning
  sun ~35 deg, from frame-left behind camera. 1 unit = 1 m for the props; the track is a **device**: ~360 m of set
  stands for 100 km, and a distance ruler under the track carries the real numbers.
- Trains: two short identical two-car trains (~25 m), left one painted the pack's warm accent, right one the cool
  accent, so "left" and "right" never need saying.
- Fly: scaled up as a device (reads >= 40 px), dark body, two blurred wings, a thin bright trail line (pack highlight
  colour) that stays drawn behind it. The trail is the fly's distance all film.
- Colour meanings: trail colour = the fly's distance; a lit amber bar = the gap between the trains; white tags =
  speeds and distances.
- Camera: low 3/4 view from ~120 m off the track, ~6 m high, 35 mm, framing the whole track in y 520-1500;
  overhead only for the payoff straighten (a new scene via the wipe).

## Script

| Time | Spoken line | On-screen text | What the viewer sees | Capture |
|---|---|---|---|---|
| 0.0-4.1 | Two trains, one fly. Guess how far the fly travels. | HOW FAR DOES THE FLY GO? | Frame 0: 2 trains, 1 fly. Both trains already rolling toward each other on the track; the fly already leaving the left train's nose, its bright trail drawing toward the right train. Only the fly moves fast. Card upper third from frame 0. | Code: set, trains, fly, trail |
| 4.1-8.7 | The trains start a hundred kilometers apart. Each goes fifty kilometers an hour. | 50 km/h · 50 km/h | A distance ruler fades in under the track: 0 to 100 km, end to end between the train noses. A white speed tag "50 km/h" rides on each train (the tags are the card). | Code: ruler, tags |
| 8.7-14.8 | The fly zips back and forth at seventy-five an hour. It stops when the trains meet. | 75 km/h | The fly hits the right train's nose and turns back; a "75 km/h" tag rides beside it. The trail now has one bend. | Code: fly turn, tag |
| 14.8-16.3 | A classic puzzle. Pause and guess. | HOW FAR? | Hold: everything slows to a crawl; the card "HOW FAR?" pulses once beside the fly. ~1 s held picture after the voice (the guess beat). | Code: hold |
| 16.3-20.9 | You could add up every zig-zag: sixty kilometers, then twelve, then less. | | Back to speed. The first leg of the trail labels "60 km" as it is said; the trains are now 20 km apart on the ruler (F06, shown); the second leg labels "12 km"; then legs too small to label pile up as the trains close. | Code: zig-zag labels |
| 20.9-24.7 | In the puzzle, the zig-zags never end. There's a shortcut: watch the gap. | | The trail's legs shrink toward a point between the trains (the endless sum). On "watch the gap" the fly and trail dim; the space between the train noses lights as an amber bar, labelled "gap". Scene resets to the start positions for the mechanism (brand wipe). | Code: dim, gap bar, wipe |
| 24.7-29.7 | The gap shrinks by fifty plus fifty: a hundred kilometers an hour. | 50 + 50 = 100 km/h | The amber gap bar (100 km on the ruler) shrinks from both ends at once as both trains roll; arrows on each end. | Code: gap bar |
| 29.7-32.8 | So the gap closes in exactly one hour. | | A clock tag above the gap runs 0:00 -> 1:00 as the bar shrinks to nothing; the trains meet at the ruler's 50 km mark (F09, shown). | Code: clock |
| 32.8-37.4 | And the fly keeps going that whole hour, at seventy-five an hour. | | Replay of the same hour: the fly lit again with its 75 km/h tag, zig-zagging non-stop while the clock runs 0:00 -> 1:00 beside it. | Code: replay |
| 37.4-41.1 | So the fly travels seventy-five kilometers. No adding zig-zags needed. | 75 KM | Overhead (via wipe): the fly's whole trail straightens out along the ruler into one line ending at 75 km. Beside it a small running sum "60 + 12 + 2.4 + ..." ticks to 75: the zig-zag sum lands on the same answer (F08, shown). Hold ~1 s on 75 KM. | Code: straighten, sum |

## Draft post caption

Two trains 100 km apart, each at 50 km/h. A fly zips between them at 75 km/h until they meet. How far does it fly?

75 km. The gap closes at 100 km/h, so the trains meet in exactly 1 hour, and the fly flies that whole hour. Adding up
every zig-zag works too: each leg is a fifth of the one before (60 km, then 12, then 2.4...), and the endless sum is
also exactly 75 km. (After the first leg the trains are 20 km apart; they meet halfway.) It's a puzzle: the fly turns
around instantly and never slows.

Did you guess it?

Music: "Envision" by Kevin MacLeod (incompetech.com), CC BY 4.0
Voice: AI (Qwen3-TTS)

Caption facts: F08, F06, F09 (POST CAPTION), and the F02/F07 caveat (idealised fly). The von Neumann anecdote is left
out (folklore, `research.json` excluded).

## Claims (research.json)

F01-F04: the puzzle's premises and solution as stated at Wolfram MathWorld ("Two Trains Puzzle", read 2026-12-14,
same numbers). F05-F09: arithmetic on them, checked with python3 (legs 60, 12, 2.4, 0.48...; sum 75).

## Notes for the next steps

- Planner notes honoured: the guess beat is line 4 (hold ~1 s after the voice); only the zig-zag sum is ruled out
  (lines 5-6) before the shortcut, and the video never calls the sum wrong (it lands on 75 too, shown in line 10).
- Frame maths: at 35 mm (vertical FOV ~37.8 deg on a 9:16 crop: horizontal ~22 deg) a ~360 m track needs the camera
  ~900 m away to fit across: too far for the fly to read. So the camera sits at a low 3/4 angle with the track running
  diagonally into depth, and the fly is scaled up (>= 40 px); the style step must check both on its still.
- qa.py warn left: no `evidence` or `limit` line (a puzzle has no objection or fairness beat; the zig-zag sum's agreement is shown, not said, to keep
  the length).
