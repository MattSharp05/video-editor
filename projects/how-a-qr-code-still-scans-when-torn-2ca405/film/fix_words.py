# Whisper splits "30 %" into two tokens: merge them into one timed "30%" token, written the way the screen shows it.
import json
w = json.load(open('src/words.json')); out = []
for x in w:
    if out and x['w'] == '%' and out[-1]['w'].isdigit():
        out[-1] = {**out[-1], 'w': out[-1]['w'] + '%', 'e': x['e']}; continue
    out.append(x)
json.dump(out, open('src/words.json', 'w'), indent=0); print(len(w), '->', len(out))
