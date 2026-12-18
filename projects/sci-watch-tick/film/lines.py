l('hook', "This watch hand stops five times a second. Those stops help the watch keep time.", ["stops", "keep time"], "Quick and bright, then land on \"stops\" as if it were bad news. Small smile on the second sentence.", 1, ['F25', 'F27', 'F49'])
l('mechanism', "There is no battery. You wind a long spring, and it tries to unwind.", ["no battery", "unwind"], "Plain on the first sentence. Turn the knob with your voice on \"wind\", then let \"unwind\" spring open.", 2, ['F48', 'F01', 'F02', 'F03'], 'L1', myth=True)
l('mechanism', "The spring turns gear after gear, so fast it would run down in moments.", ["gear after gear", "in moments"], "Let it roll along, one gear at a time, speeding up, then drop low on \"moments\" like a warning.", 2, ['F03', 'F10', 'F06'], 'L2')
l('mechanism', "So a tiny fork catches a tooth, and every gear stops.", ["tiny fork", "stops"], "Small voice on \"tiny fork\", then a firm full stop on \"stops\".", 2, ['F13', 'F27'], 'L3')
l('mechanism', "Then a swinging wheel bumps the fork and frees the gears.", ["swinging wheel", "frees"], "Swing into it, a light tap on \"bumps\", and let go on \"frees\".", 2, ['F14'], 'L4')
l('mechanism', "That tooth kicks the fork, and the kick keeps the wheel swinging.", ["kicks", "keeps the wheel swinging"], "Pleased, like showing a clever trade: a light kick, then let \"swinging\" sway.", 1, ['F15', 'F20'], 'L5')
l('mechanism', "The fork catches the gear again, and you hear a tick.", ["catches", "tick"], "Snap on \"catches\", then crisp and clean on \"tick\".", 1, ['F16', 'F22'], 'L5', speed=.78)
l('rest', "Each swing lets the gears move one small step.", ["one small step"], "Slower and lower, almost tiptoeing on \"one small step\".", 1, ['F17', 'F18'])
l('mechanism', "A hair-thin spring pulls the wheel back, so the swings keep a steady beat.", ["hair-thin", "steady beat"], "Soft and careful on \"hair-thin\", then even and steady, like the swing itself.", 2, ['F28', 'F29', 'F30', 'F41'], 'L6')
l('evidence', "Three hundred ticks move the orange hand around in one minute.", ["three hundred ticks", "one minute"], "Count it out with pride, and settle on \"one minute\".", 2, ['F24', 'F09'], caption="300 ticks move the orange hand around in one minute.", pauseAfterS=.5)
l('limit', "Even a good watch can gain or lose several seconds a day.", ["gain or lose"], "Honest and easy, a small shrug.", 1, ['F37'], speed=.81)
l('payoff', "So the spring pushes, and the wheel sets the beat. A watch keeps time because its gears keep stopping.", ["sets the beat", "keep stopping"], "A beat before it. Slow and sure, and drop on \"keep stopping\" like the end of a story.", 1, ['F20', 'F27'])
PAUSE = .55
LOOPS = [dict(kind='big', opens='1', closes='12'), dict(kind='mid', opens='8', closes='9', question='What keeps every step the same?')]
import os as _o
SELECTED = json.load(open('film/hook_pick.json')) if _o.path.exists('film/hook_pick.json') else {'verbal': 'H1', 'visual': 'V1', 'why': 'provisional', 'judge': 'pending'}
HOOKS = {
 "set": "explainer",
 "verbal": [
  {"id": "H1", "technique": "counter-intuitive", "spoken": "This watch hand stops five times a second. Those stops help the watch keep time.", "card": "STOPS 5 TIMES A SECOND",
   "facts": ["A watch with 18,000 beats an hour ticks five times a second. (F25)", "The escape wheel moves in small jumps and is stopped most of the time. (F27)"],
   "promise": "A watch keeps time because its gears keep stopping.",
   "scores": {"specificity": 2, "grounding": 2, "promise": 2, "honesty": 2, "sound_off": 1, "contiguity": 2}},
  {"id": "H2", "technique": "contradiction", "spoken": "The spring in this watch could run out in moments. It lasts more than a day.", "card": "MOMENTS OR A DAY",
   "facts": ["With only a wound spring and gears, the power would be gone in a few moments. (F06)", "A standard mechanical watch runs about 38 to 48 hours on one full wind. (F04)"],
   "promise": "So a tiny fork catches a tooth, and every gear stops.",
   "scores": {"specificity": 2, "grounding": 2, "promise": 1, "honesty": 2, "sound_off": 1, "contiguity": 1}},
  {"id": "H3", "technique": "hidden-mechanism", "spoken": "Every time this watch ticks, a tiny red jewel is catching a gear.", "card": "A JEWEL MAKES THE TICK",
   "facts": ["The loudest part of each tick comes when a tooth of the escape wheel lands on the fork's jewel and is stopped. (F22)"],
   "promise": "The fork catches the gear again, and you hear a tick.",
   "scores": {"specificity": 2, "grounding": 2, "promise": 2, "honesty": 2, "sound_off": 1, "contiguity": 2}}
 ],
 "visual": [
  {"id": "V1", "approach": "subject-alive", "frame0": "Low, close view across a teal watch face: the orange second hand is already jumping along its small ring in tiny steps, five a second.",
   "moves": "On 'stops' the camera drops through the dial and the last gear is seen jerking from stop to stop.", "card_place": "none (captions only)"},
  {"id": "V2", "approach": "extreme-close-up", "frame0": "Macro inside the watch: a violet gear with hooked teeth, stopped dead against a red jewel, then jumping on and stopping again.",
   "moves": "The gear jumps and stops five times a second.", "card_place": "none"},
  {"id": "V3", "approach": "familiar-seen-differently", "frame0": "The watch hangs in the air and its face is already lifting off, with gold gears, a blue swinging wheel and an orange spring running underneath.",
   "moves": "Face, hands and gears float apart in layers while everything keeps ticking.", "card_place": "none"}
 ],
 "matrix": [
  {"verbal": "H1", "visual": "V1", "fit": "A watch everyone knows, and its hand really stops and starts as the line says so.", "risk": "The steps are tiny; the fall through the dial must come by the word stops."},
  {"verbal": "H1", "visual": "V2", "fit": "The gear visibly stops on the word stops.", "risk": "Nobody can tell it is a watch in the first second."},
  {"verbal": "H1", "visual": "V3", "fit": "Opens the thing the line talks about.", "risk": "Everything moves at once, so the stopping is hard to see."},
  {"verbal": "H2", "visual": "V1", "fit": "The watch is running.", "risk": "No spring in the picture."},
  {"verbal": "H2", "visual": "V2", "fit": "Shows what holds the spring back.", "risk": "Gives the answer before the gap opens."},
  {"verbal": "H2", "visual": "V3", "fit": "The orange spring is among the layers.", "risk": "The spring is one part among many."},
  {"verbal": "H3", "visual": "V1", "fit": "The tick is seen on the hand.", "risk": "The jewel is out of sight."},
  {"verbal": "H3", "visual": "V2", "fit": "Jewel and gear meet on the words.", "risk": "Tells and shows the whole answer in one line, so nothing is left open."},
  {"verbal": "H3", "visual": "V3", "fit": "The jewel is in there somewhere.", "risk": "Too small to find among the layers."}
 ],
 "selected": SELECTED
}
