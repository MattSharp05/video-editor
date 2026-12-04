# The lemmings that were pushed

Broadcast video d154f264-64ce-40a5-92ed-dfc85f34b0c6, routine "Routine Test Dec2nd - Dec5th" (slot 31, post_at
2026-12-04 17:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: story. Length target 20-45 s.
- Idea: Lemmings don't leap off cliffs together. Disney's 1958 nature film White Wilderness made the myth famous: the
  crew had lemmings shipped in, ran them on a spinning turntable to fake a mass migration, and pushed them off a ledge
  into a river (the narration called it the sea). Real lemming numbers boom and crash every 3-4 years; when crowded
  they disperse and some swim, but they don't jump on purpose.
- Hook (planner): "The famous lemming cliff jump was faked for a film."
- Audience: general scrollers who like animal facts and "it was faked" stories; grade-3 reading level.
- Payoff on screen: the reveal of the film camera behind the cliff; the turntable spinning a few lemmings into a
  "crowd"; the STAGED stamp at the end; the boom-and-crash count.
- Style: realistic-3d (three.js route in Remotion): glossy figurines on a dark stage, amber-gold highlights (as the
  sibling routine films). Hero assets: off (routine). Everything procedural (lemmings, cliff, camera, turntable, crate).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Half Mystery" by Kevin MacLeod, credit: Music: "Half Mystery" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed.
- Base: copied from factory/ostriches-don-t-bury-their-heads-16f483 (kit, render scripts, captions, mix.py).
- Time: session started 14:00 UTC for a 17:00 UTC slot, so the build is kept to one stage and a short shot list.

## Guidance read
- 2026-12-04: broadcast-factory SKILL.md (main, in full), styles/realistic-3d/README.md (full), references/review.md
  (full), references/ai-voiceover.md (setup lines), the ostriches sibling film's brief.md, script.md, caption.md and
  film source. Not read: direct.md, motion-principles.md, look-pass.md (film starts from the sibling routine film's
  kit; the look follows the sibling films).

## Pictures
- Set A (film set): a snow-capped rock cliff standing in dark water, a snowy turntable with a gold rim, a wooden crate,
  a gold push board, a film camera on a gold tripod (reels turn from "faked"). Figurine lemmings (src/lemming.ts) at 0.6
  scale on this set. Set B (tundra, l06-l08): a snowy island with moss in lit blue water; 44 lemmings at full scale.
- Beats: edge lemmings, one leaps and splashes (MYTH) -> pull back past the film camera (FAKED) -> beside the rig, a
  second leaps (1958 NATURE FILM) -> CUT: crate drops, lid opens, 6 hop out (SHIPPED IN) -> turntable spins, they run
  against it (SPUN ON A TURNTABLE / A FEW = A "CROWD") -> the gold board sweeps them off the ledge, splashes (PUSHED)
  -> CUT: tundra, one lemming (REAL LEMMINGS) -> 44 pop in, graph BOOM, 38 shrink away, CRASH -> crowd again, they walk
  outward and swim (LOOKING FOR ROOM / NOT TO JUMP) -> CUT: the empty film set, STAGED stamp.

## Steps (2026-12-04, one session)
- idea, script v1, style, visuals posted (all auto-approved).
- VO: r3-m02 cloned per line (vo/l01..l09.wav, vo/assemble.py -> vo/vo.wav, 27.4 s incl. tail), aligned to
  film/src/words.json (transcript matched the script word for word; "1958" as digits).
- Sound: film/sound/mix.py, CC0 cstack library + VO + Half Mystery (45 s preview from code-history-01) at -2 dB
  (music stem ~-26 LUFS vs voice -12.9), 28 cues.
- Captions: kit/captions.tsx gained `box` (key word in a filled accent box), per this slot's notes.
- Mute test, stills pass (fresh judge, captionless stills every 0.5 s): recovered myth, faked for a film, 1958 film,
  shipped in, turntable fakes a crowd, pushed, real lemmings boom and crash every 3-4 years, spread out looking for room,
  not to jump, staged. Flagged and fixed before the full render: no visible push (board now bright gold, camera above it),
  BOOM label clipped (card taller), 3.5 s hold at 4-7 s (camera moves beside the rig, a second lemming leaps), tundra rim
  read as a drop into the dark (lit blue water, a shoreline, ripples behind swimmers).
- Motion check skipped: quarter-scale preview not run (the 3D canvas renders at full size; render probe 1.2 s/frame);
  mc_readout runs on the full cut instead.

## Checks after the render (2026-12-04)
- v1 full render: 3 chunks at CONC=4, 14:27-14:56 UTC (817/817 frames, 1.2 s/frame probe). mc_readout median 13.75
  movers/s, no second under 6. Flicker steps only at the cuts (16.47, 25.10 s), the camera leaving the bright cliff top
  (14.8-15.0 s) and the end fade.
- Mute test on v1 (fresh judge, caption band blacked): recovered every claim (myth, faked for a 1958 nature film,
  shipped in, turntable makes a few look like a crowd, pushed off, real lemmings boom and crash every 3-4 years, spread out
  across water to find room, not to jump, staged). Flagged: the push beat cropped, with the board in the caption band.
- v2: push camera moved beside the ledge, away from the rig (frames 349-492 re-rendered with partial.sh, spliced,
  seams checked at 348/349 and 492/493).
- Open (not fixed): lemmings are stylised figurines; the gold board sits in the caption band at 15.3-16.4 s; the
  landed lemmings read as droplet shapes for a moment; the falling line crosses the CRASH label at ~21 s; the MYTH card is
  dim on the dark cliff in the first frames; the music is the 45 s preview of the track.
- Final: renders/final.mp4 27.233 s, 30 fps, 1080x1920, -14.2 LUFS, -2.3 dBTP. Cover t=2.9 s (film camera aimed at the
  lemmings, FAKED card, hook caption). Caption in caption.md, 6 hashtags.
- Render checkpoint posted 2026-12-04 ~15:10 UTC: review passed with 5 notes, cover t=2.9 s, caption in caption.md, 6 hashtags. Broadcast answered approved, next_step null.
