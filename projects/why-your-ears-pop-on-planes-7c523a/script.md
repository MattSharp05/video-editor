# Script v2: Why your ears pop on planes

@storytime_scroll · Instagram Reel 9:16 · explainer · structure `before-mechanism-after` · voice r3-m02 (curious
explainer) · music "Inspired" (Kevin MacLeod) · style `luminous-3d` (dark 3D world, glowing accent air particles; no hero
assets) · goal: reach · no avatar. 109 spoken words: ~40 s at the profile's 2.7 words/s (qa.py, with
sentence pauses: ~44.7 s; ~39 s at r3-m02's ~2.8), inside the brief's 20-45 s.

Idea: climbing, the cabin air presses less, so the air behind your eardrum swells and slips out down a tiny tube to
your nose (a pop); coming down, the cabin air pushes the eardrum in and air doesn't always get back up the tube by
itself, so landing can hurt; a swallow or yawn pulls the tube open. The pop is air moving through that tube.

Hook: H1 (`everyday-explained`, the slot's hook word for word) with V1 (`familiar-seen-differently`), picked by the fresh judge
(H1 11/12; its 8 build conditions are in `hooks.json` `selected`); see `hooks.json`. Ids, roles, claims, idea units: `pace.json`. Captions = the spoken words.
"Eustachian" is never spoken (grade 3: "a tiny tube"); it is in the post caption and `lexicon.json`.

## Look sheet (starting values; the style step tunes them)

- Style: `luminous-3d` pack (dark world, emissive accents, bloom). Anatomy stylised: clean glowing shapes, no flesh,
  no gore. Camera only pushes 1.05->1.10 or pans slowly; scenes join with the brand wipe.
- Two places: the ear (a cross-section: canal, eardrum, air pocket, tube to the back of the nose) and the plane (a
  small glowing plane in dark cloud layers, climbing then descending). Not to scale: the tube is a device.
- Colour meanings (kept all film): accent particles = air; cool tint = air going out (climb); warm tint = air coming
  in (descent); pack warning colour = strain on the eardrum (line 6 only).
- States: the tube is a closed slit (default) or open (lines 4 and 7); the eardrum is flat, bowed out (4) or bowed in
  (5-6).
- Lead band y 520-1500; cards upper third, clear of the caption band; no source line on screen.

## Script

| Time | Spoken line | On-screen text | What the viewer sees | Capture |
|---|---|---|---|---|
| 0.0-4.7 | Your ears pop on planes. A tiny tube is doing it. | THE TINY TUBE BEHIND THE POP | Frame 0 (V1): dark luminous-3d void; a stylised glowing ear cross-section in the lead band (y 560-1450): ear canal from the right, the eardrum a thin lit membrane, the small air pocket behind it, the tiny tube (mostly closed) running down-left to a soft outline of the back of the nose. Accent air particles already drifting toward the tube mouth; 1.05-1.10 push under way. The tube glow starts on 'tiny tube' (~1.5 s). No particle passes through, no pulse, the eardrum doesn't flex (judge's conditions). | Code: three.js scene |
| 4.7-11.2 | There's a pocket of air behind your eardrum. The tube links it to the back of your nose. |  | The pocket of particles brightens on 'air'; a light runs down the tube to the back of the nose on 'nose'. The tube's lower end is a closed slit (F06, shown). | Code: three.js scene |
| 11.2-14.8 | As the plane climbs, the cabin air presses less. | LESS AIR PRESSURE | Brand wipe to a small glowing plane climbing through dark cloud layers; the accent particles around it spread apart as it rises (less pressure). Card LESS AIR PRESSURE. | Code: three.js scene |
| 14.8-19.6 | So the air behind your eardrum swells, and slips down the tube. |  | Brand wipe back to the ear: the pocket's particles spread, the eardrum bows out slightly, a stream of particles squeezes down the tube and out (cool tint). | Code: three.js scene |
| 19.6-24.0 | Coming down, the cabin air presses harder, pushing your eardrum in. |  | The plane, now descending; the outside particles crowd closer. Cut to the ear: crowded particles in the canal, the eardrum bows inward. | Code: three.js scene |
| 24.0-30.1 | But air doesn't always get back up the tube by itself. So landing can hurt. |  | Particles at the tube's lower end bump against the closed slit and don't get through; a warm strain glow on the eardrum on 'hurt' (pack warning colour, no gore). | Code: three.js scene |
| 30.1-34.9 | A swallow or yawn can pull the tube open, letting air in. |  | A simple stylised jaw/throat outline moves once (swallow); the tube flicks open for a beat, particles flow up into the pocket (warm tint), the eardrum relaxes flat. | Code: three.js scene |
| 34.9-37.4 | A cold can block the tube. |  | A soft grey haze fills the tube's lower end; particles stall against it. No warning sound on this beat. | Code: three.js scene |
| 37.4-41.0 | The pop is air moving through that tiny tube. | AIR THROUGH A TINY TUBE | Particles move through the tube with a ring pulse at the tube (never at the eardrum). Card AIR THROUGH A TINY TUBE. | Code: three.js scene |
| 41.0-44.3 | On the way down, swallow or yawn often. | SWALLOW OR YAWN ON DESCENT | The descending plane with two small icons (swallow, yawn) pulsing beside it; hold ~1 s on the card. Card SWALLOW OR YAWN ON DESCENT. | Code: three.js scene |

## Draft post caption

Why do your ears pop on planes? A tiny tube, the Eustachian tube, links the air behind your eardrum to the back of
your nose.

Climbing, the cabin air presses less, so air slips out down the tube: pop. Coming down, air has to get back in, and
the tube doesn't always open by itself. That's why landing can hurt. A swallow or a yawn opens it, for about half a
second (not every swallow does). Air pushed back in can pop too.

Cabins can be kept no higher than 8,000 ft equivalent: there the air pressure is about 75 kPa, against 101 at sea
level, roughly a quarter less. The adult tube is about 3.6 cm long. Stay awake for landing: you swallow less when
asleep. You can also pinch your nose and blow GENTLY to push air in. A cold or allergies can block the tube. If pain
or muffled hearing lasts more than a few days, see a doctor. General info, not medical advice.

Swallow or yawn on the way down.

Music: "Inspired" by Kevin MacLeod (incompetech.com), CC BY 4.0
Voice: AI (Qwen3-TTS)

Caption facts: F01, F03, F05, F07, F14, F16, F18 (POST CAPTION), allergies (F17) and the F07 caveat.

## Claims (research.json)

Re-read at source 2026-12-14: F01 (Cornell LII), F03, F05-F09 (Europe PMC full text), F04, F10, F13, F14, F16, F18
(patient.info; F18's sentence sits in the page's auto-generated summary), F15-F16 (AAO-HNS via UTHealth). F17 re-read at MSD 2026-12-14
(now SAY: the limit line). Not approved: F02 (cdc.gov blocked), F12 (diving context).

## Notes for the next steps

- Review round 1 (`review-script.r1.json`: 0 blocking, 2 major, 4 minor) applied in full: line 4 names 'the air
  behind your eardrum'; a limit line (10, 'A cold can block the tube.', F17 re-read and approved) before the payoff;
  'Up or down' dropped from the payoff (the down-pop is in the caption, F14); line 6 'behind it'; line 2 reworded;
  'stay awake' moved to the caption (F16).
- qa.py warn left: `order.required` (no evidence line): no incidence data exists for 'landing hurts more'
  (excluded), so line 6 says only 'landing can hurt' (F13).
- Never show or say the eardrum 'snapping back' or 'popping': the pop is a ring pulse at the tube.
