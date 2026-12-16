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
ap.add_argument('--tones', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tones.json'),
                help="tones.json: a line with a pace.json role is paced to its tone's target_wpm (ceiling +6) instead")
ap.add_argument('--no-tones', action='store_true', help='one target and ceiling for every line, as before tones')
a = ap.parse_args()
TONES = [] if a.no_tones or not os.path.exists(a.tones) else json.load(open(a.tones))['tones']
def tone_of(role):
    if not role or not TONES: return None
    return next((t for t in TONES if role in t['roles']), next((t for t in TONES if t['id'] == 'explain'), None))
pauses = {}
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
    tone = tone_of(l.get('role'))
    target, ceiling = (tone['target_wpm'], tone['target_wpm'] + 6) if tone else (a.target, a.ceiling)
    if tone: pauses[name] = {'tone': tone['id'], 'pause_before_s': tone['pause_before_s'], 'pause_after_s': tone['pause_after_s']}
    if wpm <= ceiling:
        shutil.copyfile(raw, wav); print(f'{name}  {wpm:5.0f} wpm  kept' + (f"  ({tone['id']})" if tone else '')); continue
    tempo = max(a.floor, target / wpm)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-filter:a', f'atempo={tempo:.4f}', wav], check=True)
    after = n / speech_s(wav) * 60
    print(f'{name}  {wpm:5.0f} wpm  -> {after:5.0f} wpm  (atempo {tempo:.3f})')
    if after > ceiling + 2: left.append(f'{name} ({after:.0f} wpm)')
if pauses:
    # assemble.py reads this for the gap after each line (its pause_after plus the next line's pause_before).
    json.dump(pauses, open(os.path.join(a.dir, 'tone_pauses.json'), 'w'), indent=1)
    print('tone pauses written to', os.path.join(a.dir, 'tone_pauses.json'))
if left:
    print('still fast at the floor, shorten or regenerate:', ', '.join(left)); sys.exit(1)
