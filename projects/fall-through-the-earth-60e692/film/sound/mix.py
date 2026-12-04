# Fall through the Earth: voice (AI, r3-m02, Broadcast library) up front, "Stay the Course" (Kevin MacLeod, CC BY 4.0)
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
MUSIC = f'{HERE}/work/music.mp3'   # "Stay the Course", incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
STEM = len(sys.argv) > 2
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
def cue(w, nth=0):
    return [x['s'] for x in W if norm(x['w']) == w][nth]
T_JUMP, T_PAUSE = cue('jump', 1), cue('pause')
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
WD = 0.55   # whoosh-deep peaks 0.55 s in
WF = 0.35
ARR = L[9] - 0.2   # race arrival (timeline.ts tau: lineEnd(8) + 0.1)
FAN_END = VO_END + 0.2
CUES = [
 (0.35, f'{L_}/electrical-hum.flac', f'{lo(600)},{pitch(0.7)},atrim=0:{L[1] - 0.75},afade=t=in:d=0.3,afade=t=out:st={L[1] - 1.2}:d=0.4', -30, 'the drill bores down the tunnel'),
 (1.0, f'{L_}/pop-soft.flac', lo(2600), -32, 'TRIP TIME ??:?? card'),
 (CUT[1] - WF, f'{L_}/whoosh-fast.flac', f'{lo(2400)},{pitch(0.9)}', -31, 'cut: inside the tunnel'),
 (L[1] + 1.3, f'{L_}/pop-soft.flac', f'{lo(2600)},{pitch(0.9)}', -31, 'NO AIR tag; motes fade'),
 (CUT[2] - WF, f'{L_}/whoosh-fast.flac', f'{lo(2400)},{pitch(1.05)}', -31, 'cut: the lip'),
 (T_JUMP - 0.1, f'{L_}/whoosh-fast.flac', f'{lo(3000)},{pitch(1.25)}', -30, 'you tip into the hole'),
 (T_PAUSE - 0.05, f'{L_}/impact-deep.flac', lo(900), -31, 'freeze: pause and guess'),
 (T_PAUSE + 0.2, f'{L_}/clock-tick.flac', f'{lo(4000)},atrim=0:{L[3] - T_PAUSE - 0.4},afade=t=out:st={L[3] - T_PAUSE - 0.6}:d=0.2', -29, 'countdown ring ticks'),
 (CUT[3] - WD, f'{L_}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.85)}', -29, 'cut: the fall begins'),
 (L[3] + 0.6, f'{L_}/whoosh-deep.flac', f'{lo(1800)},{pitch(0.6)}', -32, 'the fall gathers speed'),
 (CUT[4] - WF, f'{L_}/whoosh-fast.flac', f'{lo(2800)},{pitch(1.2)}', -29, 'cut: through the centre at top speed'),
 (L[4] + 0.9, f'{L_}/pop-soft.flac', f'{lo(2800)},{pitch(1.1)}', -31, '7.9 km/s tag'),
 (CUT[5] - WD, f'{L_}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.9)}', -30, 'cut: climbing, slowing'),
 (L[6] - 0.45, f'{L_}/padlock-close.flac', lo(2500), -31, 'arrives, speed 0'),
 (L[6] + 0.8, f'{L_}/glass-ting.flac', f'{lo(3600)},afade=t=out:st=1.0:d=1.2', -28, '42 MIN card'),
 (CUT[7] - WD, f'{L_}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -30, 'cut: the twist'),
 (L[7] + 0.4, f'{L_}/pop-soft.flac', f'{lo(2800)},{pitch(1.2)}', -31, 'city A lights'),
 (L[7] + 0.65, f'{L_}/pop-soft.flac', f'{lo(2800)},{pitch(1.35)}', -31, 'city B lights'),
 (L[7] + 1.0, f'{L_}/electrical-hum.flac', f'{lo(600)},{pitch(0.8)},atrim=0:1.4,afade=t=in:d=0.2,afade=t=out:st=1.0:d=0.4', -31, 'the city tunnel is drilled'),
 (CUT[8] - WF, f'{L_}/whoosh-fast.flac', f'{lo(2400)}', -31, 'cut: the race'),
 (L[8] + 0.35, f'{L_}/whoosh-deep.flac', f'{lo(1600)},{pitch(0.7)}', -31, 'both capsules drop'),
 (ARR, f'{L_}/glass-ting.flac', f'{lo(3600)},{pitch(1.1)},afade=t=out:st=1.0:d=1.0', -28, 'both arrive together'),
 (CUT[9] - WF, f'{L_}/whoosh-fast.flac', f'{lo(2400)},{pitch(0.95)}', -31, 'cut: steep vs gentle'),
 (L[9] + 0.3, f'{L_}/pop-soft.flac', lo(2600), -31, 'gravity arrows'),
 (L[9] + 0.9, f'{L_}/pop-soft.flac', f'{lo(2600)},{pitch(1.2)}', -32, 'the part along the tunnel'),
 (L[9] + 2.2, f'{L_}/glass-ting.flac', f'{lo(3400)},{pitch(0.95)},afade=t=out:st=0.9:d=1.0', -30, 'SAME 42 MIN'),
 (CUT[10] - WD, f'{L_}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -30, 'cut: many tunnels'),
 (FAN_END - 0.05, f'{L_}/impact-deep.flac', lo(1200), -32, 'every capsule arrives at once'),
 (FAN_END, f'{L_}/glass-ting.flac', f'{lo(3800)},{pitch(1.15)},afade=t=out:st=1.2:d=1.2', -27, '42 MIN'),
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
