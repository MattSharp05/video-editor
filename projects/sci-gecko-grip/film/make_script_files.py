"""research.json, plan.json, hooks.json, pace.json and script.md for sci-gecko-grip.  python3 film/make_script_files.py (from the project)"""
import json
d = json.load(open('research.raw.json'))
CUT = {'F11': 'minority view on two plastics; disputed (F12)', 'F09': 'no second source', 'F22': 'release rounds the measured stride rate',
       'F25': 'calculated, not measured', 'F29': 'no second source', 'F39': 'the paper says "may be"', 'F35': 'no second source; used only to check the gait'}
OPENED = {'F02', 'F03', 'F07', 'F15', 'F19', 'F24', 'F30', 'F31', 'F38'}
d['claims'].append({'id': 'F40', 'claim': "The hundreds of tiny tips on each hair make very close contact with the surface.",
    'quote': 'Each seta branches into hundreds of 200-nm spatulae that make intimate contact with a variety of surface profiles.',
    'source': 'Evidence for self-cleaning in gecko setae, Hansen & Autumn, PNAS 102:385-389 (2005), https://pmc.ncbi.nlm.nih.gov/articles/PMC544316/',
    'source_type': 'academic', 'accessed': '2026-12-16', 'confidence': 'high', 'caveat': 'Added after script review 1; quote read by the main session.', 'verification': 'primary'})
for c in d['claims']:
    if c['id'] == 'F38': c['claim'] = 'A tokay gecko can hold up its whole body with one toe.'
    if c['id'] == 'F06': c['claim'] = "The toes on a tokay gecko's four feet have about one billion of these tiny tips in all."
    c['approved'] = c['id'] not in CUT
    if c['id'] in OPENED:
        c['caveat'] = (c['caveat'] + ' ' if c['caveat'] != 'none' else '') + 'Quote re-read at the source by the main session.'
    s = c.pop('source2', None)
    if isinstance(s, dict) and s.get('url'):
        c['second_source'] = s
d['researched'] = "researcher subagent + main-session fact-check, 2026-12-16 (the main session re-read the abstracts or pages behind F02 F03 F07 F15 F19 F24 F30 F31 F38; the rest rests on the researcher's text match)"
d['excluded'] += [{'item': k + ' as a line', 'reason': v} for k, v in CUT.items()]
json.dump(d, open('research.json', 'w'), indent=1, ensure_ascii=False)

L = []
def l(id, role, text, stress, direction, ideas, claims=(), link=None, caption=None):
    r = dict(id=str(id), role=role, tone={'hook': 'hook', 'rest': 'question', 'payoff': 'payoff'}.get(role, 'explain'), text=text,
             caption=caption or text, stress=stress, direction=direction, ideas=ideas, claims=list(claims))
    if link: r['link'] = link
    L.append(r)

l(1, 'hook', "One toe can hold up this whole gecko. So how does its foot ever let go?", ["One toe", "let go"],
  "Quick and amazed, lean on \"one toe\"; then puzzled, a lift on \"let go\".", 2, ['F38'])
l(2, 'candidate', "What holds it? Not glue. Gecko feet can't make any.", ["Not glue"], "Curious lift, then brisk, like crossing it off a list.", 1, ['F14'])
l(3, 'candidate', "Not suction. Take away the air, and the foot still holds.", ["Not suction", "still holds"],
  "Cross off the second one; slow down and land on \"still holds\".", 1, ['F13'])
l(4, 'parts', "Look closer. Its toes have ridges, packed with tiny hairs.", ["ridges", "tiny hairs"],
  "Drop to a hush on \"look closer\", then point at each thing in turn.", 1, ['F01', 'F02'])
l(5, 'parts', "Each hair splits into hundreds of tinier tips.", ["hundreds"],
  "Going smaller and smaller; wonder on \"hundreds\".", 1, ['F04'])
l(6, 'mechanism', "Tips that tiny get incredibly close to the glass.", ["incredibly close"],
  "Soft and careful, narrowing in on \"incredibly close\".", 1, ['F40', 'F07'], 'L1')
l(7, 'mechanism', "That close, tip and glass pull on each other.", ["pull on each other"],
  "Like letting a friend in on it; lean on \"pull\".", 1, ['F07', 'F08'], 'L2')
l(8, 'mechanism', "That pull is tiny. But on four feet, about a billion add up.", ["about a billion"],
  "Shrug off the first half, then open up big on \"about a billion\".", 1, ['F06', 'F08'], 'L3')
l(9, 'mechanism', "But pressing isn't enough. A tiny slide lines up the tips, for ten times the grip.",
  ["tiny slide", "ten times the grip"], "Flat on \"isn't enough\", then push through \"slide\" and hit \"ten times the grip\".", 2, ['F17', 'F18'], 'L4')
l(10, 'rest', "So how does it ever take a step?", ["ever"], "A real question: ease off, lift at the end, let it hang.", 0)
l(11, 'mechanism', "Tilt one hair up off the glass. Past thirty degrees, its tips peel away.", ["Tilt", "peel away"],
  "Simple and clever; a tiny stop, then release on \"peel away\".", 1, ['F19', 'F31'], 'L5', "Tilt one hair up off the glass. Past 30 degrees, its tips peel away.")
l(12, 'mechanism', "Curling a toe back tilts its hairs, row after row.", ["Curling"],
  "Let the rhythm roll on \"row after row\".", 1, ['F20', 'F31'], 'L6')
l(13, 'limit', "One catch. On dry Teflon, the slick stuff on pans, geckos slip.", ["slip"],
  "Honest and a bit amused; let \"slip\" slide down.", 1, ['F26'])
l(14, 'payoff', "So a gecko's foot is a switch. Slide the hairs, it grips. Tilt them, it lets go.", ["switch", "grips", "lets go"],
  "A beat before it, slow and sure; two even halves, and drop on \"lets go\".", 1, ['F17', 'F19'])
L[0]['speed'] = .9
L[13]['wpm'] = 143
L[9]['say'] = 'So... how does it ever take a step?'
json.dump(dict(target_s=60, pauseScale=.5, structure='question-investigation-mechanism', lines=L,
               loops=[dict(kind='big', opens='1', closes='14'), dict(kind='mid', opens='10', closes='12', question='How does it take a step?')]),
          open('pace.json', 'w'), indent=1, ensure_ascii=False)

ch = [('L1', 'the split tips are small enough to get extremely close to the glass', ['F04', 'F05', 'F40']),
      ('L2', 'things that close pull on each other a little', ['F07', 'F08']),
      ('L3', 'about a billion tiny pulls add up', ['F06', 'F08']),
      ('L4', 'a tiny slide sets the hairs, so they grip over ten times harder', ['F17', 'F18']),
      ('L5', 'tilting a hair past about thirty degrees makes it let go', ['F19']),
      ('L6', 'curling the toes back tilts the hairs, row after row', ['F20', 'F31'])]
say = {c for x in L for c in x['claims']}
post = {'F15', 'F10', 'F24', 'F30', 'F21', 'F28', 'F27'}
show = {'F03', 'F05', 'F16', 'F32', 'F33', 'F34', 'F36'}
fx = []
for c in d['claims']:
    i = c['id']
    o = 'SAY' if i in say else 'POST CAPTION' if i in post else 'SHOW' if i in show else 'CUT'
    r = dict(claim=i, outcome=o, reason={'SAY': 'on the chain, rules out a wrong answer, or a stated limit', 'POST CAPTION': 'true, off the chain',
             'SHOW': 'the picture carries it', 'CUT': CUT.get(i, 'not needed for the objective')}[o])
    if i == 'F26': r['qualification'] = True
    fx.append(r)
json.dump(dict(structure='question-investigation-mechanism',
    objective="After watching, the viewer can explain why a gecko's foot sticks to glass and how it lets go.", misconception='none',
    chain=[dict(id=a, link=b, claims=c) for a, b, c in ch], counterfactual=[], budget=dict(seconds=60, wpm=160, words=160), facts=fx,
    analogies=[dict(name='a switch', card=[
        dict(part='two positions, on and off', real='hairs slid flat grip; hairs tilted up let go', maps=True),
        dict(part='a small movement flips it', real='a slide of thousandths of a millimetre, or a tilt past about 30 degrees', maps=True),
        dict(part='a light switch makes or breaks one contact', real='each hair sets or frees on its own, row after row', maps=False,
             breaks='the foot switches off in a wave, not all at once; the line before it shows that')],
        decision='narration', why='the film has just shown both positions, so the word only names them')],
    post_caption=sorted(post), check_question="What does a gecko do to its toe hairs to make them let go?"),
    open('plan.json', 'w'), indent=1, ensure_ascii=False)

C = {c['id']: c['claim'] for c in d['claims']}
fact = lambda *a: [f"{C[i]} ({i})" + (' 1 toe' if i == 'F38' else '') for i in a]
T = {x['id']: x['text'] for x in L}
sc = lambda *a: dict(zip(('specificity', 'grounding', 'promise', 'honesty', 'sound_off', 'contiguity'), a))
ver = [dict(id='H1', technique='contradiction', spoken=T['1'], card='ONE TOE HOLDS IT ALL', facts=fact('F38', 'F31'), promise=T['14'], scores=sc(2, 2, 2, 2, 2, 2)),
       dict(id='H2', technique='gap-question', spoken="How does a gecko walk up smooth glass with no glue and no suction?", card='NO GLUE. NO SUCTION.',
            facts=fact('F14', 'F13', 'F16'), promise=T['7'], scores=sc(2, 2, 2, 2, 1, 1)),
       dict(id='H3', technique='counter-intuitive', spoken="Press this gecko hair on glass, and it barely holds. Slide it, and it grips.", card='PRESS: NO. SLIDE: YES.',
            facts=fact('F17', 'F18'), promise=T['9'], scores=sc(2, 2, 2, 2, 1, 2))]
vis = [dict(id='V1', approach='apparent-impossibility', frame0='A spotted tokay gecko hangs off a window pane by the tip of one toe, body and tail swinging over a blurred evening garden.',
            moves='The body sways under the one toe; on "let go" the toe starts to curl and the other feet slap back on.', card_place='none (captions only)'),
       dict(id='V2', approach='extreme-close-up', frame0='One ridged toe pad fills the frame, pressed on the glass, seen through it; the ridges flush white where they touch.',
            moves='The ridges whiten one after another as the weight comes on.', card_place='none'),
       dict(id='V3', approach='unusual-framing', frame0="We are inside the window, looking out: a gecko's belly and four star-shaped feet walk straight up over the lens.",
            moves='Feet peel and slap on, one after the other.', card_place='none')]
fit = {('H1', 'V1'): ("The picture is the first sentence: one toe, whole gecko.", "Must look like gripping, not floating: the toe needs visible contact."),
       ('H1', 'V2'): ("Shows the toe that does the work.", "The whole gecko is out of frame, so nothing shows how much it holds."),
       ('H1', 'V3'): ("Feet letting go are in plain view.", "Four feet on the glass argue with the words one toe."),
       ('H2', 'V1'): ("Glass and no help in sight.", "It hangs while the voice says walk."),
       ('H2', 'V2'): ("Smooth glass and bare toe, close up.", "Could pass for a suction cup, which the words deny."),
       ('H2', 'V3'): ("It walks up glass exactly as asked.", "A familiar sight, less surprising at frame 0."),
       ('H3', 'V1'): ("Grip is the subject of both.", "Talks about a hair nobody can see yet."),
       ('H3', 'V2'): ("Press and slide could play on the pad.", "A single hair is not visible at this size."),
       ('H3', 'V3'): ("Feet press and slide as it walks.", "The words are about one hair, the picture about an animal.")}
try: sel = json.load(open('film/hook-pick.json'))
except FileNotFoundError: sel = dict(verbal='H1', visual='V1', why='draft, waiting for the judge', judge='none yet')
json.dump(dict(set='explainer', verbal=ver, visual=vis, matrix=[dict(verbal=a, visual=b, fit=x, risk=y) for (a, b), (x, y) in fit.items()], selected=sel),
          open('hooks.json', 'w'), indent=1, ensure_ascii=False)
open('script.md', 'w').write("# How a gecko walks up glass\n\n| # | Spoken |\n|---|---|\n" + ''.join(f"| {x['id']} | {x['text']} |\n" for x in L))
print(sum(len(x['text'].split()) for x in L), 'words')
