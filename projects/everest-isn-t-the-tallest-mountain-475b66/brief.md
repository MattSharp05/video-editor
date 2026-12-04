# Everest isn't the tallest mountain

Broadcast video 475b6614-b555-4f17-af17-eec33609d1aa, routine "Routine Test Dec2nd - Dec5th" (slot 30, post_at
2026-12-04 14:00 UTC, approval auto, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: myth-buster. Length target 20-45 s.
- Idea: Myth: Everest is the tallest mountain on Earth. Fact: it's the highest above sea level (8,849 m). Mauna Kea
  (Hawaii) is taller from base to peak, about 10,200 m, most of it underwater; Chimborazo's (Ecuador) summit is the
  farthest point from Earth's centre because Earth bulges at the equator.
- Hook (planner): "Everest is the highest mountain. Not the tallest."
- Audience: general scrollers who like geography/science myths; grade-3 reading level.
- Concrete number + payoff on screen: 8,849 m above the sea vs Mauna Kea 10,200 m base to peak (6,000 m of it under
  water); Chimborazo's summit ~2 km farther from Earth's centre than Everest's. Payoff: three mountains on a podium,
  HIGHEST / TALLEST / FARTHEST.
- Style: realistic-3d (three.js route in Remotion): glossy mountain figurines on a dark stage, amber-gold highlights
  (as the sibling routine films). Hero assets: off (routine). Mountains procedural; globe uses NASA Blue Marble.
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Stay the Course" by Kevin MacLeod, credit: Music: "Stay the Course" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- Imagery: Earth texture NASA Blue Marble (public domain; credit "Earth imagery: NASA").
- References: three Instagram reels (style, graphics, animations, colours); planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed.
- Base: kit, render scripts, captions, globe and mix.py copied from factory/toilets-don-t-swirl-backwards-down-under-197256.

## Guidance read
- 2026-12-04: broadcast-factory SKILL.md (main, full), animated-video SKILL.md (full), styles/realistic-3d/README.md
  (full), ai-voiceover.md (setup), sibling film's brief.md, script and source (toilets).
- 2026-12-04 (before/after render): review.md (order list, motion, temporal checks, partial re-render, fact-check,
  mute test).

## Steps (2026-12-04, one session)
- idea, script v1, style, visuals posted (all auto-approved).
- VO: r3-m02 cloned per line (vo/l01..l07.wav, vo/assemble.py -> vo/vo.wav, 27.3 s incl. tail); transcript matched the
  script word for word (measured with whisper, not listened to). Words in film/src/words.json.
- Sound: film/sound/mix.py, CC0 cstack library + VO + "Stay the Course" at +2 dB (ducked music stem -26.4 LUFS vs voice
  -12.2), 22 cues.
- Captions: the kit's Captions got a `boxed` option (planner note: key word boxed). Fold into the template if kept.
- Stills: 4 rounds (labels moved out of the caption band; MK bar off the right edge; the globe's reach ring now uses
  Everest's true 3D distance, Chimborazo put on the limb, bulge exaggerated 25 % and labelled).
- Skipped before the first full render (routine time budget): fresh board judge, mute-test stills pass, quarter-scale
  motion preview. Ran on the full cut instead.

## Checks after the render (2026-12-04)
- v1: 814 frames at CONC=4, probe 0.2 s/frame, ~18 min. Flicker: steps only at the two cuts (14.8 s, 23.8 s) and the fade.
- mc_readout median 8 movers/s; holds at 0-2 s and 8-13 s. Fix: lateral orbit on the hook, bubbles rising in the tank,
  stronger camera drift in the cutaway, globe turns 3 deg/s.
- Mute test (fresh judge, caption band blacked): recovered highest-above-sea, Mauna Kea tallest base to peak (mostly
  underwater), Chimborazo farthest because of the bulge, and the podium summary. Fixed after it: Everest's bar dipped
  underwater while sliding (now crosses at sea level then drops), globe crops at 15 s, stray axis tick under the card,
  Chimborazo wider than its plinth, small sub-labels (0.6 -> 0.7). Open: the +2 km gap is small on screen (exaggerated
  and labelled); "8,849 m EVEREST" tag sits near Mauna Kea's slope after the slide.
- v2: full re-render with all fixes.
- v2: 814 frames at CONC=4 (~16 min). Flicker: only the cuts and the end fade. mc_readout median 7.75 movers/s (hook and
  cutaway livelier; globe opening and 22 s still under 6: one big slow mover). Final: renders/final.mp4 27.1 s, 30 fps,
  -14.2 LUFS, -2.3 dBTP, 22.3 MB. Cover t=26.0 s (podium: HIGHEST / TALLEST / FARTHEST, MYTH BUSTED).
- Render checkpoint posted 2026-12-04 ~11:52 UTC: review passed with 3 notes, cover t=26.0 s; Broadcast answered approved, next_step null.
