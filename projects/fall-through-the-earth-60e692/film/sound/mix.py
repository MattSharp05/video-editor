# How a tap-to-pay card works: voice (AI, r3-m02, Broadcast library) up front, "Envision" (Kevin MacLeod, CC BY 4.0)
# ducked under speech, and soft sounds with a visible cause, timed from the same line starts as the picture
# (src/words.json, src/line_starts.json; mirrors src/timeline.ts). CC0 library (library/sfx/cstack-cc0) only.
# usage: python3 mix.py [music_dB] [stem]
import json, os, re, subprocess, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
W = json.load(open(f'{HERE}/../src/words.json')); L = json.load(open(f'{HERE}/../src/line_starts.json'))
VO_END = W[-1]['e']; T = VO_END + 1.6   # = DUR_S in timeline.ts
CUT = [0] + [x - 0.1 for x in L[1:]]
ROOT = '/home/user/video-editor'
L_ = f'{ROOT}/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/work/Envision.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0   # Envision is hot: 0 dB puts the ducked bed ~9 dB under the voice
STEM = len(sys.argv) > 2
ss = lambda t, a, b: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, (t - a) / (b - a))))
def cardH(t):   # timeline.ts cardH, l07-l08 part
    if t < L[7] - 0.1: return 1.6 + (7.2 - 1.6) * ss(t, L[6] + 0.2, L[6] + (L[7] - L[6]) * 0.75)
    return 7.2 + (1.3 - 7.2) * ss(t, L[7] - 0.1, L[7] + 0.9)
ts = [L[6] + i / 100 for i in range(int((L[8] - L[6]) * 100))]
OFF = next(t for t in ts if cardH(t) > 3.82); ON = next(t for t in ts if t > L[7] - 0.1 and cardH(t) < 3.82)
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
WD = 0.55   # whoosh-deep peaks 0.55 s in
WF = 0.35
CUES = [
 (0.3, f'{L_}/glass-ting.flac', f'{lo(3400)},{pitch(1.1)},afade=t=out:st=0.8:d=1.0', -33, 'card glints'),
 (0.65, f'{L_}/pop-soft.flac', lo(2600), -31, 'NO BATTERY tag'),
 (CUT[1] - WF, f'{L_}/whoosh-fast.flac', f'{lo(2400)},{pitch(0.9)}', -30, 'cut: the reader'),
 (L[1] + 0.2, f'{L_}/electrical-hum.flac', f'{lo(900)},aloop=loop=-1:size=2000000,atrim=0:{T - L[1] - 0.2},afade=t=in:d=0.8,afade=t=out:st={T - L[1] - 1.8}:d=1.4', -41, 'the reader powers up (hum bed while the field is on)'),
 (CUT[2] - WD, f'{L_}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.85)}', -30, 'cut: the field'),
 (L[2] - 0.05, f'{L_}/electric-spark-crackle.flac', f'{lo(2600)},atrim=0:1.2,afade=t=out:st=0.6:d=0.6', -37, 'the field blooms up'),
 (CUT[3] - WF, f'{L_}/whoosh-fast.flac', f'{lo(2400)}', -31, 'cut: the card above'),
 (L[3] + 0.15, f'{L_}/glass-ting.flac', f'{lo(3000)},{pitch(0.85)},afade=t=out:st=0.8:d=1.0', -33, 'x-ray: the coil appears'),
 (L[4] + 0.35, f'{L_}/electric-zap.flac', f'{lo(2200)},afade=t=out:st=0.5:d=0.4', -34, 'current runs round the coil'),
 (CUT[5] - WF, f'{L_}/whoosh-fast.flac', f'{lo(2400)},{pitch(1.05)}', -31, 'cut: the chip'),
 (L[5] + 0.15, f'{L_}/glass-ting.flac', f'{lo(4200)},{pitch(1.25)},afade=t=out:st=1.0:d=1.2', -28, 'the chip wakes'),
 (CUT[6] - WD, f'{L_}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.9)}', -30, 'cut: side view, the range'),
 (L[6] + 0.2, f'{L_}/servo-arm.flac', f'{lo(3000)},atrim=0:1.4,afade=t=out:st=1.0:d=0.4', -34, 'the card lifts'),
 (OFF, f'{L_}/relay-click.flac', lo(2500), -29, 'past 4 cm: the chip goes dark'),
 (ON, f'{L_}/pop-soft.flac', f'{lo(2800)},{pitch(1.2)}', -28, 'back in range: the chip wakes again'),
 (CUT[8] - WF, f'{L_}/whoosh-fast.flac', f'{lo(2400)},{pitch(0.95)}', -31, 'cut: the code shot'),
 (L[8] + 1.4, f'{L_}/tile-clicks.flac', f'{lo(3200)},atrim=0:1.1,afade=t=out:st=0.8:d=0.3', -35, 'the code streams to the reader'),
 (L[8] + 2.6, f'{L_}/glass-ting.flac', f'{lo(3600)},afade=t=out:st=0.9:d=1.0', -29, 'APPROVED'),
 (L[9] + 0.15, f'{L_}/dslr-shutter.flac', lo(3000), -33, 'the code is copied'),
 (L[9] + 1.7, f'{L_}/impact-deep.flac', lo(900), -31, 'the copy is REJECTED'),
 (L[9] + 2.6, f'{L_}/tile-clicks.flac', f'{lo(3200)},{pitch(1.1)},atrim=0:1.0,afade=t=out:st=0.7:d=0.3', -35, 'a new code streams'),
 (L[9] + 3.6, f'{L_}/glass-ting.flac', f'{lo(3600)},{pitch(1.1)},afade=t=out:st=0.9:d=1.0', -30, 'APPROVED again'),
 (CUT[10] - WD, f'{L_}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -30, 'cut: pull back, payoff'),
 (L[10] + 0.3, f'{L_}/glass-ting.flac', f'{lo(3000)},{pitch(0.9)},afade=t=out:st=1.2:d=1.4', -31, 'NO BATTERY end card'),
]
args = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VO, '-i', MUSIC]
fc = [f'[0]aresample=48000,aformat=channel_layouts=stereo,volume=10dB,apad=whole_dur={T}[vo]', '[vo]asplit=2[voA][key]',
      f'[1]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{T},afade=t=in:d=1.5,afade=t=out:st={T - 1.8}:d=1.8,volume={MUSIC_DB}dB[m]',
      '[m][key]sidechaincompress=threshold=0.06:ratio=3:attack=60:release=700:makeup=1[mduck]']
mix = ['[voA]', '[mduck]']
for i, (t, src, flt, g, note) in enumerate(CUES):
    args += ['-f', 'lavfi', '-i', f'anoisesrc=color={src[4:]}:sample_rate=48000:duration=40:seed={i + 3}'] if src.startswith('syn:') else ['-i', src]
for i, (t, src, flt, g, note) in enumerate(CUES):
    d = int(max(0, t) * 1000)
    fc.append(f'[{i + 2}]aresample=48000,aformat=channel_layouts=stereo,{flt},volume={g}dB,adelay={d}|{d}[c{i}]'); mix.append(f'[c{i}]')
fc.append(''.join(mix) + f'amix=inputs={len(mix)}:normalize=0:duration=first,atrim=0:{T}[pre]')
fc.append('[pre]loudnorm=I=-14:TP=-2.0:LRA=11[out]')
if STEM:
    subprocess.run(args[:9] + ['-filter_complex', ';'.join(fc[:4]), '-map', '[voA]', f'{HERE}/work/stem_voice.wav', '-map', '[mduck]', f'{HERE}/work/stem_music.wav'], check=True); sys.exit()
subprocess.run(args + ['-filter_complex', ';'.join(fc), '-map', '[out]', '-ar', '48000', f'{HERE}/work/mix.wav'], check=True)
json.dump([{'t': round(c[0], 2), 'note': c[4], 'src': c[1].split('/')[-1]} for c in CUES], open(f'{HERE}/cues.json', 'w'), indent=1)
print(len(CUES), 'cues;', round(len(CUES) / T * 10, 1), 'per 10 s; total', round(T, 2))
