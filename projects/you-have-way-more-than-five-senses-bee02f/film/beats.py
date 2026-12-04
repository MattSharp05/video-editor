# beats.json from the voiceover's word timings: the one source of timing for picture, captions and sound.
# usage: python3 beats.py   (from film/; reads src/words.json and ../vo/line_starts.json) -> src/beats.json
import json, re, sys
W = json.load(open('src/words.json'))
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
toks = [norm(w['w']) for w in W]
def at(phrase, after=0.0, end=False):
    p = [norm(x) for x in phrase.split()]
    for i in range(len(toks) - len(p) + 1):
        if W[i]['s'] >= after - 0.05 and toks[i:i + len(p)] == p:
            return round(W[i + len(p) - 1]['e'] if end else W[i]['s'], 3)
    sys.exit(f'not found: "{phrase}" after {after}s')
L = json.load(open('../vo/line_starts.json'))
B = {f'L{i + 1}': round(s, 3) for i, s in enumerate(L)}
B.update({
    'eyes': at('eyes'), 'touch': at('touch'), 'six': at('six'),
    'five': at('five', after=B['L2']), 'sight': at('sight'), 'hearing': at('hearing'), 'smell': at('smell'),
    'taste': at('taste'), 'touch2': at('touch', after=B['L2']),
    'myth': at('myth'), 'nine': at('nine'), 'twenty': at('twenty'),
    'muscles': at('muscles'), 'brain': at('brain'), 'arm': at('arm'),
    'sloshes': at('sloshes'), 'balance': at('balance'),
    'heat': at('heat'), 'cold': at('cold'), 'pain': at('pain'),
    'hunger': at('hunger'), 'thirst': at('thirst'),
    'five8': at('five', after=B['L8']), 'twenty8': at('twenty', after=B['L8']),
    'busted': at('busted'),
    'end': round(W[-1]['e'], 3),
})
B['total'] = round(B['end'] + 1.6, 3)
json.dump(B, open('src/beats.json', 'w'), indent=1)
for k, v in B.items(): print(f'{k:10s} {v:7.2f}')
