# The birthday paradox

Broadcast video 0db6e737-0a97-4576-859d-5e09374e7d89, routine "Routine Test Dec2nd - Dec5th" (slot 5, post_at
2026-12-03 02:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: brainteaser. Length target 25-35 s (planner: 20-45 s).
- Idea: How many people need to be in a room for a 50% chance that two share a birthday? Pause and guess. Just 23,
  because what matters is every pair, and 23 people make 253 pairs. With 70 people it's 99.9%.
- Hook (planner): "How many people until two share a birthday? Guess." Pause-and-guess beat before the answer.
- Audience: curious scrollers, general public; grade-3 reading level.
- Style: motion-graphics (flat infographic / kinetic type, SVG in Remotion). Hero assets: off (routine).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Half Mystery" by Kevin MacLeod, credit: Music: "Half Mystery" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed. (Boxed key word conflicts with
  motion-principles "emphasis without boxes": key word gets the accent glow/lift instead.)
- Lean on what worked: one surprising claim with a concrete number, payoff shown on screen.

## Guidance read
- 2026-12-02 step 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, styles/README.md, styles/motion-graphics/README.md; ~/.animated-video/profile.md,
  ~/.video-script/profile.md.
- 2026-12-02 step 3-5: references/ai-voiceover.md, references/remotion-pipeline.md,
  real-sfx/references/studio-sound.md, templates/parts/README.md. (2D film: three.md, look-pass.md not needed.)
- 2026-12-02 step 6: references/review.md (full), read before the first full render; mute test judged by a fresh agent.

## Steps (2026-12-02, one session, STEP=all)
- Pictures: fresh brainstorm agent, fresh picker agent. Pick: one device for the whole film, people = glossy gold
  beads, pairs = lines. slider 1-365 (guess) -> wall of 365 day tiles, 23 beads land, two on one day (SAME DAY!) ->
  ring of 23, spotlight on YOU then everyone -> pairs built one bead at a time (counter to 253, gauge arc to 50.7 %)
  -> each line checked, one pair flares with matching dates (JUN 24) -> 70 beads, 2,415 pairs, 99.9 % -> 20 rooms of
  23, 10 lit ("about half"; illustration of 50.7 %) -> ASK AROUND.
- Visual language: gold bead = a person; gold line = a pair compared; hot white-gold = a match; grey-blue = the
  wrong intuition (~180 people?). Background: the 365-day wall, dim, plus drifting warm dust.
- VO: r3-m02 cloned per line (`vo/l01..l09.wav`, `vo/assemble.py` -> `vo/vo.wav`, 30.3 s, 1.7 s pause-and-guess
  gap after l01), aligned with faster-whisper; `film/fix_words.py` fixes "I guess?" -> "Guess." (one syllable in the
  envelope), "50 -50" -> "50-50", "99 .9%" -> "99.9%".
- Sound: `film/sound/mix.py` (CC0 cstack library + VO + Half Mystery ducked ~12 dB under the voice), 22 cues, 7.3/10 s.
- Film: `film/src/Film.tsx` (SVG in Remotion), times in `film/src/timeline.ts`. Render ~2 min (2D).

## Checks (2026-12-02)
- Fact-check (fresh agent): nothing wrong; l09 reworded to "it's a coin flip"; 23 shown with 50.7 %, 253 labelled pairs.
- Stills pass before v1 (my own read of two contact sheets); the captionless stills mute pass was skipped: the 2D
  render took ~2 min, so the mute test ran on the v1 cut instead.
- Mute test on v1 (fresh judge): recovered guess, 365 days, the naive ~180, 23 = 50.7 %, pairs drive the odds,
  70 = 99.9 %, rooms. Missed/broken -> fixed in v2: no question on screen in the hook (added card), header overlap
  with the gauge arc and a doubled header at 22 s (one header), unclear sweep (label "each pair: same birthday?"),
  short/faint labels (23 card held, subtitles bigger), cluttered crossfade into rooms, lit tile left in the
  background; plus my own find: 47 beads vanished in one frame at 26.4 s (now slide and fade).
- Motion readout (mc_readout, no bar on disk): v1 median 3 movers/s; v3 median 4, p25 3 (beads bob, dust, camera
  breathe, light wave on the wall, ripples on 253 / match / 99.9 %, beam through the held web). Still below the 3D
  bars (11-24): the readout counts big blobs at 1/10 scale and this is a 2D bead film; holds left at 0-9 s (slider and
  wall with small movers) are on purpose for the guess.
- Flicker: no luma steps in v3. Loudness v3: -14.2 LUFS, true peak -2.1 dBTP. 1080x1920, 30 fps, 30.1 s, 22.7 MB.
