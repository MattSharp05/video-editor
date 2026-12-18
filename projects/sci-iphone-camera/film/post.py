"""post.py IN_DIR OUT_DIR [shots]: every frame gets a soft glow round its bright lights (as a lens does) and a colour grade
(more saturation, a gentle S-curve), all in floats. Draft judges called the raw renders milky; this lifts them."""
import glob, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter


def grade(y):
    """y: display-referred 0..1. Saturation x1.22 round the pixel's luma, then an S-curve that keeps white white."""
    l = (y * np.array([.2126, .7152, .0722], np.float32)).sum(2, keepdims=True)
    y = l + (y - l) * 1.30
    y = np.clip(y, 0, 1)
    return y + .45 * y * (1 - y) * (2 * y - 1)


def one(a):
    p, q = a
    im = Image.open(p).convert("RGB")
    x = (np.asarray(im, np.float32) / 255) ** 2.2
    m = x.max(2, keepdims=True)
    sat = (m - x.min(2, keepdims=True)) / (m + 1e-4)
    hot = x * np.clip((m - .45) / .5, 0, 1) * (.20 + .9 * sat)
    out, k = x, im.width / 1080
    w, h = im.size
    q4 = hot[:h // 4 * 4, :w // 4 * 4].reshape(h // 4, 4, w // 4, 4, 3).mean((1, 3))
    for r, g in ((10, .26), (34, .20), (90, .12)):
        b = gaussian_filter(q4, (r * k / 4, r * k / 4, 0))
        b = np.stack([np.asarray(Image.fromarray(b[..., c]).resize((w, h), Image.BILINEAR)) for c in range(3)], -1)
        out = out + g * b * (1 - .6 * np.clip(out, 0, 1))
    y = grade(np.clip(out, 0, 1) ** (1 / 2.2))
    os.makedirs(os.path.dirname(q), exist_ok=True)
    n = np.random.default_rng(int(os.path.basename(p)[:4])).random(y.shape[:2] + (1,), np.float32) - .5
    Image.fromarray((np.clip(y + n / 255 * 1.5, 0, 1) * 255 + .5).astype(np.uint8)).save(q, compress_level=1)


if __name__ == "__main__":
    a, b = sys.argv[1:3]
    only = sys.argv[3].split(",") if len(sys.argv) > 3 else None
    js = [(p, p.replace(a.rstrip("/"), b.rstrip("/"), 1)) for p in sorted(glob.glob(a.rstrip("/") + "/*/[0-9]*.png")) if not only or p.split("/")[-2] in only]
    js = [j for j in js if not os.path.exists(j[1]) or os.path.getmtime(j[1]) < os.path.getmtime(j[0])]
    with ProcessPoolExecutor(8) as ex:
        list(ex.map(one, js, chunksize=8))
    print(len(js), "frames")
