# The dog who waited 10 years: voice (AI, r3-m02, Broadcast library) up front, "Dreamer" (Kevin MacLeod, CC BY 4.0)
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
VO_END = W[-1]['e']; T = VO_END + 1.6   # = DUR_S in timeline.ts
L = '/home/user/video-editor/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/work/Dreamer.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else -2.0
STEM = len(sys.argv) > 2
B = dict(ten=cue('almost 10 years'), train=cue('took the train'), evening=cue('And at the end'), home=cue('to walk him home'),
         then=cue('Then, in'), never=cue('He never came back'), but=cue('But Hachiko kept'), rain=cue('Rain,'), snow=cue('snow,'),
         summer=cue('summer heat'), people=cue('People noticed'), built=cue('they built him'), where=cue('at the station'),
         today=cue('Today,'), still=cue('His statue is still'), waiting=cue('Still waiting'))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
fade = lambda d: f'atrim=0:{d},afade=t=in:d=0.3,afade=t=out:st={d - 0.6}:d=0.6'
CUES = [
 (B['ten'] + 0.1, f'{L}/glass-ting.flac', f'{lo(5000)},{pitch(0.8)}', -32, 'he sits; the amber pool lights'),
 (B['train'] - 1.0, f'{L}/whoosh-deep.flac', f'{lo(1200)},{pitch(0.75)}', -30, 'the train slides in on the viaduct'),
 (B['train'] + 0.3, f'{L}/whoosh-fast.flac', f'{lo(3000)}', -30, 'the train streaks off with Ueno'),
 (B['evening'] - 0.1, f'{L}/city-night.flac', f'{lo(3000)},{fade(B["home"] - B["evening"] + 1.0)}', -36, 'evening crowd streams out of the gate'),
 (B['home'] - 0.6, f'{L}/pop-soft.flac', f'{lo(2500)},{pitch(1.1)}', -31, 'he stands up for Ueno'),
 (B['then'] - 0.08 - 0.55, f'{L}/whoosh-deep.flac', f'{lo(1100)},{pitch(0.7)}', -29, 'hard cut to 1925 (peaks on the cut)'),
 (B['never'] + 0.1, f'{L}/impact-deep.flac', f'{lo(600)},{pitch(0.8)}', -31, 'the light dims: he never came back'),
 (B['but'] + 0.2, f'{L}/clock-tick.flac', f'{lo(4000)},{pitch(1.4)},{fade(B["people"] - B["but"] - 0.4)}', -33, 'the clock races, years 1925-1935 tick by'),
 (B['rain'] - 0.1, f'{L}/ocean-surface.flac', f'{lo(5000)},highpass=f=900,{fade(B["snow"] - B["rain"] + 0.2)}', -34, 'rain falls'),
 (B['summer'] - 0.05, f'{L}/whoosh-fast.flac', f'{lo(2000)},{pitch(0.8)}', -32, 'summer heat: warm light floods in'),
 (B['built'] - 0.1, f'{L}/rope-or-cable-winch.flac', f'{lo(1500)},{pitch(0.8)},{fade(1.1)}', -33, 'the plinth rises under him'),
 (B['built'] + 0.9, f'{L}/vault-clank.flac', f'{lo(1800)},{pitch(0.8)}', -32, 'the plinth lands'),
 (B['where'] + 0.7, f'{L}/glass-ting.flac', f'{lo(6000)}', -30, 'the bronze reaches his ears'),
 (B['today'] - 0.3, f'{L}/whoosh-deep.flac', f'{lo(1400)},{pitch(0.9)}', -31, 'crane up over the plaza'),
 (B['today'] + 0.2, f'{L}/city-night.flac', f'{lo(3500)},{fade(B["still"] - B["today"] + 0.4)}', -35, 'people arrive from all over'),
 (B['still'] - 0.6, f'{L}/whoosh-deep.flac', f'{lo(900)},{pitch(0.6)}', -32, 'a train passes, its light washes over the statue'),
 (B['waiting'] + 0.4, f'{L}/glass-ting.flac', f'{lo(5000)},{pitch(0.7)}', -33, 'last light on the statue'),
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
