# The bat and the ball: voice (AI, r3-m02, Broadcast library) up front, "Half Mystery" (Kevin MacLeod, CC BY 4.0)
# ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture (src/words.json,
# vo/line_starts.json; mirrors src/timeline.ts). CC0 library (library/sfx/cstack-cc0) only.
# usage: python3 mix.py [music_dB] [stem]
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
W = json.load(open(f'{HERE}/../src/words.json')); L = json.load(open(f'{HERE}/../src/line_starts.json'))
norm = lambda s: re.sub(r"[^a-z0-9'%.-]", '', s.lower()).rstrip('.')
def cue(w, nth=0): return [x['s'] for x in W if norm(x['w']) == norm(w)][nth]
VO_END = W[-1]['e']; T = VO_END + 1.45   # = T.total in timeline.ts
ROOT = '/home/user/video-editor'
L_ = f'{ROOT}/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/work/half-mystery.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 6
MUSIC_SS = 0
STEM = len(sys.argv) > 2
def hit(w, nth=0): return [x for x in W if norm(x['w']) == norm(w)][nth]
norm = lambda s: re.sub(r"[^a-z0-9$.¢]", '', s.lower()).rstrip('.')
def cue(w, nth=0): return hit(w, nth)['s']
# mirrors src/timeline.ts
wrong = cue('wrong.'); pourA = L[1] + 0.1; together = cue('together.'); split = cue('$1') - 0.15; more = cue('more')
ask = cue('ball?', 2); pauseA = hit('guess.')['e']; ten = cue('10¢?') - 0.1; most = cue('most', 1); bat110 = cue('$1.10', 1) - 0.1
add = cue('add'); over = cue('$1.20'); reset = L[7] - 0.35; five = cue('5¢.') - 0.1; oneFive = cue('$1.05.') - 0.1
tog = cue('together,', 1); fit = cue('$1.10', 2); still = cue('still'); fast = cue('fast'); check = cue('check')
pourT = lambda k: pourA + 0.12 + k * 0.072 + 0.3   # coin lands
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
CUES = [
 (0.0, f'{L_}/clock-tick.flac', f'{lo(3500)},atrim=0:{wrong:.2f}', -28, 'stopwatch hand races'),
 (wrong, f'{L_}/impact-deep.flac', lo(1200), -27, 'hand slams: the fast answer'),
 (L[1] - 0.35, f'{L_}/whoosh-fast.flac', f'{lo(2200)},{pitch(0.9)}', -30, 'props travel down to the floor'),
 (pourT(0), f'{L_}/tile-clicks.flac', f'{lo(3200)},{pitch(1.15)},atrim=0:{pourT(21) - pourT(0):.2f},afade=t=out:st={pourT(21) - pourT(0) - 0.3:.2f}:d=0.3', -31, 'coins pour into the stack'),
 (together - 0.05, f'{L_}/glass-ting.flac', f'{lo(3500)},afade=t=out:st=0.8:d=0.8', -30, 'total line lights: $1.10'),
 (split + 0.2, f'{L_}/whoosh-fast.flac', f'{lo(1800)},{pitch(1.1)}', -33, '20 coins fuse into the $1 slab'),
 (split + 0.6, f'{L_}/vault-clank.flac', f'{lo(1500)},afade=t=out:st=0.5:d=0.4', -33, 'slab lands'),
 (more, f'{L_}/pop-soft.flac', f'{lo(2600)}', -30, 'BAT = BALL + $1'),
 (ask, f'{L_}/pop-soft.flac', f'{lo(2400)},{pitch(1.2)}', -31, 'ball ? pulses'),
 (pauseA + 0.05, f'{L_}/clock-tick.flac', f'{lo(3000)},atrim=0:{L[4] - pauseA - 0.1:.2f},afade=t=out:st={L[4] - pauseA - 0.4:.2f}:d=0.3', -29, 'pause ring drains'),
 (ten + 0.25, f'{L_}/pop-soft.flac', f'{lo(2200)},{pitch(0.8)}', -28, 'coral coins drop on the ball'),
 (ten + 0.33, f'{L_}/pop-soft.flac', f'{lo(2200)},{pitch(0.75)}', -30, 'second coral coin'),
 (most, f'{L_}/card-riffle.flac', f'{lo(3000)},atrim=0:1.2,afade=t=out:st=0.8:d=0.4', -34, '10¢ guesses rain'),
 (bat110 + 0.25, f'{L_}/pop-soft.flac', f'{lo(2200)},{pitch(0.8)}', -29, 'coral coins under the bat'),
 (add + 0.05, f'{L_}/whoosh-fast.flac', f'{lo(2000)}', -31, 'ball coins hop onto the bat stack'),
 (over, f'{L_}/electric-zap.flac', f'{lo(2500)},afade=t=out:st=0.25:d=0.25', -36, 'overflow past the line'),
 (over + 0.4, f'{L_}/impact-deep.flac', f'{lo(900)},{pitch(0.9)}', -30, 'TOO MUCH'),
 (reset, f'{L_}/whoosh-deep.flac', f'{lo(1500)},{pitch(1.1)}', -32, 'wrong coins leave'),
 (five + 0.25, f'{L_}/glass-ting.flac', f'{lo(3500)},{pitch(1.05)},afade=t=out:st=0.6:d=0.6', -32, 'gold coin on the ball: 5¢'),
 (oneFive + 0.25, f'{L_}/glass-ting.flac', f'{lo(3500)},{pitch(0.95)},afade=t=out:st=0.6:d=0.6', -32, 'gold coin under the bat: $1.05'),
 (tog + 0.05, f'{L_}/whoosh-fast.flac', f'{lo(2000)},{pitch(1.1)}', -31, 'ball coin hops on top'),
 (fit - 0.1, f'{L_}/glass-ting.flac', f'{lo(4000)},{pitch(1.2)},afade=t=out:st=1.0:d=1.2', -27, 'exactly the line: fit'),
 (still - 0.25, f'{L_}/whoosh-fast.flac', f'{lo(1800)},{pitch(0.9)}', -33, 'coin hops back'),
 (still + 0.1, f'{L_}/pop-soft.flac', f'{lo(2600)}', -31, 'slab glows: $1 more'),
 (fast - 0.3, f'{L_}/clock-tick.flac', f'{lo(3500)},atrim=0:{check - fast + 1.4:.2f},afade=t=out:st={check - fast + 1.0:.2f}:d=0.4', -30, 'stopwatch returns, keeps ticking'),
 (check + 0.3, f'{L_}/rubber-stamp.flac', lo(2500), -29, 'gold check draws'),
 (check + 0.35, f'{L_}/glass-ting.flac', f'{lo(4000)},afade=t=out:st=1.2:d=1.4', -30, 'CHECK IT'),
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
