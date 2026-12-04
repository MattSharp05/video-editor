# Bats are not blind

Broadcast video 8967d48a-7da1-4047-9ee8-4fee661086f3, routine "Routine Test Dec2nd - Dec5th" (slot 22, post_at
2026-12-04 02:00 UTC, approval auto, STEP=all, one session). Account @storytimescroll.ai. No avatar.

- Genre: myth-buster. Length target 20-45 s.
- Idea: Myth "blind as a bat". Fact: every bat species can see. Big fruit bats have large eyes and find food by sight
  and smell; echolocating bats still use their eyes for long-distance navigation, e.g. at dusk.
- Hook (planner): "Blind as a bat? Bats can see you just fine."
- Audience: general scrollers who like animal facts; grade-3 reading level.
- Concrete number + payoff on screen: 1,400+ kinds; a field of bats whose eyes all light up at once.
- Style: realistic-3d (three.js route in Remotion): glossy figurines on a dark stage, amber-gold highlights (as the
  sibling routine films). Hero assets: off (routine). Everything procedural.
- Voice: r3-m02 (curious explainer), credit "Voice: AI (Qwen3-TTS)".
- Music: "Half Mystery" by Kevin MacLeod, credit: Music: "Half Mystery" by Kevin MacLeod (incompetech.com), CC BY 4.0.
- References (style, graphics, animations, colours): three Instagram reels; planner's notes: dark stage, amber-gold
  highlights on glossy objects, word-by-word captions at top with the key word boxed.
- Base: kit, render scripts, captions and mix.py copied from factory/ostriches-don-t-bury-their-heads-16f483.

## Guidance read
- 2026-12-03: broadcast-factory SKILL.md (main, full), styles/realistic-3d/README.md (full),
  references/review.md (full), references/ai-voiceover.md (setup line), the sibling film's brief.md (ostrich).

## Pictures
- CAVE: a glossy procedural fruit bat figurine (src/bat.ts: wings rebuilt per frame from a finger skeleton, fold 0..1
  wraps them round the belly, eyes with lids and catchlights) hangs from a gold bar; colony of ~400 instanced bats on
  11 receding rows. Hook: eyes shut (MYTH: BATS ARE BLIND) -> open on "see" -> pull back, counter 1,400+ KINDS OF BATS
  -> every colony eye lights in a ripple -> close on the eye (BIG EYES) -> a fig glows, sight line, scent wisps, the
  bat lets go and flies to it.
- VOID: a small big-eared bat; amber sound arcs out to a moth, ice echo arcs back, ears glow, it snaps the moth up.
- DUSK: sunset sky, three hill ridges, a lone tree; the bat flies away over the hills, a sight line from its eye to
  the tree (EYES FIND THE WAY).
- END: back to the hanging fruit bat, eyes open, colony eyes glowing; BLIND AS A BAT? -> NOT BLIND.

## Steps (2026-12-03, one session)
- idea, script v1, style, visuals posted (all auto-approved).
- VO: r3-m02 cloned per line (vo/l01..l08.wav, vo/assemble.py -> vo/vo.wav, 26.4 s incl. tail), aligned to
  film/src/words.json; fix_words.py merges whisper's "1" ",400" into "1,400".
- Sound: film/sound/mix.py, CC0 cstack library (sonar-ping, wing-flutter, glass-ting...) + VO + Half Mystery at +3 dB
  (ducked music stem -28.4 LUFS vs voice -12.9), 28 cues.
- Stills: 6 rounds (capsule bones scaled into spikes -> cylinders; face turned to camera; folded wings as a cloak;
  fig and sunset/tree moved into frame).
- Mute test, stills pass (fresh judge, captions off): recovered the myth, eyes opening, 1,400+ kinds, every one can
  see, big eyes, sight + smell, sound out / echo back, eyes at dusk, not blind. Fixed after it: MYTH card now states
  the myth, EVERY ONE CAN SEE held longer, moth wings rounded, the catch moved before the cut, slower let-go, dusk
  camera pulled back.
- Motion check: quarter-scale preview (21 min at concurrency 2: the 3D canvas renders full size) -> no holds flagged.

## Checks after the render (2026-12-04)
- v1 full render: 3 chunks at CONC=4, 23:50-00:15 UTC (786/786 frames). Flicker steps only at the cuts (14.0, 18.4,
  22.9 s), the let-go (13.9 s) and the end fade. mc_readout median 19.5 movers/s; seconds 13, 14, 18 under 6 (one
  large mover each: the bat's flight, the small bat at the start of the void, the cut to dusk), not holds.
- Final: renders/final.mp4 26.2 s, 30 fps, -14.4 LUFS, -2.2 dBTP, 25 MB. Cover t=2.9 s (eyes open, EYES OPEN card).
  Caption in caption.md, 6 hashtags.
- Mute test on the full cut (fresh judge, caption band blacked): every claim recovered. Open (not fixed): fig shot crop at 13-14 s, eye close-up reads late, small moth, faceted dusk wings. Render checkpoint posted 2026-12-04 ~00:20 UTC: review passed with 4 notes, cover t=2.9 s; Broadcast answered approved, next_step null.
