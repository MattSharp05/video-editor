# The glue that failed upward: voice (AI, r3-m02, Broadcast library) up front, "Inspired" (Kevin MacLeod, CC BY 4.0)
# ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture (src/words.json,
# src/line_starts.json; mirrors src/timeline.ts). CC0 library (library/sfx/cstack-cc0) only.
# usage: python3 mix.py [music_dB] [stem]
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
W = json.load(open(f'{HERE}/../src/words.json')); L = json.load(open(f'{HERE}/../src/line_starts.json'))
norm = lambda s: re.sub(r"[^a-z0-9]", '', s.lower())
def hit(w, nth=0): return [x for x in W if norm(x['w']) == norm(w)][nth]
def cue(w, nth=0): return hit(w, nth)['s']
VO_END = W[-1]['e']; T = VO_END + 1.6   # = T.total in timeline.ts
ROOT = '/home/user/video-editor'
L_ = f'{ROOT}/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/work/inspired.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else -5.0
MUSIC_SS = 0
STEM = len(sys.argv) > 2
# mirrors src/timeline.ts
glue = cue('glue'); failed = cue('failed'); strong = cue('strong'); weak = cue('weak'); stuck = cue('stuck'); peeled = cue('peeled')
mess = hit('off')['e']; nobody = cue('nobody'); problem = cue('problem'); falling = cue('falling'); little = cue('little')
stuck2 = cue('stuck', 1); came = cue('came'); clean = hit('off', 1)['e']; weak2 = cue('weak', 1); point = cue('point')
sale = cue('sale'); america = cue('america'); twelve = cue('12'); failed2 = cue('failed', 1)
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
CUES = [
 (0.05, f'{L_}/rubber-stamp.flac', lo(2200), -28, 'note slaps onto the stage'),
 (glue - 0.1, f'{L_}/card-riffle.flac', f'{lo(3000)},atrim=0:0.5,afade=t=out:st=0.3:d=0.2', -31, 'note peels away'),
 (failed - 0.03, f'{L_}/rubber-stamp.flac', f'{lo(2500)},{pitch(0.85)}', -24, 'FAILED stamp slams'),
 (L[1] - 0.25, f'{L_}/whoosh-fast.flac', f'{lo(2000)}', -32, 'cut to 1968'),
 (strong - 0.3, f'{L_}/rope-or-cable-winch.flac', f'{lo(2500)},atrim=0:0.8,afade=t=out:st=0.5:d=0.3', -33, 'weight hoisted onto the glue'),
 (L[2] + 0.1, f'{L_}/whoosh-deep.flac', f'{lo(1500)},{pitch(1.1)}', -32, 'glue stretches, weight falls'),
 (weak + 0.1, f'{L_}/impact-deep.flac', lo(1000), -25, 'weight hits the floor'),
 (stuck - 0.05, f'{L_}/pop-soft.flac', f'{lo(2400)},{pitch(0.85)}', -29, 'strip sticks'),
 (peeled, f'{L_}/card-riffle.flac', f'{lo(3200)},atrim=0:0.5,afade=t=out:st=0.3:d=0.2', -30, 'strip peels right off'),
 (mess - 0.1, f'{L_}/glass-ting.flac', f'{lo(4000)},afade=t=out:st=0.6:d=0.6', -33, 'sparkle on the clean pane'),
 (L[3] + 0.2, f'{L_}/clock-tick.flac', f'{lo(3000)},atrim=0:{L[4] - L[3] - 0.5:.2f},afade=t=out:st={L[4] - L[3] - 0.9:.2f}:d=0.4', -31, 'calendar years flip, dust falls'),
 (L[4] - 0.25, f'{L_}/whoosh-fast.flac', f'{lo(2200)},{pitch(0.9)}', -31, 'hymn book slides in: 1974'),
 (problem - 0.1, f'{L_}/pop-soft.flac', f'{lo(2600)},{pitch(1.2)}', -30, '? pops'),
 (L[5] + 0.05, f'{L_}/card-riffle.flac', f'{lo(3000)},atrim=0:0.7,afade=t=out:st=0.4:d=0.3', -31, 'book opens'),
 (falling - 0.35, f'{L_}/wing-flutter.flac', f'{lo(3500)},atrim=0:2.2,afade=t=out:st=1.6:d=0.6', -31, 'bookmarks fly out like birds'),
 (little, f'{L_}/bubbles-burst.flac', f'{lo(3000)},atrim=0:0.5,afade=t=out:st=0.3:d=0.2', -33, 'gold dab: the slip turns yellow'),
 (stuck2 - 0.05, f'{L_}/pop-soft.flac', f'{lo(2400)},{pitch(0.9)}', -28, 'slip sticks to the page (ring)'),
 (came - 0.1, f'{L_}/card-riffle.flac', f'{lo(3200)},atrim=0:0.5,afade=t=out:st=0.3:d=0.2', -30, 'peels off'),
 (clean + 0.15, f'{L_}/pop-soft.flac', f'{lo(2400)},{pitch(1.05)}', -30, 'sticks again on the left page'),
 (L[7] - 0.2, f'{L_}/whoosh-fast.flac', f'{lo(2000)},{pitch(1.05)}', -33, 'cut to the stamp'),
 (point - 0.15, f'{L_}/glass-ting.flac', f'{lo(4000)},{pitch(1.1)},afade=t=out:st=0.9:d=0.9', -28, 'FAILED flips to FEATURE'),
 (L[8] + 0.05, f'{L_}/impact-deep.flac', f'{lo(1200)},{pitch(1.2)}', -32, '1980 lands'),
 (sale - 0.2, f'{L_}/card-riffle.flac', f'{lo(3200)},atrim=0:1.2,afade=t=out:st=0.8:d=0.4', -29, 'notes fly out and tile the stage'),
 (L[9] + 0.1, f'{L_}/whoosh-deep.flac', f'{lo(1600)}', -33, 'timeline line draws'),
 (twelve + 0.9, f'{L_}/glass-ting.flac', f'{lo(4000)},afade=t=out:st=1.0:d=1.2', -29, '12 YEARS: line reaches 1980'),
 (failed2 + 0.55, f'{L_}/rubber-stamp.flac', lo(2400), -30, 'the note covers FAILED'),
]
args = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VO, '-ss', str(MUSIC_SS), '-i', MUSIC]
fc = [f'[0]aresample=48000,aformat=channel_layouts=stereo,volume=10dB,apad=whole_dur={T}[vo]', '[vo]asplit=2[voA][key]',
      f'[1]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{T},afade=t=in:d=1.0,afade=t=out:st={T - 1.8}:d=1.8,volume={MUSIC_DB}dB[m]',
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
