# Merge whisper's split hyphen words ("mix" "-up", "sixty" "-nine") into one caption word.
import json
w = json.load(open('src/words.json')); out = []
for x in w:
    if x['w'].startswith('-') and out: out[-1] = {**out[-1], 'w': out[-1]['w'] + x['w'], 'e': x['e']}
    else: out.append(x)
json.dump(out, open('src/words.json', 'w')); print(len(w), '->', len(out))
