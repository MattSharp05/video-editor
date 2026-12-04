# The snail in the well: sound. Voice (AI, r3-m02) up front, "Half Mystery" (Kevin MacLeod, CC BY 4.0) ducked under
# speech, and soft CC0 sounds with a visible cause, timed from src/beats.json with the same offsets as src/Film.tsx.
# CC0 library (library/sfx/cstack-cc0) only. Music: sound/src/half-mystery.mp3 (incompetech.com; git-ignored, re-fetch
# from the brief's source_url).
# usage: python3 sound/mix.py [music_dB] [stem]   (from film/) -> public/mix.wav, sound/cues.json
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
B = json.load(open(f'{HERE}/../src/beats.json'))
T = B['total']
L = '/home/user/video-editor/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/src/half-mystery.mp3'
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 11
STEM = len(sys.argv) > 2
pitch = lambda r: f'asetrate=48000*{r},aresample=48000'
lerp = lambda a, b, u: a + (b - a) * u
COUNT_A, COUNT_B = B['count'] + 0.35, B['seven_m'] - 0.15          # = Film.tsx
CUES = [
 (0.05, f'{L}/pop-soft.flac', 'lowpass=f=2600', -26, 'hook card'),
 (B['well'] + 0.2, f'{L}/whoosh-deep.flac', 'lowpass=f=1100', -30, 'camera pulls back to the whole well'),
 (B['ten'] - 0.3, f'{L}/tile-clicks.flac', 'lowpass=f=2500,atrim=0:0.9', -31, 'ruler ticks draw 0-10'),
 (B['climb1'] - 0.1, f'{L}/whoosh-fast.flac', f'{pitch(1.1)},lowpass=f=2400', -29, 'day 1: snail climbs 3'),
 (B['slide1'] + 0.15, f'{L}/whoosh-deep.flac', f'{pitch(0.8)},lowpass=f=900', -28, 'night 1: snail slides 2'),
 (B['slide1'] + 1.25, f'{L}/pop-soft.flac', 'lowpass=f=2400', -28, '"1 m" tag'),
 *[(B['guess_end'] + 0.2 + 0.5 * k, f'{L}/clock-tick.flac', 'lowpass=f=3000,atrim=0:0.25', -27, f'guess ring tick {k + 1}') for k in range(4)],
 (B['oneday_end'] - 0.05, f'{L}/rubber-stamp.flac', 'lowpass=f=1800', -30, '"10 DAYS?" stamps in grey'),
 *[(lerp(COUNT_A, COUNT_B, i / 6) - 0.02, f'{L}/pop-soft.flac', f'{pitch(1 + 0.06 * i)},lowpass=f=2400', -30, f'day {i + 1} ends') for i in range(1, 7)],
 (B['day8'] + 0.35, f'{L}/whoosh-fast.flac', f'{pitch(1.2)},lowpass=f=2600', -27, 'day 8: the last climb'),
 (B['to10_end'], f'{L}/glass-ting.flac', 'lowpass=f=3500', -28, 'snail reaches the rim (OUT)'),
 (B['night8'] - 0.1, f'{L}/whoosh-deep.flac', f'{pitch(0.75)},lowpass=f=800', -31, 'moon rises'),
 (B['never'] + 0.12, f'{L}/relay-click.flac', 'lowpass=f=2500', -29, 'the night-8 slide is crossed out'),
 (B['eight'] - 0.02, f'{L}/impact-deep.flac', 'lowpass=f=500', -25, '8 DAYS lands'),
 (B['notten'] + 0.05, f'{L}/rubber-stamp.flac', 'lowpass=f=1800', -29, '10 struck through'),
 (B['ask2'], f'{L}/pop-soft.flac', f'{pitch(1.2)},lowpass=f=2600', -28, 'YOUR GUESS? card'),
]
args = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VO, '-i', MUSIC]
fc = [f'[0]aresample=48000,aformat=channel_layouts=stereo,highpass=f=70,volume=10dB,apad=whole_dur={T}[vo]', '[vo]asplit=2[voA][key]',
      f'[1]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{T},afade=t=in:d=1.0,afade=t=out:st={T - 2.5}:d=2.5,volume={MUSIC_DB}dB[m]',
      '[m][key]sidechaincompress=threshold=0.06:ratio=3:attack=60:release=700:makeup=1[mduck]']
mix = ['[voA]', '[mduck]']
for t, src, flt, g, note in CUES: args += ['-i', src]
for i, (t, src, flt, g, note) in enumerate(CUES):
    d = int(max(0, t) * 1000)
    fc.append(f'[{i + 2}]aresample=48000,aformat=channel_layouts=stereo,{flt},volume={g}dB,adelay={d}|{d}[c{i}]'); mix.append(f'[c{i}]')
fc.append(''.join(mix) + f'amix=inputs={len(mix)}:normalize=0:duration=first,atrim=0:{T}[pre]')
fc.append('[pre]loudnorm=I=-14:TP=-2.0:LRA=11[out]')
if STEM:
    subprocess.run(args[:9] + ['-filter_complex', ';'.join(fc[:4]), '-map', '[voA]', f'{HERE}/work/stem_voice.wav', '-map', '[mduck]', f'{HERE}/work/stem_music.wav'], check=True); sys.exit()
subprocess.run(args + ['-filter_complex', ';'.join(fc), '-map', '[out]', '-ar', '48000', f'{HERE}/../public/mix.wav'], check=True)
json.dump([{'t': round(c[0], 2), 'note': c[4], 'src': c[1].split('/')[-1]} for c in CUES], open(f'{HERE}/cues.json', 'w'), indent=1)
print(len(CUES), 'cues;', round(len(CUES) / T * 10, 1), 'per 10 s; total', round(T, 2))
