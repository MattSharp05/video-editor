# Physika trial (2026-12-17)

Question (Matthew): is [Physika](https://github.com/voyager-so/physika) (voyager-so, v0.2.1, a Jolt-based
rigid-body and destruction solver for Blender, built for coding agents) worth adding to the pipeline? It claims
2.4×–22× faster bakes than Blender's rigid body solver and steadier stacks (nothing sags before it is hit).
It covers rigid bodies, fracture, chips and dust only: no cloth, liquids or fire, and nothing for lighting or
render time.

## The test

Their `tower-split` example, unmodified: a 7-storey building of 20,175 bonded pieces hit by five iron balls,
baked once with Blender's solver and once with Physika, each rendered (Cycles CPU, 1920×1080, 24 fps, Poly
Haven CC0 assets downloaded and checksummed by their `film.py`), then joined side by side (Blender left).
Their published numbers, from a 14-core AMD EPYC: bake 9 min 7 s vs 1 min 52 s; 7,174 vs 0 pieces dropped
over a metre before the first hit (frame 20).

Run on the Mac mini, from the repo root:

```sh
TINY=1 bash lab/physika-test/run.sh   # 4-frame check that install and both bakes work (minutes)
bash lab/physika-test/run.sh          # full bakes, renders and split video (could take hours: CPU Cycles)
```

Needs Blender 4.5+ (their camera scripts were made on 5.2.1), `uv` and `ffmpeg`. `BLENDER=` overrides the
path (default: the app binary, `/Applications/Blender.app/Contents/MacOS/Blender`). The script pins Physika
to commit `3839fdf`, installs the add-on into the default Blender profile (`physika install-blender`), and
writes everything to `lab/physika-test/out/` (git-ignored): `machine.json`, `timing.jsonl` (one line per
step: install, doctor, bake-blender, bake-physika, film-blender, film-physika, split), each step's log,
`renders/tower-split/<engine>/result.json` (bake seconds, engine seconds, pieces dropped) and the split MP4.

## What to judge

- **Time:** bake seconds for each engine on this Mac (`result.json` → `seconds`, `engine_seconds`), and
  render time, which Physika does not change.
- **Quality:** does Blender's tower sag before the hit, and does Physika's break believably (slabs, rubble)?
  This example has no chips or dust; `wall-test.py` covers those. Watch the split at full speed and frame by frame around frames 18–30.
- **Fit:** how much work a shot of ours would take (their `v.fracture / v.debris / v.smoke / v.bake /
  v.preview` calls inside a scene script) against the shots we actually make.

## Results

Run on 2026-12-17, 22:15 to 22:56. **Verdict: adopt for certain shots only** (below).

**Machine:** Apple M5 Pro, 15 cores, 64 GB, macOS 27.2.1, Blender 5.3.1 (their camera scripts were made on 5.2.1; they
ran without changes). No other render was running. An idle Blender window stayed open, and a few seconds of small checks overlapped the start of the run.

### Time

| Step (full run) | Blender | Physika |
|---|---|---|
| Bake alone (`seconds`) | 208.5 s | **41.4 s** (5.0x faster) |
| Physics engine alone (`engine_seconds`) | not reported | 35.0 s |
| Whole bake step, with building and saving the scene | 264.2 s | 94.0 s |
| Film: 144 frames, 1920x1080, Cycles on the CPU | 697.6 s | 675.9 s |

Other steps: install 1.8 s (20.3 s the first time, with downloads), doctor 0.9 s, split 3.1 s. Baking and filming the shot took
16 min with Blender and 13 min with Physika: a render costs far more than a bake, and Physika doesn't change it.

### Against their published numbers

| | Published (AMD EPYC, 14 cores) | This Mac |
|---|---|---|
| Blender bake | 546.7 s filmed, 449.9 s benchmark | 208.5 s |
| Physika bake | 111.7 s filmed, 106.1 s benchmark | 41.4 s |
| Speedup | 4.9x filmed, 4.2x benchmark | 5.0x |
| Dropped over 1 m by frame 20, before the hit: Blender | 7,174 of 20,175 | 7,191 of 20,175 |
| The same: Physika | 0 | 0 |
| Bonds broken in Physika | 17,716 | 17,691 |

The claim holds for this scene. It is one run of one scene, so it doesn't test the rest of their 2.4x-22x range. The scene is also
theirs, with bond strengths chosen so it stands in Physika. Both solvers got the same settings; nobody tuned Blender's to do better.

### What the frames show

Judged from stills and from measuring the baked motion (`motion-check.py`). **Nobody has watched it play yet.** Stills are in `stills/`.

| Frame | Blender (left) | Physika (right) |
|---|---|---|
| 15 | Roofline and floors already droop, untouched | Straight |
| 20 | Floor slabs hang down like cloth | Straight |
| 24 | Columns bend like rubber as the balls arrive | Only the column that was hit breaks |
| 30 | The whole building ripples | Base columns knocked out, first cracks above |
| 48 | Sinks in one piece, curved like a sail | Splits into slabs, column sections and blocks |
| 144 | A huge crumpled shell, still moving | A low rubble pile with one slab on top |

- **Before the hit:** by frame 20 half of Blender's pieces had moved over 0.8 m. In Physika the largest movement was 0.0 mm.
- **Settling:** in the last half second 99.9% of Blender's pieces were still moving over 2 mm a frame, against 8.5% in Physika.
- **Jitter:** 3 of Physika's 20,175 pieces kept reversing direction at the end (10 in Blender).
- **Passing through:** no Physika piece was more than 1 mm into the floor. Pieces passing through each other weren't measured; none showed in the stills.
- **Flaws in Physika's film:** the rubble is blocky, all of a similar size, and clean, because the scene has no chips or dust. There are a
  few odd bright white spots in the final pile (cause not checked).

### Chips and dust: an extra wall test

The tower has neither, so `wall-test.py` breaks a 5 m concrete wall (350 pieces) with an iron ball, Physika only: bake 4.0 s with chips and
dust, 1,567 bonds broken, 125 MB of cache, 532 s to render 72 frames at 960x540 on the CPU. Frames 12, 14, 17, 22, 36 and 72 are in `stills/wall-chips-dust.jpg`.

- **Good:** rough, uneven broken stones; small chips left on the ground; soft dust that hangs over the rubble and drifts after it.
- **Not good:** with default settings the whole wall shatters within four frames, where a real ball would punch a hole. Chips jump off the whole
  face, not only near the hit, and in flight look like dark ticks. The dust is browner and darker than the concrete and needs its own material.
- One try, nothing tuned. `mode="impact"` and a higher `strength` are the settings to try first.

### Verdict: adopt, only for shots where things stack, fall or break

- **Use it for:** collapses, walls and towers, dominoes, loose stacks that must stand still until touched, and an object breaking into solid pieces.
- **Don't use it for:** most of what we make. Of the six Blender science films (popcorn, lake, geyser, gecko, keyboard, thunder), only the popcorn
  hull planned a physics break, and a simpler version did that job. Steam, water, cloth, hair and light are outside what it does.
- **Why not skip it:** the gain is less about minutes than about the shot working. At the same settings Blender's tower was unusable before the
  ball arrived, and a 41 s bake makes several tries cheap.
- **The risk:** version 0.2.1, very new, and bond strengths are set by eye. A believable break needs tuning; it didn't come from the defaults.

**To use it in one of our films:** a scene script adds `v.fracture`, `v.debris` and `v.smoke` on the object and then `v.bake()` (`wall-test.py` is
about 100 lines, most of it set and camera). Allow a few tries at strength and piece count, checked on quarter-size drafts. Save the .blend
after the bake and keep the chips and dust folders beside it, then render with our usual GPU settings. Cue a collapse by moving the shot's start, not by baking again.

### What was installed, and how to remove it

- The add-on is in `~/Library/Application Support/Blender/5.3/extensions/user_default/physika`, with its Python part in `extensions/.local`.
  It is enabled in that profile's `config/userpref.blend`. Comparing simple preference values and the add-on list before and after, the only difference was this entry.
- The old preferences file is kept at `out/userpref-before-physika.blend`.
- To remove it: Blender, Preferences, Get Extensions, Physika, Uninstall; or `/Applications/Blender.app/Contents/MacOS/Blender --command extension remove physika`.
- uv's downloads for this trial are inside `out/`.

### Changes to the kit

- `run.sh`: macOS's bash 3.2 stops on an empty `"${TINYFLAG[@]}"` under `set -u`, so the full run would have failed at the first bake.
- `run.sh`: `film.py` needs Python 3.11+ and `split.py` needs Pillow; macOS's `python3` is 3.9 without it. Both now run through `uv` with Python 3.13.
- `run.sh`: a rerun keeps finished full bakes and films and moves older output to `out/old/` instead of deleting it. Timing lines say whether the run was tiny.
- New: `wall-test.py` and `motion-check.py`.
