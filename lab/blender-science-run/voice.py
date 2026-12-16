"""Directed Kokoro takes: one per line, paced to its tone, joined with the tone's pauses, checked by tiny.en.

.venv/py311/bin/python lab/blender-science-run/voice.py projects/<slug> [--voice am_michael]
Reads pace.json (tone, role, text, stress, direction per line; optional per-line "say", "speed", "pauseAfterS").
Writes vo/line_NN.wav, vo/vo.wav, vo/direction.json, vo/words.json (script words with real times).
"""
import argparse, difflib, json, os, re
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT / ".venv/models"
SR = 24000
a = argparse.ArgumentParser(); a.add_argument("project"); a.add_argument("--voice", default="am_michael")
a = a.parse_args()
proj = Path(a.project); vo = proj / "vo"; vo.mkdir(exist_ok=True)
tones = {t["id"]: t for t in json.load(open(ROOT / "lab/voice-picker/library/tones.json"))["tones"]}
pace = json.load(open(proj / "pace.json")); lines = pace["lines"]
PS = pace.get("pauseScale", .8)         # the tones' pauses, scaled so 155 words fit 62 s
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
K = Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))
A = WhisperModel("tiny.en", device="cpu", compute_type="int8", download_root=str(MODELS), local_files_only=True)
norm = lambda w: re.sub("[^a-z0-9]", "", w.lower())


def trim(x):
    n = SR // 200
    fr = np.pad(x, (0, -len(x) % n)).reshape(-1, n)
    act = np.flatnonzero(np.sqrt((fr ** 2).mean(1)) >= .004)
    x = x[max(0, act[0] * n - SR // 50): min(len(x), (act[-1] + 1) * n + SR // 25)].copy()
    k = SR // 250
    x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    return x


def take(text, speed):
    x, sr = K.create(text, voice=a.voice, speed=speed, lang="en-us")
    assert sr == SR
    return trim(np.asarray(x, np.float32))


def tighten(x, cap=.36):
    """Cap silent runs inside a line (the kit's rule: none over 0.45 s)."""
    n = SR // 200
    fr = np.pad(x, (0, -len(x) % n)).reshape(-1, n)
    act = np.flatnonzero(np.sqrt((fr ** 2).mean(1)) >= .004)
    parts, cur, c = [], 0, int(cap * SR)
    for a0, a1 in zip(act, act[1:]):
        if (a1 - a0 - 1) * n > c:
            l, r = (a0 + 1) * n + c // 2, a1 * n - c // 2
            seg = x[cur:l].copy(); k = SR // 250
            seg[-k:] *= np.linspace(1, 0, k); parts.append(seg); cur = r
    return np.concatenate(parts + [x[cur:]])


def stretch(x, k):
    import subprocess
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "pipe:0", "-af",
                        f"atempo={k:.4f}", "-f", "f32le", "pipe:1"], input=np.pad(x, (0, SR // 8)).astype("<f4").tobytes(),
                       stdout=subprocess.PIPE, check=True)
    return trim(np.frombuffer(r.stdout, "<f4"))


def hear(x):
    y = np.interp(np.arange(int(len(x) * 16000 / SR)) * SR / 16000, np.arange(len(x)), x).astype(np.float32)
    y = np.pad(y, (3200, 8000))
    seg, _ = A.transcribe(y, language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    return [(w.word.strip(), max(0, w.start - .2), max(0, w.end - .2)) for s in seg for w in s.words or []]


NUM = {"356": "three hundred fiftysix", **pace.get("heardNumbers", {})}   # digits the ASR writes -> the words said
def canon(ws):
    return re.sub(r"[^a-z0-9]", "", " ".join(NUM.get(norm(w), w) for w in ws).lower())


out, rows, cur, parts = [], [], 0.0, []
for i, l in enumerate(lines):
    t = tones[l["tone"]]
    say = l.get("say", l["text"]); n = len(l["text"].split())
    target = l.get("wpm", t["target_wpm"])
    sp = l.get("speed")
    if sp is None:                      # two passes: duration is close to 1/speed
        sp = .96
        for _ in range(3):
            x = take(say, sp); wpm = n * 60 / (len(x) / SR)
            sp = float(np.clip(sp * target / wpm, .82, 1.2))
    x = tighten(take(say, sp), l.get("gapCapS", .30))
    wpm = n * 60 / (len(x) / SR)
    if wpm > target * 1.06:             # Kokoro's slow end is a floor; finish with a pitch-keeping stretch
        x = stretch(x, max(.88, target * 1.03 / wpm))
    h = hear(x); dur = len(x) / SR
    ok = canon([w for w, *_ in h]) == canon(l["text"].split())
    before = l.get("pauseBeforeS", round(PS * t["pause_before_s"], 2)); after = l.get("pauseAfterS", round(PS * t["pause_after_s"], 2))
    gap = 0 if i == 0 else max(.15, out[-1]["pauseAfterS"] + before)
    parts.append(np.zeros(int(gap * SR), np.float32)); cur += int(gap * SR) / SR
    # word times: anchor script words on heard words, spread the rest by length
    ws = l["text"].split(); m = difflib.SequenceMatcher(None, [norm(w) for w in ws], [norm(w) for w, *_ in h], autojunk=False)
    st, en = {0: 0.0}, {}
    for b in m.get_matching_blocks():
        for j in range(b.size):
            st[b.a + j] = h[b.b + j][1] if b.a + j else 0.0; en[b.a + j] = h[b.b + j][2]
    keys = sorted(st); xs = np.cumsum([0] + [len(w) + 1 for w in ws])
    starts = np.interp(xs, [xs[k] for k in keys] + [xs[-1]], [st[k] for k in keys] + [dur])
    for j, w in enumerate(ws):
        e = min(en.get(j, starts[j + 1]), starts[j + 1]) if j < len(ws) - 1 else dur - .04
        rows.append({"w": w, "s": round(cur + float(starts[j]), 3), "e": round(cur + float(max(e, starts[j] + .05)), 3),
                     "line": l["id"], "est": j not in en})
    out.append({"id": l["id"], "tone": l["tone"], "role": l["role"], "text": l["text"], "stress": l["stress"],
                "direction": l["direction"], "speed": round(sp, 3), "pauseBeforeS": before, "pauseAfterS": after,
                "wpm": round(n * 60 / dur), "seconds": round(dur, 2), "start": round(cur, 3),
                "heard": " ".join(w for w, *_ in h), "wordsOk": ok})
    sf.write(vo / f"line_{int(l['id']):02d}.wav", x, SR)
    parts.append(x); cur += dur
    print(l["id"], l["tone"], f"speed {sp:.2f} {out[-1]['wpm']} wpm {dur:.2f}s", "OK" if ok else "HEARD: " + out[-1]["heard"])
tail = .6
parts.append(np.zeros(int(tail * SR), np.float32))
v = np.concatenate(parts); sf.write(vo / "vo.wav", v, SR)
json.dump({"voice": a.voice, "engine": "kokoro-onnx v1.0", "lines": out}, open(vo / "direction.json", "w"), indent=1)
json.dump({"duration": round(len(v) / SR, 3), "words": rows}, open(vo / "words.json", "w"), indent=0)
nw = len(rows); print(f"{nw} words, {len(v)/SR:.2f}s, {nw*60/(len(v)/SR-tail):.0f} wpm overall, estimated: {[r['w'] for r in rows if r['est']]}")
