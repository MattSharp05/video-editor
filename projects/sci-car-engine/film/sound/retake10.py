"""Retakes line 10 at its old length until "bike" is heard right, and drops it into vo.wav in place (repo root)."""
import json, sys, subprocess
import numpy as np, soundfile as sf
sys.argv = ["x", "projects/sci-car-engine"]
src = open("lab/blender-science-run/voice.py").read()
head = src.split("out, rows, cur, parts = []")[0].replace("__file__", "'lab/blender-science-run/voice.py'")
exec(head)
old, _ = sf.read(vo / "line_10.wav"); D = len(old) / SR
v, _ = sf.read(vo / "vo.wav"); v = v.astype(np.float32)
W = json.load(open(vo / "words.json")); w10 = [w for w in W["words"] if w["line"] == "10"]
s0 = int(round(json.load(open(vo / "direction.json"))["lines"][9]["start"] * SR))
print("old", D, "heard", " ".join(h[0] for h in hear(old.astype(np.float32))))
best = None
for say in ("Each push turns the crank, like feet pushing bike pedals.", "Each push turns the crank, like feet pushing bike-pedals.", "Each push turns the crank, like feet, pushing bike pedals.",
            "Each push turns the crank, like feet pushing, bike pedals.", "Each push turns the crank, like feet pushing a bike's pedals.", "Each push turns the crank, like feet pushing *bike* pedals!", "Each push turns the crank, like feet pushing bike pedals!"):
    for sp in (.86, .92, .98, 1.04):
        x = tighten(take(say, sp), .30)
        y = stretch(x, len(x) / SR / D)
        y = np.pad(y, (0, max(0, len(old) - len(y))))[:len(old)]
        mixd = v.copy(); mixd[s0:s0 + len(y)] = y
        a_, b_ = s0 - SR * 3, s0 + len(y) + SR * 3
        t1, t2 = " ".join(h[0] for h in hear(y)), " ".join(h[0] for h in hear(mixd[a_:b_]))
        ok = ("bike pedals" in t1.lower()) + ("bike pedals" in t2.lower())
        print(round(sp, 2), ok, round(len(x) / SR / D, 2), say[27:], "|", t1[-32:])
        if ok == 2 and "'" not in say and (best is None or abs(len(x) / SR / D - 1) < best[0]):
            best = (abs(len(x) / SR / D - 1), y, mixd, hear(y), say, sp)
if best:
    _, y, mixd, h, say, sp = best
    print("picked", say, sp, h)
    sf.write(vo / "line_10.wav", y, SR); sf.write(vo / "vo.wav", mixd, SR)
    base = s0 / SR
    if len(h) == len(w10):
        for w, (_, a1, b1) in zip(w10, h):
            print(w["w"], w["s"], "->", round(base + a1, 3)); w["s"], w["e"] = round(base + a1, 3), round(base + b1, 3)
        w10[0]["s"] = round(base, 3)
        json.dump(W, open(vo / "words.json", "w"), indent=0)
