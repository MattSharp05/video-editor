# Merge ASR splits in src/words.json: "HY"+"per" -> "hyper", "sugar"+"-free" -> "sugar-free" (the lexicon respelled hyper as HY-per).
import json, re
W = json.load(open('src/words.json')); out = []
for w in W:
    t = w['w']
    if out and (t.startswith('-') or (re.sub(r'\W', '', out[-1]['w']) == 'HY' and t.lower().startswith('per'))):
        p = out[-1]; p['w'] = p['w'] + t; p['e'] = w['e']; continue
    out.append(dict(w))
for w in out: w['w'] = w['w'].replace('HYper', 'hyper')
json.dump(out, open('src/words.json', 'w'), indent=0); print(len(W), '->', len(out)); print(' '.join(w['w'] for w in out))
