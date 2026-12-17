"""research.raw.json -> research.json, plan.json, hooks.json, pace.json, script.md.  Run from the project folder."""
import json, os
d = json.load(open('research.raw.json'))
d['researched'] = "researcher subagent + main-session fact-check, 2026-12-18: all 37 quotes matched word for word in their live pages by film/check_quotes.py; F10 (our own sum) and F31 (reports only) not approved"
for q in d['questions']:
    if q['id'] == 'Q10': q['answer'] = ['F12', 'F25', 'F29']
RE = {'F01': 'The main camera in some iPhones has a seven-element lens: seven lenses in one stack.', 'F09': "Four electromagnets nudge a recent iPhone's sensor to keep the picture still.",
      'F15': 'For most photos, a 48MP iPhone sensor joins every four pixels into one large quad pixel.', 'F17': "Each pixel in a recent iPhone's main camera has a tiny lens and a color filter on top.",
      'F21': 'Some iPhone main cameras have 48 million pixels.', 'F22': "Each pixel in a Pro iPhone's main camera is 1.22 micrometers wide.", 'F23': "A Pro iPhone's light sensor is a little less than half an inch from corner to corner.",
      'F27': 'Apple says its Pro iPhone does up to 4 trillion operations per photo.', 'F37': 'One recent iPhone has six tiny blades that open and close to let in more or less light.'}
if not any(c['id'] == 'F38' for c in d['claims']):
    d['claims'].append(dict(id='F38', claim='The spec page that lists the seven-element main lens is the iPhone 14 Pro page.', quote='iPhone 14 Pro - Technical Specifications',
        source='iPhone 14 Pro Tech Specs, Apple Support, https://support.apple.com/en-us/111849', source_type='company page', accessed='2026-12-18', confidence='high',
        caveat='names the model for F01 and F21; the 14 Pro main camera is 48MP (same page: "48MP Main")', verification='primary'))
    next(q for q in d['questions'] if q['id'] == 'Q1')['answer'].append('F38')
for c in d['claims']:
    if c['id'] in RE: c['claim'] = RE[c['id']]          # the model named in the claim isn't in the quote: it stays in source and caveat
for c in d['claims']:
    c['approved'] = c['id'] not in {'F10', 'F31'}
json.dump(d, open('research.json', 'w'), indent=1, ensure_ascii=False)
L = []


def l(id, role, text, stress, act, ideas, claims=(), link=None, caption=None, tone=None, **kw):
    r = dict(id=str(id), role=role, tone=tone or {'hook': 'hook', 'payoff': 'payoff'}.get(role, 'explain'), text=text, caption=caption or text,
             stress=stress, direction=act, ideas=ideas, claims=list(claims))
    if link: r['link'] = link
    r.update(kw); L.append(r)


exec(open('film/lines.py').read())
st = 'unexpected-fact-cause-implication'
json.dump(dict(target_s=60, structure=st, lines=L, pauseScale=PAUSE, heardNumbers=HEARD, loops=LOOPS), open('pace.json', 'w'), indent=1, ensure_ascii=False)
ch = [('L1', 'a stack of lenses bends light from the duck into a small, upside-down picture on the chip', ['F01', 'F03', 'F11']),
      ('L2', 'current in a coil pushes against magnets and slides the lenses until the picture is sharp', ['F05', 'F06']),
      ('L3', 'the chip\'s millions of buckets collect the electricity that light knocks loose, and each amount becomes a number', ['F15', 'F18', 'F19', 'F20']),
      ('L4', 'a red, green or blue window over each bucket lets in one color, so each number now stands for a color', ['F12', 'F13', 'F33']),
      ('L5', 'the phone works out the colors each bucket missed from the buckets next door', ['F24'])]
say = {c for x in L for c in x['claims']}
post = {'F25', 'F26', 'F29', 'F30', 'F08', 'F14', 'F16', 'F22', 'F35', 'F37', 'F02', 'F07'}
show = {'F16', 'F17', 'F34', 'F36', 'F35', 'F14', 'F01', 'F22'}
why = {'SAY': 'on the chain or its evidence', 'SHOW': 'the picture carries it', 'POST CAPTION': 'true, off the chain', 'CUT': 'not needed at this length, or not approved'}
fx = []
for c in d['claims']:
    i = c['id']; o = 'SAY' if i in say else 'SHOW' if i in show else 'POST CAPTION' if i in post else 'CUT'
    fx.append(dict(claim=i, outcome=o, reason=why[o]))
json.dump(dict(structure=st, structure_why="the hook is a true fact that breaks the viewer's guess (a color camera's chip can't see color); the cause is the trip of the light; the implication is that color is rebuilt from numbers",
    objective="After watching, the viewer can explain how an iPhone camera turns light into a color photo.", misconception='none',
    chain=[dict(id=a, link=b, claims=c) for a, b, c in ch], counterfactual=[], budget=dict(seconds=60, wpm=160, words=160), facts=fx,
    analogies=[dict(name='buckets that catch light', card=[dict(part='a bucket fills up as more falls in', real='a pixel collects more freed electrons as more light hits it', maps=True),
                    dict(part='you can measure how full a bucket is', real='the charge is measured and turned into a number', maps=True),
                    dict(part='a bucket holds the thing that fell in', real='the light is used up; what is collected is the electric charge it set free', maps=False, breaks='the script says the buckets collect bits of electricity, not light')],
                    decision='narration', why="Nobel Prize page says 'small wells'; iFixit says 'bucket'; bucket is the word a child knows"),
               dict(name='colored windows', card=[dict(part='red glass lets red light through', real='a red filter passes red light', maps=True), dict(part='one window for one room', real='one filter over each pixel (blocks of four share a color)', maps=True),
                    dict(part='you can look out of a window', real='nobody looks through the filter; it only blocks the other colors', maps=False, breaks='the line says what it does: it lets in its own color')], decision='narration', why='plainer than "filter", and a child has seen colored glass')],
    post_caption=sorted(post - say - show), check_question="Why does the camera chip need tiny colored windows?"), open('plan.json', 'w'), indent=1, ensure_ascii=False)
txt = {c['id']: c['claim'] for c in d['claims']}
f = lambda i: f"{txt[i]} ({i})"
sc = lambda *a: dict(zip(('specificity', 'grounding', 'promise', 'honesty', 'sound_off', 'contiguity'), a))
pay = lambda role: next(x['text'] for x in reversed(L) if x['role'] == role)
by = {x['id']: x['text'] for x in L}
ver = [dict(id='H1', technique='contradiction', spoken=HOOKS[0], card='COLOR PHOTO. COLOR-BLIND CHIP.', facts=[f('F12'), f('F13')], promise=pay('payoff'), scores=sc(2, 2, 2, 2, 1, 2)),
       dict(id='H2', technique='counter-intuitive', spoken=HOOKS[1], card='IT LANDS UPSIDE DOWN', facts=[f('F11')], promise=next(x['text'] for x in L if 'upside' in x['text'] and x['role'] != 'hook'), scores=sc(2, 2, 2, 2, 2, 2)),
       dict(id='H3', technique='gap-question', spoken=HOOKS[2], card='WHY SO MANY WINDOWS?', facts=[f('F12'), f('F13')], promise=next(x['text'] for x in L if 'window' in x['text']), scores=sc(2, 2, 2, 2, 1, 1))]
vis = [dict(id='V1', approach='visual-contradiction', frame0='A phone stands on sunny grass, its screen showing a bright yellow duck; a finger is already coming down on the white button.', moves='The finger taps on "photos"; on "chip" the view whips through the phone to a bare chip where the same duck glows in plain gray.', card_place='none (captions only)'),
       dict(id='V2', approach='extreme-close-up', frame0="The phone's big glossy lens fills the frame, with the yellow duck mirrored in the glass and turning.", moves='The camera falls into the glass, past the lenses.', card_place='none'),
       dict(id='V3', approach='familiar-seen-differently', frame0='The camera hangs open in layers in front of the duck: cover, lenses, coil, magnets, chip, all drifting apart.', moves='The layers keep opening and a ray of light runs through them.', card_place='none')]
fit = {('H1', 'V1'): ("Color on 'photos', gray on 'chip': the picture makes the same contradiction as the words.", "Two places in three seconds; the whip must land clean."),
       ('H1', 'V2'): ("Dives to where the chip is.", "Nothing shows that the chip has no color."), ('H1', 'V3'): ("The chip can be seen.", "Reads as a parts list, not a contradiction."),
       ('H2', 'V1'): ("The duck on the chip could be shown upside down.", "The gray duck says something the words don't."), ('H2', 'V2'): ("The lens is where the flip happens.", "The mirrored duck in the glass is the right way up."),
       ('H2', 'V3'): ("The light can be followed to an upside-down duck.", "Gives the whole answer away in three seconds."), ('H3', 'V1'): ("The gray duck hints that color is missing.", "No windows in sight while the words name them."),
       ('H3', 'V2'): ("A close look invites the question.", "Windows are far too small to see here."), ('H3', 'V3'): ("The chip with its windows is in view.", "The windows are tiny among big parts.")}
h = dict(set='explainer', verbal=ver, visual=vis, matrix=[dict(verbal=a, visual=b, fit=x, risk=y) for (a, b), (x, y) in fit.items()])
if os.path.exists('film/hook_pick.json'): h['selected'] = json.load(open('film/hook_pick.json'))
json.dump(h, open('hooks.json', 'w'), indent=1, ensure_ascii=False)
print(sum(len(x['text'].split()) for x in L), 'words')
tn = {t['id']: t for t in json.load(open('../../lab/voice-picker/library/tones.json'))['tones']}
rows = ''.join(f"| {x['id']} | {x['text']} | {x['tone']}, {x.get('wpm', tn[x['tone']]['target_wpm'])} wpm | {', '.join(x['stress'])} | {x.get('pauseBeforeS', round(PAUSE * tn[x['tone']]['pause_before_s'], 2))} / {x.get('pauseAfterS', round(PAUSE * tn[x['tone']]['pause_after_s'], 2))} s | {x['direction']} | {x.get('pic', '')} |\n" for x in L)
open('script.md', 'w').write("# How an iPhone camera catches a picture\n\nVoice: Kokoro am_michael. Pauses are before / after the line.\n\n| # | Spoken | Tone, speed | Stress | Pauses | Acting note | Picture |\n|---|---|---|---|---|---|---|\n" + rows)
