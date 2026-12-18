#!/bin/zsh
# final.sh: full-size frames into $OUT (default out/frames; ONLY=s01,s02 limits the shots), resumable (finished frames kept).
# Turns are planned so each locked render stays under ~14 min: whole shots are packed together, long shots split into frame lists.
# Seconds per full-size frame = draft s/frame (third size, 10 samples) x 12 (measured 5.7-13.1 on s01-s07).
cd ${0:h}
export OUT=${OUT:-out/frames} ONLY=${ONLY:-}
python3 - > /tmp/sgc_final_plan.txt <<'E'
import json, os
spf = {}
for d in sorted(x for x in os.listdir("out") if x.startswith("draft_")):
    p = f"out/{d}/timing.jsonl"
    if os.path.exists(p):
        for l in open(p):
            r = json.loads(l); spf[r["shot"]] = r["s_per_frame"] * 12
if os.path.exists("out/frames/timing.jsonl"):                 # measured full-size seconds per frame win over the estimate
    for l in open("out/frames/timing.jsonl"):
        r = json.loads(l); spf[r["shot"]] = r["s_per_frame"] * 1.1
O = os.environ["OUT"]; ONLY = os.environ["ONLY"].split(",") if os.environ["ONLY"] else None
done = lambda s, f: os.path.exists(f"{O}/{s}/{f:04d}.png") and os.path.getsize(f"{O}/{s}/{f:04d}.png") > 1000
CAP = 14 * 60
pack, cost = [], 0
def flush():
    global pack, cost
    if pack:
        print(",".join(pack), "all")
    pack, cost = [], 0
for s in json.load(open("shots.json"))["shots"]:
    if ONLY and s["id"] not in ONLY:
        continue
    todo = [f for f in range(s["frames"]) if not done(s["id"], f)]
    if not todo:
        continue
    c = spf.get(s["id"], 6) * len(todo) + 20
    if len(todo) == s["frames"] and c <= CAP:
        if cost + c > CAP:
            flush()
        pack.append(s["id"]); cost += c
        continue
    flush()
    n = max(8, int(CAP / spf.get(s["id"], 6)))
    for i in range(0, len(todo), n):
        print(s["id"], ",".join(map(str, todo[i:i + n])))
flush()
E
cat /tmp/sgc_final_plan.txt | cut -c1-80
while read shots frames; do
  ./r.sh "final ${shots} ${frames[1,20]}" --shot $shots --frames $frames --resume --out $OUT
done < /tmp/sgc_final_plan.txt
