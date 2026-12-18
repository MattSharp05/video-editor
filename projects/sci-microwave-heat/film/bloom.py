"""bloom.py IN_DIR OUT_DIR [shots]: soft glow round the bright lights (a lens does this), in linear light, every frame."""
import glob, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter


def one(a):
    p, q = a
    im = Image.open(p).convert("RGB")
    x = (np.asarray(im, np.float32) / 255) ** 2.2
    m = x.max(2, keepdims=True)
    sat = (m - x.min(2, keepdims=True)) / (m + 1e-4)
    hot = x * np.clip((m - .38) / .5, 0, 1) * (.25 + .95 * sat)             # coloured light blooms more than pale plastic
    out, k = x, im.width / 1080
    w, h = im.size
    q4 = hot[:h // 4 * 4, :w // 4 * 4].reshape(h // 4, 4, w // 4, 4, 3).mean((1, 3))
    for r, g in ((10, .34), (34, .26), (90, .18)):                         # in floats: 8-bit blurs leave square steps
        b = gaussian_filter(q4, (r * k / 4, r * k / 4, 0))
        b = np.stack([np.asarray(Image.fromarray(b[..., c]).resize((w, h), Image.BILINEAR)) for c in range(3)], -1)
        out = out + g * b * (1 - .6 * np.clip(out, 0, 1))
    os.makedirs(os.path.dirname(q), exist_ok=True)
    n = np.random.default_rng(int(os.path.basename(p)[:4])).random(out.shape[:2] + (1,), np.float32) - .5      # dither against banding
    Image.fromarray((np.clip(np.clip(out, 0, 1) ** (1 / 2.2) + n / 255 * 1.5, 0, 1) * 255 + .5).astype(np.uint8)).save(q, compress_level=1)


if __name__ == "__main__":
    a, b = sys.argv[1:3]
    only = sys.argv[3].split(",") if len(sys.argv) > 3 else None
    js = [(p, p.replace(a.rstrip("/"), b.rstrip("/"), 1)) for p in sorted(glob.glob(a.rstrip("/") + "/*/[0-9]*.png")) if not only or p.split("/")[-2] in only]
    with ProcessPoolExecutor(8) as ex:
        list(ex.map(one, js, chunksize=8))
    print(len(js), "frames")
