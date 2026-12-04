# Napoleon wasn't short

Broadcast video fbc65dbd-8893-4a8d-b6da-e0f8f65d762b, routine "Routine Test Dec2nd - Dec5th" (slot 35, post_at
2026-12-04 23:00 UTC, approval auto, STEP=all, one session). Account @storytime_scroll. No avatar.

- Genre: myth-buster. Length target 20-45 s.
- Idea: Myth: Napoleon was tiny. Fact: he was about 1.69 m (5 ft 7 in), average or a bit taller for a Frenchman of his
  time. His "five foot two" was in French inches (pouces, 2.707 cm), longer than English inches (2.54 cm), and British
  cartoonists loved drawing him small.
- Hook (planner): "Napoleon wasn't short. A ruler mix-up made him short."
- Audience: general scrollers who like history myths; grade-3 reading level.
- Concrete number + payoff on screen: 5'2" (French) = 5'7" (English) = 1.69 m, beside an average Frenchman of ~1.65 m.
  Payoff: the figurine on the measuring stick, MYTH BUSTED.
- Style: realistic-3d (three.js route in Remotion): glossy figurines on a dark stage, amber-gold highlights (as the
  sibling routine films). Hero assets: off (routine). All objects procedural (no real likeness of Napoleon: a glossy
  pawn-like figurine wearing a bicorne hat).
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Stay the Course" by Kevin MacLeod, credit: Music: "Stay the Course" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- Imagery: none sourced (all made in code). The cartoon card is an original drawing in code, not a period cartoon.
- References: three Instagram reels (style, graphics, animations, colours); planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed.
- Base: kit, render scripts, captions and mix.py copied from factory/everest-isn-t-the-tallest-mountain-475b66.

## Guidance read
- 2026-12-04: broadcast-factory SKILL.md (main, full), animated-video SKILL.md (full), styles/realistic-3d/README.md
  (full), video-script SKILL.md (full), sibling film's brief.md, script and caption (everest).
- 2026-12-04 (before the render): references/review.md (full), references/look-pass.md, references/three.md,
  references/ai-voiceover.md.

## Steps (2026-12-04, one session)
- idea, script v1, style, visuals posted (all auto-approved).
- VO: r3-m02 cloned per line with lab/voice-picker/library/say.py (vo/l01..l07.wav, vo/assemble.py -> vo/vo.wav,
  27.5 s incl. tail). Whisper transcript matched the script word for word (measured, not listened to); hyphen words
  merged by film/fix_words.py.
- Sound: film/sound/mix.py, CC0 cstack library (22 cues) + VO + "Stay the Course" at +2 dB, ducked: voice stem -12.0
  LUFS vs music stem -26.2 LUFS.
- Board: 4 still rounds (hat upside down and too thin, black arms, ruler shot too close and washed out, tags clipped
  at the right edge, lineup cleared before the close).
- Mute test, stills pass (fresh judge, captions off): recovered 5 ft 2 in French feet, French inch longer (2.71 vs
  2.54 cm), 5 ft 7 = 1.69 m, a bit above the ~1.65 m average, British cartoons as the source. Fixed after it: hat and
  head under the caption band (all stage cameras lowered the subject), lathe seam faced the camera (turned to the
  back, gold buttons mark the front), "MEASURED IN 1821" -> "HIS DOCTOR MEASURED HIM, 1821", red ring on "tiny",
  end card moved clear of the stamp. Left: the squash at "made him short" happens beside the French stick.
- Motion check: quarter-scale preview skipped (routine time budget; 3D canvas renders full size). Probe measured
  ~1 s/frame at concurrency 4. Run mc_readout on the full cut instead.

## Checks after the render (2026-12-04)
- v1: 821 frames at CONC=4 in 3 chunks (~15 min). Flicker: steps only at the stick's turn (25.2 s) and the end fade.
- mc_readout: median 14.5 movers/s (p25 8.1); seconds under 6: 15, 18, 23-25 (the lineup settling and the close; the
  close holds on purpose under MYTH BUSTED).
- Mute test on the full cut (fresh judge, caption band blacked): recovered every claim (5 ft 2 French = 5 ft 7 English =
  1.69 m, longer French inch, average ~1.65 m, British cartoons). Fixed by partial re-render (frames 462-556, 733-820):
  small cards enlarged ("AVERAGE MAN ~1.65 m", end card "SAME 1.69 m / ON ENGLISH|FRENCH FEET").
  Open (in review notes): the squash at 2.5 s can read as a glitch; the cartoon's giant is unnamed; the lineup is cropped
  at the frame edges.
- v2 = final: renders/final.mp4 27.366667 s, 30 fps, 1080x1920, 23.1 MB, -14.2 LUFS, -2.3 dBTP; proxy 5.5 MB.
  Cover t=26.0 s (MYTH BUSTED, 1.69 m). Caption in caption.md.
- Render checkpoint posted 2026-12-04 ~20:42 UTC: review passed with 3 notes, cover t=26.0 s, caption in caption.md, 6 hashtags. Broadcast answered approved, next_step null.
