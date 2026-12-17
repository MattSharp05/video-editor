# Arch tests before the script (2026-12-17)

`arch_test.py`: a half-circle ring of loose wedge stones on two fixed piers. No bonds, pins or glue. Inner radius 2 m, 1 m deep,
20 substeps, 60 iterations, 300 frames at 30 fps. One seedless run per row. Every Physika bake took 0.5-0.7 s.

| Test | Result |
|---|---|
| Physika, 13 stones, 0.6 m thick, friction 0.7, left alone 10 s | Stands; largest movement 0.01 mm |
| Blender's solver, same scene and settings | Falls by itself (71 mm by frame 30, 3.4 m by frame 300); settings not tuned |
| Pull any of stones 0-5 (either foot up to beside the top; one side tested) | Falls every time |
| **Pull the top stone (6)** | **Holds: the halves drop up to 0.39 m, lean together and lock** |
| Top stone, friction 0.9, or pulled in 10 or 60 frames | Holds |
| Top stone, ring 0.4 m thick | Falls |
| Top stone, 11 stones at 0.6 m or 9 at 0.7 m (a wider gap) | Falls |
| Top stone, 15, 17 or 21 stones at 0.5 m (a narrower gap) | Holds |
| Friction 0.5, nothing pulled | Slides apart by itself |
| Ring 0.15 or 0.20 m thick, nothing pulled | Falls by itself |
| Ring 0.25 m thick, nothing pulled | Stands |

- The thin-ring limit falls between 0.095 and 0.118 of the mean radius. The textbook limit for a half circle is about 0.107 (to be sourced).
- **For the script:** "pull the top stone and it falls" is not always true, and the top stone is not the special one. The piers here
  can't move, which helps a re-lock. Say only what research supports, and film a setup that shows it honestly.

## Chips and breaking stones (one side stone pulled, frame 120)

Bonds exist only inside a stone; nothing joins one stone to another.

| Method | Stands before the pull | Breaks | Chips | Bake |
|---|---|---|---|---|
| `impact_test.py`: `mode="impact"`, stone, strength 1 and 4 | yes | 0 | 0 | 1.0 s |
| `precut_test.py`: 8 pieces a stone, strength 1 | yes, 0.0 mm | 143 (stones crumble) | 1,762 | 5.8 s |
| **8 pieces a stone, strength 5** | yes, 0.0 mm | 17 (a few stones split) | 244 | 5.1 s |
| 8 pieces a stone, strength 20 | yes, 0.0 mm | 0 | 46 | 4.4 s |

Strength 5 is the one to use: stones land whole, and a few split and chip. It took two methods and five bakes to find.
