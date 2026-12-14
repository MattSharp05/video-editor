# Boston's wave of molasses — script

Account @storytime_scroll · Instagram Reels 9:16 · story explainer · structure `unexpected-fact-cause-implication`
· hook H1 (dated-number, the slot's, verbatim) × V1 (subject-alive), picked by a fresh judge · voice r3-m02 (~2.8 words/s)
· music "Stay the Course" (Kevin MacLeod) · style realistic-3d (three.js). 101 spoken words: ~36 s of speech at 2.8
words/s; qa.py estimate with pauses ~42 s. Lines, claims and captions: `pace.json`; names: `lexicon.json`.

**Idea (one sentence):** In 1919 a molasses tank in Boston, built with walls too thin, burst and sent a deadly wave
through the streets, and as night fell the cold thickened the molasses into a trap, so rescue took hours. Goal: reach.
Tone: respectful (21 people died): no jokes, no puns, no faces of the dead, no gore.

| Time | Spoken line | On-screen text | What the viewer sees | Capture |
|---|---|---|---|---|
| 0.0–4.1 | In nineteen nineteen, a wave of molasses swept through Boston. | MOLASSES FLOOD, BOSTON 1919 | Frame 0 (V1, subject-alive): street level on Commercial Street, North End, a mild January noon in 1919. A dark-brown, glossy wave already surging toward camera under the steel girders of the elevated railway; a horse-drawn wagon in its path; cobbles, brick warehouses, a painted wall sign "COMMERCIAL ST · BOSTON". Only the wave moves. Slow push in; the card lands by 0.9 s. | built in three.js |
| 4.1–9.6 | The molasses sat in a giant tank. Engineers later found its walls too thin. |  | Cut to before: the giant round metal tank (about 50 ft tall, dark brown) on the waterfront beside Commercial Street, the elevated railway passing it. Camera rises along the riveted wall; on 'walls too thin' a close-up of a thin plate edge and a rivet seam weeping a brown streak. | built in three.js |
| 9.6–13.3 | On a mild January day, the tank burst open. |  | Medium on the tank in mild noon light (people outdoors in light coats, laundry on a porch, a shop calendar reading JANUARY). A vertical seam splits; plates peel outward; molasses bursts out and rises into a wave. | built in three.js |
| 13.3–17.0 | The wave crushed buildings and caught people and horses. |  | The wave, about two storeys high, rolls over the street: a wooden building folds, the elevated railway's girders bend, a wagon and its horses are swept sideways, figures (small, mid-distance, no faces, no gore) knocked off their feet. | built in three.js |
| 17.0–18.4 | Twenty-one people died. | 21 LIVES LOST | The wave has passed: a wide, quiet street under knee-to-waist-deep molasses, wreckage still. Hold. Respectful beat, no sound effect. | built in three.js |
| 18.4–22.1 | Rescuers rushed in. Why was the rescue so hard? |  | Rescuers in 1919 coats, firemen and sailors, wade in from the edge of the frame toward the wrecked firehouse, knocked off its foundation, its upper floor collapsed. | built in three.js |
| 22.1–26.9 | After dark, the air dropped below freezing. The molasses grew much thicker. |  | Time-lapse light: the sky dims to dusk, then night; breath shows in the cold air; the molasses surface stops rippling and dulls, a frost sheen at its edge. | built in three.js |
| 26.9–31.3 | Harvard lab tests found chilled molasses can get three times thicker. | 3× THICKER | Two lab beakers of molasses side by side, one warm, one chilled with frost on the glass; a spoon tilts in each: the warm one runs, the chilled one hangs in a thick rope. The card sits above. | built in three.js |
| 31.3–35.7 | The thick molasses held people fast, so some rescues took hours. |  | A rescuer in the dark street pulls at a person held to the waist in thick molasses beside the firehouse wreck (from behind, no face); lantern light; a clock on a wall reads later and later. | built in three.js |
| 35.7–40.9 | A weak tank let the molasses out. The cold made it a trap. | A WEAK TANK. A COLD TRAP. | Pull back to the whole street at night: the split tank, the flooded blocks, the lanterns of the rescue. Hold on the broken tank. | built in three.js |

## Notes for the visuals stage

- **The thread:** the brown molasses: glossy and fast in daylight (lines 1–4), dull and stiff at night (lines 7–10).
  The cold is the change the viewer must see: light, breath, the surface going still.
- **Places:** Commercial Street by the wharf in the North End, the elevated railway's steel girders, brick warehouses,
  the round tank (about 50 ft), the Engine 31 firehouse. Period types only; no real people's likenesses.
- **Respect:** people appear small or from behind; no visible injuries; line 5 holds on the empty, flooded street.
- **Cards:** four (lines 1, 5, 8, 10), six words or fewer, upper third; no source or year on screen. "21 LIVES LOST"
  is said as "Twenty-one people died."
- Captions use `caption` (same words as the voice, digits for numbers). No digits are spoken.

## Alternative hooks (not chosen)

- H2 counter-intuitive: "Slow as molasses? In Boston, a wave of it was reported at thirty-five miles an hour."
  (judge 10/12: the payoff doesn't explain the speed; a pun opening is light for a tragedy).
- H3 gap-question: "How could a wave of molasses kill twenty-one people in Boston?" (judge: rejected for tone,
  turns deaths into a riddle).

## Draft caption material (POST CAPTION facts and caveats, from plan.json)

- 2.3 million gallons; reported at about 35 mph; 1919 reports gave the wave as 15 to 50 feet, the 2016 study about 25.
- The tank (built by Purity Distilling in 1915, owned by U.S. Industrial Alcohol) leaked from the start and was painted
  brown to hide it; it was never tested before filling and no engineer was consulted.
- The owners blamed an anarchist bomb; in 1925 the court-appointed auditor, Hugh Ogden, found structural failure and
  negligence, not sabotage. Laws to certify engineers followed.
- Among the dead were two ten-year-olds and firefighter George Layhe of Engine 31; about 150 people were hurt.
- The 2016 work (Nicole Sharp, Jordan Kennedy, Shmuel Rubinstein, Harvard; a talk at the APS fluid dynamics meeting):
  cooling modern molasses from 10 to 0 °C tripled its viscosity; the night's cooling is their reconstruction.
- The day was mild; the cold did not burst the tank, it thickened the spill afterwards.

## Claims (ids → research.json)

F01 date and place · F47 the wave swept through the North End · F05/F17 the giant tank, walls far too thin (engineers)
· F26 mild day · F24 structural failure · F28/F30/F13 buildings, horse teams, horses · F12 21 dead · F35/F37 rescue
complicated, hours · F36/F34 below freezing that night, cooled and thickened · F31/F32 Harvard team, 3× from 10 to 0 °C
· F49 people trapped. Quotes checked verbatim against the fetched pages (boston.gov, Mass Moments, AP via Insurance
Journal, the AIP release via ScienceDaily, Live Science via a Fox News reprint, Popular Science, History.com, Boston.com).
