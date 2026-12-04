# Whisper hears "water fall" as "waterfall" and "water weighs" as "waterways": split them back into two timed words.
import json
w = json.load(open('src/words.json')); out = []
SPLIT = {'waterfall': ('water', 'fall?'), 'waterways': ('water', 'weighs.')}
for x in w:
    k = x['w'].strip().lower().strip('.,?!')
    if k in SPLIT:
        a, b = SPLIT[k]; m = round(x['s'] + (x['e'] - x['s']) * 0.5, 3)
        out += [{'w': a, 's': x['s'], 'e': m}, {'w': b, 's': m, 'e': x['e']}]
    else: out.append(x)
json.dump(out, open('src/words.json', 'w')); print(len(w), '->', len(out))
