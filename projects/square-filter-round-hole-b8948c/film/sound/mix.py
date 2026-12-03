# Square filter, round hole: voice (AI, r3-m02, Broadcast library) up front, "Stay the Course" (Kevin MacLeod, CC BY 4.0)
# ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture
# (src/words.json; mirrors src/timeline.ts). CC0 library (library/sfx/cstack-cc0) only.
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
MUSIC = f'{HERE}/work/StayTheCourse.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 6.0
STEM = len(sys.argv) > 2
B = dict(tape=cue('Duct tape'), bag=cue('plastic bag'), three0=cue('three astronauts'), space=cue('In 1970') - 0.12, blew=cue('blew up'),
         lander=cue('tiny moon lander'), cabin=cue('Now three people') - 0.12, threeP=cue('three people'), four=cue('almost four days'),
         breath=cue('Their breath'), socket=cue('There were spare') - 0.12, square=cue('they were square'), roundW=cue('round'),
         table=cue('So engineers') - 0.12, bags=cue('bags'), cardboard=cue('cardboard'), hose=cue('a hose'), tapeW=cue('and tape'),
         build=cue('They read') - 0.12, builtIt=cue('built it'), drain=cue('The air got') - 0.12, home=cue('All three') - 0.12, came=cue('came home'))
SA, SB = B['build'] + 0.3, B['builtIt'] - 0.1
STEPS = [SA + (SB - SA) * i / 3 for i in range(4)]   # = STEPS() in timeline.ts
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
bed = lambda a, b, fi=0.3, fo=0.4: f'atrim=0:{b - a:.2f},afade=t=in:d={fi},afade=t=out:st={b - a - fo:.2f}:d={fo}'
WH = 0.55   # whoosh-deep peaks 0.55 s in: start it that early so it peaks on the cut
CUES = [
 (B['tape'] + 0.05, f'{L}/glass-ting.flac', f'{lo(3200)},{pitch(0.75)},afade=t=out:st=0.6:d=0.6', -32, 'tape glints'),
 (B['space'] - WH, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.85)}', -29, 'cut to space (peaks on the cut)'),
 (B['blew'] + 0.08, f'{L}/impact-deep.flac', f'{lo(1400)},{pitch(0.8)}', -22, 'the tank blows'),
 (B['blew'] + 0.15, f'{L}/radio-static.flac', f'highpass=f=1500,{lo(6000)},atrim=0:2.2,afade=t=in:d=0.05,afade=t=out:st=1.2:d=1.0', -36, 'oxygen venting hiss'),
 (B['cabin'] - WH, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -30, 'cut into the cabin'),
 (B['cabin'], f'{L}/electrical-hum.flac', f'{lo(900)},{bed(B["cabin"], B["socket"], 0.05, 0.08)}', -36, 'cabin fans'),
 (B['threeP'], f'{L}/tile-clicks.flac', f'{lo(3000)},atrim=0:0.4', -31, 'PEOPLE flips 2 -> 3'),
 (B['four'], f'{L}/tile-clicks.flac', f'{lo(3000)},{pitch(1.1)},atrim=0:0.4', -31, 'DAYS flips 2 -> ~4'),
 (B['breath'] + 0.1, f'{L}/bubbles-burst.flac', f'{lo(1800)},{pitch(0.7)},atrim=0:3,afade=t=out:st=2:d=1', -32, 'CO2 bubbles pile up'),
 (B['socket'] - WH, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.9)}', -31, 'cut to the canister'),
 (B['square'] - 0.05, f'{L}/vault-clank.flac', f'{lo(2400)},{pitch(1.05)}', -26, 'canister clanks on the rim'),
 (B['roundW'] - 0.05, f'{L}/vault-clank.flac', f'{lo(2400)},{pitch(0.95)}', -25, 'turned, clanks again'),
 (B['table'] - WH, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.85)}', -31, 'cut to the table'),
 (B['table'] + 0.45, f'{L}/vault-clank.flac', f'{lo(1800)},{pitch(0.8)}', -31, 'the canister lands on the table'),
 *[(B[k], f'{L}/pop-soft.flac', f'{lo(2400)},{pitch(0.85 + 0.08 * i)}', -29, f'{k} lands') for i, k in enumerate(['bags', 'cardboard', 'hose', 'tapeW'])],
 (B['build'] - WH, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.9)}', -31, 'cut to the build'),
 *[(s - 0.6, f'{L}/radio-static.flac', f'{lo(3000)},highpass=f=400,atrim=0:0.45,afade=t=in:d=0.03,afade=t=out:st=0.3:d=0.15', -37, f'radio pulse {i + 1}') for i, s in enumerate(STEPS)],
 *[(s + 0.1, f'{L}/padlock-close.flac', f'{lo(2800)},{pitch(0.9 + 0.06 * i)}', -31, f'step {i + 1} lands') for i, s in enumerate(STEPS)],
 (B['builtIt'] + 0.1, f'{L}/glass-ting.flac', f'{lo(3600)},{pitch(0.9)},afade=t=out:st=0.6:d=0.7', -30, 'the mailbox done'),
 (B['drain'] - WH, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -31, 'cut into the cabin'),
 (B['drain'], f'{L}/electrical-hum.flac', f'{lo(900)},{bed(B["drain"], B["home"], 0.05, 0.08)}', -37, 'cabin fans'),
 (B['drain'] + 0.25, f'{L}/bubbles-burst.flac', f'{lo(1800)},{pitch(0.85)},atrim=0:2.4,afade=t=out:st=1.6:d=0.8', -31, 'bubbles drain into the mailbox'),
 (B['home'] - WH, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.85)}', -30, 'cut to the chutes'),
 (B['home'], f'{L}/ocean-surface.flac', f'{lo(1800)},{bed(B["home"], T, 0.05, 1.2)}', -31, 'sea bed'),
 (B['came'] + 0.1, f'{L}/glass-ting.flac', f'{lo(3800)},{pitch(1.0)},afade=t=out:st=0.8:d=0.8', -29, 'ALL 3 HOME'),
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
