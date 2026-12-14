# Trim each paced line (fit_pace.py output, target 170, floor 0.78; RMS -42 dB), widen its in-line pauses at punctuation, join
# with pauses (longer at the turns), write vo.wav + line_starts.json.
# Adapted from the-missing-dollar / the-horse-that-did-math assemble.py (two trains and a fly; reused for chameleons-aren-t-hiding, 2026-12-14).
import json, numpy as np, soundfile as sf
IDS = [f'l{i:02d}' for i in range(1, 11)]
# pause before each line. l01 -> l02: the hook's honesty condition (hooks.json selected.conditions: "Mostly" follows
# with no pause over 0.3 s), so 0.10 s plus the trim's tail/pre-roll (~0.125 s) ~ 0.23 s of silence.
# Turns: before l03 (the demo resets calm), l05 (the rival), l08 (the evidence), l10 (payoff).
GAP = [0, 0.10, 0.40, 0.28, 0.38, 0.28, 0.28, 0.38, 0.32, 0.42]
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
