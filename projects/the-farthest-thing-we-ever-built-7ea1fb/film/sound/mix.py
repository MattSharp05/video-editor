# The farthest thing we ever built: voice (AI, r3-m02, Broadcast library) up front, Floating Cities (Kevin MacLeod,
# CC BY 4.0) ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture
# (src/words.json; mirrors src/timeline.ts). CC0 library (library/sfx/cstack-cc0) + synthesized noise only (labelled 'syn:').
# usage: python3 mix.py [music_dB]
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
W = json.load(open(f'{HERE}/../src/words.json'))
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
def cue(p, nth=0):
    ps = [norm(x) for x in p.split()]; hits = [W[i]['s'] for i in range(len(W) - len(ps) + 1) if all(norm(W[i + j]['w']) == ps[j] for j in range(len(ps)))]
    return hits[nth]
VO_END = W[-1]['e']; T = VO_END + 1.6   # = DUR_S in timeline.ts
L = '/home/user/video-editor/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/work/FloatingCities.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 6.0
B = dict(cut1=cue('It flew') - 0.1, jup=cue('Jupiter'), sat=cue('Saturn'), never=cue('never stopped'), billion=cue('billion'),
         radio=cue('Its radio') - 0.1, fridge=cue('fridge'), cut3=cue('Its signal') - 0.1, light=cue('speed of light'), reach=cue('reach us'),
         cut4=cue('It carries') - 0.1, golden=cue('golden'), rain=cue('Rain'), heart=cue('heartbeat'), hello=cue('Hello'), incase=cue('In case'))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
sig0, sig1 = B['light'] - 0.2, B['reach'] + 0.15
CUES = [
 (0.0, f'{L}/whoosh-deep.flac', f'{lo(1000)},{pitch(0.6)}', -32, 'open on Voyager, drifting'),
 (0.5, f'{L}/sonar-ping.flac', f'{lo(2500)},{pitch(0.8)},afade=t=out:st=0.6:d=0.8', -36, 'a signal ring leaves the dish'),
 (2.3, f'{L}/sonar-ping.flac', f'{lo(2500)},{pitch(0.8)},afade=t=out:st=0.6:d=0.8', -37, 'a signal ring leaves the dish'),
 (B['cut1'] - 0.55, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.85)}', -29, 'cut: probe -> the solar system'),
 (B['jup'], f'{L}/glass-ting.flac', f'{lo(3000)},afade=t=out:st=0.8:d=0.9', -31, 'passes Jupiter'),
 (B['sat'], f'{L}/glass-ting.flac', f'{lo(3200)},{pitch(1.12)},afade=t=out:st=0.8:d=0.9', -31, 'passes Saturn'),
 (B['never'] - 0.2, f'{L}/whoosh-deep.flac', f'{lo(900)},{pitch(0.55)}', -28, 'climbs away, the camera pulls back'),
 (B['billion'] - 0.3, f'{L}/sonar-ping.flac', f'{lo(2000)},{pitch(0.7)},afade=t=out:st=0.8:d=1.0', -34, 'pierces the edge of the bubble'),
 (B['radio'] - 0.4, f'{L}/whoosh-fast.flac', f'{lo(2200)},{pitch(0.85)}', -30, 'cut: behind the dish'),
 (B['radio'], f'{L}/radio-static.flac', f'{lo(2500)},highpass=f=300,atrim=0:2.8,afade=t=in:d=0.3,afade=t=out:st=2.2:d=0.6', -40, 'the faint radio, feed glowing'),
 (B['cut3'] - 0.5, f'{L}/whoosh-deep.flac', f'{lo(1200)},{pitch(0.75)}', -29, 'cut: wide, Voyager to Earth'),
 (sig0, f'{L}/whoosh-fast.flac', f'{lo(3000)},{pitch(1.15)}', -31, 'the pulse leaves Voyager'),
] + [(sig0 + (sig1 - sig0) * k / 6, f'{L}/clock-tick.flac', f'{lo(3000)},atrim=0:0.25', -33, 'the clock counts hours') for k in range(1, 6)] + [
 (sig1 - 0.05, f'{L}/glass-ting.flac', f'{lo(3500)},afade=t=out:st=1.0:d=1.2', -28, 'the pulse reaches Earth: 24 h'),
 (B['cut4'] - 0.1, f'{L}/impact-deep.flac', lo(800), -33, 'cut: the golden record'),
 (B['golden'], f'{L}/glass-ting.flac', f'{lo(3000)},{pitch(0.9)},afade=t=out:st=1.0:d=1.2', -32, 'light sweeps the record'),
 (B['rain'] - 0.05, 'syn:pink', f'highpass=f=1500,{lo(7000)},atrim=0:1.6,afade=t=in:d=0.2,afade=t=out:st=1.0:d=0.6', -40, 'RAIN chip (syn: rain hiss)'),
 (B['heart'], f'{L}/impact-deep.flac', f'{lo(300)},atrim=0:0.4', -30, 'HEARTBEAT chip, beat 1'),
 (B['heart'] + 0.32, f'{L}/impact-deep.flac', f'{lo(260)},atrim=0:0.4', -33, 'HEARTBEAT chip, beat 2'),
 (B['hello'], f'{L}/pop-soft.flac', lo(2600), -30, 'HELLO x 55 chip'),
 (B['incase'] - 0.2, f'{L}/whoosh-deep.flac', f'{lo(900)},{pitch(0.5)}', -29, 'pull back: Voyager drifts off into the stars'),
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
subprocess.run(args + ['-filter_complex', ';'.join(fc), '-map', '[out]', '-ar', '48000', f'{HERE}/../public/mix.wav'], check=True)
json.dump([{'t': round(c[0], 2), 'note': c[4], 'src': c[1].split('/')[-1]} for c in CUES], open(f'{HERE}/cues.json', 'w'), indent=1)
print(len(CUES), 'cues;', round(len(CUES) / T * 10, 1), 'per 10 s; total', round(T, 2))
