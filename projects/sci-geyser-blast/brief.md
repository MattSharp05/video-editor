# How a geyser blasts (sci-geyser-blast)

Status: brief (2026-12-16). Film 3 of 3 in the Blender science run; read `lab/blender-science-run/README.md` first.
Made unsupervised: every decision is logged here with its reason.

## Goal and format
- Reach. Reel 1080×1920, 30 fps, about 60 s, captions on. Voice Kokoro am_michael, directed line by line.
- Third-grade reading level. Not the same territory as `s4-sinkhole` (underground rock dissolving): this one is water,
  heat and pressure.

## The idea (one sentence)
Deep underground, the weight of the water above keeps the water below from boiling even when it is hotter than
boiling, until a little steam pushes some water out, the weight drops, and the whole pipe boils at once.

## Seed angle (the script step decides; check every fact first)
- Hook direction: the column already blasting into the sky, tourists tiny at its foot for scale (unbranded, no real
  people). The surprise: the water down there is hotter than boiling and still isn't boiling.
- Chain to verify in research: hot rock heats water in a narrow underground pipe → the water above presses down, so the
  water below can get hotter than boiling without boiling → bubbles near the top push a little water out → the
  pressure drops → the super-hot water turns to steam all at once and blasts out → the pipe refills and the wait
  starts again. An everyday comparison for the pressure idea (a shaken bottle is the cliché; find a better one, and
  check its steps match). "That's why" can end on a famous geyser's real timing, only from approved claims.

## Blender technique to push (log what it took)
- **Simulation**: the eruption column as a liquid sim (Mantaflow) or geometry-nodes particles, with a volumetric steam
  cloud; baked once, seeded; measure bake time and memory on the Mac before committing.
- **The cutaway pipe** opened in place: rock layers, the narrow pipe, water coloured by temperature, the first bubbles,
  the flash-boil travelling down the pipe.
- The same wide view at the end: the pool quiet again, slowly refilling.
