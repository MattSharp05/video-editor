#!/usr/bin/env python3
"""Kept fix for align.py output (ai-voiceover.md "Assemble, time, check" step 3), adapted from the-missing-dollar's
fix_words.py: rewrite src/words.json to the spoken script tokens (vo/lines.json `text`, split on spaces, so
"seventy-five" and "zig-zag:" stay one word and "a hundred" two), keeping whisper's times. Accepted ASR forms:
digits for spelled numbers ("100" -> "a hundred", split into two timed words), "zig" + "-zag" (merged), and the one
hallucinated repeat in line 10 ("zig -zags. Zig -zags needed": the line's own audio transcribes cleanly as
"no adding zigzags needed", checked 2026-12-14). Anything else stops the script so the line goes to the listener.
Then pins the pauses to the voice's real silences (ffmpeg silencedetect -42 dB >= 0.12 s), as there.
  /home/user/.venv-fw/bin/python align.py ../vo/vo.wav && python3 fix_words.py
"""
import json, re, subprocess, sys
import numpy as np
norm = lambda s: re.sub(r"[^a-z0-9]", '', s.lower().replace('’', "'"))
script = [t for l in json.load(open('../vo/lines.json')) for t in l['text'].split()]
W0 = json.load(open('src/words.json'))
# 1. merge "zig" + "-zag(s)" pieces; drop a zero-length repeat of the previous word
W = []
for w in W0:
    if W and w['w'].startswith('-'):
        W[-1] = {'w': W[-1]['w'] + w['w'].lstrip('-').replace('-', ''), 's': W[-1]['s'], 'e': w['e']}
        continue
    W.append(dict(w))
W = [w for i, w in enumerate(W) if not (i + 1 < len(W) and norm(w['w']) == norm(W[i + 1]['w']) and w['e'] - w['s'] < 0.25
                                       and norm(w['w']).startswith('zig'))]
NUM = {'100': ['a', 'hundred'], '50': ['fifty'], '75': ['seventyfive'], '60': ['sixty'], '12': ['twelve']}
out, j, bad = [], 0, []
for w in W:
    n = norm(w['w'])
    want = NUM.get(n, [n])
    toks = script[j:j + len(want)]
    if [norm(t) for t in toks] != [x.replace('seventyfive', 'seventyfive') for x in want] and \
       [norm(t) for t in toks] != want:
        bad.append(f'{w["s"]:.2f}s heard "{w["w"]}", script "{" ".join(toks)}"'); out.append({**w}); j += 1; continue
    if len(toks) == 1:
        out.append({'w': toks[0], 's': w['s'], 'e': w['e']})
    else:  # split the time by letters
        L = [len(t) for t in toks]; t0 = w['s']; d = w['e'] - w['s']
        for t, l in zip(toks, L):
            t1 = t0 + d * l / sum(L); out.append({'w': t, 's': round(t0, 3), 'e': round(t1, 3)}); t0 = t1
    j += len(toks)
if bad or j != len(script):
    sys.exit(f'{len(out)} words -> {j}/{len(script)} script tokens; listen to:\n  ' + '\n  '.join(bad))
W = out
# 2. pin the pauses to the voice's real silences
log = subprocess.run(['ffmpeg', '-nostats', '-i', '../vo/vo.wav', '-af', 'silencedetect=n=-42dB:d=0.12', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
sil = list(zip(st, en + [None] * (len(st) - len(en))))
voice_on = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
last = sil[-1] if sil else None
voice_off = last[0] if last and (last[1] is None or last[1] > W[-1]['e'] - 0.05) else W[-1]['e']
src, dst, pins = [W[0]['s']], [voice_on], []
for a0, b0 in sil:
    if b0 is None or a0 < 0.05 or b0 >= voice_off: continue
    cands = [i for i in range(len(W) - 1) if re.search(r'[.,?!:]$', W[i]['w'])]
    i = min(cands, key=lambda i: abs((W[i]['e'] + W[i + 1]['s']) / 2 - (a0 + b0) / 2))
    if abs((W[i]['e'] + W[i + 1]['s']) / 2 - (a0 + b0) / 2) > 1.2 or any(p[0] == i for p in pins): continue
    src += [W[i]['e'] - 1e-4, W[i + 1]['s'] + 1e-4]; dst += [a0, b0]; pins.append((i, a0, b0))
src.append(W[-1]['e']); dst.append(voice_off)
o = sorted(zip(src, dst)); src = [x for x, _ in o]; dst = [y for _, y in o]
mp = lambda t: round(float(np.interp(t, src, dst)), 3)
for w in W:
    w['s'], w['e'] = mp(w['s']), mp(w['e'])
for i, a0, b0 in pins:
    W[i]['e'], W[i + 1]['s'] = round(a0, 3), round(b0, 3)
print(f'{len(pins)} pauses pinned; voice {voice_on}-{voice_off}s')
json.dump(W, open('src/words.json', 'w'), indent=0)
print(f'ok: {len(W)} words = script tokens; last word ends {W[-1]["e"]}s')
