# You don't lose most heat through your head: voice (AI, r3-m02, Broadcast library) up front, "Half Mystery" (Kevin MacLeod, CC BY 4.0)
# ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture
# (src/words.json; mirrors src/timeline.ts and src/state.ts). CC0 library (library/sfx/cstack-cc0) only.
# usage: python3 mix.py [music_dB] [stem]
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
W = json.load(open(f'{HERE}/../src/words.json'))
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
def cue(p, nth=0):
    ps = [norm(x) for x in p.split()]; hits = [W[i]['s'] for i in range(len(W) - len(ps) + 1) if all(norm(W[i + j]['w']) == ps[j] for j in range(len(ps)))]
    return hits[nth]
VO_END = W[-1]['e']; T = VO_END + 1.6   # = DUR_S in timeline.ts
L = '/home/user/video-editor/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/work/HalfMystery.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 7.5
STEM = len(sys.argv) > 2
B = dict(hat=cue('Your hat') + 0.3, myth=cue('An old army'), but=cue('But your head'), loses=cue('And it loses'), where=cue('So where'),
         fifties=cue('In the'), suits=cue('They wore'), nohats=cue('but no hats'), bare=cue('The head was'), shorts=cue('Go out in'),
         wear=cue('So wear'), zip=cue('But zip'))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
CUES = [
 (B['hat'] + 0.05, f'{L}/pop-soft.flac', f'{lo(2200)},{pitch(0.8)}', -28, 'the beanie lands on the head'),
 (B['myth'] + 0.1, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.85)}', -29, 'hat flies off; head plume swells, camera pushes in'),
 (B['but'] - 0.02, f'{L}/rubber-stamp.flac', lo(2500), -29, 'the 40-45% claim is struck'),
 (B['but'] + 0.25, f'{L}/tile-clicks.flac', f'{lo(5000)},atrim=0:1.2,afade=t=out:st=0.8:d=0.4', -30, 'body bursts into 100 tiles that click into the grid'),
 (B['where'] + 0.15, f'{L}/whoosh-fast.flac', f'{lo(2200)},{pitch(0.9)}', -29, 'tiles fly back into the body'),
 (B['fifties'] - 0.25, f'{L}/whoosh-deep.flac', f'{lo(1100)},{pitch(0.7)}', -28, 'the cold arrives: frost and snow'),
 (B['suits'] + 0.1, f'{L}/pop-soft.flac', f'{lo(1500)},{pitch(0.7)}', -30, 'suit inflates: hips, chest'),
 (B['suits'] + 0.45, f'{L}/pop-soft.flac', f'{lo(1500)},{pitch(0.8)}', -31, 'suit inflates: legs, arms'),
 (B['suits'] + 0.85, f'{L}/pop-soft.flac', f'{lo(1500)},{pitch(0.9)}', -31, 'suit inflates: shins, hands'),
 (B['nohats'] + 0.05, f'{L}/relay-click.flac', lo(3000), -30, 'NO HAT card'),
 (B['bare'] - 0.05, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.8)}', -29, 'thermal: camera pushes to the blazing head'),
 (B['shorts'] - 0.25, f'{L}/whoosh-fast.flac', f'{lo(2400)}', -29, 'suit off; coat and shorts on'),
 (B['wear'] + 0.4, f'{L}/pop-soft.flac', f'{lo(2200)},{pitch(0.8)}', -28, 'the hat lands again'),
 (B['zip'] + 0.05, f'{L}/blade-slice.flac', f'{lo(4500)},{pitch(1.3)},atrim=0:0.6,afade=t=out:st=0.4:d=0.2', -31, 'gold zip line runs up the coat'),
 (B['zip'] + 1.1, f'{L}/rubber-stamp.flac', f'{lo(2200)},{pitch(0.9)}', -27, 'MYTH BUSTED appears'),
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
