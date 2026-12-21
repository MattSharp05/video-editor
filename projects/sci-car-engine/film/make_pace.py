"""Writes pace.json from the lines below (one place for words, roles, claims, direction)."""
import json, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
# id, role, tone, text, stress, direction, ideas, link, claims, card
L = [
 ("1", "hook", "hook", "An engine's pistons only go up and down. But a car's wheels spin around!",
  ["up and down", "spin around"], "Bright and puzzled, like spotting a magic trick. Bob your voice on \"up and down\", a tiny stop after \"down\", then open wide and roll \"spin around\" with a grin.", 2, None, ["F19", "F20"], "UP-DOWN PISTONS, SPINNING WHEELS"),
 ("2", "parts", "explain", "Each piston is a metal plug that slides inside a tube.",
  ["piston", "slides"], "Friendly and clear, showing a toy: name \"piston\" crisply, then let \"slides inside a tube\" glide smoothly.", 1, None, ["F02", "F19"], "PISTON"),
 ("3", "mechanism", "explain", "First, a little door opens, and the piston pulls in air and fuel.",
  ["door opens", "air and fuel"], "Light and curious: a small lift on \"door opens\", then breathe in on \"pulls in\" and name \"air and fuel\" evenly.", 1, "L1", ["F02", "F03", "F40"], "AIR + FUEL IN"),
 ("4", "mechanism", "explain", "Then the door shuts, and the piston squeezes the air and fuel.",
  ["shuts", "squeezes"], "Firmer: a quick tap on \"shuts\", then tighten your voice and lean slowly into \"squeezes\".", 1, "L2", ["F05", "F06"], "SQUEEZE"),
 ("5", "mechanism", "explain", "A spark lights the fuel, and the fuel burns super fast.",
  ["spark", "super fast"], "A small snap on \"spark\", then speed up and get excited on \"burns super fast\".", 1, "L3", ["F11", "F13", "F16"], "SPARK!"),
 ("6", "mechanism", "explain", "The hot gas grows and shoves the piston down hard!",
  ["grows", "shoves", "down hard"], "The big moment: swell on \"grows\", hit \"shoves\" hard, and drop low and strong on \"down hard\".", 1, "L3", ["F14", "F15"], "PUSH!"),
 ("7", "mechanism", "explain", "Then a second door opens, and the piston pushes the used gas out.",
  ["second door", "used gas out"], "Calmer, tidying up: easy on \"second door\", then sweep it away on \"used gas out\".", 1, "L4", ["F08", "F09"], "USED GAS OUT"),
 ("8", "rest", "explain", "But a piston can't spin a wheel on its own.",
  ["can't spin"], "Slow down and lower your voice, like noticing a problem; lean on \"can't spin\" and let it hang a little.", 1, None, ["F19"], None),
 ("9", "mechanism", "explain", "So a metal arm joins the piston to a bent shaft called a crank.",
  ["metal arm", "crank"], "Back up to speed, like showing the answer: point at \"metal arm\", then name \"crank\" clearly and proudly.", 1, "L5", ["F18", "F19"], "CRANK"),
 ("10", "mechanism", "explain", "Each push turns the crank, like feet turning bike pedals.",
  ["turns the crank", "bike pedals"], "Warm and easy, like everyone knows this: a round, rolling feel on \"turns\", and a smile on \"bike pedals\".", 1, "L5", ["F18", "F20"], None),
 ("11", "mechanism", "explain", "The spinning crank turns gears, and the gears turn the wheels.",
  ["gears", "wheels"], "Moving along, one thing handing on to the next: step up on \"gears\", then land on \"wheels\".", 1, "L6", ["F30", "F31"], "GEARS"),
 ("12", "evidence", "explain", "A running engine can push each piston ten times a second!",
  ["ten times a second"], "Amazed and quick: hurry \"ten times a second\" a little, like it's hard to keep up.", 1, None, ["F29"], "10 PUSHES A SECOND"),
 ("13", "payoff", "payoff", "So burning fuel pushes the pistons, and the crank turns pushes into spin!",
  ["burning fuel", "pushes", "spin"], "A beat before it. Slow, sure and happy, the whole trick in one line: press \"burning fuel\", then roll it out and land bright on \"spin\".", 1, None, ["F14", "F19", "F20"], "PUSH → SPIN"),
]
lines = []
for i, ro, tone, text, stress, d, ideas, link, claims, card in L:
    r = {"id": i, "role": ro, "tone": tone, "text": text, "caption": text, "stress": stress, "direction": d,
         "ideas": ideas, "claims": claims}
    if link:
        r["link"] = link
    if card:
        r["card"] = card
    r["wpm"] = {"hook": 158, "payoff": 140}.get(tone, 155)
    lines.append(r)
json.dump({"target_s": 60, "structure": "mystery-explanation-payoff", "pauseScale": .6, "lines": lines,
           "loops": [{"kind": "big", "opens": "1", "closes": "13"},
                     {"kind": "mid", "opens": "8", "closes": "10", "question": "A piston only goes up and down: how does it spin a wheel?"}]},
          open(os.path.join(P, "pace.json"), "w"), indent=1)
print(sum(len(l["text"].split()) for l in lines), "words")
