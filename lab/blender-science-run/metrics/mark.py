#!/usr/bin/env python3
"""Log the moment a phase starts; it ends at the next mark.  python3 mark.py SLUG PHASE
Phases: start research plan hooks lines review voice build draft fixes render mix checks deliver done"""
import json, os, sys, time
d = os.path.expanduser("~/Matt-Studio/video-editor/.venv/run4"); os.makedirs(d, exist_ok=True)
open(d + "/phases.jsonl", "a").write(json.dumps(dict(slug=sys.argv[1], phase=sys.argv[2], t=round(time.time(), 2), local=time.strftime("%F %T"))) + "\n")
