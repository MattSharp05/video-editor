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
- Step 6: references/review.md (full).

## Checks
- Mute test, stills pass (fresh judge, captions off): recovered blast, 2->3 people, ~4 days, CO2 rising, square vs round,
  the mailbox steps, gauge falling, all 3 home. Fixed: unlabelled cold open (card "WHAT SAVED APOLLO 13 / GRAY TAPE + A
  PLASTIC BAG"), empty table for 2.5 s (the canister lands first), step 4 hidden by the MAILBOX card, cluttered drain shot,
  canister/tag/parachutes cropped, falling tape too close to the camera.
- Motion check (quarter-scale preview vs library/bars/s3-taipei-damper_q.mp4): FAIL, movers median 6 vs 21; flagged
  1-2, 14-15, 25, 28. Added drifting dust in the stage light, cabin floaters, bubbles from the cabin's first second.
  Full cut: median 8 vs 21, flagged 1-2, 21, 25-28, 36 -> tape rolls in, bag inflates, table camera orbits (partial).
  Left: 21 (canister lift between clanks), 36 (end card over the chutes) and the overall median under the bar.
- Full render v1: 1120/1120 frames, 4 chunks at CONC=3 (~19 min; PROBE=skip, cost known from the 946 s preview).
  -14.1 LUFS, -2.1 dBTP, 33.1 MB. Flicker steps all at the CUTs, the clank glows and the end fade.
- Mute test on the full cut (fresh judge, caption band blacked): recovered the whole story. Fixed by partial re-render
  (0-104, 562-892): CO2 FILTER card on the canister ("LiOH" alone didn't say scrubber), SQUARE label tracks the
  canister and keeps clear of the captions, canister lift lowered out of the caption band. Left: the radio rings read as
  halos; the fix is not shown in the round port (true to history: the mailbox fed the LM's air loop via the suit hose).
- Delivered v2 (v1 + partial 0-104, 562-892): 37.3 s, 1120/1120 frames, 1080x1920, 32.3 MB, -14.1 LUFS, -2.1 dBTP,
  proxy 8 MB. Seams checked (frames either side of 105, 562, 701, 893). Cover t=2.6 s. Caption: caption.md.
