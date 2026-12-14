# Lengthen the longest internal pause of a line (at its sentence break) so the line reads under the pace ceiling.
# usage: python widen_pause.py l03 0.3   (reads <id>.wav, keeps <id>.paced.wav as the input copy)
import sys, shutil, numpy as np, soundfile as sf
k, extra = sys.argv[1], float(sys.argv[2])
shutil.copyfile(f'{k}.wav', f'{k}.paced.wav')
x, sr = sf.read(f'{k}.paced.wav', dtype='float32'); hop = sr // 100
env = 20 * np.log10(np.array([np.sqrt(np.mean(x[j:j + hop] ** 2)) for j in range(0, len(x) - hop, hop)]) + 1e-9)
on = np.where(env > -42)[0]; quiet = env[on[0]:on[-1]] <= -42
best, cur, start = (0, 0), 0, 0
for i, q in enumerate(quiet):
    if q: cur += 1; start = i - cur + 1
    else: cur = 0
    if cur > best[0]: best = (cur, start)
mid = (on[0] + best[1] + best[0] // 2) * hop
y = np.concatenate([x[:mid], np.zeros(int(extra * sr), np.float32), x[mid:]])
sf.write(f'{k}.wav', y, sr); print(k, 'gap', best[0] / 100, 's at', round(mid / sr, 2), '+', extra)
