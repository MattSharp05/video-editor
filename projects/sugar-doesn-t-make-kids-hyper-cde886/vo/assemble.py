# Trim each cloned line (paced by fit_pace.py), join with pauses (longer at the turns), write vo.wav + line_starts.json.
import json, numpy as np, soundfile as sf
IDS = [str(i) for i in range(1, 12)]
# turns: 4 (the question), 6 (the placebo study), 10 (the limit), 11 (payoff)
GAP = [0, 0.35, 0.25, 0.4, 0.35, 0.45, 0.3, 0.3, 0.3, 0.45, 0.45]
SR = None; out, starts, t = [], [], 0.15
for i, k in enumerate(IDS):
    x, sr = sf.read(f'{k}.wav', dtype='float32')
    if x.ndim > 1: x = x.mean(1)
    if SR is None: SR = sr; out.append(np.zeros(int(0.15 * SR), np.float32))
    assert sr == SR
    hop = 240; env = np.array([np.sqrt(np.mean(x[j:j + hop] ** 2)) for j in range(0, len(x) - hop, hop)])
    on = np.where(20 * np.log10(env + 1e-9) > -42)[0]; a, b = max(0, on[0] * hop - 600), min(len(x), (on[-1] + 1) * hop + 2400)
    if i: out.append(np.zeros(int(GAP[i] * SR), np.float32)); t += GAP[i]
    starts.append(round(t, 3)); seg = x[a:b]; out.append(seg); t += len(seg) / SR
out.append(np.zeros(int(0.8 * SR), np.float32))
y = np.concatenate(out); sf.write('vo.wav', y, SR)
json.dump(starts, open('line_starts.json', 'w')); print('total', round(len(y) / SR, 2), 'starts', starts)
