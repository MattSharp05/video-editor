"""research.raw.json -> research.json, plan.json, hooks.json, pace.json, script.md.  Run from the project folder."""
import json, os
d = json.load(open('research.raw.json'))
no = {'F19', 'F32', 'F43', 'F44', 'F45', 'F47'}                       # secondary or single press source, not needed
WORD = {'F26': 'Watches run at a few usual beat rates; the classic one is the slowest of them.', 'F24': 'A classic watch makes 300 beats a minute.', 'F25': 'A classic watch ticks five times a second.',
        'F19': 'On each beat the escape wheel turns through half of the 24-degree angle between two teeth.', 'F11': 'When 10 teeth of a big wheel have passed, its 10-leaf pinion has made one full turn.'}
for c in d['claims']:
    c['claim'] = WORD.get(c['id'], c['claim'])
    c['approved'] = c['id'] not in no
d['researched'] = ("researcher subagent + main-session fact-check, 2026-12-18 (27 claims quote TM 9-1575, Horopedia or COSC; the main session fetched those pages and "
                   "matched 26 quotes word for word; F14 has one OCR-garbled word corrected; the rest rests on the researcher)")
json.dump(d, open('research.json', 'w'), indent=1, ensure_ascii=False)
L = []


def l(role, text, stress, direction, ideas, claims=(), link=None, **kw):
    r = dict(id=str(len(L) + 1), role=role, tone=kw.pop('tone', {'hook': 'hook', 'rest': 'explain', 'payoff': 'payoff'}.get(role, 'explain')), text=text, caption=kw.pop('caption', text),
             stress=stress, direction=direction, ideas=ideas, claims=list(claims))
    if link:
        r['link'] = link
    r.update(kw)
    L.append(r)


exec(open('film/lines.py').read())

st = 'unexpected-fact-cause-implication'
json.dump(dict(target_s=60, structure=st, lines=L, pauseScale=PAUSE, heardNumbers={'5': 'five', '300': 'three hundred', '1': 'one'}, loops=LOOPS), open('pace.json', 'w'), indent=1, ensure_ascii=False)
ch = [('L1', 'a wound spring pushes to open again', ['F01', 'F02', 'F03']), ('L2', 'the push turns gear after gear', ['F03', 'F10']), ('L3', 'a fork blocks the last gear, so every gear stops', ['F13', 'F27']),
      ('L4', 'a swinging wheel bumps the fork and frees one tooth', ['F14']), ('L5', 'the freed tooth pushes back, and the fork catches the gear again', ['F15', 'F16', 'F20', 'F22']),
      ('L6', 'a hair-thin spring makes the swings take almost the same time', ['F28', 'F29', 'F30'])]
say = {c for x in L for c in x['claims']}
post = {'F04', 'F26', 'F34', 'F36', 'F38', 'F41', 'F23', 'F08', 'F18'} - say
show = {'F05', 'F12', 'F33', 'F46', 'F49', 'F42'} - say
why = {'SAY': 'on the chain, its evidence, or the limit', 'POST CAPTION': 'true, off the chain', 'SHOW': 'the picture can carry it', 'CUT': 'not needed at this length'}
fx = []
for c in d['claims']:
    i = c['id']
    o = 'SAY' if i in say else 'POST CAPTION' if i in post else 'SHOW' if i in show else 'CUT'
    fx.append(dict(claim=i, outcome=o, reason=why[o]))
json.dump(dict(structure=st, objective="After watching, the viewer can explain how a watch lets a wound spring's push out in equal little steps, and why all that stopping makes it keep time.", misconception='a watch runs on a battery (F48)',
    chain=[dict(id=a, link=b, claims=c) for a, b, c in ch], counterfactual=[dict(id='C1', link='with nothing in the way, the spring would spend its push in moments', claims=['F06'])],
    budget=dict(seconds=60, wpm=160, words=160), facts=fx,
    analogies=[dict(name='an orange glow for the push', card=[dict(part='the glow starts in the spring and runs along the gears', real="the spring's turning force passes from tooth to tooth", maps=True), dict(part='the glow reaches the last gear and waits there', real='the force keeps pressing on the blocked tooth', maps=True),
                    dict(part='the push can be seen, and it travels slowly', real='force is invisible and acts through the whole train almost at once', maps=False, breaks='colour and speed are ours; the post caption says so')], decision='on screen only', why='force cannot be seen; one colour from spring to hand lets the eye follow it')],
    post_caption=sorted(post), check_question='Why does a watch have to keep stopping its gears?'), open('plan.json', 'w'), indent=1, ensure_ascii=False)
json.dump(HOOKS, open('hooks.json', 'w'), indent=1, ensure_ascii=False)

o = ["# How a wind-up watch keeps time", "", "Every line is directed: how to say it, what to lean on, how fast, and the pause after. Kokoro `am_michael`.", "",
     "| # | Spoken | Tone | Lean on | Acting note | Aim (wpm) | Pause after (s) | Picture |", "|---|---|---|---|---|---|---|---|"]
pics = json.load(open('film/pictures.json')) if os.path.exists('film/pictures.json') else {}
wp, pa = {'hook': 162, 'explain': 160, 'payoff': 140}, {'hook': .25, 'explain': .3, 'payoff': .4}
for r in L:
    o.append(f"| {r['id']} | {r['text']} | {r['tone']} | {', '.join(r['stress'])} | {r['direction']} | {r.get('wpm', wp[r['tone']])} | {r.get('pauseAfterS', round(pa[r['tone']] * PAUSE, 2))} | {pics.get(r['id'], '')} |")
open('script.md', 'w').write('\n'.join(o) + '\n')
