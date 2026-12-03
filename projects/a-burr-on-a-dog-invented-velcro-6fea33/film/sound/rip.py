# A synthesized hook-and-loop rip (no CC0 recording on disk): dense crackle of short noise clicks under a fast-decaying
# band-passed hiss; each click is one hook letting go. Writes work/rip.wav (short) and work/rip_dull.wav (cotton).
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; rng = np.random.default_rng(7)
def rip(dur, dens, bright):
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    env = np.minimum(1, t / 0.015) * np.exp(-t / (dur * 0.55))
    for c in rng.uniform(0, dur * 0.9, int(dens * dur)):
        i = int(c * SR); L = int(SR * 0.0015); k = np.exp(-np.arange(L) / (L / 4)) * rng.normal(0, 1, L)
        y[i:i + L] += k[:max(0, min(L, n - i))] * rng.uniform(0.4, 1)
    y = y * env + 0.15 * rng.normal(0, 1, n) * env
    y = sosfilt(butter(2, [700, bright], 'bandpass', fs=SR, output='sos'), y)
    return (y / np.abs(y).max() * 0.8).astype(np.float32)
sf.write('work/rip.wav', rip(0.42, 900, 9000), SR)
sf.write('work/rip_dull.wav', rip(0.35, 300, 2500), SR)
