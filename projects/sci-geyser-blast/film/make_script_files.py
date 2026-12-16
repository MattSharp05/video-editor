"""Writes research.json (approvals), plan.json, pace.json, hooks.json and script.md from one place. Run in the project folder."""
import json

d = json.load(open("research.raw.json"))
SAY = {"F01", "F03", "F09", "F10", "F11", "F13", "F14", "F16", "F17", "F18", "F21", "F27", "F28"}
POST = {"F06", "F08", "F20", "F23", "F30", "F35"}
SHOW = {"F15", "F04", "F33"}
for c in d["claims"]:
    if c["id"] == "F23":        # the year isn't in the quote; it lives in the caveat
        c["claim"] = "In a measured month, Old Faithful went off about every 93 minutes on average."
    c["approved"] = c["id"] in SAY | POST | SHOW and c["confidence"] != "low"
d["researched"] = ("researcher subagent + main-session fact-check, 2026-12-16 (main session re-opened the two NPS pages behind "
                   "244 F and 130 feet; the researcher matched every quote by script against the downloaded source)")
json.dump(d, open("research.json", "w"), indent=1, ensure_ascii=False)

L = []
TONE = {"hook": "hook", "rest": "question", "payoff": "payoff"}


def l(id, role, text, stress, direction, ideas, claims=(), link=None, caption=None, card=None):
    r = dict(id=str(id), role=role, tone=TONE.get(role, "explain"), text=text, caption=caption or text, stress=stress,
             direction=direction, ideas=ideas, claims=list(claims))
    if link:
        r["link"] = link
    if card:
        r["card"] = card
    L.append(r)


l(1, "hook", "This blast starts with hot water that can't boil yet. Something is holding it down.", ["can't boil yet", "holding it down"],
  "Quick and wide-eyed; land on \"can't boil yet\", then drop close and low for \"holding it down\".", 2, ["F09", "F10"])
l(2, "rest", "What could hold down water that hot?", ["that hot"], "A real question: slow, lift on \"that hot\", let it hang.", 0)
l(3, "parts", "Look under this geyser. There's a narrow pipe, full of water.", ["narrow pipe"],
  "Two beats, like lifting a lid; small voice on \"narrow\".", 1, ["F03"])
l(4, "mechanism", "Far below, hot rocks heat the water.", ["hot rocks"], "Low and steady, warm on \"hot rocks\".", 1, ["F01"], "L1")
l(5, "mechanism", "But the water above is heavy. It squashes bubbles, like books on a balloon.", ["heavy", "books on a balloon"],
  "Lean on \"heavy\"; a small smile on \"books on a balloon\".", 1, ["F09"], "L2")
l(6, "mechanism", "The deep water gets hotter than boiling, but doesn't boil yet.", ["hotter than boiling"],
  "Climb through \"hotter than boiling\", then flat and stubborn on \"doesn't boil yet\".", 1, ["F10"], "L2")
l(7, "evidence", "Inside Old Faithful, it can hit two hundred forty-four degrees.", ["two hundred forty-four"],
  "Slow down for the number and give each part its own weight.", 1, ["F11"],
  caption="Inside Old Faithful, it can hit 244 degrees.", card="244°F")
l(8, "rest", "So what sets it off?", ["sets it off"], "Hushed and quick, then hold the silence.", 0)
l(9, "mechanism", "A few bubbles rise, and push some water out.", ["push some water out"], "Light and playful; a shove on \"push some water out\".", 1, ["F13"], "L3")
l(10, "mechanism", "Now there's less weight pressing down.", ["less weight"], "Let go, like setting down a heavy bag.", 1, ["F14"], "L4")
l(11, "mechanism", "So some hot water turns to steam, deeper and deeper.", ["steam", "deeper and deeper"],
  "Snap \"turns\", then step down and down on \"deeper and deeper\".", 2, ["F16", "F17"], "L5")
l(12, "mechanism", "Steam needs hundreds of times more room. So up goes the water!", ["hundreds of times", "up"],
  "Swell through \"hundreds of times\"; a tiny stop, then launch \"up\".", 2, ["F18", "F17"], "L6")
l(13, "evidence", "Old Faithful shoots up about a hundred thirty feet.", ["hundred thirty feet"],
  "Proud, head back, looking up at it.", 1, ["F21"], caption="Old Faithful shoots up about 130 feet.", card="130 FEET")
l(14, "limit", "Soon it runs low on water or heat, and stops.", ["and stops"], "Let the energy drain out; full stop on \"stops\".", 1, ["F27"])
l(15, "limit", "Then the pipe refills, and heats up again.", ["heats up again"], "Calm, a slow breath in, a hint of trouble on \"again\".", 1, ["F28"])
l(16, "payoff", "A geyser is water, held down by water. Until a little spills out.", ["held down by water", "a little spills out"],
  "Slow and certain; stop; then quiet and sly on \"Until a little spills out\".", 1, ["F09", "F14"])
json.dump(dict(target_s=60, pauseScale=.5, heardNumbers={"244": "two hundred forty four", "130": "a hundred thirty"}, structure="unexpected-fact-cause-implication", lines=L,
               loops=[dict(kind="big", opens="1", closes="16"), dict(kind="mid", opens="8", closes="12", question="What sets it off?")]),
          open("pace.json", "w"), indent=1, ensure_ascii=False)

ch = [("L1", "hot rock heats the water deep in the pipe", ["F01"]),
      ("L2", "the weight of the water above stops the deep water boiling, so it gets hotter than boiling", ["F09", "F10"]),
      ("L3", "bubbles lift a little water out of the top", ["F13"]),
      ("L4", "less water above means less pressure below", ["F14"]),
      ("L5", "the hot water flashes to steam, and the boiling spreads down", ["F16", "F17"]),
      ("L6", "steam swells and throws the rest of the water out", ["F18", "F17"])]
fx = []
for c in d["claims"]:
    i = c["id"]
    o = "SAY" if i in SAY else "POST CAPTION" if i in POST else "SHOW" if i in SHOW else "CUT"
    fx.append(dict(claim=i, outcome=o, reason={"SAY": "on the chain or a stated qualification", "POST CAPTION": "true, off the chain",
                                              "SHOW": "the picture carries it", "CUT": "not needed, or sources disagree"}[o]))
json.dump(dict(
    structure="unexpected-fact-cause-implication",
    objective="After watching, the viewer can explain why deep geyser water gets hotter than boiling without boiling, and why losing a little water sets it off.",
    misconception="none", chain=[dict(id=a, link=b, claims=c) for a, b, c in ch], counterfactual=[],
    budget=dict(seconds=60, wpm=160, words=160), facts=fx,
    analogies=[dict(name="books on a balloon", card=[
        dict(part="a balloon trying to swell", real="a steam bubble trying to grow in the deep water", maps=True),
        dict(part="the stack of books pressing on it", real="the weight of the water above", maps=True),
        dict(part="take some books away and the balloon swells", real="some water spills out and the deep water can turn to steam", maps=True),
        dict(part="air is blown into a balloon from outside", real="the steam is made from the hot water itself", maps=False,
             breaks="nothing is pumped into a geyser; heat turns its own water to steam")],
        decision="narration", why="our own comparison (no source uses it); every step matches F09 and F14, and it also shows the trigger")],
    post_caption=sorted(POST), check_question="Why does spilling a little water set off the whole geyser?"),
    open("plan.json", "w"), indent=1, ensure_ascii=False)

sc = lambda *a: dict(zip(("specificity", "grounding", "promise", "honesty", "sound_off", "contiguity"), a))
pr = L[-1]["text"]
f9 = "The weight of all the water above keeps the deep water from boiling. (F09)"
f10 = "Deep in a geyser, water can get hotter than normal boiling and still be liquid. (F10)"
ver = [dict(id="H1", technique="counter-intuitive", spoken=L[0]["text"], card="none", facts=[f9, f10], promise=pr, scores=sc(2, 2, 2, 2, 1, 2)),
       dict(id="H2", technique="gap-question", spoken="Why does this quiet pool suddenly blast hot water at the sky?", card="WHY GEYSERS BLAST",
            facts=["Bubbles lift some water out of the top first. (F13)"], promise="A few bubbles rise, and push some water out.", scores=sc(2, 1, 2, 1, 2, 2)),
       dict(id="H3", technique="contradiction", spoken="This water is hotter than boiling. And it isn't boiling.", card="TOO HOT TO BE THIS CALM",
            facts=[f10, f9], promise="The deep water gets hotter than boiling, but doesn't boil yet.", scores=sc(2, 2, 1, 2, 1, 2))]
vis = [dict(id="V1", approach="subject-alive", frame0="A huge white column of water and steam already roaring into a deep blue sky, tiny toy visitors at its foot.",
            moves="The camera drops from the top of the column to its foot; on 'holding it down' the front of the ground is cut away and orange-hot water glows in the pipe below.", card_place="none (captions only)"),
       dict(id="V2", approach="familiar-seen-differently", frame0="A block of ground already cut open: a calm blue pool on top, orange-hot water trembling far below it.",
            moves="The hot water glows and shakes, and nothing comes out.", card_place="none"),
       dict(id="V3", approach="extreme-close-up", frame0="Inside the pipe: a steam bubble swelling, then being squashed flat by the water above it.",
            moves="It swells and is squashed again and again.", card_place="none")]
fit = {("H1", "V1"): ("The blast is on screen on the word 'blast', and the cutaway lands on 'holding it down'.", "Two places in five seconds."),
       ("H1", "V2"): ("Shows the hot, still water at once.", "Says 'this blast' with no blast in frame."),
       ("H1", "V3"): ("Shows the holding down.", "No context: nobody knows it is a geyser."),
       ("H2", "V1"): ("The blast is the question.", "The line says quiet pool while it already blasts."),
       ("H2", "V2"): ("The quiet pool is there.", "The hot water gives part of the answer away."),
       ("H2", "V3"): ("Shows the trigger's cause.", "The pool in the line isn't on screen."),
       ("H3", "V1"): ("Spectacular.", "Says it isn't boiling over a picture of boiling."),
       ("H3", "V2"): ("Exactly what the line says.", "Still and quiet: weak first second."),
       ("H3", "V3"): ("Shows why.", "Answers before the gap opens.")}
json.dump(dict(set="explainer", verbal=ver, visual=vis, matrix=[dict(verbal=a, visual=b, fit=x, risk=y) for (a, b), (x, y) in fit.items()],
               selected=json.load(open("film/hook-pick.json"))), open("hooks.json", "w"), indent=1, ensure_ascii=False)
print(sum(len(x["text"].split()) for x in L), "words")
open("script.md", "w").write("# How a geyser blasts\n\n| # | Spoken |\n|---|---|\n" + "".join(f"| {x['id']} | {x['text']} |\n" for x in L))
