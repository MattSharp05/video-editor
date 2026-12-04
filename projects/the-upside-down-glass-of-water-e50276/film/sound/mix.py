# The upside-down glass of water: voice (AI, r3-m02, Broadcast library) up front, "Envision" (Kevin MacLeod,
# CC BY 4.0) ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture
# (src/words.json; mirrors src/timeline.ts). CC0 library (library/sfx/cstack-cc0) only.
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
B = dict(fill=cue('Fill it'), card=cue('lay a card'), flip=cue('flip it over'), pause=cue('Pause'), stays=cue('It stays in'), drop=cue('just hangs'),
         why=cue('Why'), here=cue('Here'), hundred=cue('a hundred'), edge=cue('And at the edge'), skin=cue('thin skin'), sneak=cue('sneak in'),
         bubble=cue('Lift the edge'), splash=cue('splash'), sink=cue('try it over'))
FALL0 = B['splash'] - 0.05
lo = lambda f: f'lowpass=f={f}'
hi = lambda f: f'highpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
cut = lambda d, o=0.0: f'atrim=0:{d:.2f},afade=t=out:st={max(0.0, d - o - 0.08):.2f}:d={0.08 + o:.2f}'
WP = 0.55   # whoosh-deep peaks 0.55 s in: start it that early so it peaks on the cut
CUES = [
 (0.2, f'{L}/servo-arm.flac', f'{lo(3000)},{cut(2.0, 0.4)}', -30, 'hook: the rig turns the glass'),
 (B['fill'] - 0.08 - WP, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(1.1)}', -32, 'CUT to the empty glass'),
 (B['fill'] + 0.05, f'{L}/water-plunge.flac', f'{hi(300)},{pitch(1.3)},{cut(B["card"] - B["fill"] - 0.3, 0.3)}', -30, 'water pours in'),
 (B['card'] + 0.4, f'{L}/card-riffle.flac', f'{lo(5000)},{cut(0.18)}', -28, 'the card lands on the rim'),
 (B['flip'] + 0.12, f'{L}/servo-arm.flac', f'{lo(3500)},{cut(1.0, 0.2)}', -27, 'the rig flips the glass'),
 (B['pause'], f'{L}/clock-tick.flac', f'{lo(3500)},{cut(B["stays"] - B["pause"] - 0.1, 0.3)}', -30, 'pause: guess timer'),
 (B['stays'] - 0.02, f'{L}/glass-ting.flac', f'{lo(5000)},afade=t=out:st=0.6:d=0.6', -28, 'STAYS IN lights gold'),
 (B['drop'], f'{L}/relay-click.flac', f'{lo(4000)}', -30, 'the rig shakes the glass'),
 (B['why'] - 0.08 - WP, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.9)}', -31, 'CUT: pull back, air specks'),
 (B['here'] + 0.2, f'{L}/tile-clicks.flac', f'{hi(1500)},{lo(6000)},{cut(B["edge"] - B["here"] - 0.5, 0.5)}', -36, 'specks drum on the card'),
 (B['hundred'] + 0.1, f'{L}/pop-soft.flac', lo(2500), -29, 'the gold arrow grows to 100x'),
 (B['edge'] - 0.08 - WP, f'{L}/whoosh-deep.flac', f'{lo(1300)},{pitch(1.0)}', -31, 'CUT to the rim macro'),
 (B['skin'] - 0.05, f'{L}/glass-ting.flac', f'{lo(6000)},{pitch(1.3)},afade=t=out:st=0.4:d=0.5', -32, 'the water skin glows'),
 (B['bubble'] - 0.08 - WP, f'{L}/whoosh-deep.flac', f'{lo(1300)},{pitch(0.85)}', -31, 'CUT to the medium'),
 (B['bubble'] + 0.5, f'{L}/bubbles-burst.flac', f'{lo(5000)}', -27, 'air rushes in as bubbles'),
 (FALL0 - 0.02, f'{L}/water-plunge.flac', f'{lo(7000)}', -20, 'the water splashes out'),
 (FALL0 + 0.2, f'{L}/pop-soft.flac', f'{lo(1800)},{pitch(0.8)}', -28, 'the card lands on the table'),
 (B['sink'] - 0.05, f'{L}/glass-ting.flac', f'{lo(5000)},afade=t=out:st=0.8:d=0.8', -28, 'TRY IT OVER A SINK'),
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
