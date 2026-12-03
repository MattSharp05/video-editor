# How GPS knows where you are: voice (AI, r3-m02, Broadcast library) up front, Inspired (Kevin MacLeod, CC BY 4.0)
# ducked under speech, and soft sounds with a visible cause, timed from the same words and line starts as the picture
# (src/words.json, src/line_starts.json; mirrors src/timeline.ts and src/world.ts). CC0 library (library/sfx/cstack-cc0) only.
# usage: python3 mix.py [music_dB] [stem]
import json, os, re, subprocess, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
W = json.load(open(f'{HERE}/../src/words.json')); L = json.load(open(f'{HERE}/../src/line_starts.json'))
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
def cue(p, nth=0, end=False):
    ps = [norm(x) for x in p.split()]; hits = [i for i in range(len(W) - len(ps) + 1) if all(norm(W[i + j]['w']) == ps[j] for j in range(len(ps)))]
    i = hits[nth]; return W[i + len(ps) - 1]['e'] if end else W[i]['s']
VO_END = W[-1]['e']; T = VO_END + 1.6   # = DUR_S in timeline.ts
CUT = [0] + [x - 0.1 for x in L[1:]]
ROOT = '/home/user/video-editor'
L_ = f'{ROOT}/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/work/Inspired.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 7.5
STEM = len(sys.argv) > 2
# signal race (world.ts): same satellites, same speed
R = (6371 + 20200) / 6371
def nz(x, y, z): n = math.sqrt(x*x + y*y + z*z); return (x / n * R, y / n * R, z / n * R)
SATS = [nz(0.1, 1, 0.04), nz(-0.62, 0.8, 0.22), nz(0.66, 0.76, -0.3), nz(0.22, 0.84, 0.62)]
D = [math.dist(s, (0, 1, 0)) for s in SATS]
checks, later = cue('how late'), L[5]
V = (max(D) - min(D)) / max(0.8, later - 0.35 - (checks + 0.15)); T0 = checks + 0.15 - min(D) / V
ARR = [T0 + d / V for d in D]
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
WD = 0.55   # whoosh-deep peaks 0.55 s in
WF = 0.35
CUES = [
 (0.15, f'{L_}/sonar-ping.flac', f'{lo(2600)},afade=t=out:st=0.6:d=0.6', -31, 'pulse leaves the satellite'),
 (1.05, f'{L_}/sonar-ping.flac', f'{lo(2600)},{pitch(1.06)},afade=t=out:st=0.6:d=0.6', -34, 'second pulse'),
 (CUT[1] - WD, f'{L_}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -29, 'cut: pull back to the constellation'),
 (CUT[2] - WF, f'{L_}/whoosh-fast.flac', f'{lo(2400)},{pitch(0.9)}', -30, 'cut: back to the satellite'),
 (CUT[2] + 0.3, f'{L_}/clock-tick.flac', f'{lo(3000)},atrim=0:0.25', -30, 'THE TIME appears'),
 (L[2] + 2.3, f'{L_}/pop-soft.flac', lo(2600), -30, 'WHERE IT IS appears'),
 (CUT[3] - WD, f'{L_}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.9)}', -30, 'cut: four satellites over Earth'),
 (T0, f'{L_}/sonar-ping.flac', f'{lo(3000)},afade=t=out:st=0.8:d=0.8', -30, 'four signals leave together'),
] + [(ARR[i], f'{L_}/pop-soft.flac', f'{lo(2800)},{pitch(1 + 0.08 * k)}', -28, f'signal {i + 1} arrives') for k, i in enumerate(sorted(range(4), key=lambda i: ARR[i]))] + [
 (CUT[6] - WF, f'{L_}/whoosh-fast.flac', f'{lo(2400)}', -31, 'cut: the four spheres'),
 (cue('one spot'), f'{L_}/glass-ting.flac', f'{lo(3400)},afade=t=out:st=0.9:d=1.0', -28, 'YOU: the one spot'),
 (CUT[7] - 0.05, f'{L_}/impact-deep.flac', lo(900), -30, 'cut: the weird part'),
 (L[8] + 0.2, f'{L_}/clock-tick.flac', f'{lo(3000)},aloop=loop=12:size=9000,{pitch(1.3)},afade=t=out:st=2.6:d=0.6', -33, 'a day races by (clocks run)'),
 (cue('relativity'), f'{L_}/glass-ting.flac', f'{lo(3000)},{pitch(0.85)},afade=t=out:st=0.9:d=1.0', -31, 'RELATIVITY card'),
 (CUT[11] - WD, f'{L_}/whoosh-deep.flac', f'{lo(1200)},{pitch(0.75)}', -29, 'cut: the city from above'),
 (CUT[11], f'{L_}/city-night.flac', f'atrim=0:{L[12] - L[11]},afade=t=in:d=0.04,afade=t=out:st={L[12] - L[11] - 0.12}:d=0.04', -36, 'city bed (drift shot)'),
 (L[11] + 0.3, f'{L_}/radio-static.flac', f'{lo(2500)},atrim=0:2.4,afade=t=in:d=1.2,afade=t=out:st=1.8:d=0.6', -38, 'the fix drifts off'),
 (CUT[12] - WF, f'{L_}/whoosh-fast.flac', f'{lo(2400)},{pitch(0.95)}', -30, 'cut: the satellite clock'),
 (cue('a little slow') - 0.2, f'{L_}/servo-arm.flac', f'{lo(3000)},atrim=0:1.2,afade=t=out:st=0.9:d=0.3', -32, 'the dial turns back'),
 (CUT[13] - WD, f'{L_}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.9)}', -30, 'cut: back to the city'),
 (CUT[13], f'{L_}/city-night.flac', f'atrim=0:{T - CUT[13]},afade=t=in:d=0.04,afade=t=out:st={T - CUT[13] - 1.2}:d=1.2', -36, 'city bed (home shot)'),
 (L[13] + 0.75, f'{L_}/pop-soft.flac', f'{lo(2600)},{pitch(1.2)}', -27, 'the pin snaps home'),
 (L[13] + 0.85, f'{L_}/glass-ting.flac', f'{lo(3400)},afade=t=out:st=1.0:d=1.4', -30, 'YOU ARE HERE'),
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
