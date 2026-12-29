"""Builds each script.md, pace.json (voice videos) and phone.html from scripts.json. Run: python3 build.py"""
import base64, json, pathlib
here = pathlib.Path(__file__).parent
S = json.loads((here / "scripts.json").read_text())
for s in S:
    d = here / s["slug"]; d.mkdir(exist_ok=True)
    md = [f"# {s['title']}", "", f"**Draft for Matthew's approval.** {s['format']} · {s['length']} · Sells: {s['sells']}", "",
          f"**Look and sound:** {s['look']}", "", "| Time | Spoken line | On-screen text | What the viewer sees | Capture |", "|---|---|---|---|---|"]
    if s["kind"] == "carousel": md[-2] = "| Slide | Spoken line | On-screen text | What the viewer sees | Capture |"
    md += ["| " + " | ".join(r[:3] + [(r[5] + (" speaks. " if r[5] != "You" else " say it. ") if len(r) > 5 else "") + r[3], r[4]]) + " |" for r in s["rows"]]
    md += ["", "**Other openings:** " + " · ".join(s["alts"]), "", "**Post caption:** " + s["caption"], "", "**Notes**"] + ["- " + n for n in s["notes"]]
    (d / "script.md").write_text("\n".join(md) + "\n")
    if s["kind"] == "voice":
        rows = [r for r in s["rows"]]; lines = []
        for i, r in enumerate(rows, 1):
            if not r[1]: continue
            a, b = map(float, r[0].split("-"))
            lines.append({"id": str(i), "text": r[1], "caption": r[1], "start": a, "end": b, "ideas": 0 if r[1].endswith("?") or len(r[1].split()) < 5 else 1,
                          "role": "hook" if i == 1 else "signoff" if i == len(rows) else "payoff" if i == s.get("payoff", len(rows) - 1) else "rest" if len(r[1].split()) < 5 else "mechanism", "card": r[2]})
        (d / "pace.json").write_text(json.dumps({"target_s": float(rows[-1][0].split("-")[1]), "explainer": False, "lines": lines,
            "loops": [{"kind": "big", "opens": "1", "closes": str(len(rows) - 1)}]}, indent=1))
page = here / "phone.src.html"
if page.exists():
    clips = here.parents[2] / "lab/voice-picker/library/samples"
    t = page.read_text()
    for k in ("design-f2", "r3-m06"): t = t.replace("{{%s}}" % k, base64.b64encode((clips / k / "read-today.mp3").read_bytes()).decode())
    (here / "phone.html").write_text(t.replace("/*S*/[]", json.dumps(S, ensure_ascii=False).replace("</", "<\\/")))
