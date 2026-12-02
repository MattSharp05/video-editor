# Fix whisper's transcript against the kept script (vo/lines.json): l01's "Guess." heard as "I guess?" (zero-length
# "I"; the envelope has one syllable after "birthday"), "50 -50" -> "50-50", "99 .9%" -> "99.9%".
import json
w = json.load(open('src/words.json')); out = []
for x in w:
    if x['w'] == 'I' and x['e'] - x['s'] < 0.01: continue
    if x['w'] == 'birthday,' and not out[-1]['w'].startswith('your'): x = {**x, 'w': 'birthday?'}
    if x['w'] == 'guess?': x = {**x, 'w': 'Guess.', 's': 2.27, 'e': 2.6}
    if out and x['w'].startswith('-') and out[-1]['w'] == '50': out[-1] = {**out[-1], 'w': '50-50' + x['w'][3:], 'e': x['e']}; continue
    if out and x['w'].startswith('.') and out[-1]['w'] == '99': out[-1] = {**out[-1], 'w': '99' + x['w'], 'e': x['e']}; continue
    out.append(x)
json.dump(out, open('src/words.json', 'w'), indent=0); print(len(w), '->', len(out)); print(' '.join(x['w'] for x in out))
