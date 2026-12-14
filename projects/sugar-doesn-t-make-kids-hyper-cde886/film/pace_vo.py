#!/usr/bin/env python3
"""Pace the assembled voice for the render (qa.py pace.segmentWpm failed lines 2, 4, 9 and 11 at
182/184/220/204 wpm once the ASR boundaries below were measured) and fix
ASR boundaries measured on the audio (silencedetect -40 dB), without re-aligning:

  python3 pace_vo.py     # vo/vo.raw.wav, src/words.raw.json, vo/line_starts.raw.json -> vo/vo.wav, public/vo.wav,
                         # src/words.json, vo/line_starts.json (the raw files are the assembled voice as delivered)

Edits on the raw timeline (seconds), applied left to right; word times go through the same map:
  - 0.20 s of silence in the sentence pause before "Nobody" (line 2; pause 7.90-8.03);
  - line 4 "So why do parents see hyper kids?" (13.08-15.61, between measured pauses) slowed to 0.95x (rubberband);
  - line 9 "And they stayed closer than the other mums." (33.16-35.34, 220 wpm) slowed to 0.90x with a 0.35 s beat
    after "closer" (34.065, where its energy drops);
  - line 11 "So the sugar rush ..." (40.22-43.65) slowed to 0.93x and a 0.50 s beat at the comma after "party" (42.265,
    the quietest 10 ms there).
Boundary fixes (ASR folded the pauses into the neighbouring words): once.e 7.90 / Nobody.s 8.03; hyper.e 32.75 /
and.s 33.16 (the wipe into "closer" sat inside "hyper": sound.keyWords); Still.s 35.87, kids.e 39.65, So.s 40.22 (line 10
measured 190 wpm once "So" left it: it had counted ASR's 0.9 s "So" and missed "Still"); party,.e 42.265 / and.s 42.28.
"""
import json, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
VO = os.path.join(HERE, '..', 'vo')
RAW_WAV, RAW_WORDS = os.path.join(VO, 'vo.raw.wav'), os.path.join(HERE, 'src', 'words.raw.json')

# (kind, t0, t1, value): 'pause' inserts value s at t0; 'tempo' plays t0..t1 at value x speed
EDITS = [('pause', 7.965, 7.965, 0.20), ('tempo', 13.08, 15.61, 0.95), ('tempo', 33.16, 34.065, 0.90),
         ('pause', 34.065, 34.065, 0.35), ('tempo', 34.065, 35.34, 0.90), ('tempo', 40.22, 42.265, 0.93),
         ('pause', 42.265, 42.265, 0.50), ('tempo', 42.265, 43.65, 0.93)]
# (index in words.raw.json, field, raw time, expected word)
FIXES = [(19, 'e', 7.90, 'once.'), (20, 's', 8.03, 'Nobody'), (78, 'e', 32.75, 'hyper'), (79, 's', 33.16, 'And'),
         (82, 'e', 34.065, 'closer'), (83, 's', 34.065, 'than'),
         (86, 'e', 35.34, 'mums'), (87, 's', 35.87, 'Still'), (97, 'e', 39.65, 'kids'), (98, 's', 40.22, 'So'), (105, 'e', 42.265, 'party,'), (106, 's', 42.28, 'and')]


def tmap(t):
    """raw time -> paced time"""
    out, last = 0.0, 0.0
    for kind, a, b, v in EDITS:
        if t <= a:
            return out + (t - last)
        out += a - last
        if kind == 'pause':
            out += v
            last = a
        else:
            if t <= b:
                return out + (t - a) / v
            out += (b - a) / v
            last = b
    return out + (t - last)


def main():
    if not os.path.exists(RAW_WAV):
        os.rename(os.path.join(VO, 'vo.wav'), RAW_WAV)
    if not os.path.exists(RAW_WORDS):
        os.rename(os.path.join(HERE, 'src', 'words.json'), RAW_WORDS)
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', RAW_WAV]))
    sr = int(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=sample_rate', '-of', 'csv=p=0', RAW_WAV]))
    items, last = [], 0.0   # (kind, a, b, v) in output order: 'plain' | 'tempo' | 'pause'
    for kind, a, b, v in EDITS:
        if a - last > 1e-4:
            items.append(('plain', last, a, 1.0))
        items.append((kind, a, b, v))
        last = a if kind == 'pause' else b
    if dur - last > 1e-4:
        items.append(('plain', last, dur, 1.0))
    fc, segs, F = [], [], 0.008   # 8 ms fades where speech meets an inserted pause (a cut at -30 dB must not click)
    for n, (kind, a, b, v) in enumerate(items):
        if kind == 'pause':
            fc.append(f'anullsrc=r={sr}:cl=mono,atrim=0:{v}[s{n}]')
        else:
            ch = f'[0]atrim={a}:{b},asetpts=N/SR/TB' + (f',rubberband=tempo={v}' if kind == 'tempo' else '')
            if n > 0 and items[n - 1][0] == 'pause':
                ch += f',afade=t=in:d={F}'
            if n + 1 < len(items) and items[n + 1][0] == 'pause':
                ch += f',afade=t=out:st={(b - a) / v - F:.4f}:d={F}'
            fc.append(ch + f'[s{n}]')
        segs.append(f'[s{n}]')
    fc.append(''.join(segs) + f'concat=n={len(segs)}:v=0:a=1[out]')
    out = os.path.join(VO, 'vo.wav')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', RAW_WAV, '-filter_complex', ';'.join(fc), '-map', '[out]',
                    '-ar', str(sr), '-ac', '1', '-c:a', 'pcm_s16le', out], check=True)
    subprocess.run(['cp', out, os.path.join(HERE, 'public', 'vo.wav')], check=True)
    W = json.load(open(RAW_WORDS))
    for i, f, t, w in FIXES:
        assert W[i]['w'].lower().strip('.,?') == w.lower().strip('.,?'), (i, W[i]['w'], w)
        W[i][f] = t
    for w in W:
        w['s'], w['e'] = round(tmap(w['s']), 3), round(tmap(w['e']), 3)
    json.dump(W, open(os.path.join(HERE, 'src', 'words.json'), 'w'), indent=0)
    ls, ls_raw = os.path.join(VO, 'line_starts.json'), os.path.join(VO, 'line_starts.raw.json')
    if not os.path.exists(ls_raw):
        os.rename(ls, ls_raw)
    starts = json.load(open(ls_raw))
    starts[10] = 40.20   # line 11 starts with "So" (measured 40.22), not in the pause before it
    json.dump([round(tmap(t), 3) for t in starts], open(ls, 'w'))
    nd = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out]))
    print(f'vo.wav {dur:.3f}s -> {nd:.3f}s (map end {tmap(dur):.3f}); {len(W)} words re-timed; last word ends {W[-1]["e"]}')


if __name__ == '__main__':
    main()
