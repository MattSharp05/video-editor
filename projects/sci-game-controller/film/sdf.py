"""Solid shapes as distance functions, meshed once with OpenVDB and cached in out/cache. Units: cm. x right, y away from the player, z up.

Smooth blends and rounded cut edges come free this way, so shells, caps and weights get real bevels without modelling."""
import hashlib
import os

import bpy
import numpy as np
import openvdb

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "out/cache")
_SRC = hashlib.md5(open(os.path.abspath(__file__), "rb").read()).hexdigest()[:8]
L = np.sqrt


def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def cut(a, b, k=.05):
    """a minus b, with a rounded edge."""
    return smax(a, -b, k)


def box(x, y, z, c, h, r=.1):
    q = [np.abs(v - m) - (s - r) for v, m, s in zip((x, y, z), c, h)]
    return L(sum(np.maximum(v, 0) ** 2 for v in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r


def cyl(x, y, z, c, rad, z0, z1, r=.05):
    d = L((x - c[0]) ** 2 + (y - c[1]) ** 2) - (rad - r)
    h = np.abs(z - (z0 + z1) / 2) - ((z1 - z0) / 2 - r)
    return L(np.maximum(d, 0) ** 2 + np.maximum(h, 0) ** 2) + np.minimum(np.maximum(d, h), 0) - r


def capsule(x, y, z, a, b, ra, rb, sz=1.0):
    ba = [q - p for p, q in zip(a, b)]
    ba[2] /= sz
    pa = [x - a[0], y - a[1], (z - a[2]) / sz]
    h = np.clip(sum(p * q for p, q in zip(pa, ba)) / sum(q * q for q in ba), 0, 1)
    return (L(sum((p - q * h) ** 2 for p, q in zip(pa, ba))) - (ra + (rb - ra) * h)) * min(1, sz)


# ---------- the controller ----------
STICK_L, STICK_R, DPAD, FACE = (-4.35, 1.75), (2.25, -.75), (-2.25, -.75), (4.35, 1.75)
BTN = .98                                 # face button spacing from their centre
BTNS = [(FACE[0] + BTN, FACE[1]), (FACE[0], FACE[1] + BTN), (FACE[0] - BTN, FACE[1]), (FACE[0], FACE[1] - BTN)]
WELL = 1.42
WALL = .20


def outer(x, y, z):
    ax = np.abs(x)
    core = box(ax, y, z, (0, 1.2, .05), (6.3, 2.75, 1.45), 1.35)
    grip = capsule(ax, y, z, (5.35, 1.2, .05), (6.75, -5.0, -1.15), 2.25, 1.45, .80)
    d = smin(core, grip, 1.7)
    d = smax(d, z - 1.36 - .030 * (y - 1), .55)                          # a calm, nearly flat face
    d = smax(d, (y - 3.85) + .10 * z, .5)
    for c in (STICK_L, STICK_R):                                         # a low rim round each stick
        d = smin(d, cyl(x, y, z, c, WELL + .34, .4, 1.60, .16), .22)
    return d


def seam(x, y):
    return -.30 + .085 * np.minimum(0, y + .5)


def holes(x, y, z):
    h = np.full_like(x, 9.0)
    for c in (STICK_L, STICK_R):
        r = L((x - c[0]) ** 2 + (y - c[1]) ** 2)
        h = np.minimum(h, np.maximum(r - (WELL - .26 * np.clip((1.62 - z) / 1.2, 0, 1)), .2 - z))
    for c in BTNS:
        h = np.minimum(h, np.maximum(L((x - c[0]) ** 2 + (y - c[1]) ** 2) - .57, .2 - z))
    a, b = np.abs(x - DPAD[0]), np.abs(y - DPAD[1])
    cross = np.minimum(np.maximum(a - .36, b - 1.06), np.maximum(a - 1.06, b - .36))
    h = np.minimum(h, np.maximum(cross, .2 - z))
    for sx in (-1, 1):
        h = np.minimum(h, np.maximum(L(((x - sx * 1.05) / 1.35) ** 2 + ((y - 1.9)) ** 2) - .27, .2 - z))
    h = np.minimum(h, np.maximum(L(x ** 2 + (y - 2.75) ** 2) - .42, .2 - z))
    return h


def shell(x, y, z, top):
    o = outer(x, y, z)
    d = smax(o, -(o + WALL), .04)
    s = seam(x, y)
    d = smax(d, (s - z if top else z - s) + .014, .05)
    if top:
        d = cut(d, holes(x, y, z), .07)
        for c in BTNS + [(-1.05, 1.9), (1.05, 1.9)]:                     # guide collars below the buttons
            r = L((x - c[0]) ** 2 + (y - c[1]) ** 2)
            R = .57 if c in BTNS else .40
            d = np.minimum(d, np.maximum(np.maximum(r - R - .12, R - r), np.maximum(.55 - z, z - 1.2)))
    for sx in (-1, 1):                                                   # screw posts, ribs
        for px, py in ((6.1, 2.4), (1.3, 3.1)):        # no post at the motor, so the weight stands clear
            r = L((x - sx * px) ** 2 + (y - py) ** 2)
            post = np.maximum(np.maximum(r - .26, .10 - r), o + .06)
            post = np.maximum(post, (s - z) + .03 if top else (z - s) + .03)
            d = np.minimum(d, post)
    if not top:
        for yy in (-.9, .9):
            d = np.minimum(d, np.maximum(np.maximum(np.abs(y - yy) - .05, np.abs(x) - 4.6), np.maximum(o + .06, z + .95)))
    slot = box(np.abs(x), y, z, (4.75, 4.2, .45), (1.55, 1.1, .62), .2)   # where the triggers come out
    d = cut(d, slot, .06)
    return d


def shell_top(x, y, z):
    return shell(x, y, z, True)


def shell_bottom(x, y, z):
    return shell(x, y, z, False)


def stick_cap(x, y, z):
    """Origin at the top centre of the thumb pad."""
    r = L(x * x + y * y)
    d = cyl(x, y, z, (0, 0), .98, -.36, .02, .13)
    d = smax(d, -(L(r ** 2 + (z - 2.45) ** 2) - 2.52), .10)              # a hollow for the thumb
    a = np.arctan2(y, x)
    d = d + .022 * np.clip(np.cos(a * 44) * 3, -1, 1) * np.clip((r - .90) / .05, 0, 1) * np.clip((.02 - np.abs(z + .17)) / .02 + 4, 0, 1)
    for k in range(3):
        d = np.maximum(d, -(np.maximum(np.abs(r - (.56 + k * .115)) - .020, -(z + .10))))
    neck = cyl(x, y, z, (0, 0), .44, -1.10, -.2, .06)
    d = smin(d, neck, .22)
    sock = np.maximum(np.maximum(np.abs(x) - .175, np.abs(y) - .135), z + .42)      # square socket for the shaft
    return np.maximum(d, -sock)


def stick_skirt(x, y, z):
    """The dome that hides the hole; centred on the pivot."""
    r = L(x * x + y * y + z * z)
    d = np.maximum(np.abs(r - 1.52) - .05, .62 - z)
    hole = L(x * x + y * y) - .42
    return smax(d, -hole, .03)


def face_button(x, y, z):
    """Origin: top centre."""
    r = L(x * x + y * y)
    d = cyl(x, y, z, (0, 0), .53, -1.05, -.02, .10)
    d = smax(d, L(r ** 2 + (z + 1.9) ** 2) - 1.92, .07)
    lip = cyl(x, y, z, (0, 0), .66, -1.05, -.90, .03)
    d = np.minimum(d, lip)
    return np.maximum(d, -np.maximum(r - .38, z + .30))


def dpad(x, y, z):
    a, b = np.abs(x), np.abs(y)
    d = smin(box(a, b, z, (0, 0, -.35), (1.02, .33, .40), .09), box(a, b, z, (0, 0, -.35), (.33, 1.02, .40), .09), .06)
    d = smax(d, -(L(x ** 2 + y ** 2 + (z - 2.4) ** 2) - 2.42), .08)
    for s, t in ((a, b), (b, a)):                                        # arrows pressed into the arms
        tri = np.maximum(s - .86, (t - (.86 - s) * .75))
        d = smax(d, -np.maximum(np.maximum(tri, .62 - s), -(z + .11)), .02)
    return d


def trigger(x, y, z):
    """Right trigger, origin at its hinge."""
    d = box(x, y, z, (0, .35, -.35), (1.42, .95, .95), .35)
    d = smax(d, -(L((y - 2.1) ** 2 + (z + .95) ** 2) - 1.28), .2)
    return smax(d, -box(x, y, z, (0, -.3, -.6), (1.2, 1.0, .9), .25), .06)


def weight(x, y, z, R=.95, w=.80, hub=.30, bore=.10):
    """A motor's lopsided weight: half a disc on a small hub. Axis = x, heavy side = -z."""
    r = L(y * y + z * z)
    disc = np.maximum(r - R, np.abs(x) - w / 2)
    side = smax(disc, z + .06 - .18 * np.clip(np.abs(y) / R, 0, 1), .05)
    h = np.maximum(r - hub, np.abs(x) - w / 2)
    d = smin(side, h, .08)
    d = smax(d, np.abs(x) - w / 2 + .0, .05)
    d = smax(d, r - R, .06)
    d = np.maximum(d, -(np.maximum(r - .62 * R, .46 * R - r) + (np.abs(x) < w / 2 - .05) * 9.))       # turned groove on both faces
    return np.maximum(d, -(r - bore))


def yoke(x, y, z, R=.58, w=.22, slot=.135, t=.055, ax=.84, span=52):
    """One crossed arm: an arch over the pivot with a long slot, and an axle at each end. Axle = y."""
    r = L(y * y + z * z)
    a = np.degrees(np.arctan2(np.abs(y), z))
    arch = smax(np.maximum(np.abs(r - R) - t, np.abs(x) - w), -z - .12, .03)
    arch = smax(arch, -np.maximum(np.abs(x) - slot, a - span), .03)
    foot = box(x, np.abs(y), z, (0, R, -.02), (w, t + .02, .17), .05)
    axle = np.maximum(L(x * x + z * z) - .115, np.maximum(np.abs(y) - ax, R - .02 - np.abs(y)))
    return smin(smin(arch, foot, .05), axle, .04)


def yoke_in(x, y, z):
    return yoke(x, y, z, R=.42, w=.21, t=.05)


def weight_big(x, y, z):
    return weight(x, y, z)


def weight_small(x, y, z):
    return weight(x, y, z, .62, .46, .24, .10)


BOUNDS = {
    "yoke": (yoke, (-.3, -.9, -.3), (.3, .9, .7), .010),
    "yoke_in": (yoke_in, (-.3, -.9, -.3), (.3, .9, .55), .010),
    "shell_top": (shell_top, (-8.6, -7.0, -2.6), (8.6, 4.4, 2.0), .05),
    "shell_bottom": (shell_bottom, (-8.6, -7.0, -3.0), (8.6, 4.4, 1.2), .05),
    "stick_cap": (stick_cap, (-1.1, -1.1, -1.2), (1.1, 1.1, .2), .0125),
    "stick_skirt": (stick_skirt, (-1.6, -1.6, .5), (1.6, 1.6, 1.7), .025),
    "face_button": (face_button, (-.75, -.75, -1.15), (.75, .75, .1), .0125),
    "dpad": (dpad, (-1.15, -1.15, -.85), (1.15, 1.15, .15), .018),
    "trigger": (trigger, (-1.6, -.9, -1.5), (1.6, 1.5, .8), .03),
    "weight_big": (weight_big, (-.5, -1.05, -1.05), (.5, 1.05, .4), .014),
    "weight_small": (weight_small, (-.32, -.72, -.72), (.32, .72, .34), .010),
}


def mesh_data(name):
    """Cached (verts, faces) of a named solid."""
    fn, lo, hi, h = BOUNDS[name]
    p = f"{CACHE}/{name}-{_SRC}.npz"
    if not os.path.exists(p):
        n = [int(round((b - a) / h)) + 1 for a, b in zip(lo, hi)]
        ax = [np.linspace(a, a + (k - 1) * h, k, dtype=np.float32) for a, k in zip(lo, n)]
        X, Y, Z = np.meshgrid(*ax, indexing="ij")
        d = np.clip(fn(X, Y, Z) / h, -3, 3).astype(np.float32)           # narrow band, in voxels
        d[0], d[-1], d[:, 0], d[:, -1], d[:, :, 0], d[:, :, -1] = 3, 3, 3, 3, 3, 3
        g = openvdb.FloatGrid(3.0)
        g.copyFromArray(d)
        v, t, q = g.convertToPolygons(0.0, 0.0)
        os.makedirs(CACHE, exist_ok=True)
        np.savez(p, v=v * h + np.array(lo, np.float32), q=q, t=t)
    z = np.load(p)
    return z["v"], z["t"], z["q"]


def mesh(name):
    v, t, q = mesh_data(name)
    me = bpy.data.meshes.new(name)
    nt, nq = len(t), len(q)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    me.loops.add(nt * 3 + nq * 4)
    me.loops.foreach_set("vertex_index", np.concatenate([t[:, ::-1].ravel(), q[:, ::-1].ravel()]).astype(np.int32))
    me.polygons.add(nt + nq)
    st = np.concatenate([np.arange(nt) * 3, nt * 3 + np.arange(nq) * 4]).astype(np.int32)
    me.polygons.foreach_set("loop_start", st)
    me.polygons.foreach_set("use_smooth", np.ones(nt + nq, bool))
    me.update(calc_edges=True)
    me.validate()
    return me
