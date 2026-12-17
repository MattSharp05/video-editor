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
- **Quality:** does Blender's tower sag before the hit, and does Physika's break believably (slabs, rubble,
  chips, dust)? Watch the split at full speed and frame by frame around frames 18–30.
- **Fit:** how much work a shot of ours would take (their `v.fracture / v.debris / v.smoke / v.bake /
  v.preview` calls inside a scene script) against the shots we actually make.

## Results

(not run yet)
