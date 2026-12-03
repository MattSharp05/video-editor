# How a pin lock knows your key: voice (AI, r3-m02, Broadcast library) up front, "Half Mystery" (Kevin MacLeod, CC BY 4.0)
# ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture
# (src/words.json; mirrors src/timeline.ts and src/lock.ts). CC0 library (library/sfx/cstack-cc0) only.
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
MUSIC = f'{HERE}/work/HalfMystery.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 7.5
STEM = len(sys.argv) > 2
B = dict(inside=cue('Inside'), turn=cue('has to turn'), stack=cue('Each stack'), spring=cue('a spring pushes'), bottom=cue('The bottom pins'),
         slide=cue('Slide in'), notch=cue('each notch'), shear=cue('the shear line'), turns=cue('so the cylinder turns'), wrong=cue('A wrong key'),
         high=cue('too high'), nothingT=cue('and nothing turns'), five=cue('Five pins'), ten=cue('up to ten'), hundred=cue('a hundred thousand'))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
short = lambda d: f'atrim=0:{d},afade=t=out:st={d * 0.6:.2f}:d={d * 0.4:.2f}'
CUES = [
 (B['inside'] - 0.1, f'{L}/blade-slice.flac', f'{lo(2500)},{pitch(0.8)}', -31, 'key slides out of the lock'),
 (B['inside'] + 0.85, f'{L}/relay-click.flac', lo(3000), -29, 'pins drop across the shear line'),
 (B['turn'] + 0.15, f'{L}/vault-clank.flac', f'{lo(2200)},{short(0.45)}', -30, 'plug jolts and jams'),
 (B['stack'] - 0.45, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.9)}', -31, 'camera pushes in on one stack'),
 (B['spring'] + 0.2, f'{L}/relay-click.flac', f'{lo(2500)},{pitch(0.8)}', -31, 'spring presses the pins down'),
] + [(B['bottom'] + 0.35 + i * 0.22, f'{L}/pop-soft.flac', f'{lo(3000)},{pitch(0.9 + 0.08 * i)}', -31, f'bottom pin {i + 1} glows') for i in range(5)] + [
 (B['slide'] + 0.15, f'{L}/blade-slice.flac', f'{lo(2500)},{pitch(0.75)}', -30, 'right key slides in'),
 (B['slide'] + 0.5, f'{L}/tile-clicks.flac', f'{lo(3000)},atrim=0:{B["notch"] + 1.0 - B["slide"] - 0.5:.2f},afade=t=out:st={B["notch"] + 0.6 - B["slide"] - 0.5:.2f}:d=0.4', -33, 'pins ride the notches'),
 (B['shear'] - 0.1, f'{L}/glass-ting.flac', f'{lo(4500)},afade=t=out:st=0.6:d=0.6', -30, 'shear line traces across'),
 (B['turns'] - 0.15, f'{L}/padlock-open.flac', lo(3500), -26, 'cylinder turns'),
 (B['wrong'] + 0.5, f'{L}/blade-slice.flac', f'{lo(2200)},{pitch(0.7)}', -31, 'wrong key in'),
 (B['high'], f'{L}/pop-soft.flac', f'{lo(2000)},{pitch(0.7)}', -30, 'TOO HIGH pin lights red'),
 (B['nothingT'] + 0.1, f'{L}/vault-clank.flac', f'{lo(2000)},{short(0.45)}', -29, 'plug jams'),
 (B['five'] - 0.4, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.85)}', -30, 'pull back'),
 (B['hundred'] - 0.05, f'{L}/impact-deep.flac', lo(1500), -27, '100,000 lands; keys fill the stage'),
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
