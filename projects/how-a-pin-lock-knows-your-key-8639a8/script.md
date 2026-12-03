# Script v1 (explainer, ~35 s, voice r3-m02)

Idea in one sentence: the right key lifts five spring-loaded pin stacks so every gap sits on the cylinder's edge,
and only then can the lock turn (goal: reach).

| id | Spoken line | On-screen card | Picture (draft; the pictures pass decides) |
|---|---|---|---|
| l01 | Your key is just a ruler for five tiny pins. | 5 PINS. 1 KEY. | A brass key; its five bumps read as tick marks against five pin stacks. |
| l02 | Inside, a cylinder has to turn, and five stacks of pins block it. | | Cutaway lock: plug inside housing, five pin stacks crossing the gap; the plug tries to turn and jams. |
| l03 | Each stack is usually two pins, and a spring pushes them down into the cylinder. | | One stack close: spring, top pin, bottom pin; the spring presses them down. |
| l04 | The bottom pins come in different lengths. | | The five bottom pins line up side by side, all different. |
| l05 | Slide in the right key, and each notch lifts its stack to just the right height. | | The key slides in; stacks ride up and down the bumps and settle. |
| l06 | Now the gap in every stack lines up with the cylinder's edge: the shear line. | SHEAR LINE | A glowing line along the plug's edge; every gap sits on it. |
| l07 | Nothing blocks that line, so the cylinder turns. | | The plug rotates; the top pins stay in the housing. |
| l08 | A wrong key leaves a pin too high or too low, and nothing turns. | WRONG KEY | Wrong key: one pin crosses the line; the plug jams. |
| l09 | Five pins, up to ten heights each: that's up to a hundred thousand possible keys. | 100,000 KEYS | Ten heights per pin, 10×10×10×10×10, a fan of keys. |

Claims to verify: typical house locks have 5 pin stacks (key pin + driver pin + spring); key pins vary in length;
the right key aligns the key-pin/driver-pin gaps at the shear line (plug/housing boundary); a wrong key leaves at
least one pin crossing the shear line; Schlage-style systems use 10 cut depths, so 10^5 = 100,000 theoretical
combinations (fewer in practice: MACS rules).

Fact-check (fresh agent, 2026-12-03): l03 "usually two pins" (master-keyed locks add a spacer pin); l05 "notch" (the pin
sits in a cut, not on a bump); l09 "possible keys" (Schlage depths 0-9, 10^5 theoretical; MACS lowers the practical
count, "up to" covers it). Five pins: Kwikset KW1 / Schlage SC1 (Wikipedia "Pin tumbler lock"; LockWiki; CLK Schlage
rekeying guide; Allegion KB on MACS). Others OK.
