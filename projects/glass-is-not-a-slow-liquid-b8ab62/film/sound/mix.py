# Glass is not a slow liquid: voice (AI, r3-m02, Broadcast library) up front, "Envision" (Kevin MacLeod, CC BY 4.0)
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
B = dict(bottom=cue('thicker at the bottom', 0), myth=cue('Lots of people'), nope=cue('Nope'), solid=cue('a solid'), room=cue('At room temperature'),
         billion=cue('fourteen billion'), why=cue('So why the thick'), spun=cue('was spun'), hot=cue('hot glass'), cut=cue('Panes were cut'),
         uneven=cue('uneven'), builders=cue('Builders often'), top=cue('thicker at the top'), busted=cue('Myth busted'))
CUT1, CUT2 = B['spun'] - 0.25, B['builders'] - 0.12      # = timeline.ts
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
bed = lambda a, b, f: f'{lo(f)},atrim=0:{b - a:.2f},afade=t=in:d=0.4,afade=t=out:st={b - a - 0.6:.2f}:d=0.6'
CUES = [
 (B['bottom'] + 0.0, f'{L}/glass-ting.flac', f'{lo(5000)},afade=t=out:st=0.6:d=0.6', -31, 'thick bottom edges light up'),
 (B['myth'] + 0.3, f'{L}/ship-creak.flac', f'{lo(1500)},{pitch(1.3)},atrim=0:2.2,afade=t=out:st=1.6:d=0.6', -33, 'the pane slumps (the myth)'),
 (B['myth'] + 2.4, f'{L}/pop-soft.flac', f'{lo(1800)},{pitch(0.7)}', -29, 'the drip swells'),
 (B['nope'] - 0.02, f'{L}/rubber-stamp.flac', lo(2500), -29, 'MYTH struck'),
 (B['nope'] + 0.1, f'{L}/whoosh-fast.flac', f'{lo(3000)},{pitch(1.2)}', -31, 'the drip snaps back'),
 (B['solid'] + 0.1, f'{L}/glass-ting.flac', f'{lo(6000)},{pitch(1.15)},afade=t=out:st=0.5:d=0.6', -30, 'GLASS IS A SOLID'),
 (B['room'] - 0.2, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.85)}', -29, 'pull back; the stars start racing'),
 (B['room'] + 0.2, f'{L}/clock-tick.flac', bed(B['room'] + 0.2, B['why'], 3000), -33, 'years counting'),
 (B['billion'] + 0.0, f'{L}/impact-deep.flac', lo(900), -30, 'counter lands on 14 BILLION'),
 (B['why'] + 0.0, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -30, 'push in to the thick edge'),
 (CUT1 - 0.55, f'{L}/whoosh-deep.flac', f'{lo(1600)},{pitch(0.9)}', -28, 'CUT to the spinning disc'),
 (CUT1, f'{L}/electrical-hum.flac', bed(CUT1, B['cut'] + 0.6, 260), -33, 'furnace glow of the hot disc'),
 (B['cut'] + 0.2, f'{L}/blade-slice.flac', lo(4000), -31, 'gold scribe lines'),
 (B['uneven'] - 0.5, f'{L}/whoosh-fast.flac', f'{lo(2500)},{pitch(0.9)}', -31, 'panes lift out'),
 (CUT2 - 0.55, f'{L}/whoosh-deep.flac', f'{lo(1600)},{pitch(0.95)}', -29, 'CUT back to the frame'),
] + [(CUT2 + 0.95 + k * 0.32, f'{L}/glass-ting.flac', f'{lo(4500)},{pitch(0.9 + 0.06 * k)},afade=t=out:st=0.3:d=0.4', -35, f'pane {k + 1} lands') for k in range(5)] + [
 (B['top'] + 0.1, f'{L}/glass-ting.flac', f'{lo(5000)},{pitch(0.8)},afade=t=out:st=0.6:d=0.6', -29, 'last pane lands thick edge UP'),
 (B['busted'] - 0.02, f'{L}/rubber-stamp.flac', f'{lo(2200)},{pitch(0.9)}', -27, 'MYTH BUSTED appears'),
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
