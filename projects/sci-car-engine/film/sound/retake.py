"""Retakes a line at its old length until every word is heard right in the finished mix (music and effects on), then
puts it into vo.wav in place.  retake.py LINE  (repo root)"""
import json, sys
import numpy as np, soundfile as sf
L = int(sys.argv[1]); FLAGS = sys.argv[2:]; sys.argv = ["x", "projects/sci-car-engine"]
exec(open("lab/blender-science-run/voice.py").read().split("out, rows, cur, parts = []")[0].replace("__file__", "'lab/blender-science-run/voice.py'"))
work = proj / "film/sound/work"
mono = lambda p: sf.read(p, always_2d=True)[0].mean(1).astype(np.float32)
v = mono(vo / "vo.wav"); st = mono(work / "stem_voice.wav"); r0 = sf.info(work / "stem_voice.wav").samplerate
bg = mono(work / "stem_music.wav") + mono(work / "stem_fx.wav")
bg = np.interp(np.arange(len(v)) * r0 / SR, np.arange(len(bg)), bg).astype(np.float32)
g = float(np.sqrt((st ** 2).mean()) / np.sqrt((v ** 2).mean()))
D = json.load(open(vo / "direction.json")); d = D["lines"][L - 1]; text = d["text"]
old, _ = sf.read(vo / f"line_{L:02d}.wav"); T = len(old) / SR; s0 = int(round(d["start"] * SR))
want = canon(text.split()); nxt = canon(D["lines"][L]["text"].split()[:4])
SAY = {1: [text, text.replace("wheels spin", "wheels, spin"), text.replace("car's wheels", "car's, wheels"), text.replace("wheels", "wheelz"), text.replace("wheels spin around!", "wheels spin around.")],
       10: [text, text.replace("pushing bike", "pushing, bike"), text.replace("bike pedals", "bike-pedals"), text.replace("feet pushing", "feet, pushing")]}[L]
best = None
for say in SAY:
    for sp in (.82, .85, .88, .91, .95, .99):
        x = tighten(take(say, sp), .34); k = len(x) / SR / T
        y = stretch(x, k); y = np.pad(y, (0, max(0, len(old) - len(y))))[:len(old)]
        m = v.copy(); m[s0:s0 + len(y)] = y; m = m * g + bg
        t = [canon([h[0] for h in hear(z)]) for z in (m[max(0, s0 - SR // 2): s0 + len(y) + SR // 3], m[max(0, s0 - 4 * SR): s0 + len(y) + 5 * SR])]
        ok = sum(want in q for q in t)
        if ok == 2 and "--full" in FLAGS:              # and in the whole film, at two beam sizes, twice as strict
            z = np.interp(np.arange(int(len(m) * 16000 / SR)) * SR / 16000, np.arange(len(m)), m).astype(np.float32)
            ok = 2 if all(want in canon(" ".join(q.text for q in A.transcribe(z * f, language="en", beam_size=b)[0]).split()) for b, f in ((1, 1), (5, 1), (1, 1.6), (5, .7))) else 1
        print(round(sp, 2), ok, round(k, 2), say[-34:])
        if ok == 2 and .85 < k < 1.12 and (best is None or abs(k - 1) < best[0]):
            best = (abs(k - 1), y, hear(y), say, sp)
if best:
    _, y, h, say, sp = best
    v[s0:s0 + len(y)] = y
    sf.write(vo / f"line_{L:02d}.wav", y, SR); sf.write(vo / "vo.wav", v, SR)
    W = json.load(open(vo / "words.json")); w = [q for q in W["words"] if q["line"] == str(L)]
    print("picked", say, sp, len(h), len(w))
    if len(h) == len(w):
        for q, (_, a, b) in zip(w, h):
            print(q["w"], q["s"], round(s0 / SR + float(a), 3)); q["s"], q["e"] = round(s0 / SR + float(a), 3), round(s0 / SR + float(b), 3)
        w[0]["s"] = d["start"]
        json.dump(W, open(vo / "words.json", "w"), indent=0)
    d.update(speed=sp, wordsOk=True, heard=" ".join(q[0] for q in h), note="retaken at the same length so it is heard right under the music; spoken as: " + say)
    json.dump(D, open(vo / "direction.json", "w"), indent=1)
