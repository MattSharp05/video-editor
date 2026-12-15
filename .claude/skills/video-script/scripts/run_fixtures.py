#!/usr/bin/env python3
"""Planted-error fixtures for the script checks (Explainer Playbook ch 9; Matthew 2026-12-13: run whenever a skill
or check changes; a missed catch blocks the change).

Each folder in fixtures/ (except judgement/) is a small project: pace.json and, as the case needs, plan.json,
research.json, hooks.json, lexicon.json. Its expected.json says what qa.py --stage script must report:
  {"fail": ["facts.claims"], "warn": ["plan.facts"], "planted": "what was planted"}
"fail" lists every check that must fail, and no other check may fail (a planted case catches exactly its error;
the clean case has "fail": []). "warn" lists checks that must at least warn. Every case runs at 2.7 words/s so
the profile can't change the timing.

The judgement fixtures (fixtures/judgement/*.md: the researcher and the script reviewer) need a fresh agent; this
runner only lists them.

Usage
  python3 .claude/skills/video-script/scripts/run_fixtures.py [--only case,case] [-v]
Exit status 1 when any expected failure or warning is missed, or a check fails that wasn't planted.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "..", "fixtures")
QA = os.path.join(HERE, "qa.py")
WPS = "2.7"


def run_case(path, verbose):
    exp = json.load(open(os.path.join(path, "expected.json"), encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        report = os.path.join(tmp, "qa.json")
        r = subprocess.run([sys.executable, QA, "--project", path, "--stage", "script", "--wps", WPS,
                            "--report", report], capture_output=True, text=True)
        if verbose:
            print(r.stdout)
        if not os.path.exists(report):
            return [f"qa.py wrote no report (exit {r.returncode}): {(r.stderr or r.stdout).strip()[-300:]}"], exp
        checks = json.load(open(report, encoding="utf-8"))["checks"]
    status = {}
    for c in checks:  # a check id can appear once; keep the worst if repeated
        order = {"pass": 0, "warn": 1, "fail": 2}
        if order[c["status"]] >= order.get(status.get(c["id"]), -1):
            status[c["id"]] = c["status"]
    notes = {c["id"]: c.get("note", "") for c in checks}
    problems = []
    for cid in exp.get("fail", []):
        if status.get(cid) != "fail":
            problems.append(f"missed: {cid} should fail, got {status.get(cid, 'no record')}")
    for cid in exp.get("warn", []):
        if status.get(cid) not in ("warn", "fail"):
            problems.append(f"missed: {cid} should warn, got {status.get(cid, 'no record')}")
    for cid, st in status.items():
        if st == "fail" and cid not in exp.get("fail", []):
            problems.append(f"unexpected fail: {cid} ({notes.get(cid, '')[:120]})")
    if (r.returncode == 1) != bool(exp.get("fail")):
        problems.append(f"exit status {r.returncode} (expected {1 if exp.get('fail') else 0})")
    return problems, exp


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--only", help="comma-separated case names")
    ap.add_argument("-v", "--verbose", action="store_true", help="print each qa.py run")
    a = ap.parse_args()
    only = set(a.only.split(",")) if a.only else None
    cases = sorted(d for d in os.listdir(FIXTURES)
                   if os.path.isdir(os.path.join(FIXTURES, d)) and d != "judgement"
                   and os.path.exists(os.path.join(FIXTURES, d, "expected.json")))
    bad = 0
    for name in cases:
        if only and name not in only:
            continue
        problems, exp = run_case(os.path.join(FIXTURES, name), a.verbose)
        want = ", ".join(exp.get("fail", [])) or "no fail"
        print(f"{'ok  ' if not problems else 'MISS'}  {name:<20} expects {want}")
        for p in problems:
            print(f"      {p}")
        bad += bool(problems)
    judge = os.path.join(FIXTURES, "judgement")
    if os.path.isdir(judge) and not only:
        print("judgement fixtures (run by a fresh agent, not here): "
              + ", ".join(sorted(f for f in os.listdir(judge) if f.endswith(".md"))))
    print(f"\n{bad} case(s) missed." if bad else "\nall fixtures behave as expected.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
