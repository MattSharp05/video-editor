#!/usr/bin/env python3
"""Log this Mac's load every 10 s until .venv/run4/STOP exists (or 36 h; first argument: hours). Read-only apart from its log.
One line: time, whole-machine watts, GPU % and GPU joules since the last line, CPU load, memory used, disk free."""
import json, os, re, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import power
D = os.path.expanduser("~/Matt-Studio/video-editor/.venv/run4"); os.makedirs(D, exist_ok=True)
run = lambda *a: subprocess.run(a, capture_output=True, text=True).stdout
chip, smc = power.Chip(), power.SMC(); t_end = time.time() + float(sys.argv[1] if len(sys.argv) > 1 else 36) * 3600; last = time.time()
PAGE = int(run("sysctl", "-n", "hw.pagesize"))
open(D + "/sampler.pid", "w").write(str(os.getpid()))
while time.time() < t_end and not os.path.exists(D + "/STOP"):
    w = []
    for _ in range(5): w.append(smc.watts()); time.sleep(1.9)
    now = time.time(); e = chip.read(); vm = run("vm_stat")
    pg = lambda k: int(re.search(k + r":\s+(\d+)", vm).group(1))
    used = (pg("Anonymous pages") + pg("Pages wired down") + pg("Pages occupied by compressor")) * PAGE / 2**30
    g = re.search(r'"Device Utilization %"=(\d+)', run("ioreg", "-r", "-d", "1", "-w", "0", "-c", "IOAccelerator"))
    rec = dict(t=round(now, 1), dt=round(now - last, 2), watts=round(sum(w) / 5, 2), gpu_pct=int(g.group(1)) if g else None,
        gpu_j=round(e.get("GPU Energy", 0), 1), load1=round(os.getloadavg()[0], 2), mem_gb=round(used, 1), disk_free_gb=round(shutil.disk_usage(D).free / 1e9, 1))
    open(D + "/samples.jsonl", "a").write(json.dumps(rec) + "\n"); last = now
