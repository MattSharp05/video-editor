# Dropped bullet vs fired bullet: voice (AI, r3-m02, Broadcast library) up front, "Stay the Course" (Kevin MacLeod,
# CC BY 4.0) ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture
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
MUSIC = f'{HERE}/work/StayTheCourse.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 6.0
STEM = len(sys.argv) > 2
B = dict(fire=cue('flies out') + 0.05, pause=cue('Pause'), split=cue('But they hit') - 0.1, land=cue('ground together') + 0.3,
         gravity=cue('Gravity pulls'), look=cue('Look'), half=cue('In about half') - 0.1, still=cue('still lands'), air=cue('Real air') - 0.1, blink=cue('a blink later'), without=cue('Without air'), tie=cue('perfect tie'))
TL = (2 * 1.5 / 9.81) ** 0.5; AIR_A = B['air'] + 0.5; AIR_B = B['blink'] + 0.1; AIR_LAG = 0.04 * (AIR_B - AIR_A) / TL
lo = lambda f: f'lowpass=f={f}'
hi = lambda f: f'highpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
WP = 0.55   # whoosh-deep peaks 0.55 s in: start it that early so it peaks on the cut
CUES = [
 (B['fire'] - 0.01, f'{L}/impact-deep.flac', f'{hi(120)},{pitch(1.6)},afade=t=out:st=0.25:d=0.4', -22, 'muzzle flash (test barrel fires)'),
 (B['fire'] - 0.01, f'{L}/relay-click.flac', lo(4000), -28, 'electromagnet lets go'),
 (B['fire'] + 0.02, f'{L}/whoosh-fast.flac', f'{lo(5000)},{pitch(1.2)}', -28, 'bullet streaks out'),
 (B['pause'] - 0.02, f'{L}/clock-tick.flac', f'{lo(3500)},atrim=0:{B["split"] - B["pause"] - 0.1:.2f},afade=t=out:st={B["split"] - B["pause"] - 0.4:.2f}:d=0.3', -30, 'freeze: guess timer'),
 (B['split'] - WP, f'{L}/whoosh-deep.flac', f'{lo(1600)},{pitch(0.9)}', -29, 'CUT to the split screen'),
 (B['land'] - 0.02, f'{L}/impact-deep.flac', f'{lo(1200)}', -24, 'both touch down on one frame'),
 (B['land'] + 0.05, f'{L}/glass-ting.flac', f'{lo(5000)},{pitch(1.1)},afade=t=out:st=0.6:d=0.6', -30, 'TIE chip lights gold'),
 (B['gravity'] - 0.25, f'{L}/whoosh-fast.flac', f'areverse,{lo(3000)},{pitch(0.9)}', -31, 'rewind'),
 (B['look'] - 0.6, f'{L}/pop-soft.flac', f'{lo(2500)}', -29, 'replay landing'),
 (B['look'] - 0.25, f'{L}/whoosh-fast.flac', f'areverse,{lo(3000)},{pitch(0.95)}', -31, 'rewind'),
 (B['half'] - 0.35, f'{L}/pop-soft.flac', f'{lo(2500)},{pitch(1.05)}', -29, 'replay landing'),
 (B['half'] - WP, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -30, 'CUT to the crane view'),
 (B['still'] + 0.08, f'{L}/impact-deep.flac', f'{lo(1000)},{pitch(0.85)}', -25, 'both land, 500 m apart'),
 (B['air'] - WP, f'{L}/whoosh-deep.flac', f'{lo(1300)},{pitch(0.75)}', -31, 'CUT to the end split'),
 (AIR_B - 0.02, f'{L}/pop-soft.flac', lo(2000), -28, 'with air: dropped one lands'),
 (AIR_B + AIR_LAG - 0.02, f'{L}/pop-soft.flac', f'{lo(2200)},{pitch(1.15)}', -28, 'with air: fired one lands a blink later'),
 (B['without'] - 0.1, f'{L}/whoosh-fast.flac', f'areverse,{lo(3000)},{pitch(0.9)}', -31, 'rewind'),
 (B['tie'] + 0.08, f'{L}/impact-deep.flac', lo(1100), -25, 'without air: both land together'),
 (B['tie'] - 0.02, f'{L}/glass-ting.flac', f'{lo(5000)},afade=t=out:st=0.8:d=0.8', -28, 'PERFECT TIE'),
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
