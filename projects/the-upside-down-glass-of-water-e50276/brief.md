# The upside-down glass of water

Broadcast video e5027675-c2ac-4116-b3b9-ce8a5d39b204, routine "Routine Test Dec2nd - Dec5th" (slot 32, post_at
2026-12-04 17:00 UTC, approval auto, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: brainteaser. ~30 s (planner: 20-45 s), pause-and-guess beat before the answer.
- Idea: fill a glass to the brim, lay a card on top and flip it. Does the water pour out? It stays in: the air outside
  pushes up on the card far harder than the water's weight pushes down, and the water's surface tension seals the edge
  so no air gets in. Break the seal (one bubble in) and it all pours out.
- Numbers: 10 cm tall glass, 7 cm mouth. Air pressure ~101 kPa; the water's weight per area at 10 cm is ~1 kPa, so
  air pushes up ~100x harder than the water pushes down (force on a 7 cm card ~390 N, like ~40 kg).
- Hook (planner): "Flip a full glass upside down. Does the water fall?"
- Audience: curious scrollers, kids to adults; grade-3 reading level. Most guess it pours out.
- Style: realistic-3d (three.js in Remotion). Hero assets off (routine).
- Voice: r3-m02, credit "Voice: AI (Qwen3-TTS)".
- Music: Music: "Envision" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- Refs (planner notes): dark stage, amber-gold highlights on glossy objects, word-by-word captions at top with the key
  word emphasised (glow/lift, not boxed, per motion-principles).

## Guidance read
- 2026-12-04 steps 1-2: broadcast-factory SKILL.md (main), animated-video SKILL.md, references/direct.md,
  references/motion-principles.md, styles/README.md, styles/realistic-3d/README.md, references/look-pass.md,
  references/water.md (the water kit is rivers/sea; a glass of water is built by hand); profile (animated-video).
  Film infrastructure (kit, render/partial/mux scripts, captions, mix.py, snap.sh) taken from the sibling routine film
  factory/dropped-bullet-vs-fired-bullet-3b07d0.
- Step 3: references/ai-voiceover.md.
- Skipped for the slot deadline (post 17:00 UTC, fired 14:00): brainstorm/picker agents (pictures chosen directly),
  remotion-pipeline.md, studio-sound.md, three.md, sourcing.md (everything procedural), video-script skill pages.

## Visual language
GOLD = air and its push (the answer); BLUE = water (tinted so it reads in the glass); WHITE = labels and the card.
A glossy tumbler on a dark glossy table, amber rim light, dim amber bokeh behind (dark stage). The glass is turned by a
dark lab rig (stand, axle and clamp ring), no hands.
- Step 6: references/review.md (full).

## Pictures (chosen directly)
Hook: the full glass with a card turned all the way over by the rig ("DOES IT POUR OUT?"). Cut to the setup with step
cards (HOW TO: 1. FILL IT / 2. ADD A CARD / 3. FLIP IT): a stream fills the upright glass to a slight dome, dragging
tiny bubbles in; the card slides on; the rig flips it. Pause ring and chips POURS OUT / STAYS IN; STAYS IN lights gold
and the rig shakes the glass. Cut to a wide: gold specks (air, labelled as a drawing) everywhere; down under the card
the specks rise into it and flash; gold AIR PUSH arrow grows to ~100x beside a small blue WATER'S WEIGHT 1x. Cut to a
macro of the rim: a glowing blue ring of water (WATER SKIN, IT SEALS THE EDGE, AIR CAN'T GET IN), gold specks bounce
off it. Cut to a medium: the card's edge dips, a stream of bubbles rushes in, the card falls and the water pours out
in streams onto the table (puddle, spray, drips). TRY IT OVER A SINK.

## Steps (2026-12-04, one session)
- idea, script v1 (fact-checked by a fresh agent before the VO: l04, l06, l08 reworded; see script.md), style,
  visuals posted (all auto-approved).
- VO: r3-m02 cloned per line (vo/l01..l08.wav, vo/assemble.py -> vo/vo.wav, 31.0 s), aligned; fix_words.py splits
  Whisper's "waterfall" / "waterways" back to "water fall" / "water weighs".
- Sound: sound/mix.py, 18 CC0 cues (library/sfx/cstack-cc0), Envision ducked; voice stem -12.5 LUFS, music -25.2
  (12.7 dB under). Measured only, not listened to.

## Checks
- Stills (3 rounds, self-read): fixed the camera too close (glass under the captions, cropped in the hook), the gold
  clamp ring (gold is reserved for air: ring now steel), the grey table horizon (darker table + fog), the white pour
  cone (now several thin streams and drops), the edge macro framing, labels cropped at the frame edges.
- Mute test, stills pass (fresh judge, 0.5 s stills, captions off): recovered every claim (stays in, air pushing on
  everything, air push ~100x the water's weight, the water skin sealing the edge, edge lifted -> air in -> pours out,
  try it over a sink). Fixed: the hook stopped 30 deg short of upside down (now a full turn); the setup read as the
  same action twice (HOW TO step cards); the shake invisible (bigger); specks under the card read as falling (they now
  only rise into the card and flash); unlabelled macro (THE RIM, UP CLOSE); the pour looked like a ghost cup; labels
  cropped at the edges; the base reading as a grey block when inverted (more transparent).
- Motion check (quarter-scale preview vs bar s3-taipei-damper): movers median 10 vs 21; flagged seconds 1, 3-8, 11,
  29. Fixed before the full render (not re-previewed: the quarter preview took 16 min): entrained bubbles rising in
  the water during the pour, drifting bokeh in every shot, a bigger shake, drips from the rim after the pour. The pause
  (8-9 s) is still on purpose (the guess). Re-checked on the full cut.
- v1 full render (chunks, conc 4: ~6-7 min per 300 frames, 922 frames, ~19 min). v2 = v1 + partial re-render 0-99
  ("FULL OF WATER" was cut at the left edge in the hook).
- Mute test on the v2 cut (fresh judge, caption band masked): recovered every claim (the setup steps, the guess,
  STAYS IN + shake, air as specks pushing on everything, AIR PUSH ~100x vs WATER'S WEIGHT 1x, the water skin sealing
  the rim, edge lifted -> air in -> pours out, try it over a sink). Fixed by partial re-render (590-640, 766-830) -> v3:
  WATER'S WEIGHT label sat on the clamp (moved above it); the card's edge dip read as a pop (smaller, slower dip).
  Left (review notes): the hook shows the water staying in before the question; the stand base cropped bottom right in
  wide shots; the rig's arm looks different between shots (camera angle); "over a sink" shown over a table.
- Motion check on v2 (full cut vs bar s3-taipei-damper): movers median 8 vs 21; flagged 1, 3-8, 11 (hook turn, setup,
  pause, shake: one object performing per line). Left as is (deadline); in the review notes.
- Flicker: steps only at the cuts (21.10, 25.53) and the splash (27.50).
- v3: 30.7 s, 922 frames, 1080x1920 30 fps, 22.2 MB, -14.1 LUFS, -2.1 dBTP. Cover t=2.6 s (hook: upside-down glass
  over the card, DOES IT POUR OUT?). Sound measured only (not listened to): 18 CC0 cues, music ducked ~13 dB under.
- Render checkpoint posted 2026-12-04 15:13 UTC: review passed with 4 notes, cover t=2.6 s, caption in caption.md, 6 hashtags. Broadcast answered approved, next_step null.
