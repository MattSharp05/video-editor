"""Writes research.json, plan.json, hooks.json, pace.json and script.md. Run from the project folder."""
import json
d = json.load(open('research.raw.json'))
nssl = "NOAA National Severe Storms Laboratory, Severe Weather 101: Lightning FAQ, https://www.nssl.noaa.gov/education/svrwx101/lightning/faq/"
d['claims'] = [c for c in d['claims'] if c['id'] != 'F35'] + [dict(id='F35', claim="Each point along a bolt makes its own shock wave and sound wave, so thunder is many sound waves added together.",
    quote="each point along the channel produces a shock wave and sound wave, so what you hear as thunder is actually an accumulation of multiple sound waves from the different portions of the lightning channel",
    source=nssl, source_type="other", accessed="2026-12-16", confidence="high", caveat="none", verification="primary",
    second_source=dict(title="Understanding Lightning: Thunder, National Weather Service", url="https://www.weather.gov/safety/lightning-science-thunder",
                       quote="you'll hear the sound created from the portions of the channel farther and farther away"))]
for c in d['claims']:
    if c['id'] == 'F22':
        c['claim'] = "Scientists have made the first pictures of thunder, built from its sound."
keep = {'F01','F02','F03','F04','F05','F06','F07','F08','F09','F10','F11','F12','F13','F14','F16','F18','F19','F21','F27','F29','F30','F32','F33','F34','F35'}
for c in d['claims']:
    c['approved'] = c['id'] in keep
for q in d['questions']:
    if q['id'] == 'Q5' and 'F35' not in q['answer']:
        q['answer'].append('F35')
d['researched'] = ("researcher subagent + main-session fact-check, 2026-12-16 (opened again by the main session: NSSL FAQ, NWS Thunder, NWS Melbourne, "
                   "NWS lightning temperature; the rest rests on the researcher's text match)")
json.dump(d, open('research.json', 'w'), indent=1, ensure_ascii=False)
L = []


def l(role, text, stress, direction, ideas, claims=(), link=None, caption=None, **kw):
    r = dict(id=str(len(L) + 1), role=role, tone={'hook': 'hook', 'rest': 'question', 'payoff': 'payoff'}.get(role, 'explain'), text=text,
             caption=caption or text, stress=stress, direction=direction, ideas=ideas, claims=list(claims), **kw)
    if link:
        r['link'] = link
    L.append(r)


l('hook', "A lightning bolt is only inches wide. So how can you hear it miles away?", ["inches wide", "miles away"],
  "Close and quick, shrink on \"inches wide\", then open right up on \"miles away\".", 2, ['F05', 'F21'])
l('misconception', "Thunder isn't clouds bumping together. It's air!", ["air"],
  "Wave the old idea off with a small smile; then pop \"air\".", 1, ['F10', 'F27', 'F29'])
l('parts', "These beads are air, around the bolt.", ["beads are air"],
  "Drop to a hush, like leaning over a magnifying glass.", 1, ['F05'])
l('mechanism', "Air in its path can get five times hotter than the Sun's surface. In millionths of a second!", ["five times hotter", "millionths"],
  "Build through \"five times hotter\"; then a fast, amazed snap on \"millionths\".", 2, ['F01', 'F04'], 'L1')
l('mechanism', "Hot air needs more room. With no time to spread, it pushes hard.", ["more room", "pushes hard"],
  "Open up on \"more room\"; stop dead on \"no time\"; lean your weight on \"pushes hard\".", 2, ['F06', 'F33'], 'L2')
l('rest', "Where does that push go?", ["push"], "A real question: slow, hushed, lift on \"go\", hold the silence.", 0)
l('mechanism', "It bursts out, slamming the air around it.", ["bursts out"],
  "Punch \"bursts\", then drive straight through \"slamming\".", 1, ['F08'], 'L3')
l('mechanism', "That squeezes the next bit, and the next. A shock wave, racing outward!", ["shock wave"],
  "Hand it along, each \"next\" a step further off; wide-eyed on \"shock wave\".", 1, ['F08'], 'L4')
l('mechanism', "Soon, it weakens into a sound wave. Boom! That's thunder.", ["Boom"],
  "Ease down into \"sound wave\", a beat, a big round \"Boom\", then plain and pleased.", 2, ['F09', 'F10'], 'L5')
l('rest', "But why does it rumble on and on?", ["rumble"], "Puzzled, stretch \"on and on\", leave it hanging.", 0, say="But why does it rumble... on, and on?")
l('mechanism', "A bolt can be miles long. Every bit booms, and far booms arrive later.", ["every bit", "later"],
  "Sweep up through \"miles long\"; slow a little and place \"later\" at the end.", 2, ['F14', 'F13', 'F35'], 'L6')
l('evidence', "Up close, the nearest boom can crack. Far away, booms blend into a rumble.", ["crack", "rumble"],
  "Snap \"crack\" short; let \"rumble\" roll out low.", 2, ['F12', 'F13', 'F35'])
l('limit', "Slow heat won't do it. Air just spreads out. No boom.", ["Slow heat", "No boom"],
  "Soft and unhurried, a small shake of the head on \"won't\"; a tiny shrug on \"No boom\".", 1, ['F34', 'F33'])
l('payoff', "Thunder starts when a thin line of air heats up so fast, it bursts. You can hear that huge push miles away.", ["so fast it bursts", "miles away"],
  "A beat before it, slow and sure; stop; then let \"miles away\" roll off.", 1, ['F10', 'F33', 'F05', 'F21'], wpm=146)
S_ = 'mystery-explanation-payoff'
json.dump(dict(target_s=60, pauseScale=.5, structure=S_, lines=L, loops=[dict(kind='big', opens='1', closes='14'),
          dict(kind='mid', opens='10', closes='11', question='Why does thunder rumble on and on?')]), open('pace.json', 'w'), indent=1, ensure_ascii=False)
ch = [('L1', 'the bolt heats a thin line of air to a huge heat in millionths of a second', ['F01', 'F04']),
      ('L2', 'the air has no time to spread, so its push shoots up', ['F06', 'F33']),
      ('L3', 'the squeezed hot air bursts outward into the air around it', ['F08']),
      ('L4', 'the squeeze is handed on from air to air: a wave', ['F08']),
      ('L5', 'the wave settles into an ordinary sound wave: thunder', ['F09', 'F10']),
      ('L6', 'every part of a miles-long bolt booms, and far parts arrive later', ['F14', 'F13', 'F35'])]
said = {c for x in L for c in x['claims']}
post = {'F12', 'F18', 'F19', 'F30', 'F32', 'F16', 'F11', 'F02'} - said
fx = []
for c in d['claims']:
    i = c['id']
    o = 'SAY' if i in said else 'POST CAPTION' if i in post else 'SHOW' if i in ('F07',) else 'CUT'
    fx.append(dict(claim=i, outcome=o, reason={'SAY': 'on the chain, the myth or the hook', 'POST CAPTION': 'true, off the chain', 'SHOW': 'the beads pack together',
                                               'CUT': 'not needed, or sources disagree'}[o]))
json.dump(dict(structure=S_, objective="After watching, the viewer can explain why a lightning bolt makes a boom, and why thunder can rumble on.",
    misconception="Thunder is clouds bumping together.", chain=[dict(id=a, link=b, claims=c) for a, b, c in ch], counterfactual=[],
    budget=dict(seconds=60, wpm=160, words=160), facts=fx,
    analogies=[dict(name='beads that stand for air', card=[dict(part='a bead', real='a small bit of air', maps=True), dict(part='beads pack together in front of the push', real='air is squeezed at the wave front', maps=True),
        dict(part='beads sit still with gaps between them', real='air is always moving and is everywhere', maps=False, breaks='the beads are a drawing, far bigger and calmer than real air')],
        decision='narration', why='named on screen and in the voice the first time, then carried by the picture')],
    post_caption=sorted(post), check_question='Why does lightning boom when slowly heated air does not?'), open('plan.json', 'w'), indent=1, ensure_ascii=False)
f5 = "The hot path of a lightning bolt is only inches wide or less. (F05)"
f21 = "You can usually hear thunder from about 10 miles away. (F21)"
pay, rum = L[13]['text'], L[10]['text']
sc = lambda *a: dict(zip(('specificity', 'grounding', 'promise', 'honesty', 'sound_off', 'contiguity'), a))
ver = [dict(id='H1', technique='contradiction', spoken=L[0]['text'], card='INCHES WIDE. HEARD FOR MILES.', facts=[f5, f21], promise=pay, scores=sc(2, 2, 2, 2, 1, 2)),
       dict(id='H2', technique='hidden-mechanism', spoken="This air just got five times hotter than the Sun's surface. It's about to burst.", card="HOTTER THAN THE SUN'S SURFACE",
            facts=["The air in a bolt can get about five times hotter than the surface of the Sun. (F01)", "The squeezed hot air bursts outward. (F08)"], promise=L[6]['text'], scores=sc(2, 2, 2, 2, 1, 2)),
       dict(id='H3', technique='everyday-explained', spoken="Why does thunder crack when it's close, but rumble when it's far away?", card='CRACK OR RUMBLE?',
            facts=["Close thunder sounds like a sharp crack, and faraway thunder sounds like a rumble. (F12)"], promise=rum, scores=sc(2, 2, 2, 2, 1, 1))]
vis = [dict(id='V1', approach='subject-alive', frame0="A bright bolt already burns between a glowing storm cloud and a dark hill beside a tiny lit farmhouse; raindrops hang almost still.",
            moves="A clear gold wave swells out from the bolt in slow motion, shoving the raindrops aside, until it reaches the house on 'miles away'.", card_place='none (captions only)'),
       dict(id='V2', approach='extreme-close-up', frame0="A white-hot thread of lightning fills the middle of the frame from top to bottom, blue beads of air packed on both sides.",
            moves="The nearest beads flash orange and are flung outward, piling into a gold wall.", card_place='none'),
       dict(id='V3', approach='dramatic-zoom', frame0="Mid-dive from high over a dark valley toward one thin bright bolt, the farmhouse a speck beside it.",
            moves="The camera keeps falling until the thread of light stands beside a fence post, no wider than the post.", card_place='none')]
fit = {('H1', 'V1'): ("Thin bolt, then the wave travels out on 'miles away'.", "The glow makes the bolt look wider than inches."),
       ('H1', 'V2'): ("The thread really looks thin.", "No sense of miles; beads are unnamed at frame 0."),
       ('H1', 'V3'): ("The fence post proves 'inches wide'.", "A dive is busy, and 'miles away' has no picture."),
       ('H2', 'V1'): ("The wave is the burst.", "It has burst already while the voice says about to."),
       ('H2', 'V2'): ("Heat and burst on the words.", "Gives away the answer in three seconds; unreadable without context."),
       ('H2', 'V3'): ("Dives to the hot air it names.", "Hot air itself is never seen."),
       ('H3', 'V1'): ("A near house to hear the crack.", "Only shows close, not far."),
       ('H3', 'V2'): ("None of crack or rumble is seen.", "Picture answers another question."),
       ('H3', 'V3'): ("Far to near in one move.", "Sound can't be seen; needs the voice.")}
sel = json.load(open('film/hook-pick.json')) if __import__('os').path.exists('film/hook-pick.json') else dict(verbal='H1', visual='V1', why='(judge to pick)', judge='pending')
json.dump(dict(set='explainer', verbal=ver, visual=vis, matrix=[dict(verbal=a, visual=b, fit=x, risk=y) for (a, b), (x, y) in fit.items()], selected=sel),
          open('hooks.json', 'w'), indent=1, ensure_ascii=False)
print(sum(len(x['text'].split()) for x in L), 'words')
open('script.md', 'w').write("# Why lightning makes thunder\n\n| # | Role | Spoken |\n|---|---|---|\n" + ''.join(f"| {x['id']} | {x['role']} | {x['text']} |\n" for x in L))
