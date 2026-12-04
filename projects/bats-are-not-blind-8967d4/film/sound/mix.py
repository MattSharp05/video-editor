# Bats are not blind: voice (AI, r3-m02, Broadcast library) up front, "Half Mystery" (Kevin MacLeod, CC BY 4.0)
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
MUSIC = f'{HERE}/work/HalfMystery.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0   # Half Mystery is quiet: +3 dB puts the ducked bed ~15 dB under the voice
STEM = len(sys.argv) > 2
B = dict(see=cue('see you'), there=cue('There are'), kinds=cue('kinds'), canSee=cue('can see', 1), big=cue('Big fruit'), huge=cue('huge eyes'),
         find=cue('They find'), sight=cue('by sight'), smell=cue('smell'), small=cue('Small bats'), shout=cue('They shout'), echo=cue('the echo'),
         but=cue('But on'), eyes=cue('their eyes'), end=cue('Blind as', 1), no=cue('Not even'))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
fade = lambda d: f'atrim=0:{d},afade=t=in:d=0.2,afade=t=out:st={max(0.05, d - 0.4)}:d=0.4'
PULSES = [B['shout'] + 0.05 + i * 0.32 for i in range(3)]
CUES = [
 (0.0, f'{L}/whoosh-deep.flac', f'{lo(900)},{pitch(0.6)}', -33, 'open on the hanging bat'),
 (B['see'] - 0.02, f'{L}/glass-ting.flac', f'{lo(6000)},{pitch(1.1)}', -31, 'the eyes open'),
 (B['there'] + 0.1, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -31, 'camera pulls back over the colony'),
 (B['there'] + 0.3, f'{L}/tile-clicks.flac', f'{lo(3000)},{pitch(1.2)},{fade(B["kinds"] - B["there"])}', -37, 'the counter climbs to 1,400'),
] + [(B['canSee'] - 0.2 + i * 0.12, f'{L}/glass-ting.flac', f'{lo(7000)},{pitch(1.0 + 0.12 * i)}', -35, f'the colony eyes light ({i + 1})') for i in range(4)] + [
 (B['big'] - 0.12, f'{L}/whoosh-fast.flac', f'{lo(2500)},{pitch(0.8)}', -32, 'cut: close on the eye'),
 (B['huge'] + 0.1, f'{L}/glass-ting.flac', f'{lo(5000)},{pitch(0.9)}', -34, 'BIG EYES tag'),
 (B['find'] + 0.05, f'{L}/pop-soft.flac', f'{lo(2500)},{pitch(0.8)}', -32, 'the fig drops in and glows'),
 (B['sight'] - 0.02, f'{L}/glass-ting.flac', f'{lo(7000)},{pitch(1.2)}', -32, 'the sight line draws'),
 (B['smell'] + 0.1, f'{L}/wing-flutter.flac', f'{lo(5000)},{fade(1.5)}', -28, 'the bat lets go and flies to the fig'),
 (B['small'] - 0.12, f'{L}/whoosh-fast.flac', f'{lo(3000)}', -31, 'cut: the small bat'),
 (B['small'] + 0.1, f'{L}/wing-flutter.flac', f'{lo(4000)},{pitch(1.15)},{fade(B["but"] - B["small"] - 0.2)}', -36, 'the small bat flaps'),
] + [(p, f'{L}/sonar-ping.flac', f'highpass=f=600,{pitch(1.35)},{fade(0.5)}', -33, f'sound pulse {i + 1}') for i, p in enumerate(PULSES)] + [
 (B['echo'] - 0.05 + i * 0.28, f'{L}/sonar-ping.flac', f'{lo(2500)},{pitch(1.1)},{fade(0.5)}', -38, f'echo {i + 1}') for i in range(3)] + [
 (B['echo'] + 0.55, f'{L}/pop-soft.flac', f'{lo(4000)},{pitch(1.2)}', -31, 'the bat snaps up the moth'),
 (B['but'] - 0.12, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.8)}', -31, 'cut: dusk'),
 (B['but'] + 0.1, f'{L}/wing-flutter.flac', f'{lo(3500)},{pitch(0.95)},{fade(B["end"] - B["but"] - 0.3)}', -37, 'wings over the hills'),
 (B['eyes'] - 0.05, f'{L}/glass-ting.flac', f'{lo(6000)},{pitch(0.95)}', -32, 'the sight line to the far tree'),
 (B['end'] - 0.12, f'{L}/whoosh-fast.flac', f'{lo(2500)},{pitch(0.8)}', -32, 'cut back to the hanging bat'),
 (B['no'] - 0.02, f'{L}/impact-deep.flac', f'{lo(900)},{pitch(0.9)}', -32, 'NOT BLIND'),
 (B['no'] + 0.02, f'{L}/glass-ting.flac', f'{lo(7000)},{pitch(1.1)}', -33, 'the eyes glint'),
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
