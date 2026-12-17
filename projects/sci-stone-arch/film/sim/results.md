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

## The film's bakes (2026-12-17): why the set-up changed twice

Line 7 says heavy end blocks stop the ends sliding apart. In the tests above the blocks were fixed and grippy, so that wasn't being shown.

| Set-up | What happened | Kept? |
|---|---|---|
| `bake_on_piers.py`: feet on fixed end blocks | Stands; side falls, top holds, thin falls | No: blocks can't slide, so line 7 is only said, not shown |
| Blocks beside the feet, arch on slippery ground (block 0.4-1.5 m high) | Stands; the side pull jams shut on the ground | No |
| `bake_gully.py`: the same over a 1.5 m gully | Side pull falls for stones 8 and 11, jams shut for 7, 9, 10 and 12; the thin arch stays up | No: one falling side stone would have been a cherry-pick |
| **`bake.py`: feet on end blocks that are free to slide (ground friction 0.3)** | see below | **Yes** |

Final set-up, one bake each, 60 fps, 12 substeps, 60 iterations, 8 pieces a stone, strength 5, stone friction 0.7:

| Case | Bake (s) | Pieces | Breaks | Chips | Result |
|---|---|---|---|---|---|
| Nothing pulled, stone blocks (9,200 kg each) | 2.3 | 106 | 0 | 0 | Stands 7 s; nothing moves 0.1 mm |
| Same, blocks 40 times lighter | 2.1 | 106 | 4 | 336 | Blocks slide 1.1 m apart, the arch falls. (At ground friction 0.4 even these held.) |
| Pull stone 7, 8, 9, 10 or 11 (between top and foot) | 1.9-2.4 | 99 | 3-13 | 82-323 | Falls, all five |
| Pull stone 12 (the foot) | 2.7 | 99 | 6 | 108 | Drops up to 0.6 m and jams; does not fall |
| Pull the top stone | 2.6 | 99 | 5 | 98 | Halves drop 0.4 m, meet 0.6 s later and hold; one corner breaks off |
| Ring 0.4 m instead of 0.6 m, pull the top stone | 2.1 | 99 | 8 | 302 | Falls |
| Ring 0.3 m instead of 0.6 m, pull the top stone (used in the film) | 2.4 | 98 | 8 | 326 | Falls |

The film uses 0.3 m because a silent viewer couldn't see that 0.4 m was thinner. It too stands by itself before the pull (0.004 mm).

The film pulls stone 9 for the side. A repeat bake of the first set-up matched frame for frame (compared array by array; not in the log).
In s26 the thick and thin arch run on separate clocks, so their relative timing means nothing.
