"""Tune the seven elements so the stack focuses a duck 300 mm away on the sensor (sharp spot, image half-height ~2.45 mm),
with no two surfaces touching anywhere out to the outer edge. Writes lens.json, which optics.py reads."""
import json, math, numpy as np, optics as O
from scipy.optimize import minimize
# per element: thickness, gap below, c1, c2, a1, a2, clear r, outer r, glass
start = [(.80, .30, .40, .05, 0, 0, 1.75, 2.05, 0), (.30, .25, -.10, .25, 0, 0, 1.75, 2.15, 1), (.45, .30, .10, -.05, 0, 0, 1.85, 2.35, 0),
         (.35, .35, -.10, -.15, 0, 0, 2.0, 2.6, 1), (.65, .25, -.10, -.35, 0, 0, 2.3, 2.95, 0), (.45, .45, .25, .30, -.006, -.006, 2.8, 3.45, 1),
         (.45, 1.05, .20, .38, -.010, -.012, 3.4, 3.95, 0)]
FREE = [2, 3]
BFL = [1.05]


def build(p):
    els, z = [], 0.0
    rows = [list(r) for r in start]
    k = 0
    for r in rows:
        for j in FREE: r[j] = p[k]; k += 1
    rows[-1][1] = p[-1]
    for t, g, c1, c2, a1, a2, cl, ro, ni in reversed(rows):   # stack from the sensor up
        z += g
        els.append((z + t, t, c1, c2, a1, a2, cl, ro, ni)); z += t
    return list(reversed(els))


def overlap(els):
    bad = 0
    for i, e in enumerate(els):
        zf, t, c1, c2, a1, a2, cl, ro, ni = e
        for r in np.linspace(0, ro, 12):
            top, bot = zf - O.sag(c1, a1, r), zf - t - O.sag(c2, a2, r)
            bad += max(0, .12 - (top - bot)) * 10
            if i + 1 < len(els):
                n = els[i + 1]; nt = n[0] - O.sag(n[2], n[4], min(r, n[7]))
                bad += max(0, .05 - (bot - nt)) * 10
    return bad


def cost(p, verbose=False):
    O.ELEMENTS = build(p); c = overlap(O.ELEMENTS) * 50
    ys114 = None
    for h, w in ((0, 1), (-57, 1), (-114, 1.4)):
        rs = O.bundle(h, 300, 7, pupil=1.3)
        ok = [r for r in rs if r[1]]
        c += (7 - len(ok)) * 3
        if len(ok) > 2:
            ys = np.array([r[0][-1][0] for r in ok]); c += w * ys.std() ** 2 * 60
            if h == -114: ys114 = ys.mean()
    c += ((ys114 or 0) - 2.45) ** 2 * 3
    return c


p0 = [v for r in start for j, v in enumerate(r) if j in FREE] + BFL
import time; T=time.time(); N=[0]
def cost2(p):
    N[0]+=1; c=cost(p)
    if N[0]%500==0: print(N[0], round(c,5), round(time.time()-T), flush=True)
    return c
b = minimize(cost2, p0, method='Powell', options=dict(maxfev=6000, xtol=1e-4, ftol=1e-7))
b = minimize(cost2, b.x, method='Nelder-Mead', options=dict(maxfev=4000, xatol=1e-5, fatol=1e-9))
O.ELEMENTS = build(b.x); print("cost", b.fun, "overlap", overlap(O.ELEMENTS))
for h in (0, -57, -114): print(h, [round(float(x), 4) for x in O.spot(h, 300, 0)])
for s in (-.25, -.12, 0): print('shift', s, [round(float(x), 3) for x in O.spot(0, 300, s)], [round(float(x), 3) for x in O.spot(-114, 300, s)])
json.dump([[round(float(x), 5) if isinstance(x, float) else x for x in e] for e in O.ELEMENTS], open("lens.json", "w"))
