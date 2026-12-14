#!/usr/bin/env python3
"""Stand-in src/words.json from the script before the voice exists (label the film a stand-in).
Words at --wps (default: the profile's "Draft at N" pace, else 2.6), a longer pause after sentence ends.
Replace with align.py output once the voiceover exists, then `npm run build` re-times every scene.
  python3 standin_words.py script.txt [--wps 2.6]     (one spoken line per row; blank rows ignored)
"""
import argparse, json, os, re
ap = argparse.ArgumentParser(); ap.add_argument("script"); ap.add_argument("--wps", type=float); ap.add_argument("--out", default="src/words.json")
a = ap.parse_args()
wps = a.wps
if not wps:
    try: wps = float(re.search(r"Draft at (\d+(?:\.\d+)?)", open(os.path.expanduser("~/.video-script/profile.md")).read()).group(1))
    except Exception: wps = 2.6
out, t = [], 0.2
for line in [l.strip() for l in open(a.script, encoding="utf-8") if l.strip()]:
    for w in line.split():
        d = 1.0 / wps
        out.append({"w": w, "s": round(t, 3), "e": round(t + d * 0.85, 3)})
        t += d + (0.22 if re.search(r"[.!?]$", w) else 0.08 if w.endswith(",") else 0)
    t += 0.15
json.dump(out, open(a.out, "w"), indent=0)
json.dump([0.0] * (int(out[-1]["e"] * 30) + 120), open(os.path.join(os.path.dirname(a.out) or ".", "vo_env.json"), "w"))  # lib.ts voLevel()
print(f"{len(out)} words at {wps} w/s, last ends {out[-1]['e']}s -> {a.out} (stand-in)")
