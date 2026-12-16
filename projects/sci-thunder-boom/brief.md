# Why lightning makes thunder (sci-thunder-boom)

Status: in production (2026-12-16). Run 2 of the Blender science films; read `lab/blender-science-run/run2.md` first.
Made unsupervised: every decision is logged here with its reason.

## Goal and format
- Reach. 1080x1920, 30 fps, about 60 s, captions on. Voice Kokoro am_michael, directed line by line.
- A 12-year-old must be able to follow it (Matthew, 2026-12-16; replaces the third-grade aim).

## The idea (one sentence)
A bolt heats a thin line of air so fast that the air bursts outward, and that push travels on as the sound we call thunder.

## Showpiece shots (named before the build; judged at full size)
1. **s01, the strike in the rain:** an inches-wide bolt beside a fence post, wet grass blade by blade, raindrops hanging, its light in a puddle.
2. **s11-s12, the burst:** thousands of beads of air thrown into a gold wall, from above and then at bead height.
3. **s14, the shock wave:** the gold front crossing a rain-filled valley, pushing drops and trees aside.
4. **s18, the miles-long bolt:** a crooked bolt over a lit valley, lighting real volume cloud from inside.

## Flash safety (set before the build)
The bolt is already lit at frame 0 of a shot or eases up once. No flicker, restrikes or white frames. Beads warm in one smooth sweep.
Measured on the render with `visual_check.py` (at most 3 flashes in any second, WCAG 2.3.1); my own target is at most 1.
