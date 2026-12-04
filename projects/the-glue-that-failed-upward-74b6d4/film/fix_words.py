# Whisper splits "Post-it" ("Post" "-it") and "coworker" ("co" "-worker") and heard "three M" once as "3AM".
# Merge the splits into one timed token and write 3M, so captions and cues match the script.
import json
w = json.load(open('src/words.json')); out = []
for x in w:
    if out and x['w'][:1] == '-':
        out[-1] = {**out[-1], 'w': out[-1]['w'] + x['w'], 'e': x['e']}; continue
    if x['w'].startswith('3AM'): x = {**x, 'w': '3M' + x['w'][3:]}
    out.append(x)
json.dump(out, open('src/words.json', 'w'), indent=0); print(len(w), '->', len(out)); print(' '.join(x['w'] for x in out))
