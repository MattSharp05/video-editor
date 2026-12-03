# How a tap-to-pay card works with no battery: script v1

Voice r3-m02 (AI, Qwen3-TTS clone), 11 lines, 40.0 s of speech. Grade-3 words. Hook from the routine's slot.

| id | line | picture |
|---|---|---|
| l01 | Your bank card has no battery. So where's the power? | the card turns in the dark above a counter; NO BATTERY tag (coral) |
| l02 | It comes from the card reader. | cut: the terminal; its antenna ring lights amber; the card drops toward it |
| l03 | The reader makes an invisible magnetic field that flips back and forth thirteen million times a second. | low side view: amber field lines bloom out of the glass, dots flow one way then the other; 13.56 MILLION FLIPS / S card |
| l04 | Hidden inside your card, a loop of wire runs around the edge. | from above: the card turns to x-ray, the copper coil appears; LOOP OF WIRE tag |
| l05 | When that field passes through the loop, it pushes electricity into the wire. | the coil lights; current dots race round it; FIELD → CURRENT |
| l06 | And that wakes up a tiny chip. | close: the chip glows gold; CHIP: AWAKE |
| l07 | But the field fades fast. Past about four centimeters, the chip goes dark. | side view with a ruler and a ring of light at 4 cm: the card lifts, crosses it, coil and chip go dark (CHIP OFF, coral) |
| l08 | That's why you have to tap so close. | the card drops back, lights again; TAP CLOSE |
| l09 | Once it's awake, the chip makes a secret code, just for this one payment. | code characters (ice blue) fly from the chip into the reader; screen APPROVED; ONE-TIME CODE card |
| l10 | Copy that code, and it's useless. The next payment needs a brand new one. | a coral copy is replayed: screen REJECTED; a new code streams in; APPROVED |
| l11 | No battery. Just a loop of wire, a chip, and a field. | pull back: everything glowing; NO BATTERY end card |

## Fact-check (fresh agent, 2026-12-03)
| claim | verdict | source |
|---|---|---|
| no battery, powered by the reader's field | OK | um.edu.mt eavesdropping NFC paper (2013) |
| 13.56 MHz ("thirteen million times a second"; on screen 13.56 million) | OK, spoken figure rounded down | same |
| antenna = loop of wire round the card edge | OK (standard simplification of the coil) | US patent 8322624 |
| ~4 cm | EMV operating volume (ISO 14443 allows ~10 cm): on screen labelled "4 cm, RELIABLE RANGE"; "goes dark" kept as a tolerable simplification | Analog Devices MAX32570 EMV L1 app note |
| one-time code per payment; a copy is rejected | OK (ARQC with transaction counter) | arXiv 1209.2531; Cambridge "Be Prepared" (2015) |
