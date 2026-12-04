# The $125 million unit mix-up: voice (AI, r3-m02) up front, "Stay the Course" (Kevin MacLeod, CC BY 4.0) ducked
# under speech, and sounds with a visible cause, timed from the same words and line starts as the picture
# (mirrors src/timeline.ts and src/world.ts). CC0 library (library/sfx/cstack-cc0) only.
# usage: python3 mix.py [music_dB] [stem]
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
W = json.load(open(f'{HERE}/../src/words.json')); LS = json.load(open(f'{HERE}/../src/line_starts.json'))
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
def cue(p, nth=0):
    ps = [norm(x) for x in p.split()]; hits = [W[i]['s'] for i in range(len(W) - len(ps) + 1) if all(norm(W[i + j]['w']) == ps[j] for j in range(len(ps)))]
    return hits[nth]
VO_END = W[-1]['e']; T = VO_END + 2.0
L = '/home/user/video-editor/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'; MUSIC = f'{HERE}/work/StayTheCourse.mp3'
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 4
STEM = len(sys.argv) > 2
l = lambda i: LS[i - 1]
mixup, months, pounds, newtons, half, bigger, dipped, destroyed, lost = (cue('units'), cue('nine-month'), cue('pounds of force'), cue('newtons'),
    cue('four and a half newtons'), cue('bigger'), cue('It dipped'), cue('destroyed'), cue('lost to'))
PUFFS = [l(3) + 0.9, l(3) + 1.9, l(3) + 2.9, pounds - 0.2, pounds + 0.7]
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
WD = 0.55   # whoosh-deep peaks 0.55 s in: start that early so it peaks on the cut
CUES = [
 (mixup + 0.05, f'{L}/pop-soft.flac', f'{lo(2400)},{pitch(0.9)}', -27, 'lb tag peels off'),
 (l(2) - 0.1 - WD, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.85)}', -28, 'cut: pull back to the Earth-Mars trip'),
 (months + 0.6, f'{L}/glass-ting.flac', f'{lo(3500)},afade=t=out:st=0.4:d=0.6', -32, 'probe arrives at Mars'),
] + [
 (p, f'{L}/whoosh-fast.flac', f'{lo(1800)},{pitch(0.7 + 0.06 * i)}', -31, f'thruster puff {i + 1}') for i, p in enumerate(PUFFS)
] + [
 (b + 0.35, f'{L}/screen-tap.flac', f'{lo(3000)},{pitch(1 + 0.08 * i)}', -30, f'card {i + 1} lands in TEAM 1') for i, b in enumerate([l(4) + 0.5, pounds - 0.2, pounds + 0.7])
] + [
 (newtons + 0.2 + 0.18 * i, f'{L}/rubber-stamp.flac', f'{lo(2200)},{pitch(1 + 0.06 * i)}', -31, f'N stamp {i + 1}') for i in range(3)
] + [
 (l(6) - 0.1 - WD, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.9)}', -30, 'cut: the pound cube'),
] + [
 (half + 0.1 + 0.16 * i, f'{L}/pop-soft.flac', f'{lo(3000)},{pitch(1.0 + 0.07 * i)}', -29, f'newton cube {i + 1}') for i in range(5)
] + [
 (bigger - 0.35, f'{L}/whoosh-deep.flac', f'{lo(1200)},{pitch(0.75)}', -26, 'the real puff, 4.5x'),
 (l(8) - 0.1 - WD, f'{L}/whoosh-deep.flac', f'{lo(1300)},{pitch(0.95)}', -31, 'cut + pull out: paths split'),
 (dipped - 0.1, f'{L}/whoosh-deep.flac', f'{lo(1000)},{pitch(0.7)}', -27, 'the real path dives to 57 km'),
 (l(10) - 0.1, f'{L}/electric-spark-crackle.flac', f'{lo(2500)},aloop=loop=2:size=69120,afade=t=out:st=2.4:d=0.6', -31, 'sparks off the burning probe'),
 (destroyed - 0.05, f'{L}/impact-deep.flac', f'{lo(900)},afade=t=out:st=1.5:d=1.5', -27, 'the solar wing breaks off'),
 (lost - 0.15, f'{L}/card-riffle.flac', f'{lo(3000)}', -28, '$125,000,000 shatters'),
 (lost + 0.55, f'{L}/relay-click.flac', f'{lo(2500)}', -30, 'lb x 4.45 -> N chip'),
]
args = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VO, '-ss', '0', '-i', MUSIC]
fc = [f'[0]aresample=48000,aformat=channel_layouts=stereo,volume=10dB,apad=whole_dur={T}[vo]', '[vo]asplit=2[voA][key]',
      f'[1]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{T},afade=t=in:d=1.5,afade=t=out:st={T - 2.5}:d=2.5,volume={MUSIC_DB}dB[m]',
      '[m][key]sidechaincompress=threshold=0.06:ratio=3:attack=60:release=700:makeup=1[mduck]']
mix = ['[voA]', '[mduck]']
for c in CUES: args += ['-i', c[1]]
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
