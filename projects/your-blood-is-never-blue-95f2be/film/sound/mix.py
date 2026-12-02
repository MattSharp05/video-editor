# Your blood is never blue: voice (AI, r3-m02, Broadcast library) up front, "Half Mystery" (Kevin MacLeod, CC BY 4.0)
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
VO_END = W[-1]['e']; T = VO_END + 1.3   # = DUR_S in timeline.ts
L = '/home/user/video-editor/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/work/HalfMystery.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 6.0
STEM = len(sys.argv) > 2
B = dict(never=cue('Your blood never'), myth=cue('Lots of people'), air=cue('hits air'), nope=cue('Nope'), whole=cue('the whole time'),
         full=cue('Blood full of oxygen'), back=cue('heading back'), darker=cue('darker red'), why=cue('So why do veins'), light=cue('Light', 0),
         red=cue('Red light'), soaks=cue('soaks it up'), blue=cue('Blue light', 1), bounces=cue('Some bounces back'), above=cue('So above a vein'),
         eye=cue('next to your skin'), every=cue('Every drop'), busted=cue('Myth busted'))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
CUES = [
 (B['never'] - 0.05, f'{L}/whoosh-deep.flac', f'{lo(1600)},{pitch(0.85)}', -29, 'camera swings to the cut end'),
 (B['never'] + 0.75, f'{L}/glass-ting.flac', f'{lo(3000)},afade=t=out:st=0.6:d=0.8', -33, 'IS RED: the vein shows red'),
 (B['myth'] + 0.3, f'{L}/bubbles-burst.flac', f'{lo(2400)},atrim=0:1.2,afade=t=out:st=0.8:d=0.4', -32, 'blue drop swells out of the skin'),
 (B['air'] + 0.02, f'{L}/pop-soft.flac', lo(2600), -27, 'drop flips red in air (puff ring)'),
 (B['nope'] - 0.02, f'{L}/rubber-stamp.flac', lo(2500), -29, 'THE MYTH struck'),
 (B['nope'] + 0.3, f'{L}/whoosh-fast.flac', f'{lo(2000)},{pitch(0.85)}', -28, 'camera dives into the vein'),
 (B['whole'] + 0.2, f'{L}/underwater-deep.flac', f'{lo(900)},atrim=0:{B["why"] - B["whole"]:.2f},afade=t=in:d=0.4,afade=t=out:st={B["why"] - B["whole"] - 0.7:.2f}:d=0.7', -33, 'inside the vein: flow bed'),
 (B['full'] + 0.15, f'{L}/pop-soft.flac', f'{lo(3000)},{pitch(1.1)}', -29, 'O2 docks'),
 (B['full'] + 0.45, f'{L}/pop-soft.flac', f'{lo(3000)},{pitch(1.22)}', -30, 'O2 docks'),
 (B['full'] + 0.75, f'{L}/pop-soft.flac', f'{lo(3000)},{pitch(1.35)}', -31, 'O2 docks: 100%'),
 (B['back'] + 0.4, f'{L}/pop-soft.flac', f'{lo(1800)},{pitch(0.75)}', -30, 'one O2 leaves each cell'),
 (B['why'] + 0.1, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -28, 'pull back out of the vein'),
 (B['light'] - 0.05, f'{L}/electric-zap.flac', f'{lo(3500)},atrim=0:0.5,afade=t=out:st=0.25:d=0.25', -33, 'white beam snaps on'),
 (B['red'] + 0.1, f'{L}/electrical-hum.flac', f'{lo(700)},atrim=0:{B["above"] - B["red"]:.2f},afade=t=in:d=0.5,afade=t=out:st={B["above"] - B["red"] - 0.8:.2f}:d=0.8', -36, 'photons streaming'),
 (B['soaks'] + 0.05, f'{L}/impact-deep.flac', f'{lo(800)},{pitch(0.8)}', -31, 'the vein soaks up red light'),
 (B['bounces'] + 0.1, f'{L}/glass-ting.flac', f'{lo(4000)},{pitch(1.2)},afade=t=out:st=0.5:d=0.6', -33, 'blue bounces back out'),
 (B['above'] + 0.1, f'{L}/servo-arm.flac', f'{lo(2500)},atrim=0:1.4,afade=t=out:st=0.9:d=0.5', -36, 'scan bar starts across the skin'),
 (B['eye'], f'{L}/relay-click.flac', f'{lo(2500)}', -30, 'line tints blue-grey'),
 (B['every'] + 0.2, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.9)}', -29, 'camera rises; skin clears over the vein'),
 (B['busted'] - 0.02, f'{L}/rubber-stamp.flac', f'{lo(2200)},{pitch(0.9)}', -27, 'MYTH BUSTED'),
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
