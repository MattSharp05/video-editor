# How your fridge moves heat outside: voice (AI, r3-m02, Broadcast library) up front, "Inspired" (Kevin MacLeod, CC BY 4.0)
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
MUSIC = f'{HERE}/work/Inspired.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 7.5
STEM = len(sys.argv) > 2
B = dict(loop=cue('A special liquid'), coils=cue('In the coils inside'), boils=cue('it boils'), soaks=cue('soaks up heat'), pump=cue('Then a pump'),
         squeezes=cue('squeezes that gas'), hot=cue('makes it hot'), back=cue('The hot gas'), spills=cue('the heat spills'), cools=cue('It cools back'),
         tiny=cue('a tiny tube'), cold=cue('gets cold again'), why=cue("That's why"), four=cue('about four'), door=cue('So leaving'), warmer=cue('makes it warmer'))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
short = lambda d: f'atrim=0:{d},afade=t=out:st={d * 0.6:.2f}:d={d * 0.4:.2f}'
CUES = [
 (0.0, f'{L}/electrical-hum.flac', f'{lo(900)},atrim=0:3.0,afade=t=in:d=0.3,afade=t=out:st=2.2:d=0.8', -34, 'fridge hum under the hook'),
 (B['loop'] - 0.1, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.9)}', -31, 'beads trace the loop; camera orbits'),
 (B['coils'] - 0.3, f'{L}/whoosh-fast.flac', f'{lo(2500)},{pitch(0.8)}', -32, 'push in through the door'),
 (B['boils'] + 0.05, f'{L}/bubbles-burst.flac', f'{lo(3500)},{short(1.4)}', -31, 'refrigerant fizzes into gas'),
 (B['soaks'], f'{L}/glass-ting.flac', f'{lo(4000)},{pitch(0.8)},afade=t=out:st=0.5:d=0.6', -33, 'heat motes sink into the coils'),
 (B['pump'] - 0.05 - 0.55, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.85)}', -30, 'hard cut to the compressor (whoosh peaks on the cut)'),
 (B['squeezes'] - 0.05, f'{L}/servo-arm.flac', f'{lo(2200)},{short(1.6)}', -29, 'compressor squeezes'),
 (B['hot'], f'{L}/electric-spark-crackle.flac', f'{lo(3000)},{short(0.8)}', -34, 'gas turns hot orange'),
 (B['back'] - 0.2, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.95)}', -31, 'crane up the outside coils'),
 (B['spills'], f'{L}/whoosh-fast.flac', f'{lo(1800)},{pitch(0.7)}', -32, 'heat pours into the kitchen'),
 (B['tiny'] + 0.1, f'{L}/tile-clicks.flac', f'{lo(3000)},{short(0.9)}', -34, 'beads squeeze through the tiny tube'),
 (B['cold'] + 0.1, f'{L}/glass-ting.flac', f'{lo(5000)},{pitch(1.1)},afade=t=out:st=0.6:d=0.6', -31, 'beads flash cold blue'),
 (B['why'] - 0.2, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.9)}', -31, 'pull back wide'),
 (B['four'], f'{L}/pop-soft.flac', f'{lo(3000)}', -31, '4 degC tag on the milk'),
 (B['door'] - 0.05, f'{L}/padlock-open.flac', f'{lo(3000)},{pitch(0.8)}', -30, 'door swings open'),
 (B['warmer'] - 0.1, f'{L}/impact-deep.flac', lo(1500), -29, 'thermometer climbs: WARMER'),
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
