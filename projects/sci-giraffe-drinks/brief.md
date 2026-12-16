# How a giraffe drinks (sci-giraffe-drinks)

Goal: test our own blocks in the 3D science shorts style against the kit's turtle example. Not for posting.
Platform: 9:16 short, about 30 s. Status: v1 rendered 2026-12-16 (31 s). Matthew called the kit's turtle
"probably the best looking video we've made"; this film tests our own blocks against it.

## Make it again

```sh
lab/kits/3d-science-shorts-kit/ours/install.sh /tmp/gkit
python3 projects/sci-giraffe-drinks/film/make_story.py EP/story.json   # EP: a fresh folder; copy film/sources.md in
cd /tmp/gkit && python scripts/setup.py --install                         # in a venv; Kokoro + tiny.en
python scripts/voice.py EP && python scripts/render.py EP stills --software && python scripts/check.py EP --stills
python scripts/render.py EP frames --software && python scripts/check.py EP
```

Encode: the kit's `encode.py` refuses this narration (it can't reach -14 LUFS under its peak limit), so v1 was
encoded with FFmpeg: `acompressor=threshold=-24dB:ratio=3:attack=5:release=120:makeup=4` then two-pass
`loudnorm=I=-14:TP=-1.5:LRA=7`. Measured -14.6 LUFS, -1.2 dBTP.

## Guidance read

Kit: SKILL.md, reference/procedural.md, look.md, story_format.md, moves.md; renderer/blocks/clinic.js (turtle),
registry.js, camera.js, stage.js.

## Facts

Two sources per claim in `film/sources.md`. Simplified: "about twice our blood pressure" (~200 vs ~120 mmHg), and
the valves are one of several mechanisms; measured pressures while drinking are more complex. Heart and vein
views are schematic.

## Open corrections

- Opening holds almost still for 3 s; start with the head already swinging down.
- Heart section looks plasticky: rounder shape, muscle texture, brighter cut face.
- Closed-valve shot near 25 s is static (kit check); add a slow push.
