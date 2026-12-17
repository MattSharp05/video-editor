#!/usr/bin/env python3
"""Exact token counts for one session from its own transcript, subagents included.  python3 tokens.py SESSION_UUID [--since EPOCH]"""
import collections, datetime, glob, json, os, sys
R = os.path.expanduser("~/Matt-Studio/.claude-config/projects/-Users-jdai2-Matt-Studio-video-editor/")
def count(uuid, since=0):
    best = {}
    files = [R + uuid + ".jsonl"] + glob.glob(R + uuid + "/subagents/**/*.jsonl", recursive=True)
    for f in files:
        for line in open(f, errors="replace"):
            if '"usage"' not in line: continue
            try: d = json.loads(line)
            except ValueError: continue
            m = d.get("message") or {}; u = m.get("usage")
            if d.get("type") != "assistant" or not u or m.get("model") == "<synthetic>": continue
            if since and datetime.datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).timestamp() < since: continue
            k = m["id"]
            if k not in best or u.get("output_tokens", 0) >= best[k][1].get("output_tokens", 0): best[k] = (m["model"], u)
    out = collections.defaultdict(collections.Counter)
    for mod, u in best.values():
        c = u.get("cache_creation") or {}
        out[mod].update(calls=1, input=u.get("input_tokens", 0), output=u.get("output_tokens", 0), cache_read=u.get("cache_read_input_tokens", 0),
            cache_write_5m=c.get("ephemeral_5m_input_tokens", 0), cache_write_1h=c.get("ephemeral_1h_input_tokens", 0))
    return {k: dict(v) for k, v in out.items()}, len(files) - 1
if __name__ == "__main__":
    since = float(sys.argv[sys.argv.index("--since") + 1]) if "--since" in sys.argv else 0
    r, n = count(sys.argv[1], since); print(json.dumps(dict(subagent_files=n, models=r), indent=1))
