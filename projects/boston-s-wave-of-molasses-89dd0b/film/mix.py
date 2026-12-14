#!/usr/bin/env python3
"""The film's mix from what the build wrote (sound/cues.json, qa-facts.json), with the stems qa.py measures.

  python3 mix.py [--vo ../vo/vo.wav] [--music-db 0] [--stems-only]

Writes sound/work/stem_voice.wav (the narration as it sits in the mix), sound/work/stem_music.wav (the music bed,
ducked under the voice, as it sits in the mix), sound/work/stem_sfx.wav (every other cue: wipe whooshes, keyed
one-shots, ambience beds) and sound/work/mix.wav (all three, loudness-normalised to -14 LUFS, -2 dBTP before the
render's limiter). `qa.py --stage render` reads the two stems for mix.musicGap (voice 10-12 dB over the music while
speaking; the Moon tides convention, projects/moon-tides-01/film/sound/mix.py). Mux mix.wav onto the silent picture
with mux.sh, or let render.sh normalise a full render.

cues.json rows {t, src, gain?, bed?, music?}: `src` is a file (absolute, relative to sound/, or a file name found under
the repo's library/sfx/), or `syn:pink|brown|white` (synthesized noise, labelled). A bed lasts the whole film; the bed
with `music: true` (spec `beds[].music`) is the music. Needs only ffmpeg.
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOUND, WORK = os.path.join(HERE, 'sound'), os.path.join(HERE, 'sound', 'work')


def find_src(src):
    if src.startswith('syn:'):
        return src
    for p in (src, os.path.join(SOUND, src), os.path.join(HERE, src)):
        if os.path.isabs(p) and os.path.exists(p) or os.path.exists(p):
            return os.path.abspath(p)
    d = HERE
    for _ in range(8):   # a file name from the shared library (library/sfx/<pack>/<name>)
        lib = os.path.join(d, 'library', 'sfx')
        if os.path.isdir(lib):
            for r, _, fs in os.walk(lib):
                if os.path.basename(src) in fs:
                    return os.path.join(r, os.path.basename(src))
        d = os.path.dirname(d)
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--vo', default=os.path.join(HERE, '..', 'vo', 'vo.wav'))
    ap.add_argument('--music-db', type=float, default=0.0, help='extra gain on the music bed (dB), set by measuring musicGap')
    ap.add_argument('--stems-only', action='store_true')
    a = ap.parse_args()
    facts = json.load(open(os.path.join(HERE, 'qa-facts.json')))
    cues = json.load(open(os.path.join(SOUND, 'cues.json')))
    T = facts['total_s']
    if not os.path.exists(a.vo):
        sys.exit(f'no voice at {a.vo} (--vo): the stems measure the real narration')
    os.makedirs(WORK, exist_ok=True)
    args = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', a.vo]
    fc = [f'[0]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={T},atrim=0:{T}[vo]', '[vo]asplit=3[voA][key][voM]']
    music, sfx, missing = None, [], []
    n = 1
    for i, c in enumerate(cues):
        src = find_src(c['src'])
        if not src:
            missing.append(c['src']); continue
        if src.startswith('syn:'):
            args += ['-f', 'lavfi', '-i', f'anoisesrc=color={src[4:]}:sample_rate=48000:duration={T if c.get("bed") else 2}:seed={i + 3}']
        else:
            args += ['-i', src]
        g = c.get('gain', 0.0) + (a.music_db if c.get('music') else 0.0)
        if c.get('bed'):
            chain = f'[{n}]aresample=48000,aformat=channel_layouts=stereo,{"aloop=loop=-1:size=2e9," if not src.startswith("syn:") else ""}atrim=0:{T},afade=t=in:d=1,afade=t=out:st={max(0, T - 2)}:d=2,volume={g}dB'
        else:
            d = int(max(0, c['t']) * 1000)
            chain = f'[{n}]aresample=48000,aformat=channel_layouts=stereo,volume={g}dB,adelay={d}|{d},apad=whole_dur={T},atrim=0:{T}'
        if c.get('music') and music is None:
            fc.append(chain + '[mraw]')
            # ducked by the voice, gently (moon tides: ~10 dB under while he speaks, rising in the pauses)
            fc.append('[mraw][key]sidechaincompress=threshold=0.06:ratio=3:attack=60:release=700:makeup=1[music]')
            music = '[music]'
        else:
            fc.append(chain + f'[c{n}]'); sfx.append(f'[c{n}]')
        n += 1
    if music is None:
        fc.append('[key]anullsink'); fc.append(f'anullsrc=r=48000:cl=stereo,atrim=0:{T}[music]'); music = '[music]'
    if sfx:
        fc.append(''.join(sfx) + f'amix=inputs={len(sfx)}:normalize=0:duration=longest,atrim=0:{T}[sfx]')
    else:
        fc.append(f'anullsrc=r=48000:cl=stereo,atrim=0:{T}[sfx]')
    fc += [f'{music}asplit=2[musA][musM]', '[sfx]asplit=2[sfxA][sfxM]',
           '[voM][musM][sfxM]amix=inputs=3:normalize=0:duration=first[pre]', '[pre]loudnorm=I=-14:TP=-2.0:LRA=11[out]']
    outs = ['-map', '[voA]', os.path.join(WORK, 'stem_voice.wav'), '-map', '[musA]', os.path.join(WORK, 'stem_music.wav'),
            '-map', '[sfxA]', os.path.join(WORK, 'stem_sfx.wav')]
    if not a.stems_only:
        outs += ['-map', '[out]', '-ar', '48000', os.path.join(WORK, 'mix.wav')]
    else:
        fc[-1] = '[pre]anullsink'
    subprocess.run(args + ['-filter_complex', ';'.join(fc)] + outs, check=True)
    print(f"wrote sound/work/stem_voice.wav, stem_music.wav ({'music bed' if any(c.get('music') for c in cues) else 'silent: no music bed'}), "
          f"stem_sfx.wav ({len(sfx)} cues){'' if a.stems_only else ', mix.wav'}")
    if missing:
        print(f"! {len(missing)} cue source(s) not found, left out: {', '.join(sorted(set(missing)))}")


if __name__ == '__main__':
    main()
