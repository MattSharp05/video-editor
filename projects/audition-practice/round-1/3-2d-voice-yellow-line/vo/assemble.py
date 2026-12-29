"""Joins the voice clips with timed gaps for the viewer's lines. Writes vo.wav and ../film/src/timeline.json (the film's only clock).
Run in the voice venv after say.py: python vo/assemble.py"""
import json, os, re, numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000
TXT = {l["id"]: l for n in ("guide", "riley", "cta") for l in json.load(open(f"{H}/lines_{n}.json"))}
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

C = {k: clip(f"{H}/{'guide' if k[0] == 'g' else 'riley'}/{k}.wav") for k in TXT}
C["r2b"] = clip(f"{H}/riley_b/r2.wav"); TXT["r2b"] = TXT["r2"]
W = {k: words(C[k], TXT[k]["text"]) for k in C}
t, ev, out = .12, {}, []
def say(name, k, gap):
    global t
    t += gap; d = len(C[k]) / SR; ev[name] = {"at": round(t, 3), "end": round(t + d, 3), "text": TXT[k]["text"], "words": [round(t + w, 3) for w in W[k]]}
    out.append((t, C[k])); t += d
def turn(name, gap, **parts):  # the viewer's line: named stretches in seconds
    global t
    t += gap; e = {"at": round(t, 3)}
    for p, d in parts.items(): e[p] = [round(t, 3), round(t + d, 3)]; t += d
    e["end"] = round(t, 3); ev[name] = e
say("ready", "g1", 0); say("r1", "r1", 1.0)
turn("you1", .1, a=1.35, pause=.6)
say("cut", "r2", 0); say("unfinished", "g2", .4); say("again", "g3", .45); say("r1b", "r1", .6)
turn("you2", .1, a=1.35, pause=1.7, b=2.0)
say("lands", "r2b", .2)
turn("you3", .15, a=1.4, beat=.6, b=2.7)
say("building", "g4", .35); say("name", "g5", .5); say("cta", "g6", .55)
ev["total"] = round(t + 1.6, 3)
v = np.zeros(int(ev["total"] * SR) + 1)
for a, x in out: i = int(a * SR); v[i:i + len(x)] += x
sf.write(f"{H}/vo.wav", v, SR); json.dump(ev, open(f"{H}/../film/src/timeline.json", "w"), indent=1)
print({k: (x["at"], x["end"]) if isinstance(x, dict) else x for k, x in ev.items()})
