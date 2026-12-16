# Blender science run: results (2026-12-16)

Three 60 s 3D science shorts, pictures rendered in Blender 5.3.1 on the Mac (M5 Pro, 16 GPU cores), made without
approvals. Nothing was posted and nothing was paid for. **Nobody has listened to any of them yet**: Claude checks sound by
measurement only.

## Side by side

| | Popcorn | Frozen lake | Geyser |
|---|---|---|---|
| Project | `sci-popcorn-pop` | `sci-lake-freeze` | `sci-geyser-blast` |
| Branch | `claude/brave-fermat-iqadwk` | `claude/sci-lake-freeze` | `claude/sci-geyser-blast` |
| Length | 61.8 s | 61.8 s | 61.5 s |
| Final rendering | 92 min (3 shots twice) | 83 min (5 shots twice) | 105 min |
| Seconds a frame | 2.65 | 2.3 | 3.23 |
| Cycles samples | 32 | 16 | 32, and 16 in steam shots |
| Start to finish | about 4.5 h, including the shared tools | about 4 h 40 min, sharing the GPU | about 3.5 h, sharing the GPU |
| Loudness / true peak | -14.1 LUFS / -1.9 dBTP | -14.1 / -1.6 | -14.1 / -1.8 |
| Technique | Light passing into the shell and starch; geometry-nodes foam; a hull that bursts in 13 pieces | Refraction in ice and glass; moving sunlight on the lake bed; branching ice | Simulated steam (Mantaflow) lit as a volume; thousands of droplets; one cutaway set for 31 shots |
| Sound-off test, full cut | Nothing marked must fix | Nothing marked must fix | Nothing marked must fix |
| Render `qa.py` | 17 pass, 4 warn, 2 fail | 17 pass, 4 warn, 3 fail | 17 pass, 5 warn, 2 fail |

The films' briefs explain each `qa.py` fail. All three share one false caption match. The one worth an ear is the lake's: six
sounds sit up to 17 frames from their word, because they follow the picture. The lake and geyser films had a few shots
changed after the sound-off test; those were checked on stills only. The geyser's board scored 8/14 before its fixes and was not scored again.

## What worked

- **Popcorn:** the cutaway looks like food, not plastic, and the foam grows as one body.
- **Lake:** the clearest use of light. The slab of ice, the glass of water and the sun on the lake bed all come from one renderer.
- **Geyser:** the eruption is the most convincing single picture of the run, and the one hardest to get from three.js.
- **In all three:** motion written as functions of time and cued by spoken words, so one shot re-renders alone; a
  quarter-size draft of every frame before the full render; fresh judges in place of approvals. All stayed under the 3 h budget.

## What didn't

- **Popcorn:** the popped flake hovers above the pan at about 42 s; the kernel is smooth again at 38 s; some flakes overlap; it ends mid-burst.
- **Lake:** the ice branches at 4.7-6.5 s look a bit like roots; the heat streaks are stylised; the ice cube has a yellowish
  edge; line 8 (30-34 s) may be misheard. The sinking frozen oil rests on one home experiment, and is labelled that way.
- **Geyser:** the "NORMAL BOILING" label (about 20.5-23 s) is small and pale; the steam drop at 40 s looks like a flame; the side streams at
  52 s look like tubes.
- **Physically correct was often worse to look at:** real glass edges went black, cut ice showed seams, and glowing rock read as lava.
- **Planned but not used:** hull fracture by physics, liquid simulation and underwater volumes. Simpler versions did the job.

## Recommendation for the animated-video skill

No three.js version of these topics was made, so this is a judgement from three films, not a measured comparison.

**Add now, as the Blender route for 3D science shorts:**

1. Cycles on the Mac's GPU, 16 samples plus the denoiser; 32 where light passes into a material. Allow about 1.5 h of rendering for 60 s.
   EEVEE was 3-4x faster in two test scenes but looked flatter: use it for drafts.
2. The shared tools in this folder (`bsci.py`, `voice.py`, `assemble.py`, `mixlib.py`) and the order draft, sound-off test, full render.
3. Light passing into materials for food, skin and ice, with the fast (Burley) method. The default method took the popcorn estimate from 1.7 h to 4.9 h.
4. Geometry nodes for growing foam and for droplets on calculated paths: no bake, and any frame renders alone.
5. One reusable cutaway set per film, with water level, heat and foam as functions of time.

**Use only when the shot is about it:**

6. Simulated steam or smoke. The main column took 9.5 min to bake and 4.6 GB. Turn motion blur off in those shots (it
   roughly tripled the render), and tilt gravity for lean, since a wind field stopped the jet.
7. Real refraction, for a hero piece of ice or water. Use thin non-refracting glass and a painted cut face elsewhere.

**Leave out:** volumes for small puffs (layered soft shells are cheaper and whiter) and for underwater haze (distance haze in the material is enough).

**Checklist lines to add:** drop objects from their true lowest point; hide helper lights from reflections; time test
frames with the film's own motion blur; use amber for hot water, because AgX turns red-orange glow coral; look at the first
shot at full size before the full render.

The skill itself has not been changed. The three branches have not been merged.
