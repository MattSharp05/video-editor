# Glass is not a slow liquid

Broadcast video b8ab6251-f4f9-4821-9a2a-d9afa65a549b, routine "Routine Test Dec2nd - Dec5th" (slot 11,
post_at 2026-12-03 11:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: myth-buster. Length target 30-38 s (planner: 20-45 s).
- Idea: Myth: old church windows are thicker at the bottom because glass slowly flows. Fact: glass is a solid; at room
  temperature it would take far longer than the age of the universe to sag visibly. Old panes were uneven from how they
  were spun and were often fitted thick side down.
- Hook (planner): "Old windows are thicker at the bottom. Glass didn't drip." (fact-check: "Lots of old windows...").
- Concrete number: the age of the universe, about 14 billion years (counter on screen).
- Audience: curious scrollers, general public; grade-3 reading level.
- Style: realistic-3d (three.js in Remotion): glossy amber glass on a dark stage. Hero assets: off (routine).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Envision" by Kevin MacLeod, credit: Music: "Envision" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": glow/lift on the key word instead).

## Guidance read
- 2026-12-03 steps 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, styles/README.md, styles/realistic-3d/README.md, references/look-pass.md;
  ~/.video-script/profile.md, ~/.animated-video/profile.md.
- 2026-12-03 step 3: references/ai-voiceover.md.
- 2026-12-03 steps 4-6: references/review.md (full). Not read: references/remotion-pipeline.md, templates/parts/README.md,
  references/three.md, references/sourcing.md (film started from the sibling routine film's kit and render scripts,
  factory/your-blood-is-never-blue-95f2be; nothing sourced: window, panes, disc are procedural).

## Steps (2026-12-03, one session)
- idea, script v1 (fact-checked by a fresh agent before the VO; 3 lines softened), style, visuals posted (auto-approved).
  The visuals checkpoint went out with 4 of 8 still URLs as "FAIL": Broadcast's Vercel firewall answered the asset
  uploads with its JS "Security Checkpoint" page (it also challenged checkpoint POSTs for a few minutes).
- Pictures: no separate brainstorm/picker agents (slot deadline); concept by this session. Picks: a leaded window with
  wedge panes (amber edge glow = the thick edge), the myth as glass oozing over the sill into a drip that snaps back,
  time as stars racing and a years counter with "GLASS SAGGED: 0 mm", a hot crown-glass disc spinning on a rod, scribed
  into four panes whose thick edges face the bullseye, panes flying into the frame thick edge down, the last thick edge up.
- VO: r3-m02 cloned per line (`vo/l01..l10.wav`, `vo/assemble.py` -> `vo/vo.wav`, 40.7 s incl. tail), aligned to
  `film/src/words.json` (whisper wrote "14" and "disk": fixed to "fourteen" / "disc"; otherwise word for word).
- Film: `src/Scene.tsx` (slab builder for variable-thickness glass, window, disc), `src/state.ts`, `src/cam.ts` (3 shots,
  hard cuts CUT1 = "was spun" - 0.25 s, CUT2 = "Builders" - 0.12 s), `src/timeline.ts`, `src/Film.tsx` overlays.
- Bug found: transmission glass refracted only opaque objects (the transparent backdrop showed black); stars as points
  also wrong through glass -> opaque backdrop plane, instanced star spheres. Big white blobs on the panes were the
  RoomEnvironment reflections through wavy glass (clearcoat 1, env 1.3) -> clearcoat 0.3, env 0.45, 0 at night.
  The disc's emissive map used world-unit UVs (hot spot off centre, orbiting) -> UVs mapped to 0..1.
- Sound: `film/sound/mix.py` (CC0 cstack library + VO + Envision ducked), 22 cues (5.4 per 10 s).

## Checks (2026-12-03)
- Stills: 5 rounds of contact sheets at beat key words.
- Mute test, stills pass (fresh judge, captions off): recovered thick bottoms, the myth drip, GLASS IS A SOLID, years to
  the age of the universe with 0 mm sag, crown glass spun hot, thick centre / thin rim, cut into panes, every pane
  uneven, thick edge down, MYTH BUSTED. Missed/confusing: "thicker at the top" had no picture -> card "SOME: THICK EDGE
  UP" + THICK tag on the last pane's top edge; drip read as leaking from the wall -> a glass tongue from the pane over
  the sill; overlapping SOLID/counter cards; THIN/THICK labels cropped or in the caption band; panes flying through the
  frame -> path in front, pushed in at the end. Fixes checked on stills, not re-judged.
- Probe: ~1.8 s/frame at concurrency 4 (disc shot). Quarter-scale motion preview skipped (slot 11:00 UTC); motion
  readout run on the full cut instead.
