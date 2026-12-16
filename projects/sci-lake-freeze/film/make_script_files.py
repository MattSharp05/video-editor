"""research.raw.json + the lines below -> research.json, plan.json, hooks.json, pace.json, script.md (run from the project folder)."""
import json
d = json.load(open('research.raw.json'))
keep = {'F01','F02','F03','F04','F05','F06','F07','F08','F09','F10','F11','F14','F15','F16','F17','F18','F19','F20','F21','F22','F25','F27','F28','F29','F30'}
for c in d['claims']:
    c['approved'] = c['id'] in keep
C = {c['id']: c for c in d['claims']}
q, s2 = C['F01'], C['F01']['second_source']      # the page that prints plain "39 degrees" goes first
if '39.2' in q['quote']:
    q['second_source'] = dict(title='Water Density, USGS', url='https://www.usgs.gov/water-science-school/science/water-density', quote=q['quote'])
    q['quote'], q['source'] = s2['quote'], 'Pond Turnover, Missouri Department of Conservation, ' + s2['url']
C['F04']['claim'] = 'The sinking stops when the lake reaches the temperature where water is heaviest; after that, colder water stays on top.'
C['F12']['claim'] = 'In big, shallow lakes the whole lake can cool almost to freezing before ice forms.'
d['researched'] = ("researcher subagent + main-session fact-check, 2026-12-16. Opened again and matched word for word: USGS, HyperPhysics, UAF, "
                   "MDC, NOAA, OpenStax, OpenLearn, Lake Scientist, UW Limnology, lakeice. The rest rests on the researcher's reading.")
json.dump(d, open('research.json', 'w'), indent=1, ensure_ascii=False)
L = []
def l(id, role, text, stress, direction, ideas, claims=(), link=None, caption=None, **k):
    r = dict(id=str(id), role=role, tone={'hook': 'hook', 'rest': 'question', 'payoff': 'payoff'}.get(role, 'explain'), text=text,
             caption=caption or text, stress=stress, direction=direction, ideas=ideas, claims=list(claims), **k)
    if link: r['link'] = link
    L.append(r)
l(1, 'hook', "This lake is frozen. But under the ice, the fish are still alive.", ["still alive"], "Flat and cold on \"frozen\", a stop, then warm and surprised on \"still alive\".", 2, ['F16', 'F09'])
l(2, 'rest', "Why doesn't all the water freeze?", ["all"], "A real question: lean on \"all\", lift at the end, let it hang.", 0)
l(3, 'parts', "Slice it open. Ice on top, water below, and fish down deep.", ["Ice", "water", "fish"], "Crisp on \"slice\", then point at each thing in turn, stepping down.", 1, ['F16'])
l(4, 'mechanism', "In fall, cold air chills the top water. That water gets heavier, and sinks.", ["heavier", "sinks"], "Easy and steady; let the voice sink with the last word.", 2, ['F03'], 'L1', say="In fall, cold air chills the top water. That water gets heavier. And, sinks.")
l(5, 'rest', "But then water does something odd.", ["odd"], "Slow down, lower, like spotting something strange; hang on \"odd\".", 0)
l(6, 'mechanism', "At about thirty-nine degrees, it's as heavy as it gets.", ["as heavy as it gets"], "Plain on the number, then weight on every word of \"as heavy as it gets\".", 1, ['F01'], 'L2', caption="At about 39 degrees, it's as heavy as it gets.")
l(7, 'mechanism', "Any colder, it gets a little lighter. So the coldest water stays on top, and turns to ice.", ["lighter", "on top"], "Lift on \"lighter\"; then click the logic into place: coldest, on top, ice.", 2, ['F02', 'F04'], 'L3')
l(8, 'mechanism', "Freezing pushes water's tiny pieces apart. So ice is lighter, and floats.", ["apart", "lighter", "floats"], "Spread \"apart\" out a little; light and sure on \"floats\".", 2, ['F08', 'F06'], 'L4')
l(9, 'evidence', "Most liquids don't do that. Frozen oil sinks in oil.", ["sinks"], "An aside to a friend; drop \"sinks\" like a stone.", 1, ['F21', 'F22'])
l(10, 'mechanism', "Now the ice is a lid. It slows heat leaving the water.", ["lid"], "Close \"lid\" firmly, then calm and slow.", 2, ['F09'], 'L5')
l(11, 'evidence', "The heavier, slightly warmer water can stay deep. Most fish rest there.", ["slightly warmer"], "Soft and cosy, almost a bedtime voice.", 2, ['F14', 'F15', 'F16'])
l(12, 'mechanism', "What if the coldest water sank? Lakes could freeze from the bottom up.", ["from the bottom up"], "Raise the what-if, then let it darken, climbing on \"from the bottom up\".", 1, ['F25'], 'C1')
l(13, 'limit', "In very cold places, some shallow lakes freeze solid.", ["freeze solid"], "Honest and plain, a small nod.", 1, ['F27'])
l(14, 'payoff', "So the ice is a floating lid. It helps fish reach spring.", ["floating lid"], "A beat before it, slow and certain; warm and settling on \"spring\".", 1, ['F09', 'F16'])
json.dump(dict(target_s=60, structure='unexpected-fact-cause-implication', pauseScale=.55, lines=L,
               loops=[dict(kind='big', opens='1', closes='14'), dict(kind='mid', opens='5', closes='7', question='What odd thing does water do?')]),
          open('pace.json', 'w'), indent=1, ensure_ascii=False)
ch = [('L1', 'cold air cools the top water, so it gets heavier and sinks', ['F03']), ('L2', 'at about 39 F water is as heavy as it gets', ['F01']),
      ('L3', 'colder water is lighter, so it stays on top and freezes there', ['F02', 'F04']), ('L4', 'freezing spreads the molecules apart, so ice is lighter and floats', ['F08', 'F06']),
      ('L5', 'the floating ice slows the heat leaving the water below', ['F09'])]
say = {'F01','F02','F03','F04','F06','F08','F09','F14','F15','F16','F21','F22','F25','F27'}
post = {'F17','F18','F20','F11','F29'}
show = {'F07','F30','F10'}
fx = []
for c in d['claims']:
    i = c['id']
    o = 'SAY' if i in say else 'POST CAPTION' if i in post else 'SHOW' if i in show else 'CUT'
    r = dict(claim=i, outcome=o, reason={'SAY': 'on the chain, its evidence or a stated limit', 'POST CAPTION': 'true, off the chain', 'SHOW': 'the picture carries it', 'CUT': 'not needed for the objective, or only one place'}[o])
    if i in ('F27', 'F14'): r['qualification'] = True
    fx.append(r)
json.dump(dict(structure='unexpected-fact-cause-implication', objective="After watching, the viewer can explain why lake ice forms on top and why the water below stays liquid so fish survive.",
    misconception='none', chain=[dict(id=a, link=b, claims=c) for a, b, c in ch],
    counterfactual=[dict(id='C1', link='if water were heaviest at freezing, a lake could freeze from the bottom up', claims=['F25'])],
    budget=dict(seconds=60, wpm=160, words=160), facts=fx,
    analogies=[dict(name='a lid', card=[dict(part='a lid on a pot keeps heat in', real='ice slows heat leaving the water', maps=True), dict(part='a lid sits on top', real='ice floats on the water', maps=True),
        dict(part='a good lid seals heat in', real='ice only slows the loss, and it also keeps new oxygen out', maps=False, breaks='it slows, it does not stop; the line says "slows"')], decision='narration', why='UAF calls it "a buoyant lid"; one word carries the idea')],
    post_caption=sorted(post), check_question='Why is there still liquid water for the fish under the ice?'), open('plan.json', 'w'), indent=1, ensure_ascii=False)
pr = L[-1]['text']
sc = lambda *a: dict(zip(('specificity', 'grounding', 'promise', 'honesty', 'sound_off', 'contiguity'), a))
f16 = "In winter, most fish rest in groups near the bottom, in the deepest pools (F16)"; f09 = "The ice acts like a lid and slows the loss of heat from the water below (F09)"
ver = [dict(id='H1', technique='contradiction', spoken=L[0]['text'], card='FROZEN LAKE. LIVE FISH.', facts=[f16, f09], promise=pr, scores=sc(2, 2, 2, 2, 1, 2)),
       dict(id='H2', technique='gap-question', spoken="Why does a lake freeze on top, but not at the bottom?", card='WHY ONLY THE TOP?', facts=["Colder water stays on top, where it freezes (F04)"], promise="So the coldest water stays on top, and turns to ice.", scores=sc(2, 2, 2, 1, 1, 2)),
       dict(id='H3', technique='counter-intuitive', spoken="The bottom of this frozen lake can be warmer than the top.", card='WARMER AT THE BOTTOM', facts=["The water at the bottom of an ice-covered lake is warmer than the water under the ice (F15)"], promise="The heavier, slightly warmer water can stay deep.", scores=sc(2, 2, 2, 2, 1, 1))]
vis = [dict(id='V1', approach='visual-contradiction', frame0='Split view at the waterline: snow, wind and pines above a thick slab of blue ice, a golden striped perch already swimming in calm water below it.', moves='Wind blows above; the camera sinks under the ice with the fish, light shifts through the ceiling.', card_place='none (captions only)'),
       dict(id='V2', approach='dramatic-zoom', frame0='A snowy lake with pines, the camera already diving at the ice.', moves='It stops at the ice; a shape moves underneath.', card_place='none'),
       dict(id='V3', approach='familiar-seen-differently', frame0='The whole lake as a block of cake, cut open, a lid of ice on top.', moves='The slice slides away; fish circle at the bottom.', card_place='none')]
fit = {('H1','V1'): ("Ice and living fish in one frame, as the words say both.", "Needs the ice edge to read at phone size."), ('H1','V2'): ("\"Frozen\" reads at once.", "The fish arrives late."), ('H1','V3'): ("Both facts in one view.", "Spends the cutaway before line 3 opens it."),
       ('H2','V1'): ("Shows the unfrozen part.", "The bottom is out of frame."), ('H2','V2'): ("Shows the frozen top.", "Nothing shows the bottom."), ('H2','V3'): ("Top and bottom together.", "A still diagram at frame 0."),
       ('H3','V1'): ("The fish is where the warmer water is.", "Warmth can't be seen."), ('H3','V2'): ("Frozen reads at once.", "The bottom is far from the picture."), ('H3','V3'): ("Top and bottom in one view.", "Needs the colour code before it is taught.")}
import os
old = json.load(open('hooks.json')).get('selected') if os.path.exists('hooks.json') else None
json.dump(dict(set='explainer', verbal=ver, visual=vis, matrix=[dict(verbal=a, visual=b, fit=x, risk=y) for (a, b), (x, y) in fit.items()],
               selected=dict(verbal='H1', visual='V1', why='Ice and a living fish share frame 0, so the picture shows the contradiction as the words say it.', judge='fresh subagent, 2026-12-16; asked for still alive instead of just fine, applied')), open('hooks.json', 'w'), indent=1, ensure_ascii=False)
print(sum(len(x['text'].split()) for x in L), 'words')
open('script.md', 'w').write("# Why a lake freezes from the top\n\n| # | Spoken |\n|---|---|\n" + ''.join(f"| {x['id']} | {x['text']} |\n" for x in L))
