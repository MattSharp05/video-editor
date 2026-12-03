# Square filter, round hole

Broadcast video b8948c4d-531e-48e7-b62e-bd08ff0e7ce3, routine "Routine Test Dec2nd - Dec5th" (slot 10, post_at
2026-12-03 08:00 UTC, approval auto, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: story. Target 20-45 s.
- Idea: April 1970, Apollo 13's oxygen tank exploded; the three-man crew lived in the lunar module (built for two
  people for about two days) and carbon dioxide built up. The spare filters (command module) were square, the
  lunar module's holder took round ones. Engineers in Houston built an adapter from what was on board (bags,
  cardboard, a sock, duct tape), read the steps over the radio, the crew copied it, CO2 fell, all three came home.
- Hook (planner): "Duct tape and a sock kept three astronauts alive."
- Concrete numbers: built for 2 people / 2 days -> 3 people / 4 days; 3/3 home.
- Style: realistic-3d (three.js in Remotion). Hero assets: off (routine, nobody to approve).
- Voice: r3-m02, credit "Voice: AI (Qwen3-TTS)". Music: "Stay the Course" by Kevin MacLeod (incompetech.com),
  CC BY 4.0, baked in, ducked.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word emphasised (glow/lift, not a box:
  motion-principles "emphasis without boxes").

## Guidance read
- 2026-12-03 steps 1-2: broadcast-factory SKILL.md (origin/main; missing on the session branch), animated-video
  SKILL.md, references/direct.md, references/motion-principles.md, styles/realistic-3d/README.md,
  references/look-pass.md; ~/.video-script/profile.md, ~/.animated-video/profile.md.
- Steps 1-5 (pictures, script, VO, build): animated-video references/ai-voiceover.md, references/remotion-pipeline.md,
  real-sfx/references/studio-sound.md, references/three.md, templates/parts/README.md, references/sourcing.md (1-80).
  Not read: references/assembly.md (no parts assembly beyond the mailbox), characters.md (figures are faceless silhouettes).

## Steps (2026-12-03, one session)
- idea, script v1 (fact-checked by a fresh agent before the VO), style, visuals posted (all auto-approved).
- Fact-check changed the planner's hook: the sock was only suggested from the ground (the crew used a towel), so the
  sock is out of the film; hook "Duct tape and a plastic bag helped save three astronauts."
- Pictures: brainstorm and picker by fresh agents; picks simplified for one session (no cutaway of the stack).
- Models (CC BY 4.0, credited): Apollo 11 Lunar Module by CMFDesign; Lunar Command Module by rhcreations (Sketchfab).
  Earth: NASA Blue Marble. Git-ignored in film/public/models (re-fetch: find_asset.py "apollo lunar module" --get 3,13).
- Film base: factory/the-ship-found-3-km-under-the-ice kit and scripts. New: src/props.ts, world.ts (space), assets.ts,
  Scene.tsx, cam.ts, timeline.ts.
- Visual language: gold = the fix and home; grey-green = CO2; red = danger/the blast; steel = parts that don't fit.
- Stills: 4 rounds (stage framing, stack cropped, Earth too big, canister dark, table floor z-fighting, mailbox hidden
  behind the figures, tape read bronze).
