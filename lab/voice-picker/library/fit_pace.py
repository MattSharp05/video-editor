# Bring each generated line under the pacing ceiling (Explainer Playbook ch 2: 150-165 wpm, never above ~170 in a
# segment). Our cloned voices read 180-245 wpm inside a line (measured 2026-12-13 over 15 films), so after say.py:
#   python fit_pace.py --lines lines.json --dir ../../projects/<slug>/vo/ [--target 162 --ceiling 168 --floor 0.85]
# For each line: trim the silence (RMS, -42 dB, as assemble.py does), words / speech time = wpm; a line above the
# ceiling is slowed toward the target with ffmpeg atempo (keeps pitch), never below --floor of its speed (more
# sounds stretched). The original stays as <id>.raw.wav, so a re-run starts from it. A line still above the ceiling
# at the floor is listed: shorten it or regenerate it with another seed. Prints one row per line; exit 1 if any.
import argparse, json, os, re, shutil, subprocess, sys
import numpy as np, soundfile as sf

ap = argparse.ArgumentParser()
ap.add_argument('--lines', required=True); ap.add_argument('--dir', required=True)
ap.add_argument('--target', type=float, default=162); ap.add_argument('--ceiling', type=float, default=168)
ap.add_argument('--floor', type=float, default=0.85)
a = ap.parse_args()
lines = json.load(open(a.lines))
lines = lines.get('lines', lines) if isinstance(lines, dict) else lines
lines = [l if isinstance(l, dict) else {'id': f'line_{i:02d}', 'text': l} for i, l in enumerate(lines)]


def speech_s(path):
    x, sr = sf.read(path, dtype='float32')
    if x.ndim > 1: x = x.mean(axis=1)
    hop = sr // 100
    env = np.array([np.sqrt(np.mean(x[k:k + hop] ** 2)) for k in range(0, max(1, len(x) - hop), hop)])
    on = np.where(20 * np.log10(env + 1e-9) > -42)[0]
    return (on[-1] - on[0] + 1) * hop / sr if len(on) else len(x) / sr


left = []
for i, l in enumerate(lines):
    name = str(l['id']) if isinstance(l, dict) and 'id' in l and os.path.exists(os.path.join(a.dir, f"{l['id']}.wav")) \
        else f'line_{i:02d}'
    wav, raw = os.path.join(a.dir, f'{name}.wav'), os.path.join(a.dir, f'{name}.raw.wav')
    if not os.path.exists(wav):
        sys.exit(f'missing {wav}')
    if not os.path.exists(raw): shutil.copyfile(wav, raw)
    n = len(re.findall(r"[A-Za-z0-9%$']+", l['text']))
    wpm = n / speech_s(raw) * 60
    if wpm <= a.ceiling:
        shutil.copyfile(raw, wav); print(f'{name}  {wpm:5.0f} wpm  kept'); continue
    tempo = max(a.floor, a.target / wpm)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-filter:a', f'atempo={tempo:.4f}', wav], check=True)
    after = n / speech_s(wav) * 60
    print(f'{name}  {wpm:5.0f} wpm  -> {after:5.0f} wpm  (atempo {tempo:.3f})')
    if after > a.ceiling + 2: left.append(f'{name} ({after:.0f} wpm)')
if left:
    print('still fast at the floor, shorten or regenerate:', ', '.join(left)); sys.exit(1)
