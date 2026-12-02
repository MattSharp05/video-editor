# You use way more than 10% of your brain

Broadcast video 655abc8d-451c-4f0f-be17-756c000441e2, routine "Routine Test Dec2nd - Dec5th" (slot 3,
post_at 2026-12-02 23:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: myth-buster. Length target 25-35 s (planner: 20-45 s).
- Idea: Myth: we only use 10% of our brain. Fact: brain scans show almost every region switching on over a
  normal day, and even during sleep. Damage to almost any small area causes problems, which wouldn't happen if
  90% sat idle.
- Hook (planner): "You don't use 10% of your brain. Not even close."
- Audience: curious scrollers, general public; grade-3 reading level.
- Style: luminous-3d (three.js in Remotion). Hero assets: off (routine, nobody to approve).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Envision" by Kevin MacLeod, credit: Music: "Envision" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage,
  amber-gold highlights on glossy objects, word-by-word captions at top with the key word boxed. (Boxed key word
  conflicts with motion-principles "emphasis without boxes": use a glow/lift on the key word instead.)
- Lean on what worked: one surprising claim with a concrete number, payoff shown on screen.

## Guidance read
- 2026-12-02 step 1-2: animated-video SKILL.md, references/direct.md, references/motion-principles.md,
  styles/README.md, styles/luminous-3d/README.md, references/look-pass.md; ~/.video-script/profile.md,
  ~/.animated-video/profile.md; broadcast-factory SKILL.md (main).
- 2026-12-02 step 3-5: references/ai-voiceover.md, references/remotion-pipeline.md, real-sfx/references/studio-sound.md
  (sections 1-4), templates/parts/README.md, references/three.md, references/sourcing.md (to "Sources").
- 2026-12-02 step 6: review.md read by the fact-check and mute-test judges (fresh agents).

## Steps (2026-12-02, one session)
- idea, script v1 (fact-checked by a fresh agent: l01 "just", l04/l05 reworded to "leans on its own spots" / "scan
  enough jobs", l08 "in lots of spots", l09 "about ... even at rest"), style, visuals posted.
- VO: r3-m02 cloned per line (`vo/l01..l10.wav`, `vo/assemble.py` -> `vo/vo.wav`, 37.0 s), aligned to
  `film/src/words.json` (`fix_words.py` merges "10 %" -> "10%").
- Brain: Sketchfab "Human Brain" by Versal, CC BY 4.0 (uid 49bcdf19c1904c76a456b31838b0d7ac), merged, smoothed, our
  shader. Front = +x, up = +y, patient's left = -z.
- Visual language: dark glossy brain = idle; amber = active (the lead); grey = the myth's "switched off" 90%;
  coral ring = injury. Words WALK/TALK/READ amber leaders; MOVE/SEE/TALK coral, struck.
- Sound: `film/sound/mix.py` (CC0 cstack library + VO + Envision ducked), 23 cues.
- Caption: `caption.md`.

## Checks (2026-12-02)
- Fact-check: fresh agent, 6 rewordings applied before the VO (see Steps). No wrong claims.
- Mute test, stills pass (fresh judge): scan ring, sleep and injury (read as a heart) unclear -> added cards
  BRAIN SCAN / ASLEEP / SMALL INJURY and a crisp crack-in-a-ring lesion marker.
- Motion check: quarter-scale preview skipped (slot at 23:00 UTC); run on the first full cut instead with
  mc_readout: median 16.5 movers/s (bar medians 11-24.5); <6 movers at 0-5 s and 21-22 s -> wider camera arc in the
  hook, slower grey-over at 20-21 s.
- Flicker scan: steps only at 2.7 s (brain floods on "not even close") and 3.4-3.5 s (back to the myth), both events.
- Mute test on the first full cut (fresh judge): main idea gets across muted; fixes applied: brain framed below the
  caption band, smooth orange->grey at 20 s, ending card "BUSTED / the 10% myth", frame 0 shows the lit 10% and card.
- Final render v2 (full re-render with those fixes).
