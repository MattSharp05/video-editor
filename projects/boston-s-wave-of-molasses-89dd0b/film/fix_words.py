# Kept-script fix of src/words.json after align.py (ai-voiceover.md: ASR writes numbers as digits).
# The voice said the spoken forms in pace.json: "1919" -> "nineteen nineteen" (split in two timed words),
# "21" -> "Twenty-one". Re-run after every align.py.
import json
W = json.load(open('src/words.json')); out = []
for w in W:
    t = w['w']
    if t.rstrip(',.') == '1919':
        m = round((w['s'] + w['e']) / 2, 3); p = t[4:]
        out += [{'w': 'nineteen', 's': w['s'], 'e': m}, {'w': 'nineteen' + p, 's': m, 'e': w['e']}]
    elif t.rstrip(',.') == '21':
        out.append({**w, 'w': 'Twenty-one' + t[2:]})
    else:
        out.append(w)
json.dump(out, open('src/words.json', 'w'), indent=0)
print(len(out), ' '.join(x['w'] for x in out))
# Render v1 fix: vo/assemble.py inserts 0.3 s after "out." in line 10 (at 37.666 + 2.75 = 40.416 s); shift later words.
SHIFT_AT, SHIFT = 40.416, 0.3
W = json.load(open('src/words.json'))
if not any(w.get('shifted') for w in W):
    for w in W:
        if w['s'] >= SHIFT_AT: w['s'] = round(w['s'] + SHIFT, 3); w['e'] = round(w['e'] + SHIFT, 3); w['shifted'] = True
    json.dump(W, open('src/words.json', 'w'), indent=0)
