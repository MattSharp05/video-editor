# The horse that did math — script

Account @storytimescroll.ai · Instagram Reels 9:16 · story explainer · structure `mystery-explanation-payoff`
· hook H1 (contradiction) × V1 (subject-alive), picked by a fresh judge · voice r3-m02 (~2.8 words/s) ·
music "Dreamer" (Kevin MacLeod) · style realistic-3d (three.js). Estimated runtime ~45 s at 2.8 words/s
(qa.py with pauses: ~46 s). Lines, claims and captions: `pace.json`; names: `lexicon.json`.

**Idea (one sentence):** Clever Hans got sums right because he read the tiny, unintended lean and head lift of
whoever asked, which is one reason experiments are now run blind. Goal: reach.

| Time | Spoken line | On-screen text | What the viewer sees | Capture |
|---|---|---|---|---|
| 0.0–4.3 | A horse kept getting the math right without knowing any math. | RIGHT ANSWERS. NO MATH. | Frame 0 (V1, subject-alive): low 3D shot in a cobbled Berlin courtyard, about 1904, tenement walls behind. Hans, a dark Russian trotter, already mid-tap with his right forefoot; a puff of dust on each tap. A chalkboard on an easel reads 3 + 2. The crowd behind is still. Slow push in. | built in three.js |
| 4.3–8.2 | In Berlin, Clever Hans tapped out sums with his hoof. |  | Wider: the courtyard crowd in hats and long coats around the horse; the chalkboard now shows a fraction sum (2/5 + 1/2); Hans taps, the hoof the only fast motion. A painted sign or the shot's composition places us in Berlin (no real logos). | built in three.js |
| 8.2–12.5 | Was his owner secretly signaling him? A panel found no cheating. |  | A man with a white beard and hat (the owner, von Osten) stands beside Hans; the camera eyes him with suspicion, slow dolly. Then a row of men in suits and uniforms (the 1904 panel: a cavalry officer, a circus man, professors) watch closely with notebooks; one shrugs, closes his notebook. | built in three.js |
| 12.5–15.3 | Then a scientist, Oskar Pfungst, tested Hans. |  | A younger man in spectacles and a dark suit (Oskar Pfungst) steps into the courtyard with a notebook and a stopwatch, and faces the horse. | built in three.js |
| 15.3–21.0 | If nobody there knew the answer, Hans failed. So the answer came from a person. | NOBODY KNEW? HE FAILED. | Pfungst holds up a number card to Hans with its face turned away from everyone (even himself). The hoof taps on and on, past the right number; the crowd shifts. Then the camera turns from the horse to the people standing in front of him. | built in three.js |
| 21.0–25.3 | The questioner leaned in to watch the hoof, so Hans tapped. |  | Side-on view of the questioner in front of Hans. As he finishes asking, his head and upper body tip forward a few degrees, eyes on the hoof (a subtle dotted line from his eyes to the hoof). Hans's hoof lifts and starts tapping in time. | built in three.js |
| 25.3–29.6 | At the right number, the questioner's head lifted slightly. Hans stopped. |  | Close on the questioner's head in profile with a faint guide line at eye level. The taps count up (soft tick per tap); on the right number his head lifts a hair, the guide line nudges up. Cut to the hoof: it swings back and stops. | built in three.js |
| 29.6–32.8 | The questioners gave these cues without knowing it. |  | Wide: several different questioners in turn (the owner, a woman, a soldier) each lean in and lift their head the same tiny way, none of them aware; small motion traces glow on each head and fade. | built in three.js |
| 32.8–36.4 | When blinders hid the questioner from him, Hans failed. |  | Hans wears large leather blinders. The questioner stands to his side, out of view; Hans strains to turn his head. The hoof taps on with no stop, wrong. | built in three.js |
| 36.4–39.6 | Hans wasn't doing math. He was reading people. | NO MATH. JUST PEOPLE. | Close-up of Hans's eye; reflected in it, the questioner's face and the head lift. Pull back to Hans and the person together in the courtyard. | built in three.js |
| 39.6–45.3 | Hans is part of why experiments are now run blind. The tester doesn't know the answer. |  | Cut to a modern lab: a researcher at a desk with a sealed envelope (the answer) she can't see; a test subject across the table. The envelope stays closed. End on a still of Hans in the courtyard light. | built in three.js |

## Notes for the visuals stage

- **The thread:** the hoof and the questioner's head. Every mechanism beat is the same two-shot (questioner left,
  Hans right, side-on), so the lean (line 6) and the lift (line 7) read as small changes against a still frame. Make
  the motions visibly small but readable (a few degrees of lean, a short head lift) and add a faint guide line so a
  phone viewer catches them.
- **Cast:** Hans (dark Russian trotter, ungroomed mane), von Osten (old man, white beard, hat), Pfungst (younger,
  spectacles, dark suit, notebook), a 1904 crowd. No real people's likenesses: period types only.
- **Taps:** one soft hoof tick per tap; the count is the sound's job, not a counter card.
- **Cards:** only three (lines 1, 5, 10), six words or fewer, upper third; no source or year on screen.
- Captions use `caption` (same words as the voice). No digits are spoken.

## Alternative hooks (not chosen)

- H2 hidden-mechanism: "This horse got his sums right. The person asking was giving him the answers, without
  knowing it." (judge: 9/12, gives the payoff away early).
- H3 dated-number: "In Berlin, thirteen experts checked this horse for tricks. They found none." (judge: rejected,
  7/12: drops the commission's caveat).

## Claims (ids → research.json)

F06/F07 the 1904 commission (no deliberate tricks only) · F08 failed when nobody knew · F10 right when the questioner
knew · F11 blinders · F12/F25 the lean and the head jerk · F17/F18/F22 blind experiments (F17, F18 secondary,
worded as "part of why") · F19/F21 involuntary cues, APA definition. All Pfungst/Stumpf quotes were checked verbatim
against Project Gutenberg #33936.
