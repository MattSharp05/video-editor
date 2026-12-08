# Sound for "17 Seconds, 422 Times": voice up front, Floating Cities (Kevin MacLeod, CC BY 4.0, the brief's track)
# ducked under speech, and a few quiet CC0 cues from the picture's events, timed from the same words.json the film
# reads (cue() as in src/lib.ts; ACTS start 0.08 s before their phrase). Restraint: ~2.7 cues per 10 s.
# usage (from film/): python3 sound/mix.py MUSIC.mp3 [music_db] [--stems]
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
W = json.load(open(f'{HERE}/../src/words.json'))
norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())
def cue(p, nth=None, end=False):
    ps = [norm(x) for x in p.split()]
    hits = [i for i in range(len(W) - len(ps) + 1) if all(norm(W[i + j]['w']) == x for j, x in enumerate(ps))]
    assert hits and (nth is not None or len(hits) == 1), (p, len(hits))
    i = hits[nth or 0]
    return W[i + len(ps) - 1]['e'] if end else W[i]['s']
T = round(W[-1]['e'] + 1.2, 3)        # = TOTAL_S in src/lib.ts
L = '/home/user/video-editor/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = sys.argv[1]
MUSIC_DB = float(sys.argv[2]) if len(sys.argv) > 2 and not sys.argv[2].startswith('-') else 4    # measured 2026-12-08: +4 dB puts Floating Cities ~11 dB under the voice in 1-4 kHz (+12 was 3 dB under)
STEM = '--stems' in sys.argv
soft = 'lowpass=f=2500'
CUES = [
 (cue('That is the marathon') - 0.1, f'{L}/whoosh-deep.flac', 'lowpass=f=1800', -20, 'camera rises off the track onto the marathon road'),
 (cue('under two hours', end=True) - 0.05, f'{L}/impact-deep.flac', 'lowpass=f=900', -24, 'Sawe crosses the finish line'),
 (cue('17 seconds', 1) + 0.3, f'{L}/pop-soft.flac', soft, -24, 'he crosses the 100 m line, board ticks'),
 (cue('21') - 0.2, f'{L}/whoosh-fast.flac', 'lowpass=f=2000', -26, 'speed dial swings to 21 km/h'),
 (cue('Try') + 0.2, f'{L}/pop-soft.flac', soft + ',asetrate=48000*1.12,aresample=48000', -24, 'your lane lights up'),
 (cue('Bolt ran') - 0.1, f'{L}/whoosh-fast.flac', 'lowpass=f=2200', -21, 'Bolt drives out of the blocks'),
 (cue('Race') + 0.32, f'{L}/whoosh-fast.flac', 'lowpass=f=2200', -23, 'the race replay starts'),
 (cue('only at') - 0.2, f'{L}/impact-deep.flac', 'lowpass=f=1000', -21, 'Bolt hits 100 m: freeze, Sawe at 56 m'),
 (cue('So Bolt') + 0.2, f'{L}/pop-soft.flac', soft, -25, '100 / 56 = 1.8x appears'),
 (cue('Sawe keeps') - 0.3, f'{L}/tile-clicks.flac', 'lowpass=f=2400,atrim=0:1.6,afade=t=out:st=1.0:d=0.6', -30, 'split board races to 422'),
 (cue('Could') - 0.05, f'{L}/pop-soft.flac', soft + ',asetrate=48000*0.9,aresample=48000', -24, 'back to your lane, 0 / 422'),
]
args = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VO, '-i', MUSIC]
fc = [f'[0]aresample=48000,aformat=channel_layouts=stereo,highpass=f=70,volume=10dB,apad=whole_dur={T}[vo]', '[vo]asplit=2[voA][key]',
      f'[1]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{T},afade=t=in:d=1.5,afade=t=out:st={T - 2.5}:d=2.5,volume={MUSIC_DB}dB[m]',
      '[m][key]sidechaincompress=threshold=0.06:ratio=3:attack=60:release=700:makeup=1[mduck]']
if STEM:
    subprocess.run(args + ['-filter_complex', ';'.join(fc), '-map', '[voA]', f'{HERE}/work/stem_voice.wav', '-map', '[mduck]', f'{HERE}/work/stem_music.wav'], check=True); sys.exit()
mix = ['[voA]', '[mduck]']
for t, src, flt, g, note in CUES: args += ['-i', src]
for i, (t, src, flt, g, note) in enumerate(CUES):
    d = int(max(0, t) * 1000)
    fc.append(f'[{i + 2}]aresample=48000,aformat=channel_layouts=stereo,{flt},volume={g}dB,adelay={d}|{d}[c{i}]'); mix.append(f'[c{i}]')
fc.append(''.join(mix) + f'amix=inputs={len(mix)}:normalize=0:duration=first,atrim=0:{T}[out]')
subprocess.run(args + ['-filter_complex', ';'.join(fc), '-map', '[out]', '-ar', '48000', f'{HERE}/work/mix.wav'], check=True)
json.dump([{'t': round(c[0], 2), 'note': c[4]} for c in CUES], open(f'{HERE}/cues.json', 'w'), indent=1)
print(len(CUES), 'cues over', T, 's =', round(len(CUES) / T * 10, 1), 'per 10 s')
