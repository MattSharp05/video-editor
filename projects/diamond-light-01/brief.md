# Diamond light 01: brief

Test film for the lighting upgrade (Matthew, 2026-11-28): brighter, more engaging colour, and film lighting techniques,
using his photos of a museum exhibit as guides (a Cornell-box style room, physical vs computed, with buttons for
direct light, bounced light, caustics, reflection, refraction and shadows; and a car shown with simple vs full lighting).
The photos guide the techniques only; nothing from the exhibit's film characters is used.

- Topic: why diamonds sparkle. Explainer, ~45-60 s, 1080x1920, 30 fps, Reels. Goal: reach.
- Voice: American male `design-m2`, cloned from `projects/grand-canyon-01/vo/ref_design-m2_hook.wav` (house default).
- Music: "Floating Cities" (Kevin MacLeod, CC BY 4.0, credit in caption), ducked under the voice.
- Route: three.js in Remotion, made in code. Diamond cut modelled procedurally (`film/src/gem.ts`, Tolkowsky proportions).
- Status: concept + lighting test only. Concept not yet approved; no VO, no animation.

## Concept (draft, for approval)
Hook in his preferred format, ~3rd-grade reading level.
| # | Line | Picture |
|---|---|---|
| 1 | Most people think diamonds sparkle because they're shiny. | A lit room like the exhibit; a diamond and its glass twin on stands. |
| 2 | But glass is shiny too, and it barely sparkles. | Same light hits both; the glass twin just glows; the diamond throws colour on the walls. |
| 3 | A diamond bends light very hard. | Camera pushes into the diamond; a beam enters the top and bends steeply. |
| 4 | So light gets trapped inside and bounces around. | The beam ricochets off the inside facets (total internal reflection), the stone lights up from within. |
| 5 | When it finally escapes, it splits into colours. | The beam exits the top as a fan of rainbow rays; rainbow spots land on the walls (fire). |
| 6 | That's why cutters shape it this exact way. | Pull back: angles that are too shallow leak light out the bottom (stone goes dark); the ideal cut sends it back up. |
| 7 | The sparkle isn't the surface. It's light that couldn't get out. | Back to the room, now speckled with the diamond's colours. |

## Lighting test (2026-11-28)
Stills: `stills/before_after.jpg` (hook and close-up, before vs after), `stills/ladder.jpg` (one technique added per
frame, like the exhibit's buttons). Code: `film/src/Lab.tsx` (each technique is a switch), `film/variants.mjs`,
`film/variants.json`. Re-render: `cd film && node variants.mjs variants.json ../stills/lab 1`.

What changed from our current look ("before" = dark stage, one warm spot, ACES, dull materials):
1. Bright palette: a lit room with saturated side walls (orange #ff5a1f, green #14c47a), warm-white back wall and floor,
   dark navy stands so the white stone is the brightest thing in frame. Khronos PBR Neutral tone mapping in place of
   ACES (ACES greys out saturated colour and shifts hues).
2. Soft key: a large soft box front-left, ~45 degrees up (the standard film key), not a hard spot.
3. Soft shadows (VSM, blurred) plus contact shadows where objects meet the floor.
4. Bounced light: each coloured wall lights the room in its own colour (area lights) plus a room environment, so the
   stands pick up orange on one side and green on the other, as in the exhibit's physical box.
5. Reflection: glossy floor and stands reflect the room; the diamond reflects a jeweller's studio (dark, many small
   lights, spectrum slivers), which gives its dark/bright facet mosaic. Star glints where a facet mirrors a light.
6. Refraction: the glass twin uses real transmission (IOR 1.5). The diamond is faked: three.js transmission can't
   bounce light inside a stone, so it rendered milky; a mirror of the studio with scattered facet angles reads as a
   diamond. A ray-bounce shader would be the real fix (later upgrade).
7. Caustics and fire: rainbow spots thrown by the diamond onto the wall and floor; a focused spot from the glass.
8. Rim and background light: a back light outlines the stands and stone; a soft pool on the back wall behind them.

Measured (colour, 108x192 samples): mean brightness 0.07 -> 0.65 (hook), 0.23 -> 0.62 (close-up). Mean saturation did
NOT rise (0.42 -> 0.37): the old frames are saturated but nearly black (amber on black); the new frames are bright but
much of the area is warm-white wall. More saturated area needs a coloured back wall or more of the side walls in frame.
Single-still times at 1080x1920, dpr 1.5, CPU (includes scene build; not a per-frame cost): before 3.4 s, + bright
palette 4.1, + shadows 6.7, + bounce 12.3, + reflection 15.0, + refraction 24.7, + caustics 24.0, full 25.8 s.
Room-environment maps (PMREM) and transmission are the costly ones. Per-frame cost still to measure on a 30-frame run.

Open issues: caption legibility on a bright wall (white text with shadow; judge at phone size); rim light effect is
subtle; the fire spots on the wall can read as floating particles; navy stands pick up purple/teal from the walls.

## Guidance read
- 2026-11-28, concept + lighting test: animated-video SKILL.md, direct.md, motion-principles.md, styles/README.md,
  luminous-3d, realistic-3d, look-pass.md, three.md. Profiles: animated-video, video-edit, video-script.
- Skipped: the fresh brainstorm/picker agents (pictures above are a draft for the lighting test; run them after the
  concept is approved), sourcing.md (the diamond is simple geometry, modelled in code), review.md (no full render yet).
