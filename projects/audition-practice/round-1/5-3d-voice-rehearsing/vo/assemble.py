"""Joins the voice clips with a breath for each picture. Writes vo.wav and ../film/src/timeline.json (the film's only clock).
Run in the voice venv after say.py: python vo/assemble.py"""
import json, os, re, numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000
TXT = {l["id"]: l for l in json.load(open(f"{H}/lines.json"))}
try:
    if os.environ.get("NO_ASR"): raise RuntimeError("NO_ASR")
    from faster_whisper import WhisperModel
    asr = WhisperModel("small.en", device="cpu", compute_type="int8")
except Exception as e: asr = None; print("NO SPEECH CHECK (model not available): word times are estimated from word length")

def clip(path):
    x, sr = sf.read(path); x = x if x.ndim == 1 else x.mean(1)
    x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    w = SR // 100; e = np.sqrt(np.convolve(x**2, np.ones(w) / w, "same")); on = np.where(e > 10 ** (-42 / 20))[0]
    x = x[max(0, on[0] - int(.03 * SR)): on[-1] + int(.12 * SR)]; n = int(.01 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    v = x[np.abs(x) > .01]; return x * (10 ** (-19 / 20) / np.sqrt(np.mean(v**2)))

norm = lambda s: re.sub(r"[^a-z' ]", "", s.lower().replace("’", "'")).split()
def words(x, text):
    want = text.split(); c = np.cumsum([0] + [len(w) + 1 for w in want]); est = [round(float(v / c[-1] * len(x) / SR), 3) for v in c[:-1]]
    if not asr: print("    ", text, "%.2f s, %d wpm" % (len(x) / SR, len(want) / (len(x) / SR) * 60)); return est
    y = np.interp(np.arange(0, len(x), SR / 16000), np.arange(len(x)), x).astype("f4")
    seg, _ = asr.transcribe(np.pad(y, (3200, 6400)), word_timestamps=True); ws = [w for s in seg for w in s.words]
    heard = norm(" ".join(w.word for w in ws)); ok = heard == norm(text)
    print("OK " if ok else "DIFF", text, "| heard:", " ".join(heard), "| %.2f s, %d wpm" % (len(x) / SR, len(want) / (len(x) / SR) * 60))
    if ok and len(ws) == len(want): return [round(max(0, w.start - .2), 3) for w in ws]
    return est

GAP = dict(role=.12, nocall=.5, running=.45, sides=1.2, deadline=.8, that=.9, building=.6, ready=1.3, cta=.8)   # silence before each line: room for the picture
C = {k: clip(f"{H}/guide/{k}.wav") for k in TXT}; W = {k: words(C[k], TXT[k]["text"]) for k in C}
t, ev, out = 0, {}, []
for k in TXT:
    t += GAP[k]; d = len(C[k]) / SR; ev[k] = {"at": round(t, 3), "end": round(t + d, 3), "text": TXT[k]["text"], "words": [round(t + w, 3) for w in W[k]]}; out.append((t, C[k])); t += d
ev["warm"] = ev["deadline"]["words"][2]; ev["warm"] = float(ev["warm"]); ev["total"] = round(float(t) + 2.0, 3)
v = np.zeros(int(ev["total"] * SR) + 1)
for a, x in out: i = int(a * SR); v[i:i + len(x)] += x
sf.write(f"{H}/vo.wav", v, SR); json.dump(ev, open(f"{H}/../film/src/timeline.json", "w"), indent=1)
print({k: (x["at"], x["end"]) if isinstance(x, dict) else x for k, x in ev.items()})
