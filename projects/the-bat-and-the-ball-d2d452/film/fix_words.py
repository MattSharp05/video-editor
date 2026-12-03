# Whisper writes the spoken prices as split digits ("$1" ".10", "$0" ".05"). Merge them into one timed token per
# price, written the way the screen shows it: $1.10, $1.20, $1.05, 10¢, 5¢ ("one dollar" stays "$1").
import json
w = json.load(open('src/words.json')); out = []
for x in w:
    if out and x['w'][:1] == '.' and out[-1]['w'] in ('$1', '$0'):
        p = out[-1]; cents = x['w'][1:3]; tail = x['w'][3:]
        txt = f'$1.{cents}' if p['w'] == '$1' else f'{int(cents)}¢'
        out[-1] = {**p, 'w': txt + tail, 'e': x['e']}; continue
    out.append(x)
json.dump(out, open('src/words.json', 'w'), indent=0); print(len(w), '->', len(out)); print(' '.join(x['w'] for x in out))
