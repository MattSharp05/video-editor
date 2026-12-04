# How an elevator lifts with a tiny motor: voice (AI, r3-m02, Broadcast library) up front, "Inspired" (Kevin MacLeod,
# CC BY 4.0) ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture
# (src/words.json; mirrors src/timeline.ts and src/geo.ts). CC0 library (library/sfx/cstack-cc0) only.
# usage: python3 mix.py [music_dB] [stem]
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
W = json.load(open(f'{HERE}/../src/words.json'))
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
def cue(p, nth=0):
    ps = [norm(x) for x in p.split()]; hits = [W[i]['s'] for i in range(len(W) - len(ps) + 1) if all(norm(W[i + j]['w']) == ps[j] for j in range(len(ps)))]
    return hits[nth]
VO_END = W[-1]['e']; T = VO_END + 1.4   # = DUR_S in timeline.ts
L = '/home/user/video-editor/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/work/Inspired.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else -1.5
STEM = len(sys.argv) > 2
B = dict(motor0=cue('motor lifts far'), car=cue('The car hangs'), cables=cue('steel cables'), wheel=cue('over a wheel'), cw=cue('heavy counterweight'),
         weighs=cue('It weighs as'), half=cue('plus about half'), balance=cue('So the two sides'), friend=cue('a friend on'), six=cue('Say six people'),
         now=cue("Now it's"), motor=cue('So the motor mostly'), diff=cue('the difference'), without=cue('Without the counterweight'), all=cue('lift all'))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
short = lambda d: f'atrim=0:{d},afade=t=out:st={d * 0.6:.2f}:d={d * 0.4:.2f}'
CUT1, CUT2, DROP = B['balance'] - 0.1, B['six'] - 0.1, B['friend'] + 0.15
CUES = [
 (0.0, f'{L}/electrical-hum.flac', f'{lo(1200)},atrim=0:3.2,afade=t=in:d=0.3,afade=t=out:st=2.4:d=0.8', -33, 'motor hums in the hook'),
 (B['car'] - 0.75, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.9)}', -31, 'camera drops down the shaft to the car'),
 (B['cables'], f'{L}/rope-or-cable-winch.flac', f'{lo(3000)},atrim=0:2.5,afade=t=in:d=0.3,afade=t=out:st=1.8:d=0.7', -34, 'glint runs up the cables'),
 (B['cw'], f'{L}/vault-clank.flac', f'{lo(2500)},{pitch(0.8)},{short(0.7)}', -32, 'counterweight shown'),
 (B['weighs'] + 0.2, f'{L}/tile-clicks.flac', f'{lo(4000)},{short(0.8)}', -33, 'ten plates light amber'),
 (B['half'] + 0.1, f'{L}/tile-clicks.flac', f'{lo(4000)},{pitch(1.2)},{short(0.6)}', -33, 'five plates light coral'),
 (CUT1 - 0.55, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.85)}', -30, 'hard cut to the seesaw (peaks on the cut)'),
 (DROP + 0.12, f'{L}/impact-deep.flac', lo(1500), -29, 'counterweight lands on the seesaw'),
 (DROP + 0.3, f'{L}/ship-creak.flac', f'{lo(2500)},atrim=0:1.6,afade=t=out:st=1.0:d=0.6', -34, 'plank rocks level'),
 (CUT2 - 0.3, f'{L}/whoosh-fast.flac', f'{lo(2500)},{pitch(1.1)}', -33, 'hard cut back to the car'),
] + [(B['six'] + 0.6 + i * 0.22, f'{L}/pop-soft.flac', f'{lo(3000)},{pitch(1 + i * 0.05)}', -36, f'person {i + 1} steps in') for i in range(6)] + [
 (B['motor'] - 0.1, f'{L}/electrical-hum.flac', f'{lo(1200)},atrim=0:4.5,afade=t=in:d=0.3,afade=t=out:st=3.6:d=0.9', -32, 'motor works, car rises'),
 (B['diff'], f'{L}/pop-soft.flac', lo(3000), -31, '~50 kg card'),
 (B['without'] + 0.1, f'{L}/relay-click.flac', f'{lo(4000)},{short(0.4)}', -32, 'counterweight goes'),
 (B['without'] + 0.6, f'{L}/electric-spark-crackle.flac', f'{lo(2500)},{short(1.4)}', -36, 'motor strains red'),
 (B['all'], f'{L}/impact-deep.flac', lo(1500), -30, '1,450 kg card'),
]
args = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VO, '-ss', '0', '-i', MUSIC]
fc = [f'[0]aresample=48000,aformat=channel_layouts=stereo,volume=10dB,apad=whole_dur={T}[vo]', '[vo]asplit=2[voA][key]',
      f'[1]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{T},afade=t=in:d=1.0,afade=t=out:st={T - 1.8}:d=1.8,volume={MUSIC_DB}dB[m]',
      '[m][key]sidechaincompress=threshold=0.06:ratio=3:attack=60:release=700:makeup=1[mduck]']
mix = ['[voA]', '[mduck]']
for i, (t, src, flt, g, note) in enumerate(CUES): args += ['-i', src]
for i, (t, src, flt, g, note) in enumerate(CUES):
    d = int(max(0, t) * 1000)
    fc.append(f'[{i + 2}]aresample=48000,aformat=channel_layouts=stereo,{flt},volume={g}dB,adelay={d}|{d}[c{i}]'); mix.append(f'[c{i}]')
fc.append(''.join(mix) + f'amix=inputs={len(mix)}:normalize=0:duration=first,atrim=0:{T}[pre]')
fc.append('[pre]loudnorm=I=-14:TP=-2.0:LRA=11[out]')
if STEM:
    subprocess.run(args[:11] + ['-filter_complex', ';'.join(fc[:4]), '-map', '[voA]', f'{HERE}/work/stem_voice.wav', '-map', '[mduck]', f'{HERE}/work/stem_music.wav'], check=True); sys.exit()
subprocess.run(args + ['-filter_complex', ';'.join(fc), '-map', '[out]', '-ar', '48000', f'{HERE}/work/mix.wav'], check=True)
json.dump([{'t': round(c[0], 2), 'note': c[4], 'src': c[1].split('/')[-1]} for c in CUES], open(f'{HERE}/cues.json', 'w'), indent=1)
print(len(CUES), 'cues;', round(len(CUES) / T * 10, 1), 'per 10 s; total', round(T, 2))
