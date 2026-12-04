# You have way more than five senses: sound. Voice (AI, r3-m02) up front, "Envision" (Kevin MacLeod, CC BY 4.0) ducked
# under speech, and soft sounds with a visible cause, timed from the same beats as the picture (src/beats.json; offsets
# mirror GEMS / Counter in src/Film.tsx). CC0 library (library/sfx/cstack-cc0) only. From a-brainteaser-video-dcbb53.
# usage: python3 sound/mix.py [music_dB] [stem]   (from film/) -> public/mix.wav, sound/cues.json
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
B = json.load(open(f'{HERE}/../src/beats.json'))
T = B['total']
L = '/home/user/video-editor/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/music/Envision.mp3'   # incompetech.com, CC BY 4.0 (also Broadcast's library copy)
MUSIC_START = 0.0
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else -8
STEM = len(sys.argv) > 2
pitch = lambda r: f'asetrate=48000*{r},aresample=48000'
# gem landings = GEMS[i].at in Film.tsx; each new sense lands a pop, rising in pitch as the count grows
land = [B['sight'], B['hearing'], B['smell'], B['taste'], B['touch2']]
lands = [(B['six'] + 0.2, 5)] + [(x + 0.35, i) for i, x in enumerate(land)] + [(B['arm'] + 0.35, 5), (B['balance'] + 0.35, 6),
         (B['heat'] + 0.55, 7), (B['cold'] + 0.55, 8), (B['pain'] + 0.45, 9), (B['hunger'] + 0.6, 10), (B['thirst'] + 0.6, 11)]
CUES = [
 (B['touch'] + 0.38, f'{L}/glass-ting.flac', 'lowpass=f=4000', -27, 'fingertip lands on the nose'),
 *[(t - 0.02, f'{L}/pop-soft.flac', f'{pitch(1 + 0.035 * k)},lowpass=f=2600', -26, f'gem {k + 1} lands') for t, k in lands],
 (B['myth'] - 0.03, f'{L}/rubber-stamp.flac', 'lowpass=f=5000', -20, 'MYTH stamp'),
 (B['nine'] - 0.1, f'{L}/whoosh-deep.flac', 'lowpass=f=1200', -28, 'camera rises, sockets 7-9 appear'),
 (B['twenty'] - 0.05, f'{L}/tile-clicks.flac', 'lowpass=f=3500,atrim=0:1.2,afade=t=out:st=0.9:d=0.3', -27, 'sockets ripple round the ring'),
 (B['muscles'] - 0.1, f'{L}/electrical-hum.flac', 'lowpass=f=1500,atrim=0:1.6,afade=t=in:d=0.2,afade=t=out:st=1.2:d=0.4', -32, 'signal runs up the arm'),
 (B['sloshes'] - 0.2, f'{L}/water-plunge.flac', 'lowpass=f=1800,atrim=0:1.2,afade=t=out:st=0.8:d=0.4', -30, 'fluid sloshes in the ring'),
 (B['heat'] - 0.3, f'{L}/electric-spark-crackle.flac', 'lowpass=f=2500,atrim=0:0.6,afade=t=out:st=0.4:d=0.2', -32, 'flame'),
 (B['pain'] - 0.05, f'{L}/blade-slice.flac', f'{pitch(1.2)},lowpass=f=4000', -30, 'needle pokes'),
 (B['thirst'] - 0.2, f'{L}/bubbles-burst.flac', 'lowpass=f=2500,atrim=0:0.8,afade=t=out:st=0.5:d=0.3', -31, 'water drains'),
 (B['five8'] - 0.05, f'{L}/whoosh-fast.flac', 'lowpass=f=2500', -29, 'the 5 is struck out'),
 *[(B['twenty8'] + 0.25 + 0.07 * (i - 12) - 0.02, f'{L}/pop-soft.flac', f'{pitch(1.3 + 0.03 * (i - 12))},lowpass=f=2800', -31, f'rain gem {i + 1}') for i in range(12, 24, 2)],
 (B['busted'] - 0.05, f'{L}/rubber-stamp.flac', 'lowpass=f=5000', -19, 'MYTH BUSTED stamp'),
]
args = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VO, '-ss', str(MUSIC_START), '-i', MUSIC]
fc = [f'[0]aresample=48000,aformat=channel_layouts=stereo,highpass=f=70,volume=10dB,apad=whole_dur={T}[vo]', '[vo]asplit=2[voA][key]',
      f'[1]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{T},afade=t=in:d=0.5,afade=t=out:st={T - 2.5}:d=2.5,volume={MUSIC_DB}dB[m]',
      '[m][key]sidechaincompress=threshold=0.06:ratio=3:attack=60:release=700:makeup=1[mduck]']
mix = ['[voA]', '[mduck]']
for t, src, flt, g, note in CUES:
    args += ['-i', src]
for i, (t, src, flt, g, note) in enumerate(CUES):
    d = int(max(0, t) * 1000)
    fc.append(f'[{i + 2}]aresample=48000,aformat=channel_layouts=stereo,{flt},volume={g}dB,adelay={d}|{d}[c{i}]'); mix.append(f'[c{i}]')
fc.append(''.join(mix) + f'amix=inputs={len(mix)}:normalize=0:duration=first,atrim=0:{T}[pre]')
fc.append('[pre]loudnorm=I=-14:TP=-2.0:LRA=11[out]')
if STEM:
    subprocess.run(args[:11] + ['-filter_complex', ';'.join(fc[:4]), '-map', '[voA]', f'{HERE}/work/stem_voice.wav', '-map', '[mduck]', f'{HERE}/work/stem_music.wav'], check=True); sys.exit()
subprocess.run(args + ['-filter_complex', ';'.join(fc), '-map', '[out]', '-ar', '48000', f'{HERE}/../public/mix.wav'], check=True)
json.dump([{'t': round(c[0], 2), 'note': c[4], 'src': c[1].split('/')[-1]} for c in CUES], open(f'{HERE}/cues.json', 'w'), indent=1)
print(len(CUES), 'cues;', round(len(CUES) / T * 10, 1), 'per 10 s; total', round(T, 2))
