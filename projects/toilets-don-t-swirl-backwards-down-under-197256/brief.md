# Toilets don't swirl backwards down under

Broadcast video 1972564e-91ff-4232-a2ce-ca859420630a, routine "Routine Test Dec2nd - Dec5th" (slot 27, post_at
2026-12-04 11:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: myth-buster. Length target 20-45 s.
- Idea: Myth: water drains the other way in the Southern Hemisphere because of Earth's spin (Coriolis). Fact: the
  effect is real for hurricanes but far too weak in a sink or toilet; the bowl's shape and the angle of its rim jets
  decide the swirl, in either hemisphere.
- Hook (planner): "Your toilet doesn't care which hemisphere you're in."
- Audience: general scrollers who like everyday-science myths; grade-3 reading level.
- Concrete number + payoff on screen: a flush ~4 s vs one Earth turn = 24 h (about 1/20,000 of a turn); payoff: two
  identical toilets, SYDNEY and SEATTLE, swirling the same way.
- Style: realistic-3d (three.js route in Remotion): glossy objects on a dark stage, amber-gold highlights (as the
  sibling routine films). Hero assets: off (routine). Everything procedural except the globe's NASA Blue Marble map.
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Envision" by Kevin MacLeod, credit: Music: "Envision" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- Imagery: Earth texture NASA Blue Marble (public domain; credit "Earth imagery: NASA").
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed.
- Base: kit, render scripts, captions and mix.py copied from factory/bats-are-not-blind-8967d4.

## Guidance read
- 2026-12-04: broadcast-factory SKILL.md (main, full), animated-video SKILL.md (full), styles/realistic-3d/README.md
  (full), parts README (globe), ai-voiceover.md (setup line), sibling film's brief.md, script and source (bats).

## Steps (2026-12-04, one session)
- idea, script v1, style, visuals posted (all auto-approved).
- VO: r3-m02 cloned per line (vo/l01..l08.wav, vo/assemble.py -> vo/vo.wav, 31.4 s incl. tail), aligned to film/src/words.json.
- Sound: film/sound/mix.py, CC0 cstack library (ocean-surface, water-plunge, clock-tick, glass-ting, rubber-stamp...) + VO +
  Envision at -5 dB (ducked music stem -25.7 LUFS vs voice -12.4), 23 cues.
- Stills: 3 rounds (globe pulled back and glare cut; toilets' exposure lowered; pair framed whole; minis turned to camera).
- Skipped before the full render (routine time budget): quarter-scale motion preview and a fresh board judge. Stills read in
  session instead.

## Checks after the render (2026-12-04)
- v1: 4 chunks at CONC=4, 08:13-08:33 UTC (941/941 frames). Flicker: only the end fade steps.
- mc_readout median 7.75 movers/s; globe seconds 11-17 under 6 (one big rotating mover + the ring drawing). Fix: globe
  turns 4 deg/s (was 1.5) with more dolly, partial re-render 76-578.
- Mute test (fresh judge, caption band blacked): followed myth -> storms -> 4 s vs 24 h -> rim jets -> same swirl -> busted.
  Fixed after it: SYDNEY/SEATTLE tags sat in the caption band; moved under the toilets, pair arrows enlarged (partial 726-832).
  Open: mini toilets on the globe are small; the 1/20,000 hairline is tiny on purpose; storms' opposite turn only reads moving.
- Final: renders/final.mp4 31.4 s, 30 fps, -14.1 LUFS, -2.3 dBTP, 15.4 MB. Cover t=26.9 s (SYDNEY/SEATTLE, SAME SWIRL).
- Render checkpoint posted 2026-12-04 09:16 UTC: review passed with 3 notes, cover t=26.9 s; Broadcast answered approved,
  next_step null. Broadcast's API answered 403 (Vercel Security Checkpoint challenge page) intermittently from ~08:53 to
  ~09:16 UTC; uploads and the checkpoint went through with retries every 45-60 s.
