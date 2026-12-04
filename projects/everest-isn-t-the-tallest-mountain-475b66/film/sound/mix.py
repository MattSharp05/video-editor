# Everest isn't the tallest mountain: voice (AI, r3-m02, Broadcast library) up front, "Stay the Course" (Kevin MacLeod,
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
MUSIC = f'{HERE}/work/StayTheCourse.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
STEM = len(sys.argv) > 2
B = dict(notT=cue('Not the'), its=cue('Its peak'), sea=cue('above the sea'), but=cue('But Mauna'), deep=cue('deep under'),
         bottom=cue('From bottom'), ten=cue('10,000'), taller=cue('Taller than'), far=cue('And the peak'), notEv=cue('Not Everest'),
         bulges=cue('Earth bulges'), chimbo=cue('so'), pokes=cue('pokes out'), highest=cue('Highest', 1), tallest2=cue('tallest', 1),
         farthest2=cue('farthest', 1), three=cue('Three different'))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
fade = lambda d: f'atrim=0:{d},afade=t=in:d=0.2,afade=t=out:st={max(0.05, d - 0.4)}:d=0.4'
CUES = [
 (0.3, f'{L}/glass-ting.flac', f'{lo(7000)},{pitch(1.1)}', -32, 'HIGHEST tick'),
 (B['notT'] - 0.03, f'{L}/pop-soft.flac', f'{lo(2500)},{pitch(0.8)}', -32, 'TALLEST? cross (red)'),
 (B['its'] - 0.05, f'{L}/rope-or-cable-winch.flac', f'{lo(3000)},{pitch(1.1)},{fade(1.5)}', -36, 'Everest bar draws up'),
 (B['sea'] - 0.05, f'{L}/ocean-surface.flac', f'{lo(1800)},{fade(B["but"] - B["sea"] + 0.6)}', -34, 'the sea at the foot'),
 (B['but'] - 0.1, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -31, 'pull back to the cutaway'),
 (B['deep'] - 0.1, f'{L}/underwater-deep.flac', f'{lo(1500)},{fade(B["far"] - B["deep"])}', -33, 'under the water'),
 (B['deep'] + 0.05, f'{L}/sonar-ping.flac', f'{lo(4000)}', -36, '~6,000 m under water bar'),
 (B['bottom'] - 0.05, f'{L}/rope-or-cable-winch.flac', f'{lo(3000)},{pitch(1.2)},{fade(1.6)}', -35, 'Mauna Kea bar draws up'),
 (B['ten'] - 0.02, f'{L}/glass-ting.flac', f'{lo(7000)}', -32, '10,200 m label'),
 (B['taller'] - 0.1, f'{L}/whoosh-fast.flac', f'{lo(3000)},{pitch(0.9)}', -33, 'Everest bar slides over'),
 (B['taller'] + 0.5, f'{L}/impact-deep.flac', f'{lo(900)}', -34, 'bars side by side'),
 (B['far'] - 0.12, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.9)}', -31, 'cut: the globe'),
 (B['far'] + 0.2, f'{L}/servo-arm.flac', f'{lo(3000)},{fade(0.7)}', -37, 'Everest pin'),
 (B['notEv'] - 0.02, f'{L}/pop-soft.flac', f'{lo(3000)}', -34, 'reach ring'),
 (B['bulges'] - 0.05, f'{L}/rope-or-cable-winch.flac', f'{lo(1500)},{pitch(0.7)},{fade(1.0)}', -34, 'the globe squashes'),
 (B['chimbo'], f'{L}/servo-arm.flac', f'{lo(3000)},{pitch(1.1)},{fade(0.7)}', -36, 'Chimborazo pin'),
 (B['pokes'] - 0.03, f'{L}/glass-ting.flac', f'{lo(7000)},{pitch(1.2)}', -31, '+2 km past the ring'),
 (B['highest'] - 0.12, f'{L}/whoosh-fast.flac', f'{lo(2500)},{pitch(0.8)}', -32, 'cut: the podium'),
 (B['highest'] + 0.05, f'{L}/pop-soft.flac', f'{lo(3000)}', -32, 'HIGHEST'),
 (B['tallest2'] + 0.05, f'{L}/pop-soft.flac', f'{lo(3000)},{pitch(1.1)}', -32, 'TALLEST'),
 (B['farthest2'] + 0.05, f'{L}/pop-soft.flac', f'{lo(3000)},{pitch(1.2)}', -32, 'FARTHEST'),
 (B['three'] + 0.08, f'{L}/rubber-stamp.flac', f'{lo(3000)}', -30, 'MYTH BUSTED'),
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
