# How an induction stove heats only the pan: voice (AI, r3-m02, Broadcast library) up front, "Envision" (Kevin MacLeod, CC BY 4.0)
# ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture
# (src/words.json; mirrors src/timeline.ts). CC0 library (library/sfx/cstack-cc0) only.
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
MUSIC = f'{HERE}/work/Envision.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else -1.5
STEM = len(sys.argv) > 2
B = dict(under=cue('Under the glass'), coil=cue('coil of copper'), elec=cue('Electricity flips'), twenty=cue('over 20,000'), field=cue('That makes a magnetic'),
         put=cue('Put an iron pan'), swirl=cue('swirling electric currents'), heat=cue('Those currents heat'), boils=cue('until the water boils'),
         ice=cue('But an ice cube'), melts=cue('barely melts'), swap=cue('Swap in an aluminum'), test=cue('Quick test'), sticks=cue('a magnet sticks'), works=cue('it works on induction'))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
short = lambda d: f'atrim=0:{d},afade=t=out:st={d * 0.6:.2f}:d={d * 0.4:.2f}'
CUES = [
 (0.0, f'{L}/bubbles-burst.flac', f'{lo(3000)},atrim=0:3.2,afade=t=in:d=0.2,afade=t=out:st=2.4:d=0.8', -33, 'pot boiling in the hook'),
 (B['under'] - 0.15, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.9)}', -31, 'pot lifts away, push down to the coil'),
 (B['elec'], f'{L}/electrical-hum.flac', f'{lo(1200)},atrim=0:4.5,afade=t=in:d=0.2,afade=t=out:st=3.5:d=1.0', -32, 'current runs in the coil'),
 (B['twenty'], f'{L}/pop-soft.flac', lo(3000), -31, '20,000+ card'),
 (B['field'], f'{L}/electric-zap.flac', f'{lo(3500)},{short(0.7)}', -35, 'field loops rise'),
 (B['put'] + 0.45, f'{L}/vault-clank.flac', f'{lo(2500)},{pitch(1.2)},{short(0.6)}', -31, 'iron pot set down on the glass'),
 (B['swirl'], f'{L}/electric-spark-crackle.flac', f'{lo(3000)},{short(1.2)}', -35, 'currents swirl in the base'),
 (B['heat'] + 0.3, f'{L}/bubbles-burst.flac', f'{lo(3000)},atrim=0:4,afade=t=in:d=1.5,afade=t=out:st=3:d=1', -32, 'water starts to boil'),
 (B['ice'] - 0.1, f'{L}/glass-ting.flac', f'{lo(5000)},{pitch(1.1)},afade=t=out:st=0.6:d=0.6', -32, 'ice cube close-up'),
 (B['swap'] - 0.05 - 0.55, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.85)}', -30, 'hard cut to the wide swap (whoosh peaks on the cut)'),
 (B['swap'] + 1.25, f'{L}/vault-clank.flac', f'{lo(3500)},{pitch(1.4)},{short(0.5)}', -33, 'aluminium pot set down'),
 (B['test'], f'{L}/whoosh-fast.flac', f'{lo(2500)},{pitch(1.1)}', -34, 'magnets slide in'),
 (B['sticks'] + 0.15, f'{L}/padlock-close.flac', f'{lo(4000)}', -29, 'magnet snaps onto the iron pot'),
 (B['sticks'] + 0.45, f'{L}/tile-clicks.flac', f'{lo(3000)},{short(0.5)}', -32, 'other magnet falls off the aluminium pot'),
 (B['works'], f'{L}/impact-deep.flac', lo(1500), -31, 'STICKS = WORKS'),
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
