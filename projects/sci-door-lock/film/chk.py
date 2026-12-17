"""chk.py RESEARCH DIR: is each quote's core in the downloaded source text?"""
import json, re, sys, html, glob, os
from pypdf import PdfReader
d = json.load(open(sys.argv[1])); D = sys.argv[2]
n = lambda s: re.sub(r"[^a-z0-9]", "", html.unescape(re.sub(r"<[^>]+>", " ", s)).lower())
T = {}
for p in glob.glob(D + "/*"):
    T[os.path.basename(p)] = n(" ".join((x.extract_text() or "") for x in PdfReader(p).pages) if p.endswith("pdf") else open(p, errors="ignore").read())
print({k: len(v) for k, v in T.items()})
for c in d["claims"]:
    hit = []
    for part in re.split(r"\[\.\.\.\]", c["quote"]):
        q = n(part); 
        hit.append([k for k, v in T.items() if q and q in v])
    print(c["id"], hit)
