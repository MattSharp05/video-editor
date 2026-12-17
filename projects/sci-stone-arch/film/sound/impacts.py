"""Hard landings in the bakes -> film/sound/impacts.json (seconds after the pull, speed). Needs film/out/sim/*.npz."""
import json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
out = {}
for case in ("side", "thin", "slide"):
    d = np.load(f"{H}/../out/sim/{case}.npz"); P, own = d["poses"], d["stone"]; pull = 0 if case == "slide" else int(d["pull"])
    v = np.diff(P[:, :, 2, 3], axis=0) * 60; seen, L = {}, []
    for f in range(max(1, pull), pull + 200):
        for k in np.where((v[f - 1] < -2.5) & (v[f] > v[f - 1] * .4))[0]:
            s = int(own[k])
            if s == int(d["pulled"]) or s >= 100 or f - seen.get(s, -99) < 12: continue
            seen[s] = f; L.append([round((f - pull) / 60, 3), round(float(-v[f - 1, k]), 2), round(float(P[f, k, 0, 3]), 2)])
    out[case] = L
json.dump(out, open(f"{H}/impacts.json", "w")); print({k: [x[0] for x in v] for k, v in out.items()})
