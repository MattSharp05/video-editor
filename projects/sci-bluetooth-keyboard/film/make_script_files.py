"""research.raw.json -> research.json, plan.json, hooks.json, pace.json, script.md.  Run from the project folder."""
import json
d = json.load(open('research.raw.json'))
no = {'F03', 'F19', 'F22', 'F33', 'F34', 'F35', 'F36', 'F20', 'F28', 'F31'}
for c in d['claims']:
    c['approved'] = c['id'] not in no
    if c.get('source2'):
        c['second_source'] = c['source2']
d['researched'] = ("researcher subagent + main-session fact-check, 2026-12-16 (the quotes behind F01, F02, F06, F07, F12, F13, F14, F18, F21, "
                   "F26, F27 and F29 were matched by the main session in the original pages and PDFs; the rest rests on the researcher)")
for q in d['questions']:
    if not q['answer']:
        q['answer'] = 'not found'
json.dump(d, open('research.json', 'w'), indent=1, ensure_ascii=False)
L = []


def l(id, role, text, stress, direction, ideas, claims=(), link=None, caption=None, **kw):
    r = dict(id=str(id), role=role, tone={'hook': 'hook', 'rest': 'question', 'payoff': 'payoff'}.get(role, 'explain'), text=text,
             caption=caption or text, stress=stress, direction=direction, ideas=ideas, claims=list(claims))
    if link:
        r['link'] = link
    r.update(kw)
    L.append(r)


l(1, 'hook', "You press A. But the letter A never leaves your keyboard.", ["never leaves"], "Plain and quick on the press, a tiny stop, then lean in on \"never leaves\" like a secret.", 1, ['F06'], say="You press, A! But the letter, A, never leaves your keyboard.")
l(2, 'rest', "So what does it send instead?", ["instead"], "A real question: slower, lift on \"instead\", let it hang.", 0)
l(3, 'parts', "Under this key, a springy bit of metal almost touches another.", ["almost touches"], "Curious, like pointing with a pencil; small and careful on \"almost touches\".", 1, ['F05'])
l(4, 'parts', "Each key has its own spot on a wire grid.", ["own spot"], "Steady; set it down neatly on \"own spot\".", 1, ['F01'])
l(5, 'mechanism', "Push down, and the metal joins the wires. Electricity flows.", ["joins", "flows"], "Press on \"joins\", then let \"flows\" run.", 1, ['F01', 'F05'], 'L1')
l(6, 'mechanism', "A chip finds the spot: key number four.", ["number four"], "Brisk, like a quick search, then land flat and sure on \"number four\".", 2, ['F02', 'F07'], 'L2')
l(7, 'rest', "There's no cable. How does a four cross your desk?", ["no cable", "cross your desk"], "Firm on \"no cable\", then slow and puzzled, lift at the end.", 0, ['F07'])
l(8, 'mechanism', "A tiny radio sends four as ones and zeros, in quicker and slower wiggles.", ["ones and zeros", "quicker", "slower"], "Light; hurry \"quicker\", stretch \"slower\".", 2, ['F21', 'F07'], 'L3')
l(9, 'mechanism', "We made these invisible waves green. They spread at light speed.", ["green", "light speed"], "A smile on \"green\", then let it open out to \"light speed\".", 2, ['F23', 'F24', 'F25'], 'L4')
l(10, 'rest', "But other gadgets make waves too. Which are yours?", ["yours"], "Lower and busier, then a clean question on \"yours\".", 1, ['F37'])
l(11, 'mechanism', "A label marks your keyboard's messages. They're scrambled, but your computer knows the secret code.", ["label", "secret code"], "Calm and sure; hush a little on \"secret code\".", 2, ['F26', 'F27', 'F29', 'F32'], 'L5')
l(12, 'mechanism', "Inside is the four. Your computer checks its letter list, then types A.", ["letter list"], "Open it like a box, then tap out \"types A\".", 1, ['F12', 'F07'], 'L6')
l(13, 'evidence', "In France, that key is Q. Swap in a French list. Now four types Q!", ["four types Q"], "Playful, like showing a trick; pop the last \"Q\".", 1, ['F07', 'F12', 'F13', 'F14'])
l(14, 'limit', "Message lost? Your keyboard sends it again.", ["again"], "Easy and matter of fact, a small lift on \"lost\".", 1, ['F38'])
l(15, 'payoff', "So your keyboard sends numbers. Your computer turns them into letters.", ["numbers", "letters"], "A beat before it, slow and certain; drop on \"letters\".", 1, ['F06', 'F12'])
st = 'unexpected-fact-cause-implication'
json.dump(dict(target_s=60, structure=st, lines=L, pauseScale=.55, heardNumbers={'4': 'four'}, loops=[dict(kind='big', opens='1', closes='15'), dict(kind='mid', opens='7', closes='9', question='How does a four cross the desk with no wire?')]), open('pace.json', 'w'), indent=1, ensure_ascii=False)
ch = [('L1', 'pressing the key lets two metal contacts touch, so current can flow', ['F01', 'F05']), ('L2', 'the chip checks the grid, finds the crossing and gets the key\'s number, four', ['F02', 'F07']),
      ('L3', 'a radio sends the number as ones and zeros, by wiggling a little quicker or slower', ['F21', 'F06']), ('L4', 'the waves spread out through the room at light speed', ['F23', 'F25']),
      ('L5', 'the computer picks out its own keyboard by a label and unlocks the message with a shared secret', ['F26', 'F27', 'F29', 'F32']), ('L6', 'the computer looks the number up in its layout and types the letter', ['F12'])]
say = {c for x in L for c in x['claims']}
post = {'F15', 'F16', 'F17', 'F18', 'F10', 'F40', 'F30'}
show = {'F41', 'F11'}
fx = []
for c in d['claims']:
    i = c['id']
    o = 'SAY' if i in say else 'POST CAPTION' if i in post else 'SHOW' if i in show else 'CUT'
    fx.append(dict(claim=i, outcome=o, reason={'SAY': 'on the chain, its evidence, or the limit', 'POST CAPTION': 'true, off the chain', 'SHOW': 'the picture can carry it', 'CUT': 'not needed at this length, or true of one product only'}[o]))
json.dump(dict(structure=st, objective="After watching, the viewer can explain what a Bluetooth keyboard sends when you press a key, and how the computer turns it into a letter.", misconception='none',
    chain=[dict(id=a, link=b, claims=c) for a, b, c in ch], counterfactual=[], budget=dict(seconds=60, wpm=160, words=160), facts=fx,
    analogies=[dict(name='a label on a message', card=[dict(part='a label says which pair a parcel belongs to', real='the access address marks one connection', maps=True), dict(part='anyone can read a label', real='the address is sent in the open', maps=True),
                    dict(part='a parcel goes to one door', real='the radio waves reach every device nearby; the others ignore them', maps=False, breaks='nothing is delivered to one place, so the picture shows the waves reaching everyone')], decision='narration', why='"address" is the spec\'s own word; label is the simpler noun'),
               dict(name='green waves', card=[dict(part='rings opening from the antenna', real='radio waves spreading from the antenna', maps=True), dict(part='spacing of the rings', real='frequency a little higher for one, lower for zero', maps=True),
                    dict(part='green, slow and centimetres thick', real='invisible, at light speed, 12 cm long, and the change is far smaller', maps=False, breaks='colour, speed and the size of the change are ours; line 9 says the colour is made up')], decision='narration', why='radio cannot be seen; the line says so aloud')],
    post_caption=sorted(post), check_question='Why can the same key type an A on one computer and a Q on another?'), open('plan.json', 'w'), indent=1, ensure_ascii=False)
txt = {c['id']: c['claim'] for c in d['claims']}
f = lambda i: f"{txt[i]} ({i})"
sc = lambda *a: dict(zip(('specificity', 'grounding', 'promise', 'honesty', 'sound_off', 'contiguity'), a))
ver = [dict(id='H1', technique='counter-intuitive', spoken=L[0]['text'], card='A NEVER LEAVES', facts=[f('F06'), f('F12')], promise=L[-1]['text'], scores=sc(2, 2, 2, 2, 1, 2)),
       dict(id='H2', technique='almost-know', spoken="You tap keys all day with no wire. So how does your computer know which key?", card='NO WIRE. HOW?', facts=[f('F02'), f('F06')], promise=L[11]['text'], scores=sc(1, 2, 2, 1, 1, 2)),
       dict(id='H3', technique='hidden-mechanism', spoken="Press one key. A tiny radio inside starts calling out a number.", card='A RADIO IN HERE', facts=[f('F06'), f('F21')], promise=L[5]['text'], scores=sc(2, 2, 2, 2, 1, 1))]
vis = [dict(id='V1', approach='extreme-close-up', frame0='Low macro along wine-red keys with amber light glowing between them; a fingertip already coming down on the key marked A.', moves='The A key sinks and its letter flares.', card_place='none (captions only)'),
       dict(id='V2', approach='familiar-seen-differently', frame0='The whole keyboard hanging open in layers: keys, switches, plate, circuit board, all drifting apart.', moves='The layers keep opening and one green dot runs along the board.', card_place='none'),
       dict(id='V3', approach='unusual-framing', frame0='From under the A key, looking up: the glowing letter from below as the sky darkens with a giant fingertip.', moves='The finger lands and the whole ceiling drops.', card_place='none')]
fit = {('H1', 'V1'): ("The A is pressed as the voice says it.", "Nothing yet shows that the letter stays behind."), ('H1', 'V2'): ("Asks what is inside straight away.", "No press and no A on screen while the voice says so."),
       ('H1', 'V3'): ("The A looms over us and stays put.", "A letter seen from below is mirrored and slow to read."), ('H2', 'V1'): ("Finger and key match the habit.", "The missing wire can't be seen this close."),
       ('H2', 'V2'): ("Opens the thing the question asks about.", "Shows the works before the question ends."), ('H2', 'V3'): ("A fresh view of a habit.", "Hard to tell it is a keyboard in one second."),
       ('H3', 'V1'): ("One key, one press.", "The radio is out of sight."), ('H3', 'V2'): ("The radio can be seen among the layers.", "Tells the answer, a number, in the first line."), ('H3', 'V3'): ("Already inside, where the radio is.", "The antenna is nowhere in view.")}
h = dict(set='explainer', verbal=ver, visual=vis, matrix=[dict(verbal=a, visual=b, fit=x, risk=y) for (a, b), (x, y) in fit.items()])
try:
    h['selected'] = json.load(open('film/hook_pick.json'))
except FileNotFoundError:
    pass
json.dump(h, open('hooks.json', 'w'), indent=1, ensure_ascii=False)
print(sum(len(x['text'].split()) for x in L), 'words')
open('script.md', 'w').write("# How a Bluetooth keyboard sends a letter\n\n| # | Spoken |\n|---|---|\n" + ''.join(f"| {x['id']} | {x['text']} |\n" for x in L))
