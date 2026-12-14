# Script v1: Why your ears pop on planes

@storytime_scroll · Instagram Reel 9:16 · explainer · structure `before-mechanism-after` · voice r3-m02 (curious
explainer) · music "Inspired" (Kevin MacLeod) · style `luminous-3d` (dark 3D world, glowing accent air particles; no hero
assets) · goal: reach · no avatar. 112 spoken words: ~41 s at the profile's 2.7 words/s (qa.py, with
sentence pauses: ~45.5 s; ~40 s at r3-m02's ~2.8), inside the brief's 20-45 s.

Idea: climbing, the cabin air presses less, so the air behind your eardrum swells and slips out down a tiny tube to
your nose (a pop); coming down, the cabin air pushes the eardrum in and air doesn't always get back up the tube by
itself, so landing can hurt; a swallow or yawn pulls the tube open. The pop is air moving through that tube.

Hook: H1 (`everyday-explained`, the slot's hook word for word) with V1 (`familiar-seen-differently`), provisional until
the fresh judge picks; see `hooks.json`. Ids, roles, claims, idea units: `pace.json`. Captions = the spoken words.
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
| 0.0-4.7 | Your ears pop on planes. A tiny tube is doing it. | THE TINY TUBE BEHIND THE POP | Frame 0 (V1): dark luminous-3d void; a stylised glowing ear cross-section in the lead band (y 560-1450): ear canal from the right, the eardrum a thin lit membrane, the small air pocket behind it, the tiny tube running down-left to a soft outline of the back of the nose. Accent air particles in the pocket already drifting toward the tube; the tube glows along its length on 'tiny tube'. Slow 1.05-1.10 push. | Code: three.js scene |
| 4.7-10.8 | Behind your eardrum is air. The tube links it to the back of your nose. |  | The pocket of particles brightens on 'air'; a light runs down the tube to the back of the nose on 'nose'. The tube's lower end is a closed slit (F06, shown). | Code: three.js scene |
| 10.8-14.5 | As the plane climbs, the cabin air presses less. | LESS AIR PRESSURE | Brand wipe to a small glowing plane climbing through dark cloud layers; the accent particles around it spread apart as it rises (less pressure). Card LESS AIR PRESSURE. | Code: three.js scene |
| 14.5-20.6 | So that air swells and slips out down the tube. You may feel a pop. |  | Brand wipe back to the ear: the pocket's particles spread, the eardrum bows out slightly, a stream of particles squeezes down the tube and out; a soft ring pulse at the tube on 'pop'. | Code: three.js scene |
| 20.6-25.4 | Coming down, the cabin air presses harder and pushes your eardrum in. |  | The plane, now descending; the outside particles crowd closer. Cut to the ear: crowded particles in the canal, the eardrum bows inward. | Code: three.js scene |
| 25.4-30.8 | But air doesn't always get back in by itself. So landing can hurt. |  | Particles at the tube's lower end bump against the closed slit and don't get through; a warm strain glow on the eardrum on 'hurt' (pack warning colour, no gore). | Code: three.js scene |
| 30.8-36.6 | A swallow or a yawn can pull the tube open. Air gets back in. |  | A simple stylised jaw/throat outline moves once (swallow); the tube flicks open for a beat, particles flow up into the pocket, the eardrum relaxes flat. | Code: three.js scene |
| 36.6-41.3 | Up or down, the pop is air moving through that tiny tube. | AIR THROUGH A TINY TUBE | Both flows in one shot: out down the tube (climb, cool tint), then in up the tube (descent, warm tint), each with a ring pulse. Card AIR THROUGH A TINY TUBE. | Code: three.js scene |
| 41.3-45.7 | On the way down, swallow or yawn often, and stay awake. | SWALLOW OR YAWN ON DESCENT | The descending plane with two small icons (swallow, yawn) pulsing beside it; hold ~1 s on the card. Card SWALLOW OR YAWN ON DESCENT. | Code: three.js scene |

## Draft post caption

Why do your ears pop on planes? A tiny tube, the Eustachian tube, links the air behind your eardrum to the back of
your nose.

Climbing, the cabin air presses less, so air slips out down the tube: pop. Coming down, air has to get back in, and
the tube doesn't always open by itself. That's why landing can hurt. A swallow or a yawn opens it, for about half a
second (not every swallow does).

Cabins can be kept no higher than 8,000 ft equivalent: there the air pressure is about 75 kPa, against 101 at sea
level, roughly a quarter less. The adult tube is about 3.6 cm long. You can also pinch your nose and blow GENTLY to
push air in. A cold or allergies can block the tube. If pain or muffled hearing lasts more than a few days, see a
doctor. General info, not medical advice.

Swallow or yawn on the way down, and stay awake for landing.

Music: "Inspired" by Kevin MacLeod (incompetech.com), CC BY 4.0
Voice: AI (Qwen3-TTS)

Caption facts: F01, F03, F05, F07, F14, F17, F18 (POST CAPTION) and the F07 caveat (not every swallow).

## Claims (research.json)

Re-read at source 2026-12-14: F01 (Cornell LII), F03, F05-F09 (Europe PMC full text), F04, F10, F13, F14, F16, F18
(patient.info; F18's sentence sits in the page's auto-generated summary), F15-F16 (AAO-HNS via UTHealth). Not
re-read: F17 (MSD, caption only). Not approved: F02 (cdc.gov blocked), F12 (diving context).

## Notes for the next steps

- qa.py warn left: `order.required` (no evidence or limit line). Evidence: no incidence data exists for 'landing
  hurts more' (excluded), so line 6 says only 'landing can hurt' (F13). Limit: the clinical caveats (a cold blocks
  the tube, see a doctor) go to the post caption, as the brief's rule says; the tip line stays general.
- Never show or say the eardrum 'snapping back' or 'popping': the pop is shown as air moving through the tube (ring
  pulse at the tube, not the eardrum).
