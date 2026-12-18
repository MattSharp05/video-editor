"""After cut.py: hold the last shot TAIL seconds past the voice so the film ends settled (python3 film/tail.py)."""
import json
TAIL = 1.5
p = "film/shots.json"
d = json.load(open(p))
k = round(TAIL * d["fps"])
d["shots"][-1]["frames"] += k
d["total"] += k
d["tail_frames"] = k
json.dump(d, open(p, "w"), indent=1)
print("total", d["total"], "frames =", d["total"] / d["fps"], "s")
