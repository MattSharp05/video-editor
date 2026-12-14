#!/usr/bin/env python3
"""Kept fix for align.py output (ai-voiceover.md "Assemble, time, check" step 3): rewrite src/words.json to the
script's caption tokens (script.json `caption`), word by word, keeping whisper's times. Only known ASR equivalences
are accepted (spelled numbers <-> digits, a dropped apostrophe, "to" heard for "2"); anything else stops the script
so the line goes to the listener instead.
  python3 fix_words.py            (after: .venv-fw/bin/python align.py ../vo/vo.wav)
Then the timing: whisper's word times drift up to ~0.7 s at pauses (it folds each pause into a neighbouring word),
so cuts and wipe whooshes seemed to land inside words. Every silence in the voice (ffmpeg silencedetect, -42 dB,
>= 0.12 s) is matched to the nearest word boundary after punctuation; those boundaries are pinned to the silence's
edges, the first and last words to the voice's start and end, and every other time is mapped piecewise-linearly.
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
# pin the pauses to the voice's real silences
import subprocess
log = subprocess.run(['ffmpeg', '-nostats', '-i', '../vo/vo.wav', '-af', 'silencedetect=n=-42dB:d=0.12', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
sil = list(zip(st, en + [None] * (len(st) - len(en))))
voice_on = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
voice_off = sil[-1][0] if sil and sil[-1][1] is None or (sil and sil[-1][1] and sil[-1][1] > W[-1]['e'] - 0.05) else W[-1]['e']
src, dst = [W[0]['s']], [voice_on]                       # anchors: whisper time -> real time
pins = []
for a0, b0 in sil:
    if b0 is None or a0 < 0.05 or b0 >= voice_off: continue
    cands = [i for i in range(len(W) - 1) if re.search(r'[.,?!]$', W[i]['w'])]
    i = min(cands, key=lambda i: abs((W[i]['e'] + W[i + 1]['s']) / 2 - (a0 + b0) / 2))
    if abs((W[i]['e'] + W[i + 1]['s']) / 2 - (a0 + b0) / 2) > 1.2: continue
    src += [W[i]['e'] - 1e-4, W[i + 1]['s'] + 1e-4]; dst += [a0, b0]; pins.append((i, a0, b0))
src.append(W[-1]['e']); dst.append(voice_off)
o = sorted(zip(src, dst)); src = [x for x, _ in o]; dst = [y for _, y in o]
import numpy as np
mp = lambda t: round(float(np.interp(t, src, dst)), 3)
for w in W:
    w['s'], w['e'] = mp(w['s']), mp(w['e'])
for i, a0, b0 in pins:                                   # the pause itself, exactly
    W[i]['e'], W[i + 1]['s'] = round(a0, 3), round(b0, 3)
print(f'{len(src) // 2 - 1} pauses pinned to the voice\'s silences; voice {voice_on}-{voice_off}s')
json.dump(W, open('src/words.json', 'w'), indent=0)
print(f'ok: {len(W)} words match the captions; last word ends {W[-1]["e"]}s')
