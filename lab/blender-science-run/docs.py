"""Tables for a film's docs, built from its files.  docs.py projects/<slug>
Writes sources.md from research.json (claims used in pace.json first) and stills/direction.md + stills/render-times.md,
which brief.md includes by copy: `docs.py projects/<slug> --brief` replaces the blocks between <!--direction--> and
<!--times--> markers in brief.md."""
import json, os, re, sys
P = sys.argv[1]
J = lambda f: json.load(open(f"{P}/{f}"))
R, pace, D, S = J("research.json"), J("pace.json"), J("vo/direction.json"), J("film/shots.json")
used = [c for l in pace["lines"] for c in l.get("claims", [])]
src = [f"# Sources: {R['topic']}", "", f"Researched {R['researched']} by a fresh agent; quotes checked as noted in brief.md. `used` = the line that says it.", ""]
rows = sorted([c for c in R["claims"] if c.get("approved")], key=lambda c: (c["id"] not in used, c["id"]))
for c in rows:
    ls = [l["id"] for l in pace["lines"] if c["id"] in l.get("claims", [])]
    s2 = c.get("second_source") or {}
    src += [f"## {c['id']} {'(used: line ' + ', '.join(ls) + ')' if ls else '(not used)'}", c["claim"], "",
            f"- \"{c['quote']}\" ({c['source']})"]
    if isinstance(s2, dict) and s2.get("url"):
        src.append(f"- \"{s2.get('quote', '')}\" ({s2.get('title', '')}, {s2['url']})")
    if c.get("caveat") and c["caveat"] != "none":
        src.append(f"- Caveat: {c['caveat']}")
    src.append("")
open(f"{P}/sources.md", "w").write("\n".join(src))
dt = ["| # | Tone | Role | Line | Stress | Direction | Speed | Pause before / after (s) | Length (s) | wpm | Heard right |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for l in D["lines"]:
    dt.append(f"| {l['id']} | {l['tone']} | {l['role']} | {l['text']} | {', '.join(l['stress'])} | {l['direction']} | {l['speed']} | {l['pauseBeforeS']} / {l['pauseAfterS']} | {l['seconds']} | {l['wpm']} | {'yes' if l['wordsOk'] else 'NO'} |")
tt = []
tf = f"{P}/film/out/frames/timing.jsonl"
if os.path.exists(tf):
    agg = {}
    for x in open(tf):
        x = json.loads(x)
        a = agg.setdefault(x["shot"], {"engine": x["engine"], "samples": x["samples"], "n": 0, "t": 0.0, "b": 0.0})
        a["n"] += x["frames"]; a["t"] += x["total_s"] - x["build_s"]; a["b"] = x["build_s"]
    tt = ["| Shot | Engine | Samples | Frames rendered | s/frame | Scene build (s) | Minutes |", "|---|---|---|---|---|---|---|"]
    tot = 0
    for r in S["shots"]:
        a = agg.get(r["id"])
        if a:
            tot += a["t"] + a["b"]
            tt.append(f"| {r['id']} | {a['engine']} | {a['samples']} | {a['n']} | {a['t'] / a['n']:.2f} | {a['b']:.1f} | {(a['t'] + a['b']) / 60:.1f} |")
    tt.append(f"| **All** | | | {sum(a['n'] for a in agg.values())} | {sum(a['t'] for a in agg.values()) / sum(a['n'] for a in agg.values()):.2f} | | **{tot / 60:.0f}** |")
if "--brief" in sys.argv:
    b = open(f"{P}/brief.md").read()
    for k, v in (("direction", dt), ("times", tt)):
        b = re.sub(rf"<!--{k}-->.*?<!--/{k}-->", lambda m: f"<!--{k}-->\n" + "\n".join(v) + f"\n<!--/{k}-->", b, flags=re.S)
    open(f"{P}/brief.md", "w").write(b)
print(len(rows), "claims;", len(used), "cited")
