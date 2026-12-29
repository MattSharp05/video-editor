"""Builds kit.md and phone.html from kit.src.md, phone.src.html and ideas.json. Run: python3 build.py"""
import json, pathlib
here = pathlib.Path(__file__).parent
ideas = json.loads((here / "ideas.json").read_text())
order = ["Get the edge", "The role you want", "A better reader", "Your turn", "Self-tape life"]
assert all(i["theme"] in order for i in ideas)
out = []
for theme in order:
    out += [f"### {theme}", "", "| # | Hook | Point | Best format | Evidence | Rating |", "|---|---|---|---|---|---|"]
    for i in (x for x in ideas if x["theme"] == theme):
        links = " · ".join(f"[{a}]({b})" for a, b in i["src"])
        out.append(f"| {i['n']} | **{i['hook']}** | {i['point']} | {i['format']} | {i['why']} {links} | {i['rating']} |")
    out.append("")
md = (here / "kit.src.md").read_text().replace("{{COUNT}}", str(len(ideas))).replace("{{IDEAS}}", "\n".join(out).strip())
(here / "kit.md").write_text(md)
page = (here / "phone.src.html").read_text().replace("{{COUNT}}", str(len(ideas)))
(here / "phone.html").write_text(page.replace("/*IDEAS*/[]", json.dumps(ideas, ensure_ascii=False).replace("</", "<\\/")))
print(len(ideas), "ideas")
