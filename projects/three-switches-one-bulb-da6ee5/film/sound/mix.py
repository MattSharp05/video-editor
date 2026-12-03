# Three switches, one bulb: voice (AI, r3-m02, Broadcast library) up front, "Envision" (Kevin MacLeod, CC BY 4.0)
# ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture
# (src/words.json; mirrors src/timeline.ts and src/state.ts). CC0 library (library/sfx/cstack-cc0) only.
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
MUSIC = f'{HERE}/work/Envision.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 7.5
STEM = len(sys.argv) > 2
B = dict(bulb=cue('one bulb'), solve=cue('Can you solve'), out=cue('out here'), hangs=cue('hangs behind'), closed=cue('closed door'),
         once=cue('only once'), which=cue('Which switch'), pause=cue('Pause now'), got=cue('Got it'), one=cue('switch one on'),
         wait=cue('wait five'), off=cue('turn it off'), two=cue('switch two on'), open=cue('Now open'), bon=cue('Bulb on'),
         boff=cue('Bulb off'), warm=cue('but warm'), cold=cue('Off and cold'), eyes=cue('Your eyes'), hand=cue('Your hand'))
CUT1 = B['bon'] - 0.12      # = timeline.ts
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
bed = lambda a, b, f: f'{lo(f)},atrim=0:{b - a:.2f},afade=t=in:d=0.3,afade=t=out:st={b - a - 0.4:.2f}:d=0.4'
CUES = [
 (0.15, f'{L}/electric-spark-crackle.flac', f'{lo(5000)},atrim=0:0.5,afade=t=out:st=0.3:d=0.2', -36, 'hook bulb flickers on'),
 (B['out'] - 0.3, f'{L}/whoosh-fast.flac', f'{lo(2500)},{pitch(0.9)}', -32, 'push in to the switches'),
 (B['hangs'] - 0.2, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(1.1)}', -32, 'crane up over the wall'),
 (B['closed'] + 0.45, f'{L}/vault-clank.flac', f'{lo(1800)},{pitch(1.2)}', -31, 'door shuts'),
 (B['once'] + 0.1, f'{L}/glass-ting.flac', f'{lo(5000)},afade=t=out:st=0.5:d=0.5', -32, 'OPEN THE DOOR ONCE'),
] + [(B['which'] + k * 0.12, f'{L}/pop-soft.flac', f'{lo(3000)},{pitch(1 + 0.12 * k)}', -31, f'? over switch {k + 1}') for k in range(3)] + [
 (B['pause'], f'{L}/clock-tick.flac', bed(B['pause'], B['got'] - 0.1, 3500), -30, 'countdown ticking'),
 (B['one'] + 0.25, f'{L}/relay-click.flac', lo(6000), -26, 'lever 1 up'),
 (B['wait'] + 0.1, f'{L}/clock-tick.flac', bed(B['wait'] + 0.1, B['off'] - 0.2, 3500) + f',{pitch(1.3)}', -33, 'timer to 5:00'),
 (B['off'] + 0.2, f'{L}/relay-click.flac', f'{lo(5000)},{pitch(0.85)}', -26, 'lever 1 down'),
 (B['two'] + 0.05, f'{L}/relay-click.flac', f'{lo(6000)},{pitch(1.1)}', -26, 'lever 2 up'),
 (B['open'] + 0.1, f'{L}/ship-creak.flac', f'{lo(2000)},{pitch(1.4)},atrim=0:0.9,afade=t=out:st=0.6:d=0.3', -31, 'door creaks open'),
 (CUT1 - 0.55, f'{L}/whoosh-deep.flac', f'{lo(1600)},{pitch(0.95)}', -29, 'CUT to the answer house'),
 (CUT1, f'{L}/electrical-hum.flac', bed(CUT1, B['boff'] - 0.1, 400), -36, 'top bulb hums, lit'),
 (B['boff'] - 0.3, f'{L}/whoosh-fast.flac', f'{lo(2200)},{pitch(0.8)}', -33, 'crane down to the middle floor'),
 (B['warm'], f'{L}/electric-spark-crackle.flac', f'{lo(1500)},{pitch(0.7)},atrim=0:1.2,afade=t=out:st=0.8:d=0.4', -37, 'ember glow, heat rising'),
 (B['cold'] - 0.3, f'{L}/whoosh-fast.flac', f'{lo(2200)},{pitch(0.75)}', -33, 'crane down to the bottom floor'),
 (B['cold'] + 0.3, f'{L}/glass-ting.flac', f'{lo(7000)},{pitch(1.3)},afade=t=out:st=0.4:d=0.5', -34, 'cold blue bulb'),
 (B['eyes'] - 0.2, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.85)}', -30, 'pull back to the whole house'),
 (B['hand'] + 0.05, f'{L}/rubber-stamp.flac', f'{lo(2200)},{pitch(0.9)}', -30, 'HAND: HEAT card'),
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
