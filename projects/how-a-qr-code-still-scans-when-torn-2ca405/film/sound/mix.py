# How a QR code still scans when torn: voice (AI, r3-m02, Broadcast library) up front, "Inspired" (Kevin MacLeod,
# CC BY 4.0) ducked under speech, and soft sounds with a visible cause, timed from the same words as the picture
# (src/words.json; mirrors src/timeline.ts). CC0 library (library/sfx/cstack-cc0) only.
# usage: python3 mix.py [music_dB] [stem]
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
W = json.load(open(f'{HERE}/../src/words.json'))
norm = lambda s: re.sub(r"[^a-z0-9%']", '', s.lower())
def cue(w, nth=0): return [x['s'] for x in W if norm(x['w']) == norm(w)][nth]
VO_END = W[-1]['e']; T = VO_END + 1.6   # = T.total in timeline.ts
L_ = '/home/user/video-editor/library/sfx/cstack-cc0'
VO = f'{HERE}/../../vo/vo.wav'
MUSIC = f'{HERE}/work/inspired.mp3'   # incompetech.com source_url from the brief (git-ignored)
MUSIC_DB = float(sys.argv[1]) if len(sys.argv) > 1 else -2
STEM = len(sys.argv) > 2
# mirrors src/timeline.ts
tearA = cue('tear') + 0.05; still = cue('still') + 0.1; trick = cue('trick.'); squares = cue('squares'); message = cue('message.')
backup = cue('backup.'); missing = cue('missing,') - 0.1; rebuild = cue('rebuild'); level = cue('strongest'); thirty = cue('30%')
torn = cue('torn,'); smudged = cue('smudged,'); logo = cue('logo.'); touch = cue("don't"); three = cue('three')
where = cue('where'); up = cue('up.'); keep = cue('keep'); rest = cue('rest'); take = cue('take'); beating = cue('hit.')
lo = lambda f: f'lowpass=f={f}'
pitch = lambda k: f'asetrate=48000*{k},aresample=48000'
CUES = [
 (tearA - 0.05, f'{L_}/blade-slice.flac', f'{lo(5000)},{pitch(0.7)}', -26, 'the code rips'),
 (tearA + 0.25, f'{L_}/whoosh-fast.flac', lo(2500), -32, 'torn piece flies off'),
 (still, f'{L_}/dslr-shutter.flac', lo(5000), -30, 'bracket locks'),
 (still + 0.08, f'{L_}/glass-ting.flac', f'{lo(4000)},afade=t=out:st=0.6:d=0.6', -30, 'STILL SCANS'),
 (trick - 0.15, f'{L_}/whoosh-fast.flac', f'{lo(2200)},{pitch(0.85)}', -32, 'piece flies back'),
 (squares, f'{L_}/tile-clicks.flac', f'{lo(3500)},atrim=0:0.9,afade=t=out:st=0.6:d=0.3', -33, 'x-ray: squares lift'),
 (message, f'{L_}/pop-soft.flac', lo(2800), -29, 'message bytes turn amber'),
 (backup, f'{L_}/electric-spark-crackle.flac', f'{lo(3000)},atrim=0:1.4,afade=t=out:st=1.0:d=0.4', -38, 'backup chunks shimmer'),
 (missing, f'{L_}/blade-slice.flac', f'{lo(4500)},{pitch(0.75)}', -28, 'the tear again'),
 (rebuild, f'{L_}/tile-clicks.flac', f'{lo(3500)},{pitch(1.2)},atrim=0:1.4,afade=t=out:st=1.0:d=0.4', -31, 'missing bytes refill'),
 (rebuild + 1.2, f'{L_}/dslr-shutter.flac', lo(5000), -31, 'lock'),
 (level, f'{L_}/relay-click.flac', lo(4000), -30, 'gauge L'),
 (level + 0.4, f'{L_}/relay-click.flac', f'{lo(4000)},{pitch(1.1)}', -30, 'gauge M'),
 (level + 0.8, f'{L_}/relay-click.flac', f'{lo(4000)},{pitch(1.2)}', -30, 'gauge Q'),
 (level + 1.2, f'{L_}/glass-ting.flac', f'{lo(4000)},afade=t=out:st=0.6:d=0.6', -31, 'gauge H'),
 (torn - 0.15, f'{L_}/blade-slice.flac', f'{lo(4500)},{pitch(0.8)}', -31, 'torn'),
 (smudged - 0.05, f'{L_}/water-plunge.flac', f'{lo(1500)},atrim=0:0.5,afade=t=out:st=0.3:d=0.2', -33, 'smudge'),
 (logo, f'{L_}/rubber-stamp.flac', lo(2500), -30, 'logo sticker lands'),
 (logo + 0.35, f'{L_}/dslr-shutter.flac', lo(5000), -31, 'lock'),
 (cue('catch.') + 0.15, f'{L_}/blade-slice.flac', f'{lo(4500)},{pitch(0.65)}', -27, 'corner torn'),
 (cue('catch.') + 0.6, f'{L_}/electric-zap.flac', f'{lo(2500)},afade=t=out:st=0.3:d=0.3', -33, 'NO CODE FOUND'),
 (three - 0.3, f'{L_}/whoosh-fast.flac', f'{lo(2200)},{pitch(0.85)}', -32, 'corner snaps back'),
 (three, f'{L_}/vault-clank.flac', f'{lo(1800)},afade=t=out:st=0.5:d=0.4', -32, 'three squares rise'),
 (where, f'{L_}/sonar-ping.flac', f'{lo(4000)},atrim=0:1.0,afade=t=out:st=0.6:d=0.4', -33, 'pings on the finders'),
 (where - 0.1, f'{L_}/whoosh-deep.flac', lo(1500), -36, 'code spins 30'),
 (up - 0.6, f'{L_}/whoosh-deep.flac', f'{lo(1500)},{pitch(1.1)}', -34, 'flips upside down'),
 (up + 0.5, f'{L_}/dslr-shutter.flac', lo(5000), -31, 'lock'),
 (keep - 0.2, f'{L_}/whoosh-fast.flac', lo(2000), -33, 'back upright'),
 (rest, f'{L_}/blade-slice.flac', f'{lo(4500)},{pitch(0.9)}', -31, 'bite'),
 (take, f'{L_}/water-plunge.flac', f'{lo(1500)},atrim=0:0.4,afade=t=out:st=0.25:d=0.15', -34, 'smudge'),
 (beating - 0.1, f'{L_}/rubber-stamp.flac', lo(2500), -30, 'sticker'),
 (beating + 0.35, f'{L_}/glass-ting.flac', f'{lo(4000)},afade=t=out:st=1.0:d=1.2', -28, 'final lock: STILL SCANS'),
]
args = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VO, '-i', MUSIC]
fc = [f'[0]aresample=48000,aformat=channel_layouts=stereo,volume=10dB,apad=whole_dur={T}[vo]', '[vo]asplit=2[voA][key]',
      f'[1]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{T},afade=t=in:d=1.0,afade=t=out:st={T - 1.8}:d=1.8,volume={MUSIC_DB}dB[m]',
      '[m][key]sidechaincompress=threshold=0.06:ratio=3:attack=60:release=700:makeup=1[mduck]']
mix = ['[voA]', '[mduck]']
for c in CUES: args += ['-i', c[1]]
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
