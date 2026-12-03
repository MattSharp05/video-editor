# Hammer and feather on the Moon: voice (AI, r3-m02, Broadcast library) up front, "Immersed" (Kevin MacLeod, CC BY 4.0)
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
MUSIC = f'{HERE}/work/Immersed.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 7.5
STEM = len(sys.argv) > 2
B = dict(rel=cue('same time') + 0.1, pause=cue('Pause'), earth=cue('On Earth') - 0.12, air=cue('Air pushes'), moon=cue('But the Moon') - 0.12,
         land=cue('ground together') + 0.25, tie=cue("It's a tie"), y1971=cue('In 1971') - 0.12, galileo=cue('He said Galileo'))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
WP = 0.55   # whoosh-deep peaks 0.55 s in: start it that early so it peaks on the cut
CUES = [
 (B['rel'] - 0.02, f'{L}/relay-click.flac', lo(3000), -27, 'start line releases both'),
 (B['pause'] - 0.02, f'{L}/clock-tick.flac', f'{lo(3500)},atrim=0:{B["earth"] - B["pause"] - 0.1:.2f},afade=t=out:st={B["earth"] - B["pause"] - 0.4:.2f}:d=0.3', -30, 'freeze: guess timer ring'),
 (B['earth'] - WP, f'{L}/whoosh-deep.flac', f'{lo(1600)},{pitch(0.9)}', -29, 'CUT to Earth'),
 (B['earth'] + 0.35 + 0.57, f'{L}/impact-deep.flac', lo(1800), -24, 'hammer hits the grass'),
 (B['air'] - 0.1, f'{L}/wing-flutter.flac', f'{lo(3000)},afade=t=out:st=1.0:d=0.8', -32, 'feather flutters in the air'),
 (B['moon'] - WP, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -29, 'CUT back to the Moon'),
 (B['land'] - 0.02, f'{L}/impact-deep.flac', f'{lo(900)},{pitch(0.8)}', -24, 'both touch down on one frame'),
 (B['tie'] + 0.05, f'{L}/glass-ting.flac', f'{lo(5000)},{pitch(1.1)},afade=t=out:st=0.6:d=0.6', -29, 'TIE chip lights gold'),
 (B['y1971'] + 0.2, f'{L}/whoosh-deep.flac', f'{lo(1300)},{pitch(0.75)}', -30, 'crane back to the lunar module'),
 (B['galileo'] - 0.02, f'{L}/pop-soft.flac', f'{lo(2500)},{pitch(0.9)}', -28, 'GALILEO WAS RIGHT appears'),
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
