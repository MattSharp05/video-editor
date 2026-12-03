# Merge whisper's "400" ",000" pair into one caption word "400,000" (the VO says "four hundred thousand").
import json
w = json.load(open('src/words.json')); out = []
for x in w:
    if x['w'].startswith(',000') and out: out[-1] = {**out[-1], 'w': out[-1]['w'] + x['w'], 'e': x['e']}
    else: out.append(x)
json.dump(out, open('src/words.json', 'w')); print(len(w), '->', len(out))
