"""research.raw.json -> research.json, plan.json, hooks.json, pace.json, script.md.  Run from the project folder.  The words live here."""
import json
import os
d = json.load(open('research.raw.json'))
no = {'F08', 'F18', 'F31', 'F32', 'F40', 'F42', 'F44'}          # thin or medium evidence: never said or shown
fix = {'F08': "One joystick part turns up in several brands' controllers.", 'F16': "Sony's last-generation controller reports each stick direction as a number from 0 to 255, with 128 as the middle.",
       'F18': "That controller sends its readings every few milliseconds.", 'F19': "Older Xbox controllers read the sticks and sent the result every few milliseconds.",
       'F28': "In an older Xbox controller, the left motor has the heavier weight and the right motor has the lighter one.", 'F33': "Sony's newest controller does not use the old rumble: Sony replaced it with a newer kind of feedback.",
       'F36': "Some controllers use another magnet sensor, called TMR, in their sticks."}
for c in d['claims']:
    c['claim'] = fix.get(c['id'], c['claim'])            # a model number in a claim must be in its quote
    c['approved'] = c['id'] not in no and c.get('confidence') != 'low'
d['researched'] = ("researcher subagent + main-session fact-check, 2026-12-18 (the main session matched the quotes behind F01-F06, F11, F15, F16, F22, F23, "
                   "F25-F29, F33-F35, F37, F41 and F44 in the original pages; F09, F10 and F21 blocked a second fetch and rest on the researcher)")
for q in d['questions']:
    if not q['answer']:
        q['answer'] = 'not found'
json.dump(d, open('research.json', 'w'), indent=1, ensure_ascii=False)
L = []


def l(role, text, stress, direction, ideas, claims=(), link=None, tone=None, wpm=None, **kw):
    r = dict(id=str(len(L) + 1), role=role, tone=tone or {'hook': 'hook', 'payoff': 'payoff'}.get(role, 'explain'), text=text,
             caption=kw.pop('caption', text), stress=stress, direction=direction, ideas=ideas, claims=list(claims))
    if link:
        r['link'] = link
    if wpm:
        r['wpm'] = wpm
    r.update(kw)
    L.append(r)


sc = lambda *a: dict(zip(('specificity', 'grounding', 'promise', 'honesty', 'sound_off', 'contiguity'), a))
exec(open('film/lines.py').read())
st = 'mystery-explanation-payoff'
json.dump(dict(target_s=60, structure=st, lines=L, pauseScale=.60, loops=LOOPS), open('pace.json', 'w'), indent=1, ensure_ascii=False)
say = {c for x in L for c in x['claims']}
post = {'F07', 'F09', 'F10', 'F12', 'F13', 'F33', 'F34', 'F35', 'F37', 'F38', 'F39'} - say
show = {'F03', 'F05', 'F06', 'F11', 'F16', 'F21', 'F41'} - say
why = {'SAY': 'on the chain, its evidence, or the limit', 'POST CAPTION': 'true, off the chain', 'SHOW': 'the picture can carry it', 'CUT': 'not needed at this length, thin evidence, or true of one product only'}
fx = []
for c in d['claims']:
    i = c['id']
    o = 'SAY' if i in say else 'POST CAPTION' if i in post else 'SHOW' if i in show else 'CUT'
    fx.append(dict(claim=i, outcome=o, reason=why[o], **({'qualification': True} if i in QUAL else {})))
json.dump(dict(structure=st, objective="After watching, the viewer can explain how a game controller turns a push of the thumb into a number, and how the game makes it shake back.",
    misconception='none', chain=CHAIN, counterfactual=[], budget=dict(seconds=61, wpm=160, words=163), facts=fx, analogies=ANALOGIES,
    post_caption=sorted(post), check_question='Who decides that the controller should shake, and which part does the shaking?'), open('plan.json', 'w'), indent=1, ensure_ascii=False)
txt = {c['id']: c['claim'] for c in d['claims']}
f = lambda i: f"{txt[i]} ({i})"
for v in VERBAL:
    v['facts'] = [f(i) for i in v['facts']]
h = dict(set='explainer', verbal=VERBAL, visual=VISUAL, matrix=MATRIX)
if os.path.exists('film/hook_pick.json'):
    h['selected'] = json.load(open('film/hook_pick.json'))
json.dump(h, open('hooks.json', 'w'), indent=1, ensure_ascii=False)
m = {}
if os.path.exists('vo/direction.json'):
    m = {x['id']: x for x in json.load(open('vo/direction.json'))['lines']}
out = ["# Script: how a game controller feels your thumb and shakes back", "", f"{sum(len(x['text'].split()) for x in L)} words. Voice: Kokoro `am_michael`. Bold = stressed (gold in the captions).", ""]
out += ["| # | Role / tone | Spoken line | Voice direction | Speed and pauses | Picture |", "|---|---|---|---|---|---|"]
for x in L:
    t = x['text']
    for s in x['stress']:
        t = t.replace(s, f"**{s}**", 1)
    v = m.get(x['id'])
    pa = f"{v['wpm']} wpm (speed {v['speed']}), {v['pauseBeforeS']} s before, {v['pauseAfterS']} s after" if v else f"aim {x.get('wpm', 'tone')} wpm"
    out.append(f"| {x['id']} | {x['role']} / {x['tone']} | {t} | {x['direction']} | {pa} | {PICTURE[int(x['id']) - 1]} |")
open('script.md', 'w').write("\n".join(out) + "\n")
print(len(L), 'lines', sum(len(x['text'].split()) for x in L), 'words')
