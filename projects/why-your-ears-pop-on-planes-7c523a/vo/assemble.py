# Trim each paced line (fit_pace.py output, floor 0.75; RMS -42 dB), widen its in-line pauses at punctuation, join
# with pauses (longer at the turns; the guess hold after line 4), write vo.wav + line_starts.json.
# Adapted from the-missing-dollar / the-horse-that-did-math assemble.py (render 2026-12-14, two trains and a fly).
import json, numpy as np, soundfile as sf
IDS = ['1','2','3','4','5','6','7','10','8','9']
# Why your ears pop: order 1-7, 10 (limit), 8 (payoff), 9 (tip)
# pause before each line: l02-l03 setup, l04 "Pause and guess." then the 1.8 s guess hold (pace.json line 4 hold_s),
# turns before l06 (the shortcut) and l10 (payoff)
GAP = [0, 0.3, 0.4, 0.25, 0.5, 0.3, 0.35, 0.35, 0.45, 0.45]  # turns: climb (3), descent (5), limit (10), payoff (8), tip (9)
# widen in-line pauses (sentence breaks, commas, colons) to slow the cloned voice's in-line rate (qa pace.segmentWpm):
# the longest internal gaps (>= 0.07 s) get +WIDEN s, one per punctuation break in the line's text
WIDEN = 0.08
import re
LINES = {l['id']: l['text'] for l in json.load(open('lines.json'))}
out, starts, t, SR = [], [], 0.25, None
for i, k in enumerate(IDS):
    x, sr = sf.read(f'{k}.wav', dtype='float32'); SR = SR or sr; assert sr == SR
    if x.ndim > 1: x = x.mean(axis=1)
    if not out: out.append(np.zeros(int(0.25 * SR), np.float32))
    hop = SR // 100; env = np.array([np.sqrt(np.mean(x[j:j + hop] ** 2)) for j in range(0, len(x) - hop, hop)])
    loud = 20 * np.log10(env + 1e-9) > -42; on = np.where(loud)[0]
    a, b = max(0, on[0] * hop - SR // 40), min(len(x), (on[-1] + 1) * hop + SR // 10)
    # internal gaps (in hops) between on[0] and on[-1]
    gaps, run = [], None
    for j in range(on[0], on[-1] + 1):
        if not loud[j] and run is None: run = j
        if loud[j] and run is not None:
            if j - run >= 7: gaps.append((j - run, (run + j) // 2))
            run = None
    maxw = len(re.findall(r'[.,:;](?=\s)', LINES[k]))  # only as many as the line has punctuation breaks
    gaps = sorted(gaps, reverse=True)[:maxw]
    seg = x[a:b]
    for _, mid in sorted(gaps, key=lambda g: -g[1]):
        m = mid * hop - a
        seg = np.concatenate([seg[:m], np.zeros(int(WIDEN * SR), np.float32), seg[m:]])
    if i: out.append(np.zeros(int(GAP[i] * SR), np.float32)); t += GAP[i]
    starts.append(round(t, 3)); out.append(seg); t += len(seg) / SR
    print(k, 'widened', len(gaps), 'gaps', round(len(seg) / SR, 2), 's')
out.append(np.zeros(int(1.0 * SR), np.float32))
y = np.concatenate(out); sf.write('vo.wav', y, SR)
json.dump(starts, open('line_starts.json', 'w')); print('total', round(len(y) / SR, 2), 'starts', starts)
