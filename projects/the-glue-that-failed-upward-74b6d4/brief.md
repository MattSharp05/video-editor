# The glue that failed upward

Broadcast video 74b6d4e4-7d2c-4ab1-aa2a-63c3fb031046, routine "Routine Test Dec2nd - Dec5th" (slot 34, post_at
2026-12-04 20:00 UTC, approval auto, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: story. Length target 20-45 s (planner).
- Idea: 1968, 3M chemist Spencer Silver set out to make a strong glue and made a weak one: it stuck, then peeled
  right off and left no mess. For years nobody at 3M found a use. 1974: coworker Art Fry's paper bookmarks kept
  falling out of his choir hymn book; Silver's glue made them stick and peel off clean. 1980: on sale across the US
  as the Post-it Note, twelve years after the glue that failed.
- Hook (planner): "The Post-it Note started as a glue that failed."
- Concrete number: 1968 -> 1980, 12 years.
- Audience: general scrollers who like true origin stories of everyday things; grade-3 reading level.
- Style: motion-graphics (flat infographic / kinetic type, SVG in Remotion) on a dark stage with amber-gold glossy
  highlights. Hero assets: off (routine).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Inspired" by Kevin MacLeod, credit: Music: "Inspired" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed (boxed key word conflicts with
  motion-principles "emphasis without boxes": glow/lift on the key word instead, as the sibling routine films did).
- Trademark: "Post-it" is 3M's trademark; named as a fact, no 3M logo or packaging drawn.

## Guidance read
- 2026-12-04 steps 1-2: broadcast-factory SKILL.md (origin/main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, styles/motion-graphics/README.md, ~/.animated-video/profile.md.
- 2026-12-04 step 3-5: references/ai-voiceover.md, references/remotion-pipeline.md. Film tooling started from the
  sibling motion-graphics routine film factory/the-bat-and-the-ball-d2d452 (2D: three.md, look-pass.md, sourcing
  not needed; nothing sourced).
- 2026-12-04 step 6: references/review.md (full), before the first full render.

## Pictures (brainstorm by a fresh agent; picker skipped for time, picks made in session)
- Thread: the yellow note / the gold glue. Visual language: gold-yellow = the weak glue and the note (follow this);
  coral = FAILED; cream = plain paper; steel grey = the strong-glue goal.
- Beats: note slaps down, peels away: glue bottle, FAILED stamp -> 1968 (year rolls up), a 1 TON weight slides in and
  is hoisted onto the gold glue (GOAL: SUPER STRONG) -> the glue stretches, the weight drops (WEAK GLUE); a strip
  sticks to a pane and peels right off -> the stamped bottle gathers dust on a shelf, calendar 1968 -> 1973 (NO USE)
  -> 1974, a hymn book rocks in, bookmarks jiggling (ART FRY · 3M, ?) -> it opens, the bookmarks fly out like birds
  -> a gold dab turns a bookmark yellow; it sticks to the page (ring), comes off, sticks on the other page -> FAILED
  flips to FEATURE under a sticking note -> 1980: notes fly out of a pad and tile the stage (POST-IT NOTE) ->
  timeline 1968 -> 1980, 12 YEARS, the 1968 FAILED stamp flips to FEATURE.

## Steps (2026-12-04, one session, STEP=all)
- idea, script v1 (fact-checked before the VO; l03 "and left no mess" dropped, l07 "peeled off clean" -> "came right
  off"), style, visuals posted (all auto-approved). No avatar, so no face_quote.
- VO: r3-m02 cloned per line (vo/l01..l10.wav; l03, l07 re-cloned after the fact-check), vo/assemble.py -> vo/vo.wav
  (38.75 s incl. tail). Whisper: "Post -it", "co -worker" splits merged and one "three M" heard as "3AM" -> 3M
  (film/fix_words.py; audio not listened to: "three M" is the TTS text). Captions say "co-worker".
- Film base: the sibling 2D routine film's kit, captions and render scripts; scene new (src/Film.tsx, timeline.ts).
- Sound: film/sound/mix.py, 26 cues (6.7 per 10 s, CC0 cstack library), "Inspired" at -5 dB ducked; voice stem -12.0
  LUFS vs music ~-25 (about 13 dB under). Music fetched from the brief's incompetech source_url (the Broadcast sample
  URL returned an HTML page).

## Checks (2026-12-04)
- Stills: 4 contact-sheet rounds (FAILED stamp over the GLUE label, 1980 grid too low and over the POST-IT tag, note
  peel squashing into a bar).
- Mute stills pass skipped in favour of a v1 full render (2D renders in ~80 s); mute test on v1 (fresh judge, caption
  band blacked): recovered every beat (failed lab glue, 1968 Silver/3M super strong goal, weak, years unused, 1974 hymn
  book, bookmarks fall out, sticks and re-sticks, FAILED -> FEATURE, 1980 Post-it, 12 years). Fixed in v2: strip on the
  pane read unclear (now lands in frame, PEELS RIGHT OFF card, hovers off instead of vanishing), blank calendar page,
  "1 YEARS" count, FAILED edge-on sliver on the flip, end note colliding with the FAILED stamp (stamp now flips to
  FEATURE), stamp over the GLUE label on the shelf, small cards (44 -> 54 px).
- Motion readout (mc_readout, no bar on disk): v1 median 2.0 movers/s -> v2 3.0 (weight slides in, year rolls up,
  book rocks with bookmarks jiggling, stronger camera breathing, drifting notes at the end); 2D siblings: 4-4.75.
  Quarter-scale preview skipped (2D full render costs ~80 s).
- Flicker: luma steps only at the cut times and the book opening (21.3-21.6 s).
- Final: renders/final.mp4 38.8 s, 30 fps, 1080x1920, 7.3 MB, -14.1 LUFS, -2.4 dBTP; proxy 8.0 MB. Cover t=2.6 s
  (FAILED glue bottle). Caption in caption.md, 6 hashtags. Nothing synthetic besides the AI voice.
- Render checkpoint posted 2026-12-04 ~17:25 UTC: review passed with 5 notes, cover t=2.6 s, caption in caption.md, 6 hashtags. Broadcast answered approved, next_step null.
