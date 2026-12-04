# The snail in the well: script (v1)

**Idea:** a snail that climbs 3 m a day and slips 2 m a night gets out of a 10 m well in 8 days, not 10, because on
the last day it is out before night. **Goal:** reach (comments with guesses). **Format:** Reel 1080×1920, 30 fps,
motion-graphics. **Voice:** r3-m02, drafted at 2.7 words/s (profile); 1.5 s guess hold after l4. Times are stand-ins
until the VO is aligned. No avatar: no FACE lines.

| Id | Time | Spoken line | On-screen text | What the viewer sees | Capture |
|---|---|---|---|---|---|
| l1 | 0.0–3.7 | A snail climbs three, slips two. When does it escape? | 3 UP. 2 DOWN. HOW LONG? | Hook card at frame 0 on a dark stage. A glossy amber snail sits at the bottom of a deep well drawn in cross-section; a gold up-arrow "3" and a dim down-arrow "2" pulse beside it. | MG: well, snail, arrows |
| l2 | 3.7–7.4 | It sits at the bottom of a ten meter well. | 10 M | The camera pulls back to the whole well; a ruler on the wall draws in, 0 at the bottom to 10 at the rim, ticks counting up. | MG: ruler |
| l3 | 7.4–11.8 | Each day it climbs three meters. Each night it slides back two. | +3 DAY / −2 NIGHT | A sun icon rises: the snail slides up 0→3 with a gold trail. A moon icon, the stage dims: it slides down 3→1. A "1 M" tag marks where it ends. | MG: sun, moon, trail |
| l4 | 11.8–17.0 | How many days until it gets out? Pause and guess. | PAUSE. GUESS. | The well holds still and the snail freezes; a ring timer drains for 1.5 s around a "?" next to the rim. | MG: ring timer |
| l5 | 17.0–22.6 | Most people say ten, because three up and two down is one meter a day. | 3 − 2 = 1 A DAY | The sum builds term by term (3, −, 2, =, 1) as a "1 m" bracket appears on the ruler, then "10 DAYS?" stamps under it in grey. | MG: equation |
| l6 | 22.6–27.0 | Let's count. After seven days and seven nights, it's at seven meters. | DAY 7: 7 M | A day counter ticks 1 to 7 while the snail zig-zags up the ruler (up 3, down 2), faster each day, ending on the 7 mark. | MG: counter, snail path |
| l7 | 27.0–31.1 | On day eight, it climbs three meters, from seven to ten. | 7 + 3 = 10 | The counter flips to DAY 8; the snail climbs 7→10 in one gold stroke and tips over the rim. | MG |
| l8 | 31.1–34.8 | It's out before night comes, so it never slips back. | NO NIGHT 8 | The moon rises over the well; the snail is already on the grass outside; the empty well darkens. | MG: moon, rim |
| l9 | 34.8–36.3 | Eight days, not ten. | 8 DAYS | "8 DAYS" lands huge in gold; a grey "10" slides off and is struck through. | MG: payoff card |
| l10 | 36.3–37.8 | What was your guess? | YOUR GUESS? | The snail turns toward camera on the rim; the card sits above it. | MG |

## Alternative hooks
- A (contrarian, Matthew's "most people think" format): "Most people think ten days. But the snail is out in eight." |
  NOT 10 DAYS / then: "It climbs three meters a day and slips two a night, in a ten meter well."
- B (cold open): "Watch this snail climb out of a ten meter well." | 10 M WELL. 1 SNAIL. Flagged: lands at 3.7 s, so
  it would need a shorter line ("Watch this snail escape a well.").
- Chosen: the routine slot's hook (required), checked clean by `check_script.py --hooks`.

## Draft caption
A snail climbs 3 m a day and slips 2 m a night. How long to get out of a 10 m well? Not 10 days: after 7 days it is at
7 m, and on day 8 it climbs the last 3 m and is out before night. What was your guess?

Voice: AI (Qwen3-TTS)
Music: "Half Mystery" by Kevin MacLeod (incompetech.com), CC BY 4.0

## Claims to verify
1. After n full days and nights the snail is at n m (net 1 m per day-night). After 7: 7 m. Checked by counting.
2. On day 8 it climbs from 7 m to 10 m, reaching the rim, and is out before night 8, so the answer is 8 days.
   Height at the top of day n = (n − 1) + 3 = n + 2; first n with n + 2 ≥ 10 is 8. Checked.
3. l5 "Most people say ten" is framed as the common wrong answer (the classic trap), not a measured statistic.

## Capture list
All motion graphics (style pack `motion-graphics`): dark stage, well cross-section, ruler 0-10, glossy amber snail,
sun and moon icons, day counter, ring timer, equation cards, payoff card. No footage, no imagery credits.
