# Merge whisper's "10" "%" pairs into one caption word "10%" (the VO says "ten percent").
import json
w = json.load(open('src/words.json')); out = []
for x in w:
    if x['w'].strip() in ('%', '%,', '%.') and out: out[-1] = {**out[-1], 'w': out[-1]['w'] + x['w'].strip(), 'e': x['e']}
    else: out.append(x)
json.dump(out, open('src/words.json', 'w')); print(len(w), '->', len(out))
