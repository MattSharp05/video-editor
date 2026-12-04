# The lemmings that were pushed: voice (AI, r3-m02, Broadcast library) up front, "Half Mystery" (Kevin MacLeod, CC BY 4.0)
# ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture
# (src/words.json; mirrors src/timeline.ts and src/world.ts). CC0 library (library/sfx/cstack-cc0) only.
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
MUSIC = f'{HERE}/work/HalfMystery.mp3'   # from projects/code-history-01/music/samples (45 s preview of the brief's track)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else -5.0
STEM = len(sys.argv) > 2

B = dict(faked=cue('was faked'), l02=cue('In'), movie=cue('a nature movie'), shipped=cue('but the crew'), turn=cue('They put them'),
         few=cue('so a few'), pushed=cue('Then they pushed'), river=cue('into a river'), real=cue('Real lemmings'), every=cue('Every three'),
         boom=cue('boom'), crash=cue('then crash'), crowded=cue('When it gets'), spread=cue('they spread out'), notJump=cue('not to jump'),
         staged=cue('The jump was'), stagedW=cue('staged'))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
fade = lambda d: f'atrim=0:{d},afade=t=in:d=0.2,afade=t=out:st={max(0.05, d - 0.4)}:d=0.4'
LEAP = 0.55; land = lambda y0, vy: (vy + (vy * vy + 2 * 6.0 * y0) ** 0.5) / 6.0
crateLand = B['shipped'] + 0.05 + (1.6 * 2 / 9) ** 0.5
CUES = [
 (0.0, f'{L}/whoosh-deep.flac', f'{lo(900)},{pitch(0.6)}', -33, 'open on the cliff edge'),
 (LEAP + land(0.9, 0.9) - 0.02, f'{L}/water-plunge.flac', f'{lo(5000)},{pitch(1.3)}', -30, 'the leaper hits the water'),
 (cue('leaping into') - 0.1 + land(0.9, 0.9) - 0.02, f'{L}/water-plunge.flac', f'{lo(4500)},{pitch(1.35)}', -32, 'a second lemming leaps (the film\'s shot)'),
 (B['faked'] - 0.05, f'{L}/dslr-shutter.flac', f'{lo(6000)},{pitch(0.8)}', -30, 'FAKED: the film camera is revealed'),
 (B['faked'] + 0.1, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -32, 'the camera pulls back'),
 (B['faked'] + 0.3, f'{L}/clock-tick.flac', f'{lo(3000)},{pitch(0.7)},{fade(B["shipped"] - B["faked"] - 0.4)}', -38, 'the reels turn'),
 (B['l02'] + 0.05, f'{L}/glass-ting.flac', f'{lo(5000)},{pitch(0.8)}', -32, '1958 card'),
 (crateLand, f'{L}/impact-deep.flac', f'{lo(1200)}', -27, 'the crate lands'),
 (crateLand + 0.25, f'{L}/ship-creak.flac', f'{lo(3000)},{pitch(1.3)},{fade(0.5)}', -33, 'the lid swings open'),
] + [(crateLand + 0.65 + i * 0.13, f'{L}/pop-soft.flac', f'{lo(2500)},{pitch(0.9 + 0.05 * i)}', -36, f'lemming {i + 1} hops out') for i in range(6)] + [
 (B['turn'], f'{L}/servo-arm.flac', f'{lo(2500)},{fade(B["pushed"] - B["turn"] + 0.3)}', -35, 'the turntable spins'),
 (B['turn'] + 0.1, f'{L}/tile-clicks.flac', f'{lo(3500)},{pitch(1.4)},{fade(B["pushed"] - B["turn"])}', -38, 'little feet running'),
 (B['pushed'] + 0.3, f'{L}/whoosh-fast.flac', f'{lo(3000)},{pitch(0.8)}', -31, 'the board sweeps'),
 (B['river'] - 0.2, f'{L}/water-plunge.flac', f'{lo(5000)},{pitch(1.2)}', -30, 'they splash into the water'),
 (B['river'] + 0.15, f'{L}/water-plunge.flac', f'{lo(4000)},{pitch(1.4)}', -33, 'more splashes'),
 (B['real'] - 0.1, f'{L}/whoosh-fast.flac', f'{lo(2500)},{pitch(0.8)}', -31, 'cut: the tundra'),
 (B['every'] + 0.2, f'{L}/card-riffle.flac', f'{lo(4000)},{fade(B["boom"] - B["every"] + 0.2)}', -36, 'lemmings pop in: the boom'),
 (B['boom'] + 0.1, f'{L}/glass-ting.flac', f'{lo(6000)},{pitch(1.1)}', -31, 'BOOM peak'),
 (B['crash'] + 0.1, f'{L}/impact-deep.flac', f'{lo(800)},{pitch(0.8)}', -29, 'CRASH'),
 (B['spread'] + 0.1, f'{L}/tile-clicks.flac', f'{lo(3000)},{pitch(1.3)},{fade(1.6)}', -37, 'the crowd scurries out'),
 (B['spread'] + 1.2, f'{L}/ocean-surface.flac', f'{lo(3000)},{fade(1.6)}', -36, 'some swim'),
 (B['staged'] - 0.1, f'{L}/whoosh-deep.flac', f'{lo(1500)}', -31, 'cut back to the film set'),
 (B['stagedW'] + 0.05, f'{L}/rubber-stamp.flac', f'{lo(5000)}', -26, 'STAGED stamp'),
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
