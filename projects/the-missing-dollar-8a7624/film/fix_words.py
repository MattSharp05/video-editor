#!/usr/bin/env python3
"""Kept fix for align.py output (ai-voiceover.md "Assemble, time, check" step 3): rewrite src/words.json to the
script's caption tokens (script.json `caption`), word by word, keeping whisper's times. Only known ASR equivalences
are accepted (spelled numbers <-> digits, a dropped apostrophe, "to" heard for "2"); anything else stops the script
so the line goes to the listener instead.
  python3 fix_words.py            (after: .venv-fw/bin/python align.py ../vo/vo.wav)
"""
import json, re, sys
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower().replace('’', "'"))
EQ = {('two', '2'), ('to', '2'), ('three', '3'), ('bellhops', "bellhop's")}
cap = [t for l in json.load(open('../script.json'))['lines'] for t in l['caption'].split()]
W = json.load(open('src/words.json'))
if len(W) != len(cap):
    sys.exit(f'{len(W)} words heard, {len(cap)} caption tokens: fix by hand (split/merge) first')
bad = []
for w, c in zip(W, cap):
    a, b = norm(w['w']), norm(c)
    if a == b:
        w['w'] = c
    elif (a, b) in EQ:
        print(f'{w["s"]:6.2f}s  "{w["w"]}" -> "{c}"'); w['w'] = c
    else:
        bad.append(f'{w["s"]:.2f}s heard "{w["w"]}", script "{c}"')
if bad:
    sys.exit('not an ASR equivalence, listen to these:\n  ' + '\n  '.join(bad))
json.dump(W, open('src/words.json', 'w'), indent=0)
print(f'ok: {len(W)} words match the captions; last word ends {W[-1]["e"]}s')
