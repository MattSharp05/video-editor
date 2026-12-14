"""Motion diagnosis (references/review.md#motion): measure a render against a film the user accepted.

  uv run --with numpy --with scipy python motion_check.py film RENDER.mp4 [--bar BAR.mp4|BAR.json] [--shots shots.json]
      [--strips DIR] [--camera pushpan|raw] [--json OUT.json]
      second by second: how many separate things move, how often almost nothing moves, how fast the
      picture changes. Flags shots below the bar and writes a strip of consecutive frames for each
      flagged second, so a reviewer who only sees stills can see that it is still. Fix what it finds with better
      pictures. Spec films can't skip it: `npm run motion` renders the quarter-scale preview, runs this and writes
      film/motion-readout.json, and `npm run render` / render.sh / render_chunks.sh refuse without a fresh one.

  uv run --with numpy --with scipy python motion_check.py readout ACCEPTED.mp4 OUT.json [--camera raw]
      saves an accepted film's per-second readout, small enough to commit (renders are git-ignored, so a
      fresh container has no bar MP4); pass the JSON as --bar.

Camera (recalibrated 2026-12-14 for the push/pan-only camera, motion-principles.md): by default (`--camera pushpan`)
every frame pair is first aligned for a global zoom + shift (the only moves the template's camera makes), so only
things moving in the world count. Measured at the readout's 108x192, 10 fps, on camera-only clips made from three
template stills (out/cal_*.png, 5 s each) and on renders:
  camera only           raw readout                          pushpan readout
  pan (left/up)         0-39 movers/s, change over 2 s 0.06-0.83   0 movers, change <= 0.003
  push 1.05->1.10       0 movers, change over 2 s 0.007-0.11      0 movers, change <= 0.001
  template example (quarter-scale preview of src/spec.json): raw 10-19 movers/s in the panning object scene,
    pushpan 1-2 (the turning gear); medians 1 / 1; 85 % of seconds with <= 2 movers; holds at 2-3 s.
  accepted bars (free camera): s3-jet-engine raw median 50 -> pushpan 54 (p25 39.5), s3-taipei-damper 21 -> 19
    (p25 14); both 0 % of seconds with <= 2 movers.
So with the raw readout a pan alone passed the old "~6 movers/s" line and a pan or push hid a hold (change >= 0.1);
compensated, neither can. Bars: holds = >= 2 s with <= 1 mover and change < 0.1 (unchanged numbers, now on world
motion); sparse = >= 3 s running with <= 2 movers (motion-principles: no more than ~3 s where only overlays change;
both accepted bars have none). `--camera raw` reproduces the old readout and the recorded medians in review.md.

Without --bar it flags holds and sparse runs (s2-monty-hall v1 30-32 s: 0-1 movers, change 0.04; after the fix 45-64
movers). shots.json: [{"id", "from", "to"}] in output frames of the delivered film. Exit status 1 when a check fails.
Needs numpy and scipy (the uv line brings them; the container has neither).
"""
import json, subprocess, sys
from pathlib import Path


def arg(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


def _align(a, b, iters=10):
    """Global push/pan between two blurred gray frames: the zoom s and shift (dx, dy) that map b onto a, by
    least squares on the image gradients (Lucas-Kanade on a similarity without rotation), iterated with re-warping.
    The template's only camera moves are a 1.05->1.10 push and a slow pan (motion-principles.md), both of this form."""
    import numpy as np
    from scipy import ndimage as nd
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = (w - 1) / 2, (h - 1) / 2
    X, Y = xx - cx, yy - cy
    s, dx, dy = 1.0, 0.0, 0.0
    for n in range(iters):
        bw = warp(b, s, dx, dy)
        gy, gx = np.gradient(bw)
        it = a - bw
        A = np.stack([gx * X + gy * Y, gx, gy], -1).reshape(-1, 3)
        r = it.reshape(-1)
        # after the first passes, drop pixels that still disagree a lot: things moving in the world, not the camera
        wgt = np.ones_like(r) if n < 3 else (np.abs(r) < max(12.0, 3 * np.abs(r).mean())).astype(np.float32)
        M = A.T @ (A * wgt[:, None]) + np.eye(3) * 1e-3
        # warp() reads b at T^-1(o), so a larger shift moves the warped picture the other way: bw_new ~ bw - A.delta
        ds, ddx, ddy = -np.linalg.solve(M, A.T @ (r * wgt))
        s, dx, dy = s * (1 + ds), dx + ddx, dy + ddy
        if abs(ds) < 1e-5 and abs(ddx) < 1e-3 and abs(ddy) < 1e-3:
            break
    return s, dx, dy


def warp(f, s, dx, dy):
    """f sampled so content scaled by s about the centre and shifted by (dx, dy) px lines up with the reference."""
    from scipy import ndimage as nd
    h, w = f.shape
    cx, cy = (w - 1) / 2, (h - 1) / 2
    # output (y, x) reads input at centre + ((y, x) - centre - shift) / s  (inverse of the push/pan)
    return nd.affine_transform(f, [1 / s, 1 / s], offset=[cy - (cy + dy) / s, cx - (cx + dx) / s], order=1, mode='nearest')


def readout(path, fps=10, w=108, h=192, camera='pushpan'):
    """Per second of film: [second, separate movers per frame (median), frame change, picture change over 2 s].
    camera='pushpan' (default since 2026-12-14) removes the template's push/pan from every frame pair first, so only
    things moving in the world count; camera='raw' is the old readout (free-camera films and the recorded bars)."""
    import numpy as np
    from scipy import ndimage as nd
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-vf', f'fps={fps},scale={w}:{h},format=gray', '-f', 'rawvideo', '-'],
                         capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    fr = np.stack([nd.gaussian_filter(f, 1.0) for f in fr])
    n = len(fr)
    # d[i] = |fr[i+1] - fr[i]| after removing the camera; cam[i] = the move that maps fr[i+1] onto fr[i]
    d, cam = np.empty((max(n - 1, 0), h, w), np.float32), [(1.0, 0.0, 0.0)] * max(n - 1, 0)
    for i in range(n - 1):
        if camera == 'pushpan':
            cam[i] = _align(fr[i], fr[i + 1])
            d[i] = np.abs(warp(fr[i + 1], *cam[i]) - fr[i])
        else:
            d[i] = np.abs(fr[i + 1] - fr[i])

    def composed(i, j):  # the move that maps frame j onto frame i (j > i): cam[i] o cam[i+1] o ... o cam[j-1]
        s, dx, dy = 1.0, 0.0, 0.0
        for k in reversed(range(i, j)):
            sk, xk, yk = cam[k]
            s, dx, dy = s * sk, dx * sk + xk, dy * sk + yk
        return s, dx, dy

    rows = []
    for s in range(1, n // fps):
        movers = []
        for k in d[s * fps - 1:(s + 1) * fps - 1]:  # separate moving things: blobs of change above the frame's own 90th percentile
            m = nd.binary_opening(k > max(6.0, np.percentile(k, 90)))
            lab, nb = nd.label(m)
            movers.append(int((np.asarray(nd.sum(m, lab, range(1, nb + 1))) >= 8).sum()) if nb else 0)
        i, j = (s - 1) * fps, min(n - 1, (s + 1) * fps)
        a, b = fr[i], (warp(fr[j], *composed(i, j)) if camera == 'pushpan' else fr[j])
        a, b = a - a.mean(), b - b.mean()
        rows.append((s, float(np.median(movers)), float(d[s * fps - 1:(s + 1) * fps - 1].mean()),
                     float(1 - (a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum() + 1e-9))))
    return rows


HOLD_MOVERS, HOLD_CHANGE, HOLD_RUN = 1, 0.1, 2   # a hold: >= 2 s, <= 1 mover, the picture barely changes over 2 s
SPARSE_MOVERS, SPARSE_RUN = 2, 3                  # sparse: >= 3 s with <= 2 movers (only overlays change)


def holds(R, movers=HOLD_MOVERS, change=HOLD_CHANGE, run=HOLD_RUN):
    """Seconds inside runs of >= run seconds with <= movers separate movers and 2 s change < change."""
    out, cur = [], []
    for s, mv, en, ch in R:
        if mv <= movers and ch < change:
            cur.append(int(s))
        else:
            out += cur if len(cur) >= run else []; cur = []
    return out + (cur if len(cur) >= run else [])


def strip(render, secs, strips, tag):
    Path(strips).mkdir(parents=True, exist_ok=True)
    for s in secs:  # six frames across the second: what the reviewer can't see in a single still
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s), '-t', '1', '-i', str(render), '-vf',
                        'fps=6,scale=180:-1,tile=6x1', '-frames:v', '1', str(Path(strips) / f'{tag}-{s:04d}s.jpg')], check=True)


def check_film(render, bar=None, shots=None, strips=None, camera='pushpan', out=None):
    import numpy as np
    R = np.array(readout(render, camera=camera))
    fails = []
    held = holds(R)
    if held:
        fails.append(f"holds (<={HOLD_MOVERS} mover, picture barely changes, {HOLD_RUN} s or more): seconds {held}")
        if strips:
            strip(render, held, strips, 'hold')
    sparse = holds(R, movers=SPARSE_MOVERS, change=9, run=SPARSE_RUN)
    if sparse:
        fails.append(f"sparse (<={SPARSE_MOVERS} things moving in the world for {SPARSE_RUN} s or more): seconds {sparse}")
    print(f"film {Path(render).name} (camera {camera}): movers median {np.median(R[:, 1]):.0f}, <=2 movers "
          f"{(R[:, 1] <= 2).mean() * 100:.0f}%, change over 2 s median {np.median(R[:, 3]):.2f}")
    if out:
        Path(out).write_text(json.dumps({"camera": camera, "rows": [[round(float(v), 4) for v in r] for r in R],
                                         "holds": held, "sparse": sparse, "fails": fails}, indent=None))
    if not bar:
        print(f"film {Path(render).name}: no bar given, holds and sparse runs only")
        if out:
            _amend(out, fails)
        return fails
    B = np.array(json.loads(Path(bar).read_text()) if str(bar).endswith('.json') else readout(bar, camera=camera))
    lo_movers = np.percentile(B[:, 1], 25)          # the bar's busy-ness: a quarter of its seconds are below this
    few = lambda X: (X[:, 1] <= 2).mean()           # share of seconds where at most two things move
    still = lambda X: (X[:, 2] < 2.0).mean()        # share of nearly still seconds
    print(f"bar {Path(bar).name}: movers median {np.median(B[:, 1]):.0f} (p25 {lo_movers:.0f}), <=2 movers {few(B) * 100:.0f}%, "
          f"still {still(B) * 100:.0f}%, change over 2 s median {np.median(B[:, 3]):.2f}")
    print(f"film {Path(render).name}: movers median {np.median(R[:, 1]):.0f}, <=2 movers {few(R) * 100:.0f}%, "
          f"still {still(R) * 100:.0f}%, change over 2 s median {np.median(R[:, 3]):.2f}")
    if np.median(R[:, 1]) < np.median(B[:, 1]):
        fails.append(f"film: fewer separate things move than in the bar film (median {np.median(R[:, 1]):.0f} vs {np.median(B[:, 1]):.0f})")
    if few(R) > few(B) + 0.02:
        fails.append(f"film: {few(R) * 100:.0f}% of seconds have at most two moving things (bar {few(B) * 100:.0f}%)")
    flagged = [int(s) for s, mv, en, ch in R if mv < lo_movers and ch < np.median(B[:, 3])]
    fps = 30
    for sh in shots or []:
        secs = R[(R[:, 0] * fps >= sh['from']) & (R[:, 0] * fps < sh['to'])]
        if len(secs) and np.median(secs[:, 1]) < lo_movers:
            fails.append(f"{sh['id']}: median {np.median(secs[:, 1]):.0f} separate movers, below the bar's quarter mark {lo_movers:.0f}")
    if flagged:
        fails.append(f"seconds below the bar on both movers and change: {flagged}")
    if strips and flagged:
        strip(render, flagged, strips, 'still')
    if out:
        _amend(out, fails)
    return fails


def _amend(out, fails):
    d = json.loads(Path(out).read_text())
    d["fails"] = fails
    Path(out).write_text(json.dumps(d))


if __name__ == '__main__':
    if len(sys.argv) >= 4 and sys.argv[1] == 'readout':
        Path(sys.argv[3]).write_text(json.dumps([[round(v, 4) for v in r] for r in readout(sys.argv[2], camera=arg('--camera', 'pushpan'))]))
        sys.exit(0)
    if len(sys.argv) < 3 or sys.argv[1] != 'film':
        sys.exit(__doc__)
    sh = json.loads(Path(arg('--shots')).read_text()) if arg('--shots') else None
    fails = check_film(sys.argv[2], arg('--bar'), sh, arg('--strips'), arg('--camera', 'pushpan'), arg('--json'))
    print('\n'.join(['FAIL ' + f for f in fails]) or 'PASS')
    sys.exit(1 if fails else 0)
