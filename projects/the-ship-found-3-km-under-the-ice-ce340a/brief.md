# The ship found 3 km under the ice

Broadcast video ce340a6d-931c-4e2a-b526-c31f2633cf80, routine "Routine Test Dec2nd - Dec5th" (slot 7, post_at
2026-12-03 05:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: story. Length 33.4 s (planner: 20-45 s).
- Idea: Endurance crushed by Antarctic sea ice and sank (1915); all 28 men survived months on the ice and a small-boat
  crossing for help; the wreck found in 2022, 3,008 m down, its name still on the stern.
- Hook (planner): "Their ship sank in 1915. In 2022 we found it." -> spoken "...In 2022, it was found." (fact-check).
- Concrete number on screen: 3,008 m (depth counter), plus 1915/2022, 28 men, 5 months, 7 m boat, 1,300 km, 28/28.
- Style: realistic-3d (three.js in Remotion, all procedural: ship, sea, ice, wreck). Hero assets: off (routine).
- Voice: r3-m02, credit "Voice: AI (Qwen3-TTS)". Music: Music: "Stay the Course" by Kevin MacLeod (incompetech.com),
  CC BY 4.0, baked in, ducked.
- References (style, graphics, animations, colours): three Instagram reels (not opened); planner's notes: dark stage,
  amber-gold highlights, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": glow/lift on the key word instead).

## Guidance read
- 2026-12-03 steps 1-2: broadcast-factory SKILL.md (origin/main; it was missing on the session branch), animated-video
  SKILL.md, references/direct.md, references/motion-principles.md, styles/realistic-3d/README.md, references/look-pass.md;
  ~/.video-script/profile.md, ~/.animated-video/profile.md.
- Step 3: references/ai-voiceover.md, references/remotion-pipeline.md, real-sfx/references/studio-sound.md (1-4, Rights).
- Step 6: references/review.md (full).
- Not read: templates/parts/README.md, references/three.md, references/sourcing.md (film started from the sibling
  routine film's kit; ship built procedurally, no free model searched: deadline).

## Steps (2026-12-03, one session)
- idea, script v1 (fact-checked by a fresh agent before the VO), style, visuals posted (all auto-approved).
- Pictures: brainstorm and picker by fresh agents. Picks: l01 wreck stern + years, l02 literal sailing, l03 ice closing
  top-down, l04 ridges + mast snap + sink stern last, l05 28 men then pull back, l06 boat up a wave taller than its
  mast, l07 the 28 light gold 28/28, l08 lost under the ice + year counter, l09 sub dive + depth counter, l10 beam on
  the stern name. Devices: the stern opens and closes the film; descent counters; the 28 figures.
- VO: r3-m02 cloned per line (vo/l01..l10.wav, vo/assemble.py -> vo/vo.wav), aligned (words.json fixed: "Twenty -eight"
  joined, ASR "name's" -> "name").
- Film base: factory/your-blood-is-never-blue infrastructure (kit, scripts, captions); kit motion camera (shots()).
  New: src/ship.ts, src/world.ts, src/Scene.tsx, src/cam.ts, src/timeline.ts.
- Visual language: gold = the name / found / men saved; ice blue = the ice; yellow = the sub; amber backlight above
  water, black-teal below.
- Sound: film/sound/mix.py (CC0 cstack library + VO + Stay the Course ducked), 18 cues (5.4 per 10 s).

## Checks
- Stills: 5 rounds of contact sheets (ice read as cobbles -> warped two-scale floes; floe/boat shots black: ice plane
  didn't follow the camera; sun moved in front for backlight; wreck hull black -> lighter weathered planks + sub fill
  light; sub given emissive yellow).
- Mute test, stills pass (fresh judge, captions off): recovered the whole story. Fixed: ENDURANCE tag colliding with the
  ANTARCTICA card, 28/28 never shown (faster stagger), "STILL LOST 1915" -> "LOST FOR n YEARS", boat poking through
  the wave (tilt clamped), DEPTH counter crossed by spars (dark pill), sub out of frame at 29-30 s, stern cropped at 31 s.
- Motion check: quarter-scale preview through motion_check.py (no bar on disk): PASS, no holds flagged.
- Probe: the script's probe read 0.1 s/frame (setup-dominated, not trustworthy); measured ~1.6 s/frame wall at CONC=3
  (300 frames per ~8 min). Full render v1 in 4 chunks, 02:40-03:04 UTC.
- Flicker scan: steps at the cuts (4.47, 13.60, 16.5, 20.40, 22.8), the end fade, 30.6-30.8 (camera turns from the lit
  hull to the stern), 8.6 and 23.9 (sun glint / ice underside). 27.93 was the wreck and seabed popping in: fixed by a
  fog ramp (frames 820-870 re-rendered, partial.sh); the reveal now brightens over 28.2-28.3.
- Mute test on the full cut (fresh judge, caption band blacked): recovered the whole story (wreck 1915/2022, sailing,
  trapped, crushed, 28 men, 7 m boat for help, 28/28 home, lost 106 years, sub dive to 3,008 m, the name). Fixed by
  partial re-render (frames 134-250, 355-408, 496-611): the ship never visibly went under (now sinks by 13.2 s), black
  hull slab right after the 4.5 s cut (camera pulled back to the whole silhouette), boat cropped at 19.5-20 s.
  Left as is: rescue read as "lanterns" by the judge (counter says ALL CAME HOME), small kicker lines on cards, tents
  read as dark spikes, sub clipped at the top edge 28.5-30 s.
- Delivered v1: 33.4 s, 1002/1002 frames, 1080x1920, 32.0 MB, -14.2 LUFS, -2.2 dBTP (proxy 6.7 MB). Cover t=3.3 s.
