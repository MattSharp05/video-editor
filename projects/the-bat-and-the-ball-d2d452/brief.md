# The bat and the ball

Broadcast video d2d452d4-bccb-4063-abb3-13b6635784fd, routine "Routine Test Dec2nd - Dec5th" (slot 16, post_at
2026-12-03 17:00 UTC, approval auto, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: brainteaser. Length target 25-38 s (planner: 20-45 s), with a pause-and-guess beat before the answer.
- Idea: a bat and a ball cost $1.10 together; the bat costs $1.00 more than the ball. What does the ball cost?
  Not 10 cents (then the bat is $1.10 and the total $1.20). The ball is 5 cents, the bat $1.05. Most people's fast
  first answer is wrong (Frederick 2005, Cognitive Reflection Test).
- Hook (planner): "Most people get this wrong in one second. Try it."
- Concrete numbers: $1.10, $1.00 more, 10 cents (wrong), $1.20 (the check that breaks it), 5 cents and $1.05.
  Payoff shown on screen: the two price tags add up on a receipt.
- Audience: curious scrollers, general public; grade-3 reading level.
- Style: motion-graphics (flat infographic / kinetic type, SVG in Remotion). Hero assets: off (routine).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Half Mystery" by Kevin MacLeod, credit: Music: "Half Mystery" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed. (Boxed key word conflicts with
  motion-principles "emphasis without boxes": key word gets the accent glow/lift instead, as the sibling films did.)
- Lean on what worked: one surprising claim with a concrete number, payoff shown on screen.

## Guidance read
- 2026-12-03 steps 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, styles/README.md, styles/motion-graphics/README.md; ~/.animated-video/profile.md,
  ~/.video-script/profile.md. Film tooling started from the sibling motion-graphics routine film
  (factory/the-birthday-paradox-0db6e7).
- 2026-12-03 step 3: references/ai-voiceover.md, references/remotion-pipeline.md. Step 6: references/review.md (full),
  read before the first full render. (2D film: three.md, look-pass.md, sourcing not needed; nothing sourced.)

## Steps (2026-12-03, one session, STEP=all)
- Pictures: fresh brainstorm agent, fresh picker agent. Pick: one device (bar model as coins) plus the stopwatch as
  hook and close. One coin = 5¢, the $1 is a gold slab, the $1.10 total is a dashed line across the stage.
  Hook: stopwatch hand races and slams (the fast answer), BAT + BALL = $1.10 -> 22 coins pour to the line ->
  20 fuse into the $1 slab on the bat; both columns start with the same unknown "?" (BAT = BALL + $1) -> pause ring
  -> two coral coins on the ball (10¢?), coral "10¢" guesses rain -> same two under the bat ($1.10) -> stacked:
  $1.20 pokes past the line (+10¢ TOO MUCH) -> one gold coin each (5¢, $1.05) -> stacked: exactly the line ->
  side by side, $1.05 − 5¢ = $1.00 -> stopwatch returns, hand keeps going, gold check: CHECK IT.
- Visual language: gold = money; coral = the fast (wrong) answer and the overflow; white-gold glow = checked, right.
- VO: r3-m02 cloned per line (`vo/l01..l10.wav`, `vo/assemble.py` -> `vo/vo.wav`, 33.8 s, 2.2 s pause-and-guess
  gap before l05), aligned with faster-whisper; `film/fix_words.py` merges whisper's split prices ("$1" ".10").
- Sound: `film/sound/mix.py` (CC0 cstack library + VO + Half Mystery ducked, ~16 dB under the voice at 1-4 kHz),
  27 cues, 8.0/10 s.

## Checks (2026-12-03)
- Fact-check (fresh agent): arithmetic right; l01 dropped "in one second"; sources in script.md.
- Stills: 5 contact-sheet rounds (two cues matched the wrong word; overlaps of TOO MUCH / TOTAL label / pause text).
- Mute test v1 (fresh judge, caption band blacked): whole puzzle recovered (total, $1 more, guess, 10¢ -> $1.20 too
  much, 5¢ + $1.05, $1 difference, check it). Fixed in v2: pour landed on the bat column (now centre), coins dropping
  through the slab, $1.15 tick read as a typo (now ? then $1.20), abrupt camera pushes (longer ramps), wrong coins
  vanishing in one step (lift and fade), static ending (hand whips coral again, then sweeps on in gold), 10¢ rain clutter.
- Mute test v2 (fresh judge): whole argument recovered again. Fixed in v3: "1 coin = 5¢" label during the pour, the
  bat's 10¢ slides over from the ball instead of off-screen left, faster fade of the wrong coins. Left open: stopwatch's
  meaning at the hook reads only with the voice/caption; camera pushes at 19 s and 25 s read as jumps in 2 fps stills
  (smooth 1 s eases in motion); the 10¢ rain ("most people") stays decorative without sound.
- Motion readout (mc_readout, no bar on disk): v1 median 2.75 movers/s -> v3 4.75, p25 3 (2D film; sibling 2D
  birthday-paradox v3: 4). Holds at 9-13 s are the pause-and-guess beat, on purpose.
- Flicker: no luma steps. v3: 1080x1920, 30 fps, 33.9 s, 1015 frames, 9 MB, -14.3 LUFS, -2.1 dBTP. Render ~1 min (2D).
- Cover t=0.6 s (hook: BAT + BALL = $1.10, stopwatch). Caption in caption.md.
