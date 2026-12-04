# Merge whisper's "1" ",400" into one caption word "1,400" (the VO says "fourteen hundred").
import json
w = json.load(open('src/words.json')); out = []
for x in w:
    if x['w'].startswith(',') and out and out[-1]['w'].isdigit(): out[-1] = {**out[-1], 'w': out[-1]['w'] + x['w'], 'e': x['e']}
    else: out.append(x)
json.dump(out, open('src/words.json', 'w')); print(len(w), '->', len(out))
