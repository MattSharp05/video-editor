# Why a lake freezes from the top (sci-lake-freeze)

Status: brief (2026-12-16). Film 2 of 3 in the Blender science run; read `lab/blender-science-run/README.md` first.
Made unsupervised: every decision is logged here with its reason.

## Goal and format
- Reach. Reel 1080×1920, 30 fps, about 60 s, captions on. Voice Kokoro am_michael, directed line by line.
- Third-grade reading level.

## The idea (one sentence)
Water is strange: it gets heaviest just before it freezes, so the coldest water stays on top and turns to ice, and
that floating lid keeps the water underneath liquid all winter, so the fish live.

## Seed angle (the script step decides; check every fact first)
- Hook direction: a fish swimming calmly under thick ice in midwinter. The surprise: almost everything shrinks and
  sinks when it freezes; if water did that, lakes would freeze from the bottom up.
- Chain to verify in research: water cools at the top and sinks → until about four degrees Celsius, where water is
  heaviest → colder water now stays on top → it freezes into ice, which is lighter and floats → the ice lid slows the
  cold getting in → the bottom stays near four degrees, liquid, and the fish live. A "what if" comparison (the same
  lake frozen bottom-up) is a strong second picture; keep it clearly labelled as "if".
- Every number from approved claims (the four degrees, how much lighter ice is).

## Blender technique to push (log what it took)
- **Light transport in Cycles**: ice and water with real refraction, caustics dancing on the lake bed, underwater
  volumetric light shafts through the ice; EEVEE elsewhere.
- **Ice growth**: geometry-nodes crystals spreading across the surface.
- **A cutaway of the lake** opened in place (side section: ice lid, water layers coloured by temperature, the fish
  at the bottom), and the same view returning at the end in a "frozen solid" what-if beside it.
