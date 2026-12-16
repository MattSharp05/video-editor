"""film/shots.json from vo/words.json and film/cuts.json ([["s01", line, word-number-in-line], ...]): python3 cut.py projects/<slug>"""
import json, sys
p = sys.argv[1]
d = json.load(open(f"{p}/vo/words.json")); W = d["words"]; cuts = json.load(open(f"{p}/film/cuts.json"))
FPS = 30; total = round(d["duration"] * FPS)
by = {}
for w in W: by.setdefault(w["line"], []).append(w)
st = [0 if i == 0 else round((by[str(l)][n - 1]["s"] - .05) * FPS) for i, (_, l, n) in enumerate(cuts)]
rows = []
for i, (sid, l, n) in enumerate(cuts):
    a, b = st[i], (st[i + 1] if i + 1 < len(cuts) else total)
    ws = [{"w": w["w"], "t": round(w["s"] - a / FPS, 3)} for w in W if a / FPS - .01 <= w["s"] < b / FPS - .01]
    rows.append({"id": sid, "start": a, "frames": b - a, "words": ws})
    print(sid, f"{a/FPS:6.2f} {(b-a)/FPS:5.2f}s", " ".join(w["w"] for w in ws))
json.dump({"fps": FPS, "total": total, "shots": rows}, open(f"{p}/film/shots.json", "w"), indent=1)
