# Making the lake and geyser films in parallel sessions (2026-12-16)

Read `README.md` first; this page replaces only its "one after another" rule. One session per film, on the same Mac mini.

- **Own folder, own branch.** Never switch branches or edit files in `~/Matt-Studio/video-editor` (the popcorn session is
  using it). Make a worktree beside it and work only there, e.g.
  `git -C ~/Matt-Studio/video-editor worktree add ~/Matt-Studio/video-editor-lake -b claude/sci-lake-freeze origin/claude/brave-fermat-iqadwk`
- **Python, models, font, music:** already in `~/Matt-Studio/video-editor/.venv` (git-ignored). Link it into the worktree:
  `ln -s ~/Matt-Studio/video-editor/.venv .venv`. Don't change what's in it without need.
- **One GPU.** Stills and tests can run any time. Wrap every full render and full-length draft in the lock, so they queue:
  `lockf -k ~/Matt-Studio/video-editor/.venv/gpu.lock <Blender command>` and run it in the background.
- **Shared tools** (`bsci.py`, `voice.py`, `cut.py`, `board.sh`, `sheet.py`, `assemble.py`, `mixlib.py`, `docs.py`): reuse them.
  If one needs a change, keep it small and backward compatible, and list it in the film's brief so the branches merge cleanly.
- `results.md` is written by the popcorn session once all three films are delivered. Don't write it.

## What film 1 taught (popcorn: `projects/sci-popcorn-pop/film/`)
- File order: research.json, plan, hooks, pace.json → `voice.py` → `film/cuts.json` + `cut.py` → `film/scenes.py` → `board.sh`
  → draft at `--scale 25 --samples 8` → motion check and mute test → full render → `film/sound/mix.py` → `assemble.py` → `qa.py`, `docs.py --brief`.
- Animate as functions of seconds sampled with `B.track`, cued by `S.cue("word")`, so nothing needs re-baking.
- Cycles at 32 samples with the denoiser is enough. `fast_sss=True` cut the film from 4.9 to 1.7 estimated hours.
- Volumes are slow (5–10 s a frame at one-third size) and went grey: `steam_puffs` in popcorn's `scenes.py` is the cheap white steam.
- Snap objects onto floors from their real lowest point (`rest_z`), or they look like they float.
- Turn off `visible_glossy` on coloured helper lights; their mirror images look like patches.
- Geometry-nodes inputs in Blender 5.3: `md.properties.inputs.<identifier>.value`.
- `mute_sheets.py`: use `--band 1916:4` for a captionless cut; `0:0` blacks out the whole frame.
