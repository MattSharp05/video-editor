# Trim each paced line (fit_pace.py output; RMS, -42 dB), join with pauses (longer at the turns), write vo.wav and
# line_starts.json. Adapted from the headphones film (from turbulence-seat-01) for line ids 1..10 (Boston molasses film).
import json, numpy as np, soundfile as sf
GAP = {2: 0.35, 3: 0.3, 4: 0.3, 5: 0.45, 6: 0.5, 7: 0.45, 8: 0.35, 9: 0.35, 10: 0.5}  # pause before line i (turns: 5 the deaths, 6 the question, 7 the cause, 10 the payoff)
# Extra silence inside a line, at a sentence break (s after the trimmed line's start, length s): render v1 2026-12-14,
# qa pace.segmentWpm failed line 10 at 181 wpm (> 180); 0.3 s more between "out." and "The cold".
INSERT = {10: [(2.75, 0.3)]}
out, starts, t, SR = [], [], 0.12, None
for i in range(1, 11):
    x, sr = sf.read(f'{i}.wav', dtype='float32'); SR = SR or sr; assert sr == SR
    if x.ndim > 1: x = x.mean(axis=1)
    if not out: out.append(np.zeros(int(0.12 * SR), np.float32))
    hop = SR // 100; env = np.array([np.sqrt(np.mean(x[k:k + hop] ** 2)) for k in range(0, len(x) - hop, hop)])
    on = np.where(20 * np.log10(env + 1e-9) > -42)[0]; a, b = max(0, on[0] * hop - SR // 40), min(len(x), (on[-1] + 1) * hop + SR // 10)
    if i > 1: out.append(np.zeros(int(GAP[i] * SR), np.float32)); t += GAP[i]
    starts.append(round(t, 3)); seg = x[a:b]
    for at, d in sorted(INSERT.get(i, []), reverse=True):
        k = int(at * SR); assert np.abs(seg[k - SR // 20:k + SR // 20]).max() < 0.02, f'line {i}: not a pause at {at}s'
        seg = np.concatenate([seg[:k], np.zeros(int(d * SR), np.float32), seg[k:]])
    out.append(seg); t += len(seg) / SR
out.append(np.zeros(int(0.5 * SR), np.float32))
y = np.concatenate(out); sf.write('vo.wav', y, SR)
json.dump(starts, open('line_starts.json', 'w')); print('total', round(len(y) / SR, 2), 'starts', starts)
