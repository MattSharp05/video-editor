# The $125 million unit mix-up

Broadcast video 7f173fc1-d0b4-47b1-9369-8b4e8f4ef78c, routine "Routine Test Dec2nd - Dec5th" (slot 26,
post_at 2026-12-04 08:00 UTC, approval auto, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: story. Length target 30-38 s (planner: 20-45 s).
- Idea: In 1999 NASA's Mars Climate Orbiter reached Mars and vanished. One team's software gave thruster
  impulse in pound-force seconds, the other expected newton-seconds, so every small push was off by a factor of
  about 4.45. The probe flew far too low into Mars' atmosphere and was lost.
- Hook (planner): "NASA lost a Mars probe to a units mix-up."
- Concrete number: 4.45 (one pound of force in newtons); 226 km planned vs ~57 km actual closest pass; $125 million.
- Audience: curious scrollers, general public; grade-3 reading level.
- Style: luminous-3d (three.js in Remotion: dark space, Mars and its thin atmosphere glowing, the orbiter
  modelled from parts, trajectories as light). Hero assets: off (routine).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Stay the Course" by Kevin MacLeod, credit: Music: "Stay the Course" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": glow/lift on the key word instead, as in the sibling routine films).

## Guidance read
- 2026-12-04 step 1: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, styles/luminous-3d/README.md.
- 2026-12-04 steps 2-5: references/look-pass.md, references/three.md, references/ai-voiceover.md,
  real-sfx/references/studio-sound.md (sections 1-4); remotion-pipeline.md not re-read (film started from the
  sibling routine film's kit, captions and render scripts: factory/your-blood-is-never-blue-95f2be). Not read:
  templates/parts/README.md, references/sourcing.md (probe built from primitives; no object sourced).
- 2026-12-04 step 6: references/review.md (full).

## Steps (2026-12-04, one session)
- idea, script v1 (fact-checked by a fresh agent against the MCO Phase I mishap report before the VO; l02, l03, l09, l10
  reworded), style, visuals posted (all auto-approved).
- Pictures: brainstorm and picker by fresh agents. Picks: gold-foil orbiter whose amber "lb" tag peels off; Earth-Mars
  arc with a MONTH counter; chase shot where puffs kink the gold path off a cyan planned course; TEAM 1 / TEAM 2 screens
  where "1 lb" cards cross over and become "1 N"; one amber pound cube = 4.5 cyan newton cubes; ghost (what navigation
  thought) vs real probe, real puff 4.5x; planned vs real paths splitting with each puff; Mars limb with PLANNED 226 km
  and REAL counting down to 57 km; the probe heats and its wing tears off; $125,000,000 shatters to "lb x 4.45 -> N /
  THE STEP NOBODY DID".
- Visual language: amber/gold = the real probe, its real path, pounds; cyan = what navigation thought (newtons, ghost,
  planned path); orange-red = Mars' air and heat.
- VO: r3-m02 cloned per line (vo/l01..l11.wav, vo/assemble.py -> vo/vo.wav, 41.1 s incl. tail). Transcript matched
  except whisper's splits ("mix -up", "nine -month" merged), "unit's" -> "units", and a dropped "A" before "$125"
  (audio said "A hundred and twenty-five million dollar"; caption reads "$125 million spacecraft").
- Film base: the sibling routine film's kit, captions and render scripts; scene new (src/Scene.tsx, world.ts, timeline.ts).
- Sound: film/sound/mix.py, 23 cues (5.5 per 10 s, CC0 cstack library), "Stay the Course" ducked; voice stem -12.9
  LUFS vs music -24.1 (11 dB under).

## Checks (2026-12-04)
- Stills: 6 rounds of contact sheets (framing into the caption band, probe cropped, pole-cap white ground, cube shot
  blocked by Mars, invisible dashed line from dash spacing).
- Mute test, stills pass (fresh judge): recovered the whole story. Fixed: unexplained gold rings -> cyan PLANNED
  COURSE line, jet-shaped puffs + THRUSTER PUFF tag, probe and burn shots pulled back, REAL label on the twin, REAL
  km tag moved inside the frame, end card held ~2 s (DUR = VO end + 2.0 s).
- Motion check on the quarter preview: FAIL (movers median 3 vs bar s3-jet-engine 50): one object on black. Fixed with
  world life in every shot (lens bokeh, dust, trail sparkles, asteroid belt, haze streaming through Mars' air, exhaust,
  embers): full cut movers median 24.75, no second under 6.
- Full render v1 at CONC=3 in 5 chunks (~13 min), then partial re-render of 247-364, 365-554, 650-776 (PLANNED
  COURSE label, team panels lowered off the probe, twins: REAL tag no longer collides, puffs held 2.2 s) -> v2.
- Mute test on the full cut (fresh judge, caption band masked): recovered every claim; open nits listed in review notes.
- Flicker scan: steps only at the cut times (3.43, 18.50, 21.70, 25.90, 27.80, 35.70 s). Seam frames checked.
- Delivered: 41.47 s, 1244 frames, 1080x1920, 21.3 MB, -14.2 LUFS, -2.2 dBTP; proxy 8.5 MB; cover t=37.0 s.
- Render checkpoint posted 2026-12-04 06:03 UTC: review passed with 5 notes, cover t=37.0 s ($125,000,000 over the Mars limb), caption in caption.md, 6 hashtags. Broadcast answered approved, next_step null.
