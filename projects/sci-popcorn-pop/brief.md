# Why popcorn pops (sci-popcorn-pop)

Status: brief (2026-12-16). Film 1 of 3 in the Blender science run; read `lab/blender-science-run/README.md` first
(voice, style, budget, checks, delivery). Made unsupervised: every decision is logged here with its reason.

## Goal and format
- Reach. Reel 1080×1920, 30 fps, about 60 s, captions on. Voice Kokoro am_michael, directed line by line.
- Third-grade reading level.

## The idea (one sentence)
Every popcorn kernel is a tiny pressure cooker: the water inside turns to steam, the hard shell holds it until it
can't, and then the soft inside puffs out into foam that sets as it cools.

## Seed angle (the script step decides; check every fact first)
- Hook direction: start mid-pop in extreme slow motion, a kernel tearing open. The surprise: there is water inside a
  "dry" seed, and the shell is what makes the pop possible (kernels with a cracked shell don't pop).
- Chain to verify in research: a drop of water in the starchy middle → heat turns it to steam → the tough, waterproof
  hull traps the steam, pressure climbs → at about the bursting temperature the hull fails → the pressure drops at
  once, the soft starch puffs into foam → it cools and sets crunchy. "But": an old kernel that dried out stays an
  "old maid". "That's why" ends on the verified fact, back on the same view of the pan.
- Numbers only from approved claims (moisture share, bursting temperature and pressure, how much bigger the puff is).

## Blender technique to push (log what it took)
- **Cutaway kernel** opened in place: hull, starchy middle, a glowing water drop; Cycles subsurface on the starch.
- **Steam pressure inside**: a volume or particle cloud that fills and presses on the hull (hull bulges slightly).
- **The burst**: rigid-body fracture of the hull (Cell Fracture or geometry nodes), and the starch foam growing out of
  it (geometry-nodes growth / displacement), in slow motion with motion blur.
- The pan wide shot at the end with dozens of pops (instancing, baked once).
