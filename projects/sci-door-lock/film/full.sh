#!/bin/zsh
# full.sh: final frames at full size, shots batched into ~12-minute logged GPU calls (2.5 s/frame), resumable
cd ${0:h}
groups=($(python3 - <<'Q'
import json, os
g, cur, n = [], [], 0
for r in json.load(open('shots.json'))['shots']:
    done = len([f for f in os.listdir(f"out/frames/{r['id']}") if f.endswith('.png')]) if os.path.isdir(f"out/frames/{r['id']}") else 0
    left = r['frames'] - done
    if left <= 0: continue
    if cur and n + left > 290: g.append(','.join(cur)); cur, n = [], 0
    cur.append(r['id']); n += left
if cur: g.append(','.join(cur))
print(' '.join(g))
Q
))
for s in $groups; do ./b.sh final scenes.py $s all 100 0 out/frames --resume; done
