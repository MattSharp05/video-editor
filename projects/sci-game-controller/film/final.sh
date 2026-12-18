#!/bin/zsh
# final.sh: full-size frames into out/frames, resumable (finished frames kept).
# Turns are planned so each locked render stays under ~13 min: whole shots are packed together, long shots split into frame lists.
# Seconds per full-size frame = draft s/frame (third size, 10 samples) x 14, measured on s14 (0.30 draft -> 4.31 full).
cd ${0:h}
python3 - > /tmp/sgc_final_plan.txt <<'E'
import json, os
spf = {}
for d in sorted(x for x in os.listdir("out") if x.startswith("draft_")):
    p = f"out/{d}/timing.jsonl"
    if os.path.exists(p):
        for l in open(p):
            r = json.loads(l); spf[r["shot"]] = r["s_per_frame"] * 14
done = lambda s, f: os.path.exists(f"out/frames/{s}/{f:04d}.png") and os.path.getsize(f"out/frames/{s}/{f:04d}.png") > 1000
CAP = 13 * 60
pack, cost = [], 0
def flush():
    global pack, cost
    if pack:
        print(",".join(pack), "all")
    pack, cost = [], 0
for s in json.load(open("shots.json"))["shots"]:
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
  ./r.sh "final ${shots} ${frames[1,20]}" --shot $shots --frames $frames --resume --out out/frames
done < /tmp/sgc_final_plan.txt
