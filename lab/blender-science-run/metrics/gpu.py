#!/usr/bin/env python3
"""Run one command under the shared GPU lock and log exact times and resources.
  python3 gpu.py SLUG LABEL -- command args...
Same lock file as `lockf -k .venv/gpu.lock`, so both queue together. Log: ~/Matt-Studio/video-editor/.venv/run4/gpu.jsonl"""
import fcntl, json, os, resource, subprocess, sys, time
HOME = os.path.expanduser("~/Matt-Studio/video-editor/.venv")
i = sys.argv.index("--"); slug, label = sys.argv[1], " ".join(sys.argv[2:i]); cmd = sys.argv[i + 1:]
os.makedirs(HOME + "/run4", exist_ok=True)
f = open(HOME + "/gpu.lock", "a"); t0 = time.time(); fcntl.flock(f, fcntl.LOCK_EX); t1 = time.time()
code = None
try:
    code = subprocess.call(cmd)
finally:
    t2 = time.time(); r = resource.getrusage(resource.RUSAGE_CHILDREN)
    with open(HOME + "/run4/gpu.jsonl", "a") as o:
        o.write(json.dumps(dict(slug=slug, label=label, asked=round(t0, 2), start=round(t1, 2), end=round(t2, 2), wait_s=round(t1 - t0, 2),
            run_s=round(t2 - t1, 2), cpu_s=round(r.ru_utime + r.ru_stime, 2), peak_mb=round(r.ru_maxrss / 1048576), exit=code)) + "\n")
sys.exit(code)
