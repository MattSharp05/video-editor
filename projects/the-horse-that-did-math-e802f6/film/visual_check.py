#!/usr/bin/env python3
"""Visual checks (Explainer Playbook ch 4, Matthew 2026-12-13): measured on the film's frames and source, written as
check records in the qa report format (contracts.md, category "visual"):

  visual.tokenLint        hex colours, rgb() and px sizes typed in scene code outside src/brand/  -> warn
  visual.contrastText     text >= 4.5:1 against what is behind it, measured on review stills      -> fail
  visual.contrastGraphics key graphics (qa-graphic) >= 3:1 against what is behind them             -> fail
  visual.safeArea         every text pixel inside the Reels safe area                              -> fail
  visual.textLength       <= 60 characters of on-screen text per scene (qa-facts.json `text`)      -> fail
  visual.flashing         no more than 3 flashes in any second (WCAG 2.3.1 general flash)          -> fail
A missing input (no stills with masks, no render, no qa-facts.json) is a `warn` record, never a silent skip.

How text and graphics are found: `node scripts/stills.mts --masks` renders every review still three times: as is,
with text hidden (Film prop qaHide="text": everything marked qa-text, captions included) and with key graphics hidden
(qaHide="graphic"). The pixels that change are the text (or graphic); the hidden render is exactly what is behind it.
Contrast = WCAG ratio between the glyph core (the most-changed 30% of a region's pixels) and the same pixels in the
hidden render, i.e. exactly what is behind the letters.

  python3 visual_check.py [--film .] [--stills out/review] [--video out/film.mp4] [--merge ../qa-render.json]
Writes <project>/qa-visual.json (project = the film's parent); --merge also replaces the visual records in a
qa-render.json from qa.py (summary recomputed), so one report goes to Broadcast. Exit 1 when any check fails.
"""
import argparse, glob, json, os, re, subprocess, sys
import numpy as np
from PIL import Image

TEXT_MIN, GRAPHIC_MIN = 4.5, 3.0
SAFE = dict(top=224, bottom=424, left=64, right=150, rail_x=930, rail_y=1100)   # 1080x1920 Reels UI (pipeline doc)
MAX_TEXT = 60
FLASH_MAX = 3


def rec(cid, status, measured, threshold, note=None):
    r = {"id": cid, "category": "visual", "status": status, "measured": measured, "threshold": threshold}
    if note:
        r["note"] = note[:300]
    return r


# ───────────────────────────── token lint

LINT = [
    (re.compile(r"""['"`]#[0-9a-fA-F]{3,8}\b"""), "hex colour"),
    (re.compile(r"""\brgba?\(\s*\d"""), "rgb() colour"),
    (re.compile(r"""\b\d+(?:\.\d+)?px\b"""), "px size in a string"),
    (re.compile(r"""\bfontSize\s*[:=]\s*\{?\s*\d"""), "numeric font size"),
]


def token_lint(film):
    hits = []
    for f in sorted(glob.glob(os.path.join(film, "src", "**", "*.ts*"), recursive=True)):
        rel = os.path.relpath(f, film)
        if rel.startswith(os.path.join("src", "brand")) or rel.startswith(os.path.join("src", "kit")):
            continue   # the token file is the one place for values; kit/ is style-neutral infrastructure
        for n, line in enumerate(open(f, encoding="utf-8"), 1):
            if "lint-ok" in line:
                continue
            for rx, what in LINT:
                if rx.search(line):
                    hits.append(f"{rel}:{n} {what}")
    return rec("visual.tokenLint", "warn" if hits else "pass", f"{len(hits)} literal value(s) outside src/brand/",
               "none: colours, sizes and durations come from src/brand/tokens.ts", "; ".join(hits[:12]) or None)


# ───────────────────────────── frames

def lin(c):
    c = c / 255.0
    return np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lum(rgb):
    l = lin(rgb.astype(np.float64))
    return 0.2126 * l[..., 0] + 0.7152 * l[..., 1] + 0.0722 * l[..., 2]


def ratio(a, b):
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def runs(v, gap):
    """Index runs of True in a 1-D bool array, merging runs closer than `gap`."""
    idx = np.flatnonzero(v)
    if not len(idx):
        return []
    out, s, p = [], idx[0], idx[0]
    for i in idx[1:]:
        if i - p > gap:
            out.append((s, p + 1)); s = i
        p = i
    out.append((s, p + 1))
    return out


def boxes(mask, gap):
    """Rough text/graphic boxes: row bands, then column runs inside each band."""
    out = []
    for y0, y1 in runs(mask.any(axis=1), gap):
        for x0, x1 in runs(mask[y0:y1].any(axis=0), gap * 2):
            if mask[y0:y1, x0:x1].sum() >= 12:
                out.append((y0, y1, x0, x1))
    return out


def measure(full, hidden, scale, minimum):
    """Contrast of each changed region against what is behind it; text pixels for the safe-area check."""
    a = np.asarray(Image.open(full).convert("RGB")).astype(np.int16)
    b = np.asarray(Image.open(hidden).convert("RGB")).astype(np.int16)
    diff = np.abs(a - b).max(axis=2)
    mask = diff > 48
    la, lb = lum(a), lum(b)
    worst, low = None, []
    for (y0, y1, x0, x1) in boxes(mask, max(2, int(10 * scale))):
        m = mask[y0:y1, x0:x1]
        d = diff[y0:y1, x0:x1][m]
        core = la[y0:y1, x0:x1][m][d >= np.percentile(d, 70)]      # the glyph core, not its anti-aliased edge
        t = float(np.median(core))
        # what is directly behind the glyph core: the same pixels in the render with the text hidden
        sel = d >= np.percentile(d, 70)
        bgv = float(np.median(lb[y0:y1, x0:x1][m][sel]))
        r = ratio(t, bgv)
        box = (int(x0 / scale), int(y0 / scale), int(x1 / scale), int(y1 / scale))
        if worst is None or r < worst[0]:
            worst = (r, box)
        if r < minimum:
            low.append((round(r, 2), box))
    ys, xs = np.nonzero(mask)
    pts = np.stack([xs / scale, ys / scale], axis=1) if len(xs) else np.zeros((0, 2))
    return worst, low, pts


def outside_safe(pts):
    if not len(pts):
        return 0, None
    x, y = pts[:, 0], pts[:, 1]
    bad = (y < SAFE["top"]) | (y > 1920 - SAFE["bottom"]) | (x < SAFE["left"]) | (x > 1080 - SAFE["left"]) | \
          ((x > SAFE["rail_x"]) & (y > SAFE["rail_y"]))
    n = int(bad.sum())
    if not n:
        return 0, None
    return n, (int(x[bad].min()), int(y[bad].min()), int(x[bad].max()), int(y[bad].max()))


def frame_checks(stills_dir):
    meta = os.path.join(stills_dir, "stills.json")
    if not os.path.exists(meta):
        note = f"no {meta}: run node scripts/stills.mts --masks"
        return [rec("visual.contrastText", "warn", "not measured", f">= {TEXT_MIN}:1", note),
                rec("visual.contrastGraphics", "warn", "not measured", f">= {GRAPHIC_MIN}:1", note),
                rec("visual.safeArea", "warn", "not measured", "text inside the Reels safe area", note)]
    rows = json.load(open(meta))
    w = Image.open(os.path.join(stills_dir, rows[0]["file"])).size[0]
    scale = w / 1080.0
    out, missing = [], []
    for kind, minimum, cid in (("text", TEXT_MIN, "visual.contrastText"), ("graphic", GRAPHIC_MIN, "visual.contrastGraphics")):
        worst_all, fails, n = None, [], 0
        safe_bad = []
        for r in rows:
            full = os.path.join(stills_dir, r["file"])
            hid = os.path.join(stills_dir, "masks", r["file"].replace(".jpg", f".no-{kind}.jpg"))
            if not os.path.exists(hid):
                missing.append(hid); continue
            n += 1
            worst, low, pts = measure(full, hid, scale, minimum)
            if worst and (worst_all is None or worst[0] < worst_all[0]):
                worst_all = (worst[0], worst[1], r)
            for v, box in low:
                fails.append(f"{r['t_s']:.2f}s ({r['caption'][:30]}) {v}:1 at {box}")
            if kind == "text":
                nb, bb = outside_safe(pts)
                if nb > 40:
                    safe_bad.append(f"{r['t_s']:.2f}s ({r['caption'][:30]}) {nb} px outside, box {bb}")
        if not n:
            out.append(rec(cid, "warn", "not measured", f">= {minimum}:1", "no mask stills: run node scripts/stills.mts --masks"))
            if kind == "text":
                out.append(rec("visual.safeArea", "warn", "not measured", "text inside the Reels safe area", "no mask stills"))
            continue
        meas = f"{n} stills, worst {worst_all[0]:.1f}:1 at {worst_all[2]['t_s']:.2f}s" if worst_all else f"{n} stills, no {kind} found"
        out.append(rec(cid, "fail" if fails else "pass", meas, f">= {minimum}:1 against what is behind it", "; ".join(fails[:8]) or None))
        if kind == "text":
            out.append(rec("visual.safeArea", "fail" if safe_bad else "pass", f"{n} stills, {len(safe_bad)} with text outside",
                           "text inside y 224-1496, x 64-1016, clear of the right rail (x > 930 below y 1100)",
                           "; ".join(safe_bad[:6]) or None))
    return out


# ───────────────────────────── text length

def text_length(facts_path):
    facts = json.load(open(facts_path)) if os.path.exists(facts_path) else None
    if not facts or "text" not in facts:
        return rec("visual.textLength", "warn", "not measured", f"<= {MAX_TEXT} characters per scene", f"no `text` in {facts_path}: run npm run build")
    over = [f"{t['scene']} {t['chars']}" for t in facts["text"] if t["chars"] > MAX_TEXT]
    top = max((t["chars"] for t in facts["text"]), default=0)
    return rec("visual.textLength", "fail" if over else "pass", f"longest scene {top} characters", f"<= {MAX_TEXT} per scene", "; ".join(over) or None)


# ───────────────────────────── flashing

def transitions(s):
    """Frames where luminance reverses by >= 0.1 (relative) from the last extreme, the darker side below 0.8."""
    out, lo, hi, ext, d = [], s[0], s[0], s[0], 0
    for t in range(1, len(s)):
        v = s[t]
        if d == 0:
            lo, hi = min(lo, v), max(hi, v)
            if v - lo >= 0.1 and lo < 0.8:
                out.append(t); d, ext = 1, v
            elif hi - v >= 0.1 and v < 0.8:
                out.append(t); d, ext = -1, v
        elif d == 1:
            if v > ext:
                ext = v
            elif ext - v >= 0.1 and v < 0.8:
                out.append(t); d, ext = -1, v
        else:
            if v < ext:
                ext = v
            elif v - ext >= 0.1 and ext < 0.8:
                out.append(t); d, ext = 1, v
    return out


def flashing(video):
    if not video or not os.path.exists(video):
        return rec("visual.flashing", "warn", "not measured", f"<= {FLASH_MAX} flashes in any second", f"no render at {video}")
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "default=nw=1:nk=1", video],
                           capture_output=True, text=True).stdout.split()
    num, den = ((probe[0] if probe else "30/1").strip(",").split("/") + ["1"])[:2]
    fps = float(num) / float(den or 1)
    W, H = 36, 64
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"scale={W}:{H},format=rgb24", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    L = lum(fr)                                              # relative luminance per pixel
    # 3x3 tiles: each about 11% of the frame, near WCAG's 25%-of-10-degrees area at phone distance
    T = np.stack([L[:, (H * i) // 3:(H * (i + 1)) // 3, (W * j) // 3:(W * (j + 1)) // 3].mean(axis=(1, 2))
                  for i in range(3) for j in range(3)], axis=1)
    worst, at, win = 0, 0.0, int(round(fps))
    for k in range(T.shape[1]):
        trans = np.array(transitions(T[:, k]))
        for t in trans:
            n = int(((trans >= t) & (trans < t + win)).sum()) // 2   # a flash = a pair of opposing transitions
            if n > worst:
                worst, at = n, t / fps
    status = "fail" if worst > FLASH_MAX else "pass"
    return rec("visual.flashing", status, f"most {worst} flash(es) in a second" + (f" at {at:.1f}s" if worst else ""),
               f"<= {FLASH_MAX} in any second (WCAG 2.3.1)")


# ───────────────────────────── main

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--film", default=".")
    ap.add_argument("--stills", default=None, help="review stills folder (default <film>/out/review)")
    ap.add_argument("--video", default=None, help="the render (default <project>/renders/final.mp4, else <film>/out/film.mp4)")
    ap.add_argument("--out", default=None, help="default <project>/qa-visual.json")
    ap.add_argument("--merge", default=None, help="a qa-render.json to replace the visual records in")
    a = ap.parse_args()
    film = os.path.abspath(a.film); project = os.path.dirname(film)
    video = a.video or next((p for p in (os.path.join(project, "renders", "final.mp4"), os.path.join(film, "out", "film.mp4")) if os.path.exists(p)), None)
    checks = [token_lint(film)]
    checks += frame_checks(a.stills or os.path.join(film, "out", "review"))
    checks.append(text_length(os.path.join(film, "qa-facts.json")))
    checks.append(flashing(video))
    count = {s: sum(1 for r in checks if r["status"] == s) for s in ("pass", "warn", "fail")}
    mark = {"pass": "  ok", "warn": "WARN", "fail": "FAIL"}
    for r in checks:
        print(f"{mark[r['status']]}  {r['id']:<24} {r['measured']}   [{r['threshold']}]")
        if r.get("note"):
            print(f"{'':>30}{r['note']}")
    print(f"{count['pass']} pass · {count['warn']} warn · {count['fail']} fail")
    out = a.out or os.path.join(project, "qa-visual.json")
    json.dump({"stage": "visual", "summary": count, "checks": checks}, open(out, "w"), indent=1, ensure_ascii=False)
    print(f"wrote {out}")
    if a.merge:
        rep = json.load(open(a.merge)) if os.path.exists(a.merge) else {"stage": "render", "checks": []}
        # replace only the records this script writes: qa.py's own visual-category checks (render.dead, frame0.alive,
        # render.flicker) stay (they were dropped, pass or fail: the-horse-that-did-math, 2026-12-14)
        mine = {r["id"] for r in checks}
        rep["checks"] = [r for r in rep.get("checks", []) if r.get("id") not in mine] + checks
        rep["summary"] = {s: sum(1 for r in rep["checks"] if r["status"] == s) for s in ("pass", "warn", "fail")}
        json.dump(rep, open(a.merge, "w"), indent=1, ensure_ascii=False)
        print(f"merged into {a.merge}")
    sys.exit(1 if count["fail"] else 0)


if __name__ == "__main__":
    main()
