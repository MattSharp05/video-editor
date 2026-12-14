# Trim each paced line (fit_pace.py output; RMS, -42 dB), join with pauses (longer at the turns), write vo.wav and
# line_starts.json. Adapted from the headphones film (from turbulence-seat-01) for line ids 1..11 (the horse film).
import json, numpy as np, soundfile as sf
GAP = {2: 0.3, 3: 0.35, 4: 0.3, 5: 0.4, 6: 0.35, 7: 0.3, 8: 0.35, 9: 0.3, 10: 0.45, 11: 0.4}  # pause before line i (turns: 3 the myth, 5 the test, 10-11 the payoff)
out, starts, t, SR = [], [], 0.12, None
for i in range(1, 12):
    x, sr = sf.read(f'{i}.wav', dtype='float32'); SR = SR or sr; assert sr == SR
    if x.ndim > 1: x = x.mean(axis=1)
    if not out: out.append(np.zeros(int(0.12 * SR), np.float32))
    hop = SR // 100; env = np.array([np.sqrt(np.mean(x[k:k + hop] ** 2)) for k in range(0, len(x) - hop, hop)])
    on = np.where(20 * np.log10(env + 1e-9) > -42)[0]; a, b = max(0, on[0] * hop - SR // 40), min(len(x), (on[-1] + 1) * hop + SR // 10)
    if i > 1: out.append(np.zeros(int(GAP[i] * SR), np.float32)); t += GAP[i]
    starts.append(round(t, 3)); seg = x[a:b]; out.append(seg); t += len(seg) / SR
out.append(np.zeros(int(0.5 * SR), np.float32))
y = np.concatenate(out); sf.write('vo.wav', y, SR)
json.dump(starts, open('line_starts.json', 'w')); print('total', round(len(y) / SR, 2), 'starts', starts)
