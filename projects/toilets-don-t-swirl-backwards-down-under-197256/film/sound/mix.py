# Toilets don't swirl backwards down under: voice (AI, r3-m02, Broadcast library) up front, "Envision" (Kevin MacLeod, CC BY 4.0)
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
MUSIC = f'{HERE}/work/Envision.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else -5.0
STEM = len(sys.argv) > 2
B = dict(people=cue('People say'), other=cue('other way'), spins=cue('Earth spins'), real=cue('That spin'), storms=cue('giant storms'),
         but=cue('But a'), day=cue('whole day'), slow=cue("That's way"), steer=cue('to steer'), so=cue('So what'), holes=cue('Little holes'),
         shoot=cue('shoot water'), angle=cue('an angle'), same=cue('Same toilet'), sydney=cue('Sydney'), seattle=cue('Seattle'),
         sameSwirl=cue('Same swirl'), end=cue('Down under', 1), care2=cue('care', 1))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
fade = lambda d: f'atrim=0:{d},afade=t=in:d=0.2,afade=t=out:st={max(0.05, d - 0.4)}:d=0.4'
CUES = [
 (0.0, f'{L}/ocean-surface.flac', f'{lo(1800)},{pitch(1.3)},{fade(B["people"] - 0.1)}', -34, 'the hero water swirling'),
 (B['people'] - 0.12, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -31, 'cut: the globe'),
 (B['other'] - 0.05, f'{L}/pop-soft.flac', f'{lo(3000)}', -33, 'north arrow appears'),
 (B['other'] + 0.15, f'{L}/pop-soft.flac', f'{lo(2500)},{pitch(0.85)}', -33, 'south arrow appears (red)'),
 (B['spins'] - 0.05, f'{L}/whoosh-fast.flac', f'{lo(2500)},{pitch(0.7)}', -33, 'spin arrow sweeps round'),
] + [(B['storms'] - 0.1 + i * 0.12, f'{L}/whoosh-deep.flac', f'{lo(1200)},{pitch(1.0 + 0.1 * i)},{fade(0.9)}', -36, f'storm {i + 1} blooms') for i in range(4)] + [
 (B['but'] + 0.1, f'{L}/clock-tick.flac', f'{lo(5000)},{fade(B["day"] - B["but"])}', -35, '4 seconds tick'),
 (B['day'] - 0.02, f'{L}/rope-or-cable-winch.flac', f'{lo(2500)},{pitch(0.8)},{fade(1.2)}', -36, 'the day ring draws round'),
 (B['slow'] - 0.05, f'{L}/glass-ting.flac', f'{lo(7000)},{pitch(1.2)}', -32, 'magnifier: the flush hairline'),
 (B['steer'] - 0.05, f'{L}/impact-deep.flac', f'{lo(900)},{pitch(0.9)}', -35, 'TOO SLOW TO STEER'),
 (B['so'] - 0.12, f'{L}/whoosh-fast.flac', f'{lo(3000)}', -31, 'cut: close on the bowl'),
 (B['so'], f'{L}/ocean-surface.flac', f'{lo(2200)},{pitch(1.3)},{fade(B["same"] - B["so"])}', -33, 'bowl water'),
 (B['holes'] - 0.02, f'{L}/glass-ting.flac', f'{lo(6000)},{pitch(1.1)}', -33, 'rim holes tag'),
 (B['shoot'] - 0.1, f'{L}/water-plunge.flac', f'{lo(5000)},{fade(1.6)}', -30, 'the jets squirt'),
 (B['same'] - 0.12, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.9)}', -31, 'cut: the pair'),
 (B['sydney'] - 0.05, f'{L}/pop-soft.flac', f'{lo(3000)}', -33, 'SYDNEY tag'),
 (B['seattle'] - 0.05, f'{L}/pop-soft.flac', f'{lo(3000)},{pitch(1.1)}', -33, 'SEATTLE tag'),
 (B['sameSwirl'] - 0.02, f'{L}/glass-ting.flac', f'{lo(7000)}', -32, 'SAME SWIRL'),
 (B['end'] - 0.12, f'{L}/whoosh-fast.flac', f'{lo(2500)},{pitch(0.8)}', -32, 'cut back to the hero'),
 (B['care2'] - 0.02, f'{L}/rubber-stamp.flac', f'{lo(3000)}', -30, 'MYTH BUSTED'),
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
