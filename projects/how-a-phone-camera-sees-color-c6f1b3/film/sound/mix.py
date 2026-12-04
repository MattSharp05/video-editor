# How a phone camera sees color: voice (AI, r3-m02, Broadcast library) up front, "Half Mystery" (Kevin MacLeod,
# CC BY 4.0) ducked under speech, and soft sounds with a visible cause, timed from the same words and line starts as
# the picture (src/words.json, src/line_starts.json; mirrors src/timeline.ts). CC0 library (library/sfx/cstack-cc0) only.
# usage: python3 mix.py [music_dB] [stem]
import json, os, re, subprocess, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
W = json.load(open(f'{HERE}/../src/words.json')); L = json.load(open(f'{HERE}/../src/line_starts.json'))
VO_END = W[-1]['e']; T = VO_END + 1.6   # = DUR_S in timeline.ts
CUT = [0] + [x - 0.1 for x in L[1:]]
ROOT = '/home/user/video-editor'
L_ = f'{ROOT}/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/work/music.mp3'   # "Half Mystery", incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
STEM = len(sys.argv) > 2
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
def cue(w, nth=0):
    return [x['s'] for x in W if norm(x['w']) == w][nth]
T_BLIND, T_GUESS1, T_HOW, T_FILTER, T_HALF, T_MISSING, T_PEEK = cue('colorblind'), cue('guesses', 0), cue('how'), cue('filter'), cue('half'), cue('missing'), cue('peeking')
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
WD = 0.55   # whoosh-deep peaks 0.55 s in
WF = 0.35
CUES = [
 (0.3, f'{L_}/electrical-hum.flac', f'{lo(500)},{pitch(0.7)},atrim=0:{L[1] - 0.6},afade=t=in:d=0.4,afade=t=out:st={L[1] - 1.0}:d=0.4', -34, 'the sensor glows (hook)'),
 (T_BLIND - 0.05, f'{L_}/whoosh-deep.flac', f'{lo(1200)},{pitch(0.6)},atrim=0:1.2,afade=t=out:st=0.8:d=0.4', -31, 'colour drains to grey'),
 (T_GUESS1 + 0.05, f'{L_}/tile-clicks.flac', f'{lo(5000)},{pitch(1.2)},atrim=0:1.0,afade=t=out:st=0.7:d=0.3', -30, 'colours sparkle back'),
 (CUT[1] - WD, f'{L_}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.85)}', -30, 'cut: down to the wells'),
 (L[1] + 1.8, f'{L_}/pop-soft.flac', lo(2600), -32, '12+ MILLION card'),
 (CUT[2] - WF, f'{L_}/whoosh-fast.flac', f'{lo(2400)},{pitch(0.9)}', -31, 'cut: light rains in'),
 (L[2] + 0.1, f'{L_}/tile-clicks.flac', f'{lo(4000)},{pitch(0.9)},atrim=0:2.4,afade=t=in:d=0.2,afade=t=out:st=1.9:d=0.5', -33, 'sparks land in the wells'),
 (T_HOW + 1.1, f'{L_}/pop-soft.flac', f'{lo(2400)},{pitch(0.8)}', -31, 'NO COLOR card'),
 (CUT[3] - WF, f'{L_}/whoosh-fast.flac', f'{lo(2400)},{pitch(1.05)}', -31, 'cut: the filters'),
 (T_FILTER - 0.6, f'{L_}/tile-clicks.flac', f'{lo(5000)},atrim=0:1.4,afade=t=out:st=1.0:d=0.4', -28, 'filter tiles drop in a wave'),
 (T_FILTER + 0.1, f'{L_}/glass-ting.flac', f'{lo(3600)},{pitch(1.1)},afade=t=out:st=0.8:d=0.8', -31, 'COLOR FILTER tag'),
 (CUT[4] - WF, f'{L_}/whoosh-fast.flac', f'{lo(2400)},{pitch(0.95)}', -31, 'cut: coloured light rains'),
 (L[4] + 0.1, f'{L_}/tile-clicks.flac', f'{lo(4000)},{pitch(1.1)},atrim=0:3.2,afade=t=in:d=0.2,afade=t=out:st=2.6:d=0.6', -33, 'sparks pass or bounce'),
 (L[4] + 0.0, f'{L_}/pop-soft.flac', f'{lo(2600)},{pitch(1.0)}', -32, 'RED'),
 (L[4] + 0.35, f'{L_}/pop-soft.flac', f'{lo(2600)},{pitch(1.15)}', -32, 'GREEN'),
 (L[4] + 0.7, f'{L_}/pop-soft.flac', f'{lo(2600)},{pitch(1.3)}', -32, 'BLUE'),
 (CUT[5] - WD, f'{L_}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.9)}', -31, 'cut: pull up over the grid'),
 (T_HALF, f'{L_}/servo-arm.flac', f'{lo(3000)},{pitch(1.2)},atrim=0:0.6,afade=t=out:st=0.4:d=0.2', -32, 'green tiles lift'),
 (T_HALF + 0.1, f'{L_}/glass-ting.flac', f'{lo(3400)},afade=t=out:st=0.8:d=0.8', -31, 'HALF ARE GREEN'),
 (CUT[6] - WF, f'{L_}/whoosh-fast.flac', f'{lo(2400)},{pitch(0.9)}', -31, 'cut: one pixel'),
 (L[6] + 0.5, f'{L_}/pop-soft.flac', f'{lo(2600)},{pitch(1.1)}', -31, 'RED: seen'),
 (T_MISSING, f'{L_}/relay-click.flac', lo(2500), -33, 'missing two'),
 (T_PEEK - 0.1, f'{L_}/electric-spark-crackle.flac', f'{lo(3000)},atrim=0:0.9,afade=t=in:d=0.1,afade=t=out:st=0.6:d=0.3', -36, 'neighbour light flows in'),
 (T_PEEK + 0.65, f'{L_}/glass-ting.flac', f'{lo(3800)},{pitch(1.2)},afade=t=out:st=0.8:d=0.8', -29, 'the pixel fills: guessed'),
 (T_PEEK + 1.1, f'{L_}/whoosh-deep.flac', f'{lo(1600)},{pitch(0.7)}', -32, 'colour spreads, camera pulls back'),
 (CUT[8] - WD, f'{L_}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -31, 'cut: the whole photo'),
 (L[8] + 0.2, f'{L_}/pop-soft.flac', lo(2600), -31, '12 MILLION card'),
 (L[8] + 1.2, f'{L_}/pop-soft.flac', f'{lo(2600)},{pitch(1.2)}', -31, '36 MILLION'),
 (L[9] - 0.1, f'{L_}/glass-ting.flac', f'{lo(3600)},{pitch(0.95)},afade=t=out:st=1.0:d=1.0', -28, '24 MILLION GUESSED'),
 (L[9] + 1.6, f'{L_}/pop-soft.flac', f'{lo(2600)},{pitch(1.3)}', -32, '2 OUT OF EVERY 3 bars'),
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
if STEM:
    subprocess.run(args[:9] + ['-filter_complex', ';'.join(fc[:4]), '-map', '[voA]', f'{HERE}/work/stem_voice.wav', '-map', '[mduck]', f'{HERE}/work/stem_music.wav'], check=True); sys.exit()
subprocess.run(args + ['-filter_complex', ';'.join(fc), '-map', '[out]', '-ar', '48000', f'{HERE}/work/mix.wav'], check=True)
json.dump([{'t': round(c[0], 2), 'note': c[4], 'src': c[1].split('/')[-1]} for c in CUES], open(f'{HERE}/cues.json', 'w'), indent=1)
print(len(CUES), 'cues;', round(len(CUES) / T * 10, 1), 'per 10 s; total', round(T, 2))
