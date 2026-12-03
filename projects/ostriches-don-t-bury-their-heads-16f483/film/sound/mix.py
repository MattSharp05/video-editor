# Ostriches don't bury their heads: voice (AI, r3-m02, Broadcast library) up front, "Envision" (Kevin MacLeod, CC BY 4.0)
# ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture
# (src/words.json; mirrors src/timeline.ts and src/world.ts). CC0 library (library/sfx/cstack-cc0) only.
# usage: python3 mix.py [music_dB] [stem]
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
W = json.load(open(f'{HERE}/../src/words.json'))
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
def cue(p, nth=0):
    ps = [norm(x) for x in p.split()]; hits = [W[i]['s'] for i in range(len(W) - len(ps) + 1) if all(norm(W[i + j]['w']) == ps[j] for j in range(len(ps)))]
    return hits[nth]
VO_END = W[-1]['e']; T = VO_END + 1.3   # = DUR_S in timeline.ts
L = '/home/user/video-editor/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/work/Envision.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else -5.0
STEM = len(sys.argv) > 2
B = dict(breathe=cue('If it did'), where=cue('So where does'), nest=cue('The nest'), dig=cue('Ostriches dig'), eggs=cue('lay their eggs'),
         dips=cue('dips its head'), turns=cue('turns the eggs'), far=cue('From far away'), but=cue('But a scared'), runs=cue('It runs'),
         upTo=cue('Up to'), hour=cue('an hour'), headUp=cue('Head up'))
W2 = {w['w'].lower().strip('.,?'): w for w in W}
B['breatheEnd'] = [w['e'] for w in W if w['w'].lower().startswith('breathe')][0]
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
fade = lambda d: f'atrim=0:{d},afade=t=in:d=0.2,afade=t=out:st={max(0.05, d - 0.4)}:d=0.4'
CUES = [
 (0.0, f'{L}/whoosh-deep.flac', f'{lo(900)},{pitch(0.6)}', -33, 'open on the myth pose'),
 (B['breathe'] + 0.15, f'{L}/bubbles-burst.flac', f'{lo(1500)},{pitch(0.7)}', -33, 'the sand goes see-through: no air'),
 (B['breatheEnd'] - 0.1, f'{L}/pop-soft.flac', f'{lo(3000)},{pitch(0.8)}', -30, 'the head pulls out of the mound'),
 (B['where'] + 0.1, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -31, 'camera rises, the mound sinks flat'),
 (B['nest'] - 0.05, f'{L}/glass-ting.flac', f'{lo(5000)},{pitch(0.8)}', -31, 'the gold ring marks the nest'),
 (B['dig'], f'{L}/ocean-surface.flac', f'highpass=f=1500,{lo(7000)},{fade(B["eggs"] - B["dig"])}', -34, 'the foot scrapes sand, sand sprays'),
] + [(B['eggs'] + i * 0.17, f'{L}/pop-soft.flac', f'{lo(2500)},{pitch(0.9 + 0.05 * i)}', -35, f'egg {i + 1} appears') for i in range(7)] + [
 (B['dips'] + 0.1, f'{L}/whoosh-deep.flac', f'{lo(1000)},{pitch(0.9)}', -34, 'the head dips into the bowl'),
 (B['turns'] + 0.1, f'{L}/tile-clicks.flac', f'{lo(2000)},{pitch(0.7)},{fade(0.8)}', -34, 'the egg rolls over'),
 (B['turns'] + 0.9, f'{L}/glass-ting.flac', f'{lo(6000)}', -33, 'the turned egg glints'),
 (B['far'] - 0.25, f'{L}/whoosh-fast.flac', f'{lo(2500)},{pitch(0.8)}', -32, 'cut: far and low'),
 (B['but'] + 0.1, f'{L}/whoosh-deep.flac', f'{lo(800)},{pitch(0.6)}', -29, 'a predator shadow sweeps over'),
 (B['but'] + 0.5, f'{L}/impact-deep.flac', f'{lo(700)},{pitch(0.85)}', -31, 'the head snaps up'),
 (B['runs'] - 0.05, f'{L}/whoosh-fast.flac', f'{lo(4000)}', -28, 'cut: it sprints off'),
 (B['upTo'] + 0.1, f'{L}/whoosh-fast.flac', f'{lo(5000)},{pitch(1.15)}', -30, 'speed climbs'),
 (B['hour'] + 0.3, f'{L}/glass-ting.flac', f'{lo(7000)},{pitch(1.1)}', -31, 'counter hits 70 KM/H'),
 (B['headUp'] - 0.1, f'{L}/whoosh-deep.flac', f'{lo(1500)}', -31, 'camera brakes, the bird runs into the dark'),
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
