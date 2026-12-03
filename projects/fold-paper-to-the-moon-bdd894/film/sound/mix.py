# Fold paper to the Moon: voice (AI, r3-m02, Broadcast library) up front, Inspired (Kevin MacLeod,
# CC BY 4.0) ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture
# (src/words.json; mirrors src/timeline.ts). CC0 library (library/sfx/cstack-cc0) + synthesized noise only (labelled 'syn:').
# usage: python3 mix.py [music_dB] [stem]
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
W = json.load(open(f'{HERE}/../src/words.json'))
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
def cue(p, nth=0):
    ps = [norm(x) for x in p.split()]; hits = [W[i]['s'] for i in range(len(W) - len(ps) + 1) if all(norm(W[i + j]['w']) == ps[j] for j in range(len(ps)))]
    return hits[nth]
VO_END = W[-1]['e']; T = VO_END + 1.6   # = DUR_S in timeline.ts
ROOT = '/home/user/video-editor'
L = f'{ROOT}/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/work/Inspired.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 7.5
STEM = len(sys.argv) > 2
B = dict(moon=cue('moon.'), sheet=cue('A sheet') - 0.1, fold=cue('But every'), ten=cue('Ten folds'), mug=cue('mug.'),
         pause=cue('Now pause') - 0.1, tallestEnd=[w['e'] for w in W if norm(w['w']) == 'building'][0], just=cue('Just 23.'),
         space=cue('At 30'), reaches=cue('reaches space.'), at42=cue('At 42,'), past=cue('past the moon.'), record=cue('In real life,') - 0.1,
         twelve=cue('12'), doubling=cue("That's how"))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
CUES = [
 (0.1, f'{L}/whoosh-deep.flac', f'{lo(1200)},{pitch(0.7)}', -30, 'the thread climbs toward the Moon'),
 (B['moon'] - 0.05, f'{L}/glass-ting.flac', f'{lo(3200)},afade=t=out:st=0.8:d=1.0', -29, 'the thread passes the Moon'),
 (B['sheet'] - 0.35, f'{L}/whoosh-fast.flac', f'{lo(2200)},{pitch(0.85)}', -29, 'cut: space -> one sheet on the desk'),
 (B['fold'] + 0.1, f'{L}/card-riffle.flac', f'{lo(3500)},atrim=0:0.35,afade=t=out:st=0.2:d=0.15', -27, 'fold 1'),
 (B['fold'] + 0.52, f'{L}/card-riffle.flac', f'{lo(3500)},{pitch(1.1)},atrim=0:0.35,afade=t=out:st=0.2:d=0.15', -27, 'fold 2'),
 (B['fold'] + 0.94, f'{L}/card-riffle.flac', f'{lo(3500)},{pitch(1.2)},atrim=0:0.35,afade=t=out:st=0.2:d=0.15', -27, 'fold 3'),
 (B['ten'] - 0.1, f'{L}/tile-clicks.flac', f'{lo(3000)},atrim=0:1.0,afade=t=out:st=0.7:d=0.3', -33, 'folds 4-10 stack up'),
 (B['mug'], f'{L}/pop-soft.flac', lo(2600), -28, '10 cm: as tall as the mug'),
 (B['pause'] - 0.5, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.85)}', -29, 'cut: desk -> city at night'),
 (B['tallestEnd'] + 0.15, f'{L}/clock-tick.flac', f'{lo(3000)},atrim=0:0.25', -27, 'guess dot 1'),
 (B['tallestEnd'] + 0.55, f'{L}/clock-tick.flac', f'{lo(3000)},atrim=0:0.25', -27, 'guess dot 2'),
 (B['tallestEnd'] + 0.95, f'{L}/clock-tick.flac', f'{lo(3000)},atrim=0:0.25', -27, 'guess dot 3'),
 (B['just'] - 0.1, f'{L}/whoosh-fast.flac', f'{lo(2600)},{pitch(1.1)}', -27, 'the stack shoots up past the tower'),
 (B['just'] + 0.8, f'{L}/glass-ting.flac', f'{lo(3200)},afade=t=out:st=0.6:d=0.8', -31, '839 m: past the top'),
 (B['space'] - 0.1, f'{L}/whoosh-deep.flac', f'{lo(1200)},{pitch(0.75)}', -28, 'pull back to the curve of the Earth'),
 (B['reaches'], f'{L}/sonar-ping.flac', f'{lo(3000)},afade=t=out:st=0.8:d=0.8', -32, 'the tip crosses 100 km'),
 (B['at42'] - 0.1, f'{L}/whoosh-deep.flac', f'{lo(1000)},{pitch(0.65)}', -27, 'pull back to Earth and Moon'),
 (B['past'], f'{L}/glass-ting.flac', f'{lo(3500)},afade=t=out:st=1.0:d=1.2', -29, 'the tip passes the Moon'),
 (B['record'], f'{L}/impact-deep.flac', lo(900), -31, 'cut: back to the desk, 12 folds'),
 (B['twelve'], f'{L}/rubber-stamp.flac', lo(2200), -30, 'WORLD RECORD card'),
 (B['doubling'], f'{L}/glass-ting.flac', f'{lo(3000)},{pitch(0.9)},afade=t=out:st=1.0:d=1.4', -31, 'x2 x2 x2 = the Moon'),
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
