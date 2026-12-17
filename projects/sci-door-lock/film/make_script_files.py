"""research.raw.json -> research.json, plan.json, hooks.json, pace.json, script.md.  Run from the project folder."""
import json, os
d = json.load(open('research.raw.json'))
no = {'F11', 'F12', 'F14', 'F18', 'F21', 'F22', 'F23', 'F24', 'F25', 'F26', 'F29', 'F32'}
MATCHED = 'F01 F03 F04 F05 F06 F07 F09 F10 F13 F15 F16 F17 F20 F27 F28 F30 F31 F32 F33'.split()
d['claims'].append(dict(id='F33', claim="One sheet of copy paper is about 0.004 inch thick, so one small key step is about as thick as four sheets.",
    quote="20 lb copy paper typically has a thickness, or caliper, of about 0.004 inches (4 mils) per sheet. [with F19: \"increments of 0.015\"\"; four sheets]",
    source="Plotter Paper Guys, How thick is 20 lb copy paper?, https://answers.plotterpaperguys.com/6805359/How-thick-is-20-lb-copy-paper", source_type='other',
    accessed='2026-12-18', confidence='medium', caveat="Our arithmetic: .015 / .004 = 3.75, so say 'about'. One maker's keys (Schlage), so say 'on some keys'. Paper thickness varies a little.",
    verification='primary', second_source=dict(title='Shift Design, Paper Weight Guide', url='https://www.shiftdesignmn.com/guides/paper-weight-guide', quote='20 lb bond copy paper is about 4 pt: 0.004 in (0.10 mm).')))
WORD = {'F14': "Schlage numbers its notch depths 0 to 9.", 'F17': "Keys repeat: some locks of the same common type share the same key, though it is rare (about 30 in a million for one type).", 'F19': "On a Schlage key, one depth step is only 0.015 of an inch."}
for c in d['claims']:
    c['claim'] = WORD.get(c['id'], c['claim'])          # wording kept inside what the quote says
    c['approved'] = c['id'] not in no
d['researched'] = "researcher subagent + main-session fact-check, 2026-12-18 (quotes for " + ', '.join(MATCHED) + " matched by script in the downloaded pages and PDFs; the rest rests on the researcher)"
json.dump(d, open('research.json', 'w'), indent=1, ensure_ascii=False)
L = []


def l(role, tone, text, stress, direction, ideas, claims=(), link=None, **kw):
    r = dict(id=str(len(L) + 1), role=role, tone=tone, text=text, caption=kw.pop('caption', text), stress=stress, direction=direction, ideas=ideas, claims=list(claims))
    if link:
        r['link'] = link
    r.update(kw)
    L.append(r)


HOOKS = {'H1': ("Your lock has no brain, but it knows your key.", ["no brain", "knows"], "Bright and quick, like a fun riddle. Hit \"no brain\", wait a blink at the comma, then lean in on \"knows\"."),
         'H2': ("How does your front door know your key from your neighbor's?", ["your key", "neighbor's"], "Curious and quick. Lean on \"your key\", then lift on \"neighbor's\"."),
         'H3': ("When you push in your key, tiny pins jump inside the lock.", ["tiny pins", "jump"], "Hushed and quick, as if sharing something hidden. Make \"jump\" pop.")}
pick = json.load(open('film/hook_pick.json')) if os.path.exists('film/hook_pick.json') else {'verbal': 'H1'}
hk = HOOKS[pick['verbal']]
exec(open('film/lines.py').read())
st = 'mystery-explanation-payoff'
json.dump(dict(target_s=60, structure=st, lines=L, pauseScale=PAUSE, heardNumbers={'4': 'four', '1': 'one'}, loops=LOOPS), open('pace.json', 'w'), indent=1, ensure_ascii=False)
ch = [('L1', 'with no key, springs push the top pins into the plug, so it cannot turn', ['F04']), ('L2', 'the key slides in and its bumps lift the bottom pins', ['F05', 'F07']),
      ('L3', 'the right key leaves the top of every bottom pin level with the edge of the plug', ['F05', 'F06']), ('L4', 'nothing crosses the edge, so the plug turns and takes the bottom pins along', ['F27', 'F28', 'F05']),
      ('L5', 'a bar on the back of the plug turns too and moves the bolt', ['F10'])]
say = {c for x in L for c in x['claims']}
post = {'F13', 'F15', 'F31', 'F24', 'F25'} & {c['id'] for c in d['claims'] if c['approved']}
show = {'F02', 'F03', 'F28', 'F30'}
fx = []
for c in d['claims']:
    i = c['id']
    o = 'SAY' if i in say else 'POST CAPTION' if i in post else 'SHOW' if i in show else 'CUT'
    fx.append(dict(claim=i, outcome=o, reason={'SAY': 'on the chain, its evidence, or the limit', 'POST CAPTION': 'true, off the chain', 'SHOW': 'the picture can carry it', 'CUT': 'not needed at this length'}[o], **({'qualification': True} if i == 'F17' else {})))
json.dump(dict(structure=st, objective="After watching, the viewer can explain why only a key with the right bumps lets the lock turn, and how that turn moves the bolt.", misconception='none',
    chain=[dict(id=a, link=b, claims=c) for a, b, c in ch], counterfactual=[dict(id='C1', link='a wrong key leaves a pin too high or too low, and one is enough to block the plug', claims=['F07', 'F09'])],
    budget=dict(seconds=60, wpm=160, words=160), facts=fx,
    analogies=[dict(name='the lock knows and feels', card=[dict(part='knowing a friend by their shape', real='each pin is lifted by the height of the metal under it', maps=True), dict(part='feeling for bumps', real='the pins ride on the key and end up high or low', maps=True),
                    dict(part='someone who knows you', real='the lock can only test the bumps; any key with the same bumps works', maps=False, breaks='the lock has no idea whose key it is, which the last line says')], decision='narration', why='it is the everyday way to say it, and the payoff corrects it')],
    post_caption=sorted(post), check_question='Why does a key with one wrong bump fail to open the door?'), open('plan.json', 'w'), indent=1, ensure_ascii=False)
txt = {c['id']: c['claim'] for c in d['claims']}
f = lambda i: f"{txt[i]} ({i})"
sc = lambda *a: dict(zip(('specificity', 'grounding', 'promise', 'honesty', 'sound_off', 'contiguity'), a))
P = L[-1]['text']
ver = [dict(id='H1', technique='contradiction', spoken=HOOKS['H1'][0], card='NO BRAIN. KNOWS YOUR KEY.', facts=[f('F05'), f('F07')], promise=P, scores=sc(2, 2, 2, 1, 1, 2)),
       dict(id='H2', technique='gap-question', spoken=HOOKS['H2'][0], card='YOUR KEY OR THEIRS?', facts=[f('F07'), f('F05')], promise=P, scores=sc(2, 2, 2, 2, 1, 1)),
       dict(id='H3', technique='hidden-mechanism', spoken=HOOKS['H3'][0], card='PINS JUMP INSIDE', facts=[f('F02'), f('F05')], promise=next(x['text'] for x in L if x.get('link') == 'L2'), scores=sc(2, 2, 2, 2, 1, 2))]
vis = [dict(id='V1', approach='extreme-close-up', frame0='Macro on a shiny lock in a bright yellow door: a silver key with an orange head is already sliding towards the keyhole, sun on the metal.', moves='The key goes in and the bumps vanish one by one.', card_place='none (captions only)'),
       dict(id='V2', approach='unusual-framing', frame0='From inside the lock, looking out through the keyhole at a sunny street: the giant key tip is coming straight at us between gold walls, red pins hanging from the ceiling.', moves='The key rushes in under the pins and shoves them up.', card_place='none'),
       dict(id='V3', approach='familiar-seen-differently', frame0='The lock floats cut in half in front of a warm orange wall, five coloured stacks of pins bobbing inside.', moves='The key slides in and the stacks hop.', card_place='none')]
fit = {('H1', 'V1'): ("The lock and key are named and shown in the same second.", "A key going into a lock is an everyday sight; the colours must do the work."), ('H1', 'V2'): ("The lock's own view of a key it is about to check.", "Could take a moment to read as a lock from inside."),
       ('H1', 'V3'): ("Shows there is no brain in there, only pins.", "Shows the answer before the words open the gap."), ('H2', 'V1'): ("The front door is right there.", "The neighbor's key is missing."),
       ('H2', 'V2'): ("The lock looks at the key and wonders.", "No door or neighbor in view while the words name them."), ('H2', 'V3'): ("Opens the thing the question asks about.", "Gives the answer away."),
       ('H3', 'V1'): ("The push is shown as it is said.", "The jumping pins are out of sight."), ('H3', 'V2'): ("The pins jump right over our heads on the word.", "The busiest first second of the nine."), ('H3', 'V3'): ("The pins hop on the word.", "No door, so the place is unclear.")}
h = dict(set='explainer', verbal=ver, visual=vis, matrix=[dict(verbal=a, visual=b, fit=x, risk=y) for (a, b), (x, y) in fit.items()])
if 'visual' in pick:
    h['selected'] = pick
json.dump(h, open('hooks.json', 'w'), indent=1, ensure_ascii=False)
print(sum(len(x['text'].split()) for x in L), 'words')
t = {x['id']: x for x in json.load(open('../../lab/voice-picker/library/tones.json'))['tones']}
open('script.md', 'w').write("# How a door lock knows its own key\n\nVoice: Kokoro am_michael. Every line is directed here; `pace.json` carries the same notes to the voice step.\nStress words are gold in the captions. Pauses are in seconds.\n\n"
    "| # | Spoken | Tone | Lean on | Speed (words a minute) | Pause before / after | Acting note |\n|---|---|---|---|---|---|---|\n" +
    ''.join(f"| {x['id']} | {x['text']} | {x['tone']} | {', '.join(x['stress'])} | {x.get('wpm', t[x['tone']]['target_wpm'])} | {x.get('pauseBeforeS', 0)} / {x.get('pauseAfterS', 0.2)} | {x['direction']} |\n" for x in L))
