# The ship found 3 km under the ice: voice (AI, r3-m02, Broadcast library) up front, "Stay the Course" (Kevin MacLeod, CC BY 4.0)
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
VO_END = W[-1]['e']; T = VO_END + 1.3   # = DUR_S in timeline.ts
L = '/home/user/video-editor/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/work/StayTheCourse.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 6.0
STEM = len(sys.argv) > 2
B = dict(y2022=cue('In 2022'), sail=cue('This is Endurance') - 0.1, trapped=cue('trapped it tight'), squeezed=cue('squeezed until'),
         cracked=cue('cracked'), sank=cue('Then it sank'), men=cue('Twenty-eight men') - 0.1, months=cue('for months'), boat=cue('Six of them') - 0.1,
         home=cue('And every man') - 0.1, lost=cue('The ship stayed') - 0.1, robot=cue('Then a robot'), three=cue('Three thousand'), down=cue('meters down'),
         name=cue('Its name'))
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
bed = lambda a, b, fi=0.3, fo=0.4: f'atrim=0:{b - a:.2f},afade=t=in:d={fi},afade=t=out:st={b - a - fo:.2f}:d={fo}'
CUES = [
 (0.0, f'{L}/underwater-deep.flac', f'{lo(900)},{bed(0, B["sail"] - 0.02, 0.05, 0.08)}', -30, 'deep: the wreck bed (cuts on the cut)'),
 (B['y2022'] + 0.05, f'{L}/glass-ting.flac', f'{lo(3500)},{pitch(0.8)},afade=t=out:st=0.6:d=0.6', -31, 'the name flares gold'),
 (B['sail'] - 0.55, f'{L}/whoosh-deep.flac', f'{lo(1500)},{pitch(0.85)}', -29, 'cut up to 1914 (peaks on the cut)'),
 (B['sail'], f'{L}/ocean-surface.flac', f'{lo(1800)},{bed(B["sail"], B["men"], 0.05, 0.1)}', -31, 'open sea bed'),
 (B['trapped'] - 0.3, f'{L}/ship-creak.flac', f'{lo(1800)},{pitch(0.9)}', -27, 'ice closes, hull creaks'),
 (B['squeezed'] + 0.1, f'{L}/ship-creak.flac', f'{lo(1400)},{pitch(0.7)}', -25, 'ridges squeeze the hull'),
 (B['cracked'] + 0.05, f'{L}/impact-deep.flac', f'{lo(1600)},{pitch(0.9)}', -24, 'main mast snaps'),
 (B['sank'] + 0.25, f'{L}/water-plunge.flac', f'{lo(1500)},{pitch(0.8)}', -27, 'the ship goes under'),
 (B['months'] - 0.2, f'{L}/whoosh-fast.flac', f'{lo(1800)},{pitch(0.8)}', -32, 'pull back over the ice'),
 (B['boat'], f'{L}/ocean-surface.flac', f'{lo(2400)},{bed(B["boat"], B["home"], 0.05, 0.1)}', -25, 'storm sea bed'),
 (B['home'] + 0.3, f'{L}/pop-soft.flac', f'{lo(2600)},{pitch(0.9)}', -30, 'first man lights gold'),
 (B['home'] + 1.55, f'{L}/glass-ting.flac', f'{lo(3800)},{pitch(1.1)},afade=t=out:st=0.5:d=0.6', -30, '28/28'),
 (B['lost'] - 0.55, f'{L}/whoosh-deep.flac', f'{lo(1300)},{pitch(0.75)}', -29, 'cut under the ice (peaks on the cut)'),
 (B['lost'], f'{L}/underwater-deep.flac', f'{lo(900)},{bed(B["lost"], T, 0.05, 1.5)}', -29, 'deep bed to the end'),
 (B['robot'] + 0.3, f'{L}/sonar-ping.flac', f'{lo(3000)}', -31, 'sub lights on, ping'),
 (B['three'] + 0.1, f'{L}/sonar-ping.flac', f'{lo(3000)},{pitch(1.06)}', -31, 'ping'),
 (B['down'] + 0.3, f'{L}/sonar-ping.flac', f'{lo(3000)},{pitch(1.12)}', -29, 'ping: wreck in the beam'),
 (B['name'] + 0.25, f'{L}/glass-ting.flac', f'{lo(3500)},{pitch(0.8)},afade=t=out:st=0.8:d=0.8', -29, 'ENDURANCE glows gold'),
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
