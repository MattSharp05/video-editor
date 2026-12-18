"""Writes pace.json from the lines below (one place for words, roles, claims, direction)."""
import json, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
L = [
 ("1", "hook", "hook", "A cup of water won't flush a toilet. But dump a bucket in fast, and the toilet flushes!", None,
  ["won't flush", "bucket", "fast", "flushes"], "Cheeky, like showing a magic trick. Flat and a little let down on \"won't flush\", then a quick lift and a grin on \"bucket\", hurry \"in fast\", and land bright on \"flushes\".", 2, [], ["F31", "F32"], "A CUP WON'T FLUSH IT"),
 ("2", "parts", "explain", "Behind the bowl, a bent pipe holds water up to a hump.", None,
  ["bent pipe", "hump"], "Like letting a friend in on a hiding place: lower and slower on \"Behind the bowl\", then trace the shape with your voice, up on \"bent pipe\" and over on \"hump\".", 1, [], ["F05", "F06"], "BENT PIPE"),
 ("3", "mechanism", "explain", "Push the handle, and a little chain lifts a red flap.", None,
  ["chain", "red flap"], "Brisk and clear, one step after another: a small press on \"Push\", then pull upward on \"lifts\" and name \"red flap\" crisply.", 1, ["L1"], ["F01", "F02"], "FLAP"),
 ("4", "mechanism", "explain", "The flap floats up, so the tank water rushes into the bowl.", None,
  ["floats up", "rushes"], "Light and easy on \"floats up\", like something drifting, then speed up and pour out \"rushes into the bowl\".", 1, ["L2"], ["F03", "F13"], None),
 ("5", "mechanism", "explain", "The rush fills the bent pipe, all the way over the hump.", None,
  ["rush", "over the hump"], "Rising excitement: push on \"rush\", build through \"fills the bent pipe\" and tip over the top on \"over the hump\".", 1, ["L3"], ["F08"], None),
 ("6", "mechanism", "explain", "Then the water falling down the other side pulls the bowl empty.", None,
  ["falling", "pulls the bowl empty"], "The big moment, said with wonder: let \"falling down the other side\" drop in pitch, then lean hard on \"pulls\" and finish firm on \"empty\".", 1, ["L4"], ["F11", "F12", "F09"], "THE PULL"),
 ("7", "mechanism", "explain", "When the bowl gets low, air sneaks in and stops the pulling.", None,
  ["air sneaks in", "stops"], "Playful: a little sneaky on \"air sneaks in\", with a smile, then set down \"stops the pulling\" plainly.", 1, ["L4"], ["F10"], "GURGLE!"),
 ("8", "mechanism", "explain", "As the tank empties, the flap closes and a yellow float sinks.", None,
  ["closes", "yellow float", "sinks"], "Calmer now, the tidy-up part: a soft tap on \"closes\", then let your voice sink with \"sinks\".", 1, ["L5"], ["F04", "F15"], "FLOAT"),
 ("9", "mechanism", "explain", "The low float switches the water on, so the tank refills.", None,
  ["switches the water on", "refills"], "Like flipping a light switch: bright on \"switches the water on\", then rise steadily through \"refills\".", 1, ["L5"], ["F15", "F27"], None),
 ("10", "mechanism", "explain", "A thin tube refills the bowl too.", None,
  ["thin tube", "bowl"], "A quick side note, light and friendly; point at \"thin tube\".", 1, ["L5"], ["F17"], None),
 ("11", "mechanism", "explain", "Then the float rises and switches the water off.", None,
  ["float rises", "off"], "Satisfied and neat: rise on \"float rises\", then a crisp, final \"off\", like closing a lid.", 1, ["L6"], ["F16"], None),
 ("12", "evidence", "explain", "A cup is too small to fill the bent pipe. Its water just trickles over.", None,
  ["too small", "trickles over"], "Back to the trick, a little knowing: shrink your voice on \"a cup\", lean on \"too small\", then let it dribble gently on \"trickles over\".", 1, [], ["F31", "F32", "F06"], None),
 ("13", "payoff", "payoff", "So your tank is the bucket, and falling water does the pulling!", None,
  ["tank is the bucket", "pulling"], "A beat before it. Slow and sure, the whole trick in one line; smile on \"tank is the bucket\" and drop the pitch on \"pulling\".", 1, [], ["F31", "F11", "F12"], None),
]
lines = []
for i, ro, tone, text, cap, stress, d, ideas, link, claims, card in L:
    r = {"id": i, "role": ro, "tone": tone, "text": text, "caption": cap or text, "stress": stress, "direction": d,
         "ideas": ideas, "claims": claims}
    if link:
        r["link"] = link[0]
    if card:
        r["card"] = card
    r["wpm"] = {"hook": 158, "payoff": 140}.get(tone, 155)
    lines.append(r)
json.dump({"target_s": 60, "structure": "unexpected-fact-cause-implication", "pauseScale": .6, "lines": lines,
           "loops": [{"kind": "big", "opens": "1", "closes": "13"},
                     {"kind": "mid", "opens": "7", "closes": "11", "question": "The bowl and tank are empty: how do they fill back up?"}]},
          open(os.path.join(P, "pace.json"), "w"), indent=1)
print(sum(len(l["text"].split()) for l in lines), "words")
