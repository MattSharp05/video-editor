"""handplot.py IN.npz OUT.png: shaded point views of the hands on the controller (player's view, side, below, front)."""
import sys, json, numpy as np
from PIL import Image
D = np.load(sys.argv[1])
cols = {"pad": (1.0, .75, .1), "handR": (.95, .55, .45), "handL": (.75, .5, .9)}
V = {k: D[k] for k in cols if k in D.files}
import os
W = int(os.environ.get("HW", 480))


def view(eye, tgt, up=(0, 0, 1), f=1.6):
    eye, tgt = np.array(eye, float), np.array(tgt, float)
    z = tgt - eye; z /= np.linalg.norm(z)
    x = np.cross(z, up); x /= np.linalg.norm(x)
    y = np.cross(x, z)
    img = np.ones((W, W, 3)) * .93
    zb = np.full((W, W), 1e9)
    L = -z + np.array([0, 0, .8]); L /= np.linalg.norm(L)
    for k, a in V.items():
        p, n = a[:, :3], a[:, 3:]
        d = p - eye
        zz = d @ z
        u = (d @ x) / zz * f * W / 2 + W / 2
        v = -(d @ y) / zz * f * W / 2 + W / 2
        sh = np.abs(n @ L) * .75 + .25
        for du in (0, 1):
            for dv in (0, 1):
                ui, vi = (u + du).astype(int), (v + dv).astype(int)
                ok = (ui >= 0) & (ui < W) & (vi >= 0) & (vi < W)
                for i in np.argsort(-zz[ok]):
                    pass
                idx = np.where(ok)[0]
                order = idx[np.argsort(-zz[idx])]
                img[vi[order], ui[order]] = np.outer(sh[order], cols[k])
    return (img * 255).astype(np.uint8)


c = np.array([0, -3, 0])
views = [((0, -34, 26), c), ((40, -10, 6), c), ((10, -20, -30), c), ((0, 40, 14), c)]
if os.environ.get("HV"):
    views = [tuple(map(tuple, v)) for v in json.loads(os.environ["HV"])]
im = Image.new("RGB", (W * len(views), W))
for i, (e, t) in enumerate(views):
    im.paste(Image.fromarray(view(e, t)), (i * W, 0))
im.save(sys.argv[2])
