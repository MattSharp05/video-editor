# A burr on a dog invented Velcro: voice (AI, r3-m02, Broadcast library) up front, "Inspired" (Kevin MacLeod, CC BY 4.0)
# ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture
# (src/words.json; mirrors src/timeline.ts and src/world.ts). CC0 library (library/sfx/cstack-cc0) plus a synthesized rip (rip.py).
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
MUSIC = f'{HERE}/work/Inspired.mp3'   # incompetech.com source_url from the brief (git-ignored)
RIP, DULL = f'{HERE}/work/rip.wav', f'{HERE}/work/rip_dull.wav'   # synthesized by rip.py (no CC0 rip on disk)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else -7.0
STEM = len(sys.argv) > 2
B = dict(walk=cue('In 1941'), home=cue('They came home'), most=cue('Most people'), george=cue('George put one'),
         hooks=cue('It was covered'), loop=cue('They caught on'), copied=cue('So he copied'), other=cue('loops on the'),
         cotton=cue('Cotton wore out'), years=cue('It took him'), nylon=cue('in nylon'), y1955=cue('In 1955'),
         french=cue('from the French'), now=cue('Now'), jackets=cue('jackets'), space=cue('even space suits'), all=cue('all from one'))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
fade = lambda d: f'atrim=0:{d},afade=t=in:d=0.3,afade=t=out:st={d - 0.6}:d=0.6'
WP = 0.55   # whoosh-deep peaks 0.55 s in: start it that early so it peaks on the cut
CUES = [
 (0.35, RIP, 'anull', -22, 'opener: the tapes rip apart, hooks spring up (synth)'),
 (B['walk'] - 0.1 - WP, f'{L}/whoosh-deep.flac', f'{lo(1200)},{pitch(0.8)}', -31, 'hard cut to the mountain walk'),
 (B['home'] - 0.4, f'{L}/pop-soft.flac', f'{lo(4000)},{pitch(1.3)}', -32, 'first burrs leap onto the dog'),
 (B['home'] + 0.3, f'{L}/pop-soft.flac', f'{lo(4000)},{pitch(1.5)}', -33, 'more burrs leap'),
 (B['home'] + 0.9, f'{L}/pop-soft.flac', f'{lo(4000)},{pitch(1.7)}', -34, 'more burrs leap'),
 (B['most'] + 0.4, f'{L}/tile-clicks.flac', f'{lo(5000)},{fade(1.6)}', -36, 'burrs pulled off, dropping to the floor'),
 (B['george'] + 0.0, f'{L}/glass-ting.flac', f'{lo(6000)},{pitch(0.9)}', -31, 'the one burr lights and floats to the microscope'),
 (B['hooks'] - 0.1 - WP, f'{L}/whoosh-deep.flac', f'{lo(1000)},{pitch(0.7)}', -29, 'hard cut into the microscope: the giant burr'),
 (B['copied'] + 0.1, f'{L}/whoosh-fast.flac', f'{lo(3500)},{pitch(1.1)}', -32, 'hooks fly off the burr onto the tape'),
 (B['other'] + 0.6, f'{L}/padlock-close.flac', f'{lo(5000)}', -29, 'the tapes clap shut'),
 (B['cotton'] + 0.35, DULL, 'anull', -28, 'cotton tape pulls open, dull (synth)'),
 (B['years'] + 0.5, DULL, 'anull', -28, 'worn cotton pops open, hooks limp (synth)'),
 (B['nylon'] + 0.45, f'{L}/padlock-close.flac', f'{lo(6000)}', -27, 'nylon: the tapes clap shut and hold'),
 (B['nylon'] + 0.5, f'{L}/glass-ting.flac', f'{lo(6000)}', -32, 'the nylon hooks flash gold'),
 (B['y1955'] + 0.05, f'{L}/rubber-stamp.flac', f'{lo(5000)}', -29, 'U.S. PATENT 1955 lands'),
 (B['y1955'] + 0.25, RIP, 'anull', -26, 'the nylon tape peels open (synth)'),
 (cue('named it Velcro') - 0.1, f'{L}/padlock-close.flac', f'{lo(6000)}', -28, 'and claps shut again: it holds'),
 (B['french'] + 0.95, f'{L}/pop-soft.flac', f'{lo(5000)},{pitch(1.2)}', -31, 'VELours + CROchet close up into VELCRO'),
 (B['now'] - 0.1 - WP, f'{L}/whoosh-deep.flac', f'{lo(1300)},{pitch(0.9)}', -30, 'hard cut to today'),
 (B['now'] + 0.6, RIP, f'{pitch(1.1)},areverse', -26, 'the sneaker strap swings shut (synth)'),
 (B['jackets'] + 0.35, RIP, f'{pitch(1.2)},areverse', -27, 'the jacket cuff tab closes (synth)'),
 (B['space'] + 0.85, f'{L}/pop-soft.flac', f'{lo(3000)},{pitch(0.9)}', -30, 'the floating pen sticks to the patch'),
 (B['all'] - 0.1 - WP, f'{L}/whoosh-deep.flac', f'{lo(1000)},{pitch(0.75)}', -31, 'hard cut back to the dog in the mountains'),
 (B['all'] + 0.4, f'{L}/glass-ting.flac', f'{lo(5000)},{pitch(0.75)}', -33, 'the one gold burr glints on his shoulder'),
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
