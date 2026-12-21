"""Frames + captions + cards + mix -> MP4.   .venv/py311/bin/python lab/blender-science-run/assemble.py projects/<slug> OUT.mp4
   [--frames DIR] [--no-captions] [--half] [--still SECONDS PNG]

Captions: 1-3 words, white, stressed words gold, outline and soft shadow, centred at 78 % of the height.
film/captions.json: {"replace": [["three hundred fifty-six", "356"]], "cards": [{"shot","in","out","text"|"count":[a,b,"suffix"],"y","size"}]}
(card in/out: seconds into the shot, or a word in it). Also writes film/qa-facts.json from the same timeline.
"""
import argparse
import functools
import glob
import json
import os
import re
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "../../.venv/fonts/Montserrat-ExtraBold.ttf")     # OFL, npm @fontsource/montserrat
GOLD, WHITE, INK = (255, 200, 46), (255, 255, 255), (12, 18, 24)
W, H = 1080, 1920
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())


def chunks(words, pace, rep, total, breaks=None):
    """Caption lines. breaks (captions.json "breaks"): {line id: ["phrase one", "phrase two", ...]} sets a line's
    caption breaks by hand (the words must add up to the line); other lines are split automatically."""
    rows = []
    for ln in pace["lines"]:
        ws = [dict(w) for w in words if str(w["line"]) == str(ln["id"])]
        gold = set()
        toks = [norm(w["w"]) for w in ws]
        for ph in ln.get("stress", []):
            q = [norm(x) for x in ph.split()]
            for i in range(len(toks) - len(q) + 1):
                if toks[i:i + len(q)] == q:
                    gold |= set(range(i, i + len(q)))
        for i, w in enumerate(ws):
            w["gold"] = i in gold
        for a, b in rep:
            q = [norm(x) for x in a.split()]
            for i in range(len(ws) - len(q) + 1):
                if [norm(w["w"]) for w in ws[i:i + len(q)]] == q:
                    ws[i:i + len(q)] = [{**ws[i], "w": b, "e": ws[i + len(q) - 1]["e"]}]
                    break
        hand = (breaks or {}).get(str(ln["id"]))
        if hand and sum(len(h.split()) for h in hand) == len(ws):
            k = 0
            for h in hand:
                cur = ws[k:k + len(h.split())]
                k += len(cur)
                rows.append({"in": cur[0]["s"], "end": cur[-1]["e"], "words": [(re.sub(r"[.,]$", "", x["w"]), x["gold"]) for x in cur]})
            continue
        elif hand:
            print(f"captions.json breaks for line {ln['id']} don't add up to its {len(ws)} words: split automatically")
        cur = []
        for i, w in enumerate(ws):
            cur.append(w)
            text = " ".join(x["w"] for x in cur)
            nxt = ws[i + 1]["w"] if i + 1 < len(ws) else ""
            small = norm(w["w"]) in {"a", "the", "to", "of", "is", "and", "in", "on", "but"}
            if re.search(r"[.,?!]$", w["w"]) or len(cur) == 3 or len(text) + 1 + len(nxt) > 17 or (len(cur) == 2 and not small and len(text) >= 11) or not nxt:
                rows.append({"in": cur[0]["s"], "end": cur[-1]["e"], "words": [(re.sub(r"[.,]$", "", x["w"]), x["gold"]) for x in cur]})
                cur = []
    for i, r in enumerate(rows):
        nx = rows[i + 1]["in"] if i + 1 < len(rows) else total
        r["out"] = min(nx, r["end"] + .35)
        r["text"] = " ".join(w for w, _ in r["words"])
    return rows


@functools.lru_cache(maxsize=400)
def plate(words, size, scale):
    """words: ((text, gold), ...) -> RGBA strip, drawn at `size` * scale."""
    f = ImageFont.truetype(FONT, int(size * scale))
    sp = f.getlength(" ")
    wd = sum(f.getlength(w) for w, _ in words) + sp * (len(words) - 1)
    pad = int(40 * scale)
    im = Image.new("RGBA", (int(wd) + 2 * pad, int(size * scale * 1.5) + 2 * pad))
    for layer in ("shadow", "text"):
        x = pad
        L = Image.new("RGBA", im.size)
        d = ImageDraw.Draw(L)
        for w, g in words:
            if layer == "shadow":
                d.text((x, pad + 7 * scale), w, font=f, fill=(0, 0, 0, 190), stroke_width=int(9 * scale), stroke_fill=(0, 0, 0, 190))
            else:
                d.text((x, pad), w, font=f, fill=GOLD if g else WHITE, stroke_width=max(1, int(6 * scale)), stroke_fill=INK)
            x += f.getlength(w) + sp
        if layer == "shadow":
            L = L.filter(ImageFilter.GaussianBlur(9 * scale))
        im = Image.alpha_composite(im, L)
    return im


def fit(words, size, k):
    while True:
        p = plate(words, size, k)
        if p.width <= 980 * k + 80 * k or size < 50:
            return size
        size -= 4


def main():
    a = argparse.ArgumentParser()
    a.add_argument("project"), a.add_argument("out")
    a.add_argument("--frames"), a.add_argument("--no-captions", action="store_true"), a.add_argument("--half", action="store_true")
    a.add_argument("--still", nargs=2, action="append")
    a = a.parse_args()
    F = f"{a.project}/film"
    sh = json.load(open(f"{F}/shots.json"))
    fps, total = sh["fps"], sh["total"]
    cfg = json.load(open(f"{F}/captions.json")) if os.path.exists(f"{F}/captions.json") else {}
    caps = chunks(json.load(open(f"{a.project}/vo/words.json"))["words"], json.load(open(f"{a.project}/pace.json")), cfg.get("replace", []), total / fps, cfg.get("breaks"))
    rows = {r["id"]: r for r in sh["shots"]}
    cards = []
    for c in cfg.get("cards", []):
        r = rows[c["shot"]]
        at = lambda v: v if isinstance(v, (int, float)) else next(w["t"] for w in r["words"] if norm(w["w"]) == norm(v))
        s0 = r["start"] / fps
        cards.append({**c, "t0": s0 + at(c["in"]), "t1": s0 + at(c["out"]) if c["out"] != "end" else s0 + r["frames"] / fps})
    W2, H2 = (W // 2, H // 2) if a.half else (W, H)
    k = W2 / W
    base = a.frames or f"{F}/out/frames"
    paths = []
    for r in sh["shots"]:
        have = sorted(glob.glob(f"{base}/{r['id']}/[0-9]*.png"))
        assert have, f"no frames for {r['id']}"
        idx = {int(os.path.basename(p)[:-4]): p for p in have}
        missing = [i for i in range(r["frames"]) if i not in idx]
        if missing:
            print(f"{r['id']}: {len(missing)} frames missing, nearest used")
        paths += [idx.get(i) or idx[min(idx, key=lambda j: abs(j - i))] for i in range(r["frames"])]

    def compose(f):
        t = f / fps
        im = Image.open(paths[f]).convert("RGB")
        if im.size != (W2, H2):
            im = im.resize((W2, H2), Image.LANCZOS)
        for c in cards:
            if c["t0"] - 1e-6 <= t < c["t1"] - 1e-6:                 # rounding once let a card run one frame past its cut
                if "count" in c:
                    x0, x1, suf = c["count"]
                    u = min(1, (t - c["t0"]) / max(.01, c.get("countS", 1.0)))
                    u = 1 - (1 - u) ** 2
                    tx = ((f"{round(x0 + (x1 - x0) * u)}{suf}", c.get("gold", True)),)
                else:
                    tx = tuple((w, c.get("gold", False)) for w in c["text"].split())
                p = plate(tx, fit(tx, c.get("size", 120), k), k)
                im.paste(p, ((W2 - p.width) // 2 + int(c.get("x", 0) * k), int(c["y"] * k - p.height / 2)), p)
        if not a.no_captions:
            for c in caps:
                if c["in"] <= t < c["out"]:
                    g = min(1, (t - c["in"]) * fps / 3)
                    z = round(.86 + .14 * (1 - (1 - g) ** 2), 2)
                    tx = tuple(c["words"])
                    p = plate(tx, fit(tx, 92, k), k)
                    if z < 1:
                        p = p.resize((int(p.width * z), int(p.height * z)), Image.BILINEAR)
                    im.paste(p, ((W2 - p.width) // 2, int(H2 * .78 - p.height / 2)), p)
                    break
        return im
    if a.still:
        for s, path in a.still:
            compose(min(total - 1, round(float(s) * fps))).save(path)
        return
    mix = f"{F}/out/mix.wav"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W2}x{H2}", "-r", str(fps), "-i", "-"]
    if os.path.exists(mix):
        cmd += ["-i", mix, "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "6000k", "-bufsize", "12000k", "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", "-t", str(total / fps), a.out]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    from concurrent.futures import ThreadPoolExecutor
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with ThreadPoolExecutor(8) as ex:
        for i in range(0, total, 48):
            for im in ex.map(compose, range(i, min(total, i + 48))):
                pr.stdin.write(im.tobytes())
    pr.stdin.close()
    assert pr.wait() == 0
    cuts = [round(r["start"] / fps, 3) for r in sh["shots"][1:]]
    facts = {"fps": fps, "kind": "explainer", "cuts": cuts,
             "captions": [{"in": round(c["in"], 3), "out": round(c["out"], 3), "text": c["text"]} for c in caps],
             "numbers": [{"text": f"{c['count'][1]}{c['count'][2]}", "in": round(c["t0"], 3), "next": round(c["t1"], 3), "key": True} for c in cards if "count" in c],
             "labels": [{"text": c["text"], "in": round(c["t0"], 3), "next": round(c["t1"], 3)} for c in cards if "text" in c],
             "keyed": cfg.get("keyed", [])}
    json.dump(facts, open(f"{F}/qa-facts.json", "w"), indent=1)
    print(a.out, f"{total / fps:.2f} s, {os.path.getsize(a.out) / 1e6:.1f} MB, {len(caps)} captions")


main()
