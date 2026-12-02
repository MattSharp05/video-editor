# You use way more than 10% of your brain: voice (AI, r3-m02, Broadcast library) up front, Envision (Kevin MacLeod,
# CC BY 4.0) ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture
# (src/words.json; mirrors src/timeline.ts). CC0 library (library/sfx/cstack-cc0) + synthesized noise only (labelled 'syn:').
# usage: python3 mix.py [music_dB] [stem]
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
W = json.load(open(f'{HERE}/../src/words.json'))
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
def cue(p, nth=0):
    ps = [norm(x) for x in p.split()]; hits = [W[i]['s'] for i in range(len(W) - len(ps) + 1) if all(norm(W[i + j]['w']) == ps[j] for j in range(len(ps)))]
    return hits[nth]
VO_END = W[-1]['e']; T = VO_END + 1.3   # = DUR_S in timeline.ts
ROOT = '/home/user/video-editor'
L = f'{ROOT}/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/work/Envision.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 7.5
STEM = len(sys.argv) > 2
B = dict(ten=cue('not even close'), myth=cue('The myth'), scan=cue('But brain scans'), walk=cue('Walk,'), talk=cue('talk,'), read=cue('read.'),
         jobs=cue('Scan enough jobs'), lights=cue('lights up'), sleep=cue('Even when you sleep'), ifn=cue('And if'), lots=cue('But in lots'),
         move=cue('move,'), see=cue('see,'), talk2=cue('talk.'), weight=cue('Your brain is'), two=cue('2%'), twenty=cue('20%'), end=cue('Nothing that hungry'))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
CUES = [
 (0.12, f'{L}/glass-ting.flac', f'{lo(2600)},{pitch(0.8)},afade=t=out:st=0.6:d=0.8', -31, 'the 10% sliver lights'),
 (B['ten'] - 0.1, f'{L}/whoosh-fast.flac', f'{lo(2200)},{pitch(0.9)}', -27, 'the whole brain floods with light'),
 (B['ten'] + 0.15, f'{L}/impact-deep.flac', lo(900), -31, 'flood lands; 10% struck'),
 (B['myth'] + 0.2, f'{L}/relay-click.flac', f'{lo(2500)},{pitch(0.8)}', -30, 'the 90% switches off (grey)'),
 (B['scan'] + 0.05, f'{L}/sonar-ping.flac', f'{lo(3000)},afade=t=out:st=0.8:d=0.8', -31, 'scanner ring appears'),
 (B['scan'] + 0.2, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.75)}', -29, 'ring sweeps down, speckles left behind'),
 (B['walk'], f'{L}/pop-soft.flac', lo(2600), -27, 'WALK: motor strip lights'),
 (B['talk'], f'{L}/pop-soft.flac', f'{lo(2600)},{pitch(1.12)}', -27, 'TALK: speech spot lights'),
 (B['read'], f'{L}/pop-soft.flac', f'{lo(2600)},{pitch(1.25)}', -27, 'READ: vision area lights'),
 (B['jobs'] + 0.4, f'{L}/tile-clicks.flac', f'{lo(3000)},atrim=0:2.4,afade=t=out:st=1.6:d=0.8', -37, 'patches fill the brain'),
 (B['lights'], f'{L}/glass-ting.flac', f'{lo(3200)},afade=t=out:st=0.8:d=1.0', -31, 'almost every part lit'),
 (B['sleep'] - 0.2, f'{L}/whoosh-deep.flac', f'{lo(1000)},{pitch(0.7)}', -28, 'night falls, waves roll through'),
 (B['ifn'] + 0.3, f'{L}/relay-click.flac', f'{lo(2500)},{pitch(0.8)}', -30, 'back to the myth: 90% grey'),
 (B['ifn'] + 1.2, f'{L}/pop-soft.flac', f'{lo(1500)},{pitch(0.7)}', -31, 'hit on the grey part: nothing'),
 (B['lots'] - 0.1, f'{L}/whoosh-fast.flac', f'{lo(2000)}', -29, 'the real brain comes back on'),
 (B['move'] - 0.1, f'{L}/impact-deep.flac', f'{lo(1200)},{pitch(1.2)}', -29, 'injury: MOVE out'),
 (B['see'] - 0.1, f'{L}/impact-deep.flac', f'{lo(1200)},{pitch(1.1)}', -29, 'injury: SEE out'),
 (B['talk2'] - 0.1, f'{L}/impact-deep.flac', f'{lo(1200)},{pitch(1.0)}', -29, 'injury: TALK out'),
 (B['weight'] + 0.2, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.85)}', -29, 'camera pulls back'),
 (B['two'], f'{L}/pop-soft.flac', lo(2600), -28, 'WEIGHT 2% bar'),
 (B['twenty'], f'{L}/tile-clicks.flac', f'{lo(3200)},atrim=0:0.9,afade=t=out:st=0.5:d=0.4', -34, 'ENERGY bar fills'),
 (B['twenty'] + 0.1, f'{L}/electrical-hum.flac', f'{lo(900)},atrim=0:2.4,afade=t=in:d=0.4,afade=t=out:st=1.6:d=0.8', -33, 'energy streams into the brain'),
 (B['end'], f'{L}/glass-ting.flac', f'{lo(3500)},afade=t=out:st=1.0:d=1.4', -29, 'the brain blazes'),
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
