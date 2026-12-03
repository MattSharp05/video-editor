# Trim each cloned line, join with pauses (longer at the argument's turns), write vo.wav + line_starts.json.
import json, numpy as np, soundfile as sf
SR = 24000
IDS = [f'l{i:02d}' for i in range(1, 12)]
GAP = [0, 0.4, 0.3, 0.35, 2.2, 0.25, 0.3, 0.45, 0.35, 0.35, 0.5]   # pause before each line (l05 follows the 2.2 s pause-and-guess beat; l08 the answer; l11 the moral)
out, starts, t = [np.zeros(int(0.15 * SR), np.float32)], [], 0.15
for i, k in enumerate(IDS):
    x, sr = sf.read(f'{k}.wav', dtype='float32'); assert sr == SR
    hop = 240; env = np.array([np.sqrt(np.mean(x[j:j + hop] ** 2)) for j in range(0, len(x) - hop, hop)])
    on = np.where(20 * np.log10(env + 1e-9) > -42)[0]; a, b = max(0, on[0] * hop - 600), min(len(x), (on[-1] + 1) * hop + 2400)
    if i: out.append(np.zeros(int(GAP[i] * SR), np.float32)); t += GAP[i]
    starts.append(round(t, 3)); seg = x[a:b]; out.append(seg); t += len(seg) / SR
out.append(np.zeros(int(1.4 * SR), np.float32))
y = np.concatenate(out); sf.write('vo.wav', y, SR)
json.dump(starts, open('line_starts.json', 'w')); print('total', round(len(y) / SR, 2), 'starts', starts)
