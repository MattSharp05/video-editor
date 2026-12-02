# The birthday paradox: voice (AI, r3-m02, Broadcast library) up front, "Half Mystery" (Kevin MacLeod, CC BY 4.0)
# ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture (src/words.json,
# vo/line_starts.json; mirrors src/timeline.ts). CC0 library (library/sfx/cstack-cc0) only.
# usage: python3 mix.py [music_dB] [stem]
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
W = json.load(open(f'{HERE}/../src/words.json')); L = json.load(open(f'{HERE}/../src/line_starts.json'))
norm = lambda s: re.sub(r"[^a-z0-9'%.-]", '', s.lower()).rstrip('.')
def cue(w, nth=0): return [x['s'] for x in W if norm(x['w']) == norm(w)][nth]
VO_END = W[-1]['e']; T = VO_END + 1.3   # = T.total in timeline.ts
ROOT = '/home/user/video-editor'
L_ = f'{ROOT}/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/work/half-mystery.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 6
MUSIC_SS = 0
STEM = len(sys.argv) > 2
pauseA = [x for x in W if x['w'] == 'Guess.'][0]['e']
B = dict(feels=cue('feels') - 0.25, crush=cue('23.'), ring=L[3] - 0.45, notabout=cue('not'), buildA=L[4], buildB=cue('253') + 0.3,
         sweep=L[6], flare=cue('match.'), seventy=cue('70') - 0.2, nn=cue('99.9%.') + 0.2, coin=cue('coin'), ask=cue('Ask'))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
CUES = [
 (0.05, f'{L_}/pop-soft.flac', lo(2600), -27, 'slider bead appears'),
 (pauseA + 0.05, f'{L_}/clock-tick.flac', f'{lo(3000)},atrim=0:{L[1] - pauseA - 0.1:.2f},afade=t=out:st={L[1] - pauseA - 0.4:.2f}:d=0.3', -30, 'pause-and-guess timer drains'),
 (L[1] - 0.05, f'{L_}/whoosh-fast.flac', f'{lo(2200)},{pitch(0.9)}', -28, 'slider opens into the wall of 365 days'),
 (L[1] + 0.3, f'{L_}/tile-clicks.flac', f'{lo(3000)},atrim=0:1.2,afade=t=out:st=0.8:d=0.4', -36, 'tiles fill in'),
 (B['feels'], f'{L_}/pop-soft.flac', f'{lo(2400)},{pitch(0.85)}', -30, 'first bead lands on its day'),
 (L[2] + 0.1, f'{L_}/tile-clicks.flac', f'{lo(2800)},{pitch(1.1)},atrim=0:1.4,afade=t=out:st=1.0:d=0.4', -35, 'more beads land'),
 (B['crush'] - 0.25, f'{L_}/glass-ting.flac', f'{lo(3200)},afade=t=out:st=0.8:d=0.8', -30, 'two beads on one day: match lights'),
 (B['crush'], f'{L_}/impact-deep.flac', lo(1000), -30, '~180 crushes into 23'),
 (B['ring'], f'{L_}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.85)}', -30, 'beads fly into the ring'),
 (B['notabout'], f'{L_}/relay-click.flac', f'{lo(2500)},{pitch(0.8)}', -31, 'spotlight on YOU snaps off'),
 (B['buildA'] + 0.1, f'{L_}/tile-clicks.flac', f'{lo(3000)},atrim=0:{B["buildB"] - B["buildA"]:.2f},afade=t=in:d=0.5,afade=t=out:st={B["buildB"] - B["buildA"] - 0.6:.2f}:d=0.6', -36, 'pair lines draw, one bead at a time'),
 (B['buildB'] - 0.05, f'{L_}/pop-soft.flac', f'{lo(2600)},{pitch(1.2)}', -28, 'counter lands on 253'),
 (B['sweep'] + 0.05, f'{L_}/whoosh-fast.flac', f'{lo(1800)},{pitch(1.1)}', -33, 'sweep checks every pair'),
 (B['flare'], f'{L_}/glass-ting.flac', f'{lo(3500)},{pitch(1.12)},afade=t=out:st=0.9:d=1.0', -28, 'one pair flares: MATCH'),
 (B['seventy'] + 0.1, f'{L_}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.9)}', -29, '47 more beads pour in'),
 (B['seventy'] + 0.4, f'{L_}/tile-clicks.flac', f'{lo(3200)},{pitch(1.2)},atrim=0:1.6,afade=t=out:st=1.1:d=0.5', -35, '2,415 pair lines'),
 (B['nn'], f'{L_}/impact-deep.flac', f'{lo(1100)},{pitch(1.1)}', -30, 'gauge slams to 99.9%'),
 (B['coin'] - 0.95, f'{L_}/whoosh-deep.flac', f'{lo(1300)},{pitch(0.8)}', -30, 'pull back to 20 rooms'),
 (B['coin'] + 0.15, f'{L_}/pop-soft.flac', f'{lo(2600)},{pitch(1.0)}', -31, 'rooms light (first)'),
 (B['coin'] + 0.45, f'{L_}/pop-soft.flac', f'{lo(2600)},{pitch(1.15)}', -32, 'rooms light (middle)'),
 (B['coin'] + 0.75, f'{L_}/pop-soft.flac', f'{lo(2600)},{pitch(1.3)}', -33, 'rooms light (last)'),
 (B['ask'], f'{L_}/glass-ting.flac', f'{lo(3500)},afade=t=out:st=1.0:d=1.4', -29, 'ASK AROUND'),
]
args = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VO, '-ss', str(MUSIC_SS), '-i', MUSIC]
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
if STEM:
    subprocess.run(args[:11] + ['-filter_complex', ';'.join(fc[:4]), '-map', '[voA]', f'{HERE}/work/stem_voice.wav', '-map', '[mduck]', f'{HERE}/work/stem_music.wav'], check=True); sys.exit()
subprocess.run(args + ['-filter_complex', ';'.join(fc), '-map', '[out]', '-ar', '48000', f'{HERE}/work/mix.wav'], check=True)
json.dump([{'t': round(c[0], 2), 'note': c[4], 'src': c[1].split('/')[-1]} for c in CUES], open(f'{HERE}/cues.json', 'w'), indent=1)
print(len(CUES), 'cues;', round(len(CUES) / T * 10, 1), 'per 10 s; total', round(T, 2))
