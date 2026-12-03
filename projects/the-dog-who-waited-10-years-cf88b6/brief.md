# The dog who waited 10 years

Broadcast video cf88b689-0784-4525-8804-1c3c54a77572, routine "Routine Test Dec2nd - Dec5th" (slot 15, post_at
2026-12-03 17:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: story. Length target 20-45 s (VO 37 s, film ~38.4 s).
- Idea: Hachiko, an Akita, met Professor Ueno at Shibuya Station at the end of each day. Ueno died at work
  (Tokyo Imperial University) on 21 May 1925 and never came back. Hachiko kept returning for almost ten years
  (died 8 March 1935). A bronze statue was put up at the station in April 1934; today's statue is the 1948 recast,
  one of Tokyo's most famous meeting spots.
- Hook (planner): "Every day for ten years, this dog went back." -> "Every day for almost ten years, this dog went back."
  (fact-check: about 9 years 9 months).
- Audience: general scrollers who love animal stories; grade-3 reading level.
- Style: realistic-3d (three.js route in Remotion): glossy figurines on a dark stage, amber-gold highlights.
  Hero assets: off (routine, nobody to approve). Everything procedural (dog, figurines, station, train, city).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Dreamer" by Kevin MacLeod, credit: Music: "Dreamer" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": lift/glow on the key word instead, as the sibling films did).

## Guidance read
- 2026-12-03 steps 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, styles/realistic-3d/README.md, references/look-pass.md.
- 2026-12-03 steps 3-6: references/ai-voiceover.md, references/review.md (full). Not read: remotion-pipeline.md,
  templates/parts/README.md, three.md, characters.md, real-sfx studio-sound.md (film started from the sibling routine
  film factory/you-don-t-lose-most-heat-through-your-he-4c218e: kit, render scripts, captions, mix.py).

## Pictures (brainstorm + picker by fresh agents)
- Thread: the amber pool of light around the dog: forms on "ten years", dims at "never came back", shrinks in the cold
  years, rises into bronze, is the last light at the end. Gold paw prints: the walk in, then one per day piling up.
- Visual language: amber-gold = Hachiko's waiting (pool, prints); ice blue = the lonely years; bronze = the statue;
  grey figurines = commuters; Ueno = the one figure with a bowler hat lit warm.
- Beats: walk in leaving prints (ALMOST 10 YEARS) -> Ueno beside him (tags) -> morning: Ueno into the gate, train
  slides in and streaks off -> evening crowd streams out, Ueno comes out, dog stands and wags, they walk home ->
  CUT to 1925: crowd, no Ueno, the dog searches, light dims (HE NEVER CAME BACK) -> cold blue, clock races, years
  1925->1935, rain / snow / summer heat, prints pile up -> people stop and look; plinth rises, bronze climbs from
  his paws to his ears (BRONZE STATUE · 1934) -> crane up: people arrive from every side and meet at the statue
  (TOKYO'S MEETING SPOT) -> push in, a train passes behind, still waiting.

## Steps (2026-12-03, one session)
- idea, script v1, style, visuals posted (all auto-approved). Script v1 as posted had six lines the fact-check then
  reworded (l04 "every evening" -> "at the end of each day"; l06 "Every single evening" -> "day after day"; l07
  "More than three thousand times" (unsourced count) -> "Year after year"; l08 "right where he waited" -> "In 1934 ...
  at the station"; l09 "it's" -> "his statue is"; l10 "He's still there. Waiting." -> "His statue is still there.
  Still waiting."). The VO, captions and film use the corrected lines (script.md).
- VO: r3-m02 cloned per line (vo/l01..l10.wav, vo/assemble.py -> vo/vo.wav, 38.4 s incl. tail), aligned to
  film/src/words.json (transcript matched the script word for word; numbers as digits).
- Sound: film/sound/mix.py, CC0 cstack library + VO + Dreamer at -2 dB (music stem -26.3 LUFS vs voice -12.7), 17 cues.
