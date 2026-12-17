"""Writes research.json, plan.json, hooks.json, pace.json and script.md. Run from the project folder."""
import json
d = json.load(open('research.raw.json'))
d['topic'] = 'How a stone arch stands with no glue, and what happens when one stone goes'
PICK = json.load(open('film/hook-pick.json')) if __import__('os').path.exists('film/hook-pick.json') else {'verbal': 'H3', 'visual': 'V1', 'why': 'not judged yet', 'judge': 'pending'}
OWN = "Our own computer test, projects/sci-stone-arch/film/sim/results.md (Physika 0.2.1 in Blender 5.3.1)"
def own(i, claim, quote, caveat):
    return dict(id=i, claim=claim, quote=quote, source=OWN, source_type="other", accessed="2026-12-17", confidence="high", caveat=caveat, verification="primary")
d['claims'] += [
    dict(id='F45', claim="The wedge shape of the stones makes them hold each other in place and stops them slipping.",
         quote="The wedge-shaped blocks, called voussoirs, hold each other firmly in place and prevent each other from slipping.",
         source="Arches and Vaults, ARTH 109 course page, SUNY Oneonta, https://www.oneonta.edu/faculty/farberas/arth/arth109/Arch_Vaults.html",
         source_type="other", accessed="2026-12-17", confidence="high", caveat="Friction helps too (F06).", verification="primary"),
    own('F41', "In our computer test, pulling a side stone brought the arch down.",
        "| Pull stone 7, 8, 9, 10 or 11 (between top and foot) | 1.9-2.4 | 99 | 3-13 | 82-323 | Falls, all five |",
        "A simulation, one arch shape. Say 'our computer test' aloud. The foot stone itself (12) only settled. Some stones near the feet stay up."),
    own('F42', "In the same test, pulling the top stone did not bring the arch down: the two sides leaned in and locked together.",
        "| Pull the top stone | 2.6 | 99 | 5 | 98 | Halves drop 0.4 m, meet 0.6 s later and hold; one corner breaks off |",
        "A simulation, one arch shape. Never present it as what every arch does."),
    own('F43', "With a thinner arch, pulling the top stone did bring it down.",
        "| Ring 0.3 m instead of 0.6 m, pull the top stone (used in the film) | 2.4 | 98 | 8 | 326 | Falls |", "A simulation. Wider gaps (fewer stones) also fell."),
    own('F44', "In our computer test the loose stones stood by themselves with no glue.",
        "| Nothing pulled, stone blocks (9,200 kg each) | 2.3 | 106 | 0 | 0 | Stands 7 s; nothing moves 0.1 mm |", "A simulation; friction 0.5 slid apart."),
]
SAY = {'F02', 'F07', 'F08', 'F16', 'F19', 'F24', 'F26', 'F41', 'F42', 'F43'}
SAY |= {'F44', 'F45'}
if PICK['verbal'] != 'H1': SAY -= {'F07', 'F08'}
SHOW = {'F03': 'the gold line stays inside the stones', 'F06': 'stones grip, none slides', 'F44': 'the arch on screen is the simulated one', 'F34': 'the arch is drawn thick enough'}
POST = {'F07', 'F08', 'F31', 'F30', 'F29', 'F28', 'F15', 'F39', 'F35', 'F38'}
for c in d['claims']:
    c['approved'] = c['id'] in SAY | set(SHOW) | POST
    if 'Ochsendorf25710' in c['source']:
        c['caveat'] += ' Thesis server was down for the main session (503); rests on the researcher\'s text match.'
        c['confidence'] = 'medium'
    if c['id'] == 'F19':
        c['second_source'] = dict(title='Arches and Vaults, SUNY Oneonta', url='https://www.oneonta.edu/faculty/farberas/arth/arth109/Arch_Vaults.html',
                                  quote='the lateral thrust of the arches at the end must finally be counteracted by the sheer mass of an abutment')
    if c['id'] == 'F08':
        c['claim'] = "Segovia's aqueduct in Spain was built by the Romans, probably in the early 2nd century AD."
d['questions'].append(dict(id='Q8', question='What happens in a simulation when one loose stone is pulled?', answer=['F41', 'F42', 'F43', 'F44']))
d['researched'] = ("researcher subagent + main-session fact-check, 2026-12-17 (opened again: Block et al. 2006, Segovia tourist office, Oneonta, Prusias study; "
                   "Cambridge thesis unavailable; other pages rest on the researcher's text match)")
json.dump(d, open('research.json', 'w'), indent=1, ensure_ascii=False)

L = []
def l(role, text, stress, direction, ideas, claims=(), link=None, caption=None, **kw):
    r = dict(id=str(len(L) + 1), role=role, tone={'hook': 'hook', 'rest': 'question', 'payoff': 'payoff'}.get(role, 'explain'), text=text,
             caption=caption or text, stress=stress, direction=direction, ideas=ideas, claims=list(claims), **kw)
    if link: r['link'] = link
    L.append(r)
HOOKS = {
 'H1': ("This old Roman arch in Spain has no glue. But it stands!", ["no glue", "stands"], ['F07']),
 'H2': ("Pull out this arch's top stone. It might not fall!", ["top stone", "might not fall"], ['F42']),
 'H3': ("This stone arch has no glue. So why doesn't it fall down?", ["no glue", "fall down"], ['F44'])}
t, st, cl = HOOKS[PICK['verbal']]
l('hook', t, st, "Lean in, half a smile, as if daring them to look closer; land both stressed ideas.", 1, cl)
l('misconception', "You might think the top stone holds it up. But no stone does it alone.", ["top stone", "alone"],
  "Agree kindly on the first half, then shake your head and set \"alone\" down firmly.", 1, ['F26', 'F16'])
l('parts', "Each stone is a wedge. Wide at the top, narrow at the bottom.", ["wedge"],
  "Quieter, as if holding one up between you; draw out \"wide\", pinch \"narrow\".", 1, ['F45'])
l('mechanism', "Its weight pulls it down. But it jams between its neighbours.", ["weight", "jams"],
  "Sink a little on \"down\"; stop it dead on \"jams\".", 1, ['F45'], 'L1', say="Its weight pulls it down. But it jams between its neighbors.")
l('mechanism', "It pushes on them, and they push back. That's a squeeze!", ["push back", "squeeze"],
  "Press into \"pushes\"; answer it, just as strong, on \"push back\"; name the squeeze with a grin.", 1, ['F02'], 'L2')
l('mechanism', "The squeeze passes from stone to stone, down both sides.", ["stone to stone", "both sides"],
  "Let it travel: even steps on \"stone to stone\", then slide down.", 1, ['F02'], 'L3')
l('mechanism', "At the ends, the squeeze pushes outward. Heavy blocks stop them sliding apart.", ["outward", "heavy blocks"],
  "Open out on \"outward\"; plant \"heavy blocks\" like setting them down.", 2, ['F19'], 'L4')
l('rest', "So what if one stone goes missing?", ["missing"], "Mischievous and slow; lift on \"missing\", then let it hang.", 0)
l('mechanism', "The squeeze can't cross a gap. We tested this arch on a computer.", ["gap", "computer"],
  "Firm on \"gap\"; then brighten, rolling up your sleeves.", 2, ['F24', 'F44'], 'L5')
l('evidence', "First, we pulled a side stone. Crash!", ["side stone", "Crash"],
  "Calm set-up, a short held breath, then a big round \"Crash\".", 1, ['F41'])
l('evidence', "We rebuilt it, and pulled the top one. The sides leaned in, closed the gap, and held!", ["top one", "held"],
  "Expect the same again; slow down on \"leaned in\"; then real surprise on \"held\".", 2, ['F42'])
l('limit', "That doesn't always work. When the arch was thinner, it fell.", ["thinner"],
  "Honest and level, a small shake of the head, no drama.", 1, ['F43'])
l('payoff', "So an arch can stand with no glue. Its weight squeezes the stones, and the blocks hold them in.", ["no glue", "weight squeezes", "blocks"],
  "A beat first. Slow and sure; give each stressed idea its own step, and settle on \"hold them in\".", 1, ['F02', 'F19'])
S_ = 'mystery-explanation-payoff'
json.dump(dict(target_s=60, pauseScale=.5, structure=S_, lines=L, loops=[dict(kind='big', opens='1', closes='13'),
          dict(kind='mid', opens='8', closes='11', question='What happens if one stone goes missing?')]), open('pace.json', 'w'), indent=1, ensure_ascii=False)
links = [("L1", "each wedge is too wide to drop through, though its weight pulls it down", ['F45']), ("L2", "so it pushes on its neighbours and they push back", ['F02']),
         ("L3", "the squeeze passes from stone to stone down both sides", ['F02', 'F03']), ("L4", "the ends push outward as well as down and must be held", ['F19']),
         ("L5", "a gap breaks the path of the squeeze", ['F24'])]
facts = []
for c in d['claims']:
    i = c['id']
    o, r = (('SAY', 'on the chain, the hook, the test or the payoff') if i in SAY else ('SHOW', SHOW[i]) if i in SHOW else
            ('POST CAPTION', 'true, off the chain') if i in POST else ('CUT', 'not needed for the objective, or rests on a source not opened twice'))
    f = dict(claim=i, outcome=o, reason=r)
    if i in ('F43',): f['qualification'] = True
    facts.append(f)
json.dump(dict(structure=S_, objective="After watching, the viewer can explain how an arch stands with no glue, and why a missing stone can bring it down.",
    misconception="The top stone holds the whole arch up.", chain=[dict(id=a, link=b, claims=c) for a, b, c in links], counterfactual=[],
    budget=dict(seconds=60, wpm=160, words=160), facts=facts, analogies=[], post_caption=sorted(POST),
    check_question="Why can an arch stand without glue, and why is a gap a problem?"), open('plan.json', 'w'), indent=1, ensure_ascii=False)
pay, caught = L[-1]['text'], L[10]['text']
sc = lambda *a: dict(zip(("specificity", "grounding", "promise", "honesty", "sound_off", "contiguity"), a))
cw = {c['id']: f"{c['claim']} ({c['id']})" for c in d['claims']}
V = [dict(id='V1', approach='familiar-seen-differently', frame0="A toy exploded view: the whole arch and both end blocks, thirteen wedge stones with small even gaps between them, already closing.",
          moves="Every gap is shut by the end of 'no glue'; the arch then stands still through the question.", card_place='none (captions only)'),
     dict(id='V2', approach='subject-alive', frame0="The arch fills the frame; its top stone is already sliding out towards us, lit gold.",
          moves="The stone clears the arch and the two sides start to lean. Cut before the outcome.", card_place='none'),
     dict(id='V3', approach='unusual-framing', frame0="A tall Roman-style arch seen from below, its wedge stones already easing apart along their joints, sky between them.",
          moves="The stones drift apart so you see nothing joins them, then snap home.", card_place='none')]
M = [('H1','V1',"Loose stones prove 'no glue'.","A single toy arch isn't the Roman one the line names."),('H1','V2',"None: a stone leaves as the line says they still stand.","Picture fights the words."),
     ('H1','V3',"Roman arch, visible joints, then solid on 'still stand'.","Needs a convincing aqueduct in the first second."),
     ('H2','V1',"Shows separate stones.","Nothing is pulled, so the claim has no picture."),('H2','V2',"The stone slides out as it is named.","Viewer may expect the outcome at once."),
     ('H2','V3',"Every stone moves.","Hides which stone is the top one."),
     ('H3','V1',"Gaps close on 'no glue' and the arch holds: the question is visible.","Floating stones could look like magic if held too long."),
     ('H3','V2',"Threatens the fall the line asks about.","Starts the test before the question."),('H3','V3',"Open joints show there's no glue.","Two ideas, Roman and glue, at once.")]
json.dump(dict(set='explainer', verbal=[
    dict(id='H1', technique='contradiction', spoken=HOOKS['H1'][0], card='NO GLUE. STILL STANDING.', facts=[cw['F07']], promise=pay, scores=sc(2,2,2,1,1,1)),
    dict(id='H2', technique='counter-intuitive', spoken=HOOKS['H2'][0], card='PULL THIS STONE. NO CRASH?', facts=[cw['F42']], promise=caught, scores=sc(2,2,1,2,1,2)),
    dict(id='H3', technique='gap-question', spoken=HOOKS['H3'][0], card='NO GLUE. WHY NO CRASH?', facts=[cw['F44']], promise=pay, scores=sc(2,2,2,2,1,2))],
    visual=V, matrix=[dict(verbal=a, visual=b, fit=c, risk=e) for a, b, c, e in M], selected=PICK), open('hooks.json', 'w'), indent=1, ensure_ascii=False)
open('script.md', 'w').write("# How a stone arch stands with no glue\n\n| # | Role | Spoken |\n|---|---|---|\n" + ''.join(f"| {x['id']} | {x['role']} | {x['text']} |\n" for x in L))
open('film/retell-script.txt', 'w').write('\n'.join(x['text'] for x in L) + '\n')
print(sum(len(x['text'].split()) for x in L), 'words')
