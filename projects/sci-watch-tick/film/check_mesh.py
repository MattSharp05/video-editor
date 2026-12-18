"""Measures how deep meshing gear teeth cut into each other, and the gap where they should touch. Blender -b -P check_mesh.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from world import *
import world as W

def inside_depth(poly, pts):
    """signed distance-ish: depth of points inside polygon (0 outside)"""
    a = poly; b = np.roll(poly, -1, 0)
    out = np.zeros(len(pts)); dmin = np.full(len(pts), 1e9); ins = np.zeros(len(pts), bool)
    for p, q in zip(a, b):
        c = ((p[1] > pts[:, 1]) != (q[1] > pts[:, 1]))
        with np.errstate(divide="ignore", invalid="ignore"):
            x = (q[0] - p[0]) * (pts[:, 1] - p[1]) / (q[1] - p[1]) + p[0]
        ins ^= c & (pts[:, 0] < x)
        e = q - p; t = np.clip(((pts - p) @ e) / (e @ e), 0, 1)
        dmin = np.minimum(dmin, np.hypot(*(pts - (p + t[:, None] * e)).T))
    return np.where(ins, dmin, 0), np.where(ins, 0, dmin)

def dense(lp, step=.02):
    P_ = np.array(lp); out = []
    for a, b in zip(P_, np.roll(P_, -1, 0)):
        k = max(1, int(np.hypot(*(b - a)) / step)); out += [a + (b - a) * i / k for i in range(k)]
    return np.array(out)

def R_(p, a, c): 
    return np.stack([p[:, 0] * cos(a) - p[:, 1] * sin(a) + c[0], p[:, 0] * sin(a) + p[:, 1] * cos(a) + c[1]], 1)

pairs = [("barrel-centre", 80, 6.0, A_BAR, BAR, 10, .75, A_CP, O, "barrel", "centre", 1), ("centre-third", 80, 5.2, A_CWH, O, 10, .65, A_TP, T, "centre", "third", 1),
         ("third-fourth", 75, 4.3125, A_TW, T, 10, .575, A_FP, F, "third", "fourth", 1), ("fourth-last", 80, 4.0, A_FW, F, 8, .40, A_EP, E, "fourth", "esc", 1),
         ("ratchet-crown", 42, 4.2, 0, BAR, 28, 2.8, mesh_phase(42, 0, 28, dirn(BAR, CW)), CW, None, None, 1)]
for nm, n1, r1, a1, c1, n2, r2, a2, c2, k1, k2, leaf in pairs:
    g1, g2 = dense(gear_loop(n1, r1)), dense(gear_loop(n2, r2, bool(leaf)))
    worst, gap = 0, 0
    for s in np.linspace(0, 1, 13):
        if k1:
            th = s * (360 / n2) / abs(RATIO[k2])
            b1, b2 = -rad(th * RATIO[k1]), -rad(th * RATIO[k2])
        else:
            b1 = s * 2 * pi / n1; b2 = -b1 * n1 / n2
        p1, p2 = R_(g1, a1 + b1, c1), R_(g2, a2 + b2, c2)
        near = p1[np.hypot(*(p1 - np.array(c2)).T) < r2 * 1.5 + .3]
        near2 = p2[np.hypot(*(p2 - np.array(c1)).T) < r1 * 1.12]
        d1, o1 = inside_depth(p2, near); d2, _ = inside_depth(p1, near2)
        worst = max(worst, d1.max(), d2.max()); gap = max(gap, 0 if max(d1.max(), d2.max()) > 0 else o1.min())
    print(f"[mesh] {nm}: centres {np.hypot(*(np.array(c1)-np.array(c2))):.3f} vs {r1+r2:.3f}; deepest cut {worst:.4f} mm, widest gap {gap:.4f} mm, tooth pitch {2*pi*r1/n1:.3f}")
