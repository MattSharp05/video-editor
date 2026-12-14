# Script v1: The missing dollar

@storytime_scroll · Instagram Reel 9:16 · brainteaser · structure `mystery-explanation-payoff` · voice r3-m02
(102 spoken words; qa.py estimate ~42.5 s at the profile's 2.7 words/s, ~41 s at r3-m02's ~2.8, inside the 20-45 s
target with a short guess hold) · style motion-graphics (flat infographic, bills as objects) · goal: reach · no avatar.

Idea: in the missing dollar riddle no dollar vanishes: the friends' $27 already holds the bellhop's $2, and the real
$30 is $25 + $2 + $3.

Hook: H1 (`mystery`, the slot's hook, kept word for word). The visual hook and the final pair are the fresh judge's
pick (`hooks.json`, `selected` empty until then); the picture column below assumes V1 (subject-alive desk). Line ids,
roles, claims and idea units: `pace.json`. Captions = the spoken words with digits.

| Time | Spoken line | On-screen text | What the viewer sees | Capture |
|---|---|---|---|---|
| 0.0-4.4 | Three friends pay thirty dollars for a room. One dollar vanishes. | WHERE DID $1 GO? | Frame 0: flat hotel desk from above, three friends' hands at the bottom edge; three green $10 bills ($30) already mid-slide into the clerk's till. At 2.5 s, on "vanishes", a lone $1 bill at the right edge drains to a dashed outline (one dollar gone). | Code: desk, bills, till |
| 4.4-7.7 | The room costs twenty-five, so the change goes back. |  | The till's display reads $25; five $1 bills ($5 change) pop out of the till into the bellhop's tray. | Code: till display, bills |
| 7.7-11.4 | The bellhop keeps two and gives each friend a dollar. |  | The bellhop slips two $1 bills into his pocket; the other three bills hop one each to the three friends' hands. | Code: bellhop, bills |
| 11.4-15.4 | So they paid twenty-seven. Plus the bellhop's two makes twenty-nine. | $27 + $2 = $29 | Each friend's stack now reads $9; the three stacks merge into a "$27 paid" pile. The bellhop's two bills slide in beside it; a running total counts up and stops at $29, one dashed empty bill outline next to it. | Code: stacks, counter |
| 15.4-19.3 | Pause and guess. Where did the last dollar go? |  | Hold: the $29 total and the empty outline pulse gently; a small timer ring sweeps once (the guess beat). Nothing else moves. | Code: hold |
| 19.3-21.5 | Nowhere. Follow the twenty-seven dollars. |  | The "$27 paid" pile lifts and glows; the $29 counter dims. | Code: pile highlight |
| 21.5-25.8 | Twenty-five is in the hotel till. Two are with the bellhop. |  | At 21.5 s the $27 pile opens into two: $25 flies into the hotel till, two $1 bills fly into the bellhop's pocket; at 23.6 s, on "Two", a bracket "$27" draws over both. | Code: split |
| 25.8-31.7 | So the bellhop's two is already in the twenty-seven. Adding it again counts it twice. | COUNTED TWICE | The two "+2" bills from the wrong sum turn translucent: they are ghost copies of the same two bills already inside the $27 bracket. At 28.5 s, on "Adding it again", dotted lines link each ghost to its original and the ghosts fade out. | Code: ghost bills |
| 31.7-34.7 | The other three are back with the friends. |  | The three friends' $1 bills (the $3) slide up into the row beside $25 and $2, under an empty "$30" slot. | Code: bills slide |
| 34.7-37.2 | Twenty-five plus two plus three is thirty. | 25 + 2 + 3 = 30 | The row reads $25, $2, $3; the total counts to $30 and the dashed outline from frame 0 dissolves with the $29 tag: no bill was ever missing. | Code: counter |
| 37.2-40.9 | No dollar vanished. Twenty-nine was never a real total. |  | Wide: till $25, bellhop $2, friends $3, all lit; the old "$29" tag crumples and drops out of frame. | Code: payoff wide |

Colour meanings (starting values for the style step): green = money paid, amber = money returned, grey dashed = the
"missing" dollar, translucent = a ghost (counted twice). Keep one name per thing: "the bellhop", "the hotel till",
"the twenty-seven".

## Draft post caption
Three friends pay $30 for a room, and one dollar seems to vanish. It never does.

The trap is the sum: the friends' $27 already includes the bellhop's $2, so adding it again counts it twice. Two
other ways to check it: $27 - $2 = $25, the room; and $27 + $3 back = $30.

Did you find it before the answer?

Music: "Envision" by Kevin MacLeod (incompetech.com), CC BY 4.0
Voice: AI (Qwen3-TTS)

Caption facts: F08 (the two other checks, POST CAPTION). No caveats outstanding.

## Claims (research.json)
F01-F04, F10 (the riddle's own premises and its wrong sum, from the brief's statement of the riddle); F05-F09
(arithmetic derived from them, checked with python3). Source type `other`, verification `primary`: no web source is
used. The riddle's provenance was not researched (no network in this stage) and is excluded, not claimed.

## Notes for the next steps
- Planner notes honoured: the guess beat is line 5 (hold ~1 s of picture after the voice); the wrong sum is drawn with
  bills as objects (line 4) and its double count shown as ghost copies of the same two bills (line 8).
- qa.py warns left: first sentence ends ~3.2 s (the slot's hook word for word); density peak 4.6/10 s across the
  riddle's setup (each number is a bill on screen); no `limit` line (a riddle has no objection or fairness beat).
