# Script v1: 17 Seconds, 422 Times

One idea: the marathon world record is a pace most of us could hold for one 100 m, held 422 times; even
Bolt, the fastest sprinter ever, is not twice as fast. Goal: reach (assumed). Explainer, `realistic-3d`,
9:16, voice `r3-m02`, drafted at 2.7 words/s.

## Look sheet (starting values; the style and visuals steps tune them)
- Style: `realistic-3d` pack. One 400 m stadium track at dusk, blue-hour sky, warm floodlights.
- World: 1 unit = 1 m. Lane width 1.22 m. Runners are two mannequin-style athletes (no real faces, no likeness).
- Colour roles, kept all film: amber = the marathon runner and his pace (bib "MARATHON"); cyan = the sprinter
  (bib "100 M"); white = clocks and distances.
- Thread: a 100 m split board beside the track. It shows the split time (17.0 s) and a counter `n / 422`.
- Safe area: cards in y 520–1500; captions y 250–470.

## Script

| Time | Spoken line | On-screen text | What the viewer sees | Capture |
|---|---|---|---|---|
| 0–5 | Can you run 100 metres in 17 seconds? Now do it 422 times. | 17 SECONDS × 422 | Frame 0: the amber runner already mid-stride on a lit track, low side camera tracking; split board reads "100 metres: 17.0 s". On "422 times" its counter spins 1 → 422 / 422 | 3D (build) |
| 5–10 | That is the marathon world record pace. Sabastian Sawe ran it in London. | SAWE · LONDON 2026 | Crane up: the track line stretches into a road off to the horizon, label MARATHON 42.2 KM; chip "Sabastian Sawe, London 2026" slides in at 7 s | 3D + text |
| 10–12.5 | He finished in under two hours. | 1:59:30 | A finish clock stops at 1:59:30 (two hours shown as 2:00:00 ghosted behind it); the amber runner crosses under it | 3D |
| 12.5–18 | Every 100 metres took him about 17 seconds. That is over 21 kilometres an hour. | 21 KM/H | Back on the track: 100 metres lane marks pass under the runner; each one ticks the split board 17.0 s, counter 2, 3, 4…; at 15.5 s a speedometer dial swings to 21 km/h | 3D |
| 18–21 | Try one 100 metres at that pace. | ONE 100 METRES? | The empty lane beside him lights up white, label "your lane, 100 metres"; a ghost outline (us) starts beside the amber runner | 3D |
| 21–24 | So how fast is the fastest sprint ever? | | Turn: the camera whips to the start line, where a cyan runner sets in the blocks | 3D |
| 24–27.5 | Usain Bolt ran 100 metres in 9.58 seconds. | 9.58 S | Gun. Cyan runner (bib "100 metres", label "Usain Bolt, 2009") explodes; a clock runs to 9.58 | 3D + text |
| 27.5–33 | Race Bolt against Sawe. When Bolt finishes, Sawe is only at 56 metres. | 56 METRES | Top-down: cyan (Bolt) and amber (Sawe's average pace) in neighbouring lanes start together. At 30.5 s Bolt hits the 100 metres line; freeze; amber sits at the 56 metres mark with a white bracket | 3D |
| 33–36 | So Bolt is not even twice as fast. | NOT EVEN 2× FASTER | The bracket becomes two bars: Bolt 100 metres vs marathon 56 metres; "1.8×" appears between them | 3D |
| 36–41 | But Bolt stops after 9.58 seconds. Sawe keeps that pace 422 times. | 422 / 422 | Bolt (cyan) slows to a walk at 9.58 s on the clock and steps off. At 38 s amber runs on; counter races 5 → 422; track lights stream past | 3D |
| 41–43 | Could you do even one? | COULD YOU DO ONE? | Back to the white "your lane" with the ghost outline at the start line, the split board on 17.0 s | 3D |

Estimated runtime: ~40 s of speech at 2.7 words/s (checker), 43 s with the beats. Reading level: grade 1.7 (Flesch-Kincaid, `readability.py`). Rows that hold over 4 s say in the picture what changes inside them.

## Alternative hooks
- "Fastest marathon ever: 422 sprints in a row." | 422 SPRINTS IN A ROW. Second sentence: "Each 100 metres in about 17 seconds."
- "You might think Bolt is way faster. He's not even twice as fast." | BOLT: NOT EVEN 2× FASTER. Second sentence:
  "Line him up against the marathon record and see."

## Draft caption
The marathon world record is 422 back-to-back 100 m runs at about 17 seconds each. Could you run one?

Sabastian Sawe, London Marathon, 26 Apr 2026: 1:59:30 (ratified by World Athletics, Jul 2026). Usain Bolt, 100 m,
Berlin 2009: 9.58 s. Pace is the average over the race.

Music: "Floating Cities" by Kevin MacLeod (incompetech.com), CC BY 4.0
Voice: AI (Qwen3-TTS)

## Claims to verify (checked 2026-12-08)
| Claim as worded | Source | Result |
|---|---|---|
| Marathon WR 1:59:30, Sabastian Sawe, London 2026 | worldathletics.org report "Sawe two hour… London Marathon" (26 Apr 2026); ratification reported 23 Jul 2026 (marathonhandbook.com, citizen.digital) | OK |
| "Every 100 metres took him about 17 seconds" | 7,170 s ÷ 421.95 = 16.99 s (average) | OK ("about": it is an average) |
| "over 21 kilometres an hour" | 42.195 km ÷ 1.9917 h = 21.19 km/h | OK |
| "422 times" | 42,195 m = 421.95 × 100 m, rounds to 422 | OK (the last one is 95 m) |
| Bolt 9.58 s 100 m | World Athletics: WR 9.58, Berlin 16 Aug 2009; still listed as WR in the Sep 2026 Ultimate Championship preview | OK |
| "When Bolt finishes, Sawe is only at 56 metres" (at Sawe's average pace) | 5.885 m/s × 9.58 s = 56.4 m | OK |
| "not even twice as fast" | 10.44 ÷ 5.885 = 1.77 | OK |
| "Bolt stops after 9.58 seconds" | his race lasts 9.58 s | OK |
| "Try one 100 metres at that pace" makes no claim about most people (no survey) | picture-first §5 | OK, worded to claim nothing |
