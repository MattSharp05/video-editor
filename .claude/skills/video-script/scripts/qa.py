#!/usr/bin/env python3
"""Measured pacing, timing and sync checks for a video (Explainer Playbook ch 2, "measure with code,
judge with Claude"). Writes qa-report.json: one record per check,
{id, category, status: pass|warn|fail, measured, threshold, note?}. Exit status 1 when any check fails.

Two stages:
  --stage script   before the voice exists: line times estimated at the profile's pace. Reads
                   pace.json (the lines, each tagged with its idea units, and the loops) and hooks.json,
                   then the script checks in script_checks.py (explanation order, spoken vs caption
                   text, ear rules, claim ids, the fact plan) on research.json, plan.json and the
                   lexicons (brand: profiles/lexicons/<pace.brand>.json, --lexicon, the project's
                   lexicon.json). Formats: references/order.md, research.md, plan.md, ear-rules.md.
  --stage render   after the render: the real word timings (film/src/words.json), the sound cues
                   (film/sound/cues.json), the render (renders/final.mp4) and film/qa-facts.json
                   (cuts, on-screen numbers, word-keyed animations, captions, sensitive spans), then the checks in
                   render_checks.py (transcript, music gap from the stems, effects off key words, dead air,
                   frame 0, flicker, sfx rights; --draft, --kind, --stem-voice, --stem-music).
pace.json is required. A missing qa-facts.json or cues.json is a warn record (inputs.qaFacts / inputs.cues; the
film template writes both on build); other missing inputs are skipped with a note.

pace.json (written with the script; references/pacing.md):
  {"target_s": 40, "structure": "misconception-correction-demo", "brand": "coding-journey",
   "lines": [{"id": "1", "text": "spoken form", "caption": "digits ok", "ideas": 2, "role": "hook",
              "claims": ["F01"], "card": "frame-0 card"},
             {"id": "6", "text": "...", "ideas": 0, "role": "mechanism", "link": "L2"}],
   roles: hook, misconception, parts, mechanism, evidence, limit, payoff, signoff (in that order),
   rest (anywhere), candidate (question structure); "myth": true marks a hook that names the myth
   "loops": [{"kind": "big", "opens": "1", "closes": "8"},
             {"kind": "mid", "opens": "4", "closes": "5"}]}
qa-facts.json (written by the film from its timeline; every key optional; times in seconds):
  {"fps": 30, "cuts": [12.3], "numbers": [{"text": "90%", "in": 12.4, "next": 13.9, "key": true}],
   "keyed": [{"at": 6.02, "word": "acid", "after": 5.0, "what": "acid tint"}],
   "captions": [{"in": 1.2, "out": 3.0, "text": "This road looks solid"}], "sensitive": [[20.0, 25.0]],
   "labels": [{"text": "cold air", "in": 3.0, "next": 4.6}], "holds": [[30.0, 31.0]], "key_words": [{"word": "tides"}],
   "kind": "explainer", "draft": false}   (labels, holds, key_words, kind, draft: optional, read by the render checks)
cues.json rows: {"t", "src", "note"}; add "word" (and "after") to a sound keyed to a word, "bed": true
to a bed (a note naming a bed, ambience or "whole film" counts too).

Usage
  python3 .claude/skills/video-script/scripts/qa.py --project projects/x --stage script
  python3 .claude/skills/video-script/scripts/qa.py --project projects/x --stage render [--video f.mp4]
"""

import argparse
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import script_checks  # noqa: E402  (the script-stage checks: order, spoken form, claims, plan)
import render_checks  # noqa: E402  (the render-stage checks: transcript, mix, dead air, frame 0, flicker, rights)

PROFILE = os.path.expanduser("~/.video-script/profile.md")

# Thresholds (references/pacing.md says where each comes from).
WPM_SEG_WARN, WPM_SEG_FAIL = 170, 180          # a line: the book's ceiling is 170; we fail above 180 until
                                               # the hand-run videos calibrate it (our voices ran 180-245)
WPM_SLOW, WPM_SLOW_Q = 130, 120                # statements / questions, sign-offs and payoffs
WPM_ALL = (150, 165)                           # whole voice
DENSITY_SOFT, DENSITY_HARD = 3.0, 5.0          # idea units per 10 s
REST_EVERY = 15.0                              # s: a line of <= 1 idea unit in every window after the hook
LOOP_FAIL, LOOP_PASS = 0.60, 0.70              # payoff start as a share of the length
HOOK_END = 3.0                                 # s: first sentence finished (a warning; Matthew 2026-12-13)
LAST_WORD_GAP = 0.3                            # s after the last word
HOLD = render_checks.HOLD_S                    # s an on-screen label or number stays before the next element
MIN_SCENE = 1.0                                # s between cuts
KEY_WARN, KEY_FAIL = 3, 6                      # frames between a keyed event and its word
SFX_PER_S = render_checks.SFX_PER_S            # one-shots in any 1 s
SFX_DENSITY = render_checks.SFX_DENSITY        # one-shots per 10 s on average, by film kind (--kind)
WHOOSH_LEAD = 4                                # frames a transition whoosh starts before the cut
TOTAL_SLACK = 0.15                             # share off the target length

SENT_RE = re.compile(r"[^.!?]+(?:[.!?]+|$)")
WORD_RE = re.compile(r"[A-Za-z0-9$%'’.,-]*[A-Za-z0-9%]")


def words(text):
    return WORD_RE.findall(text or "")


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


def read_wps(arg):
    if arg:
        return arg, "--wps"
    try:
        m = re.search(r"Draft at (\d+(?:\.\d+)?)", open(PROFILE, encoding="utf-8").read())
        if m:
            return float(m.group(1)), "profile"
    except OSError:
        pass
    return script_checks.DEFAULT_WPS, "default"


def load(path):
    if path and os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return None


class Report:
    def __init__(self):
        self.checks = []

    def add(self, cid, category, status, measured, threshold, note=None):
        r = {"id": cid, "category": category, "status": status, "measured": measured,
             "threshold": threshold}
        if note:
            r["note"] = note[:300]
        self.checks.append(r)

    def worst(self, *statuses):
        order = {"pass": 0, "warn": 1, "fail": 2}
        return max(statuses, key=lambda s: order[s]) if statuses else "pass"


def fmt(t):
    return f"{t:.1f}s"


# ───────────────────────────── line timing ─────────────────────────────

def estimate_lines(lines, wps, gap=0.35):
    """Script stage: each line's start and end at the speaking pace, with a short gap between lines."""
    t, out = 0.2, []
    for ln in lines:
        d = len(words(ln["text"])) / wps
        out.append((t, t + d))
        t += d + gap
    return out


def measure_lines(lines, W, starts=None):
    """Render stage: each line's start and end from words.json (vo/line_starts.json when present)."""
    toks = [norm(w["w"]) for w in W]
    spans, ptr = [], 0
    for i, ln in enumerate(lines):
        lt = [norm(x) for x in words(ln["text"]) if norm(x)]
        if starts and i < len(starts):
            s = starts[i]
            j = next((k for k, w in enumerate(W) if w["s"] >= s - 0.05), len(W))
        else:
            j = None
            for k in range(ptr, len(toks)):
                if lt and toks[k:k + 2] == lt[:2]:
                    j = k
                    break
            if j is None:
                j = ptr
        spans.append(j)
        ptr = max(ptr, j + max(1, len(lt) - 2))
    out = []
    for i, j in enumerate(spans):
        nxt = spans[i + 1] if i + 1 < len(spans) else len(W)
        nxt = max(nxt, j + 1)
        seg = W[j:nxt] or W[-1:]
        out.append((seg[0]["s"], seg[-1]["e"]))
    return out


def sentences_from_words(W):
    """Sentences as (start, end, text, n_words) from punctuation in words.json."""
    out, cur = [], []
    for w in W:
        cur.append(w)
        if re.search(r"[.!?][\"”')]*$", w["w"]):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return [(s[0]["s"], s[-1]["e"], " ".join(w["w"] for w in s), len(s)) for s in out]


# ───────────────────────────── checks ─────────────────────────────

def check_lines(rep, pace):
    lines = pace.get("lines") or []
    untagged = [ln.get("id") for ln in lines if not isinstance(ln.get("ideas"), (int, float))]
    rep.add("pace.units", "pacing", "warn" if untagged or not lines else "pass",
            f"{len(lines)} lines, {len(lines) - len(untagged)} tagged",
            "every line tags its idea units",
            f"untagged: {', '.join(map(str, untagged))}" if untagged else None)
    return lines


def check_density(rep, lines, spans, length):
    """Idea units per 10 s, each line's units spread evenly over its span; 10 s windows every 0.5 s."""
    if length <= 0 or not lines:
        return
    def units_in(a, b):
        u = 0.0
        for ln, (s, e) in zip(lines, spans):
            n = ln.get("ideas") or 0
            if n and e > s:
                u += n * max(0.0, min(b, e) - max(a, s)) / (e - s)
        return u
    win = min(10.0, length)
    peaks = []
    t = 0.0
    while t + win <= length + 1e-6:
        peaks.append((units_in(t, t + win) * 10.0 / win, t))
        t += 0.5
    peak, at = max(peaks)
    total = sum(ln.get("ideas") or 0 for ln in lines)
    avg = total / length * 10
    status = "fail" if peak > DENSITY_HARD else "warn" if peak > DENSITY_SOFT + 1.0 else "pass"
    rep.add("pace.density", "pacing", status,
            f"peak {peak:.1f}/10 s at {fmt(at)}–{fmt(at + win)}, average {avg:.1f}",
            f"≤ {DENSITY_HARD:.0f} per 10 s (aim ~{DENSITY_SOFT:.0f})",
            "split the line, move a unit into the picture, or cut it" if status != "pass" else None)


def check_rest(rep, lines, spans, length):
    """After the hook, every 15 s holds a line of at most one idea unit (a turn, a held picture)."""
    if not lines:
        return
    hook_end = spans[0][1]
    rests = [s for ln, (s, e) in zip(lines[1:], spans[1:]) if (ln.get("ideas") or 0) <= 1]
    marks = [hook_end] + rests + [length]
    longest, at = 0.0, hook_end
    for a, b in zip(marks, marks[1:]):
        if b - a > longest:
            longest, at = b - a, a
    rep.add("pace.rest", "pacing", "warn" if longest > REST_EVERY + 0.5 else "pass",
            f"longest stretch without a rest {longest:.1f}s (from {fmt(at)})",
            f"a line of ≤ 1 idea unit every {REST_EVERY:.0f} s after the hook",
            "add a turn or a held picture before the densest stretch" if longest > REST_EVERY + 0.5 else None)


def check_loops(rep, pace, lines, spans, length, hooks):
    ids = [str(ln.get("id")) for ln in lines]
    loops = pace.get("loops") or []
    big = next((lp for lp in loops if lp.get("kind") == "big"), None)
    payoff = str(big["closes"]) if big and big.get("closes") is not None else next(
        (str(ln.get("id")) for ln in lines if ln.get("role") == "payoff"), None)
    if hooks and isinstance(hooks.get("selected"), dict):
        sel = hooks["selected"].get("verbal")
        promise = next((v.get("promise") for v in hooks.get("verbal", []) if v.get("id") == sel), None)
        if promise and payoff and promise.strip() and promise not in " ".join(
                ln["text"] for ln in lines if str(ln.get("id")) == payoff):
            rep.add("pace.promise", "pacing", "warn", f"payoff line {payoff}",
                    "the payoff line delivers the chosen hook's promise",
                    f"hooks.json promise: \"{promise[:80]}\"")
    if payoff not in ids:
        rep.add("pace.loop", "pacing", "fail", "no payoff line", "a big loop that closes after 60%",
                "name the payoff: loops[kind=big].closes or a line with role payoff")
        return
    role = lines[ids.index(payoff)].get("role")
    if big and role and role != "payoff" and any(ln.get("role") == "payoff" for ln in lines):
        rep.add("pace.loopRole", "pacing", "warn", f"big loop closes on line {payoff} ({role})",
                "the big loop closes on the payoff line",
                "the answer comes before the payoff: move it, or point loops[big].closes at the payoff")
    start = spans[ids.index(payoff)][0]
    share = start / length if length else 0
    status = "fail" if share < LOOP_FAIL else "warn" if share < LOOP_PASS else "pass"
    rep.add("pace.loop", "pacing", status, f"payoff (line {payoff}) starts at {fmt(start)} = {share:.0%}",
            f"after {LOOP_FAIL:.0%}, ideally the final {1 - LOOP_PASS:.0%}",
            "move the answer later or cut what follows it" if status != "pass" else None)
    mid = [lp for lp in loops if lp.get("kind") != "big"]
    ok = False
    for lp in mid:
        if str(lp.get("opens")) in ids:
            s = spans[ids.index(str(lp["opens"]))][0] / length if length else 0
            ok = ok or (1 / 3 - 0.1) <= s <= (2 / 3)
    rep.add("pace.midLoop", "pacing", "pass" if ok else "warn",
            f"{len(mid)} smaller loop(s)" + ("" if ok else ", none opening in the middle third"),
            "a smaller question opens in the middle third")


def check_first_sentence(rep, end, text):
    rep.add("hook.firstSentence", "pacing", "warn" if end > HOOK_END else "pass",
            f"ends at {fmt(end)}", f"by {HOOK_END:.0f} s", f"\"{text[:60]}\"" if end > HOOK_END else None)


def check_total(rep, pace, length, label="length"):
    target = pace.get("target_s")
    if not isinstance(target, (int, float)) or target <= 0:
        return
    off = abs(length - target) / target
    rep.add("timing.total", "timing", "warn" if off > TOTAL_SLACK else "pass",
            f"{label} {fmt(length)}", f"{target:.0f} s ± {TOTAL_SLACK:.0%}")


def check_wpm(rep, W, lines, spans):
    speech = W[-1]["e"] - W[0]["s"]
    wpm = len(W) / speech * 60 if speech > 0 else 0
    lo, hi = WPM_ALL
    st = "fail" if wpm > 175 else "pass" if lo <= wpm <= hi else "warn"
    rep.add("pace.overallWpm", "pacing", st, f"{wpm:.0f} wpm ({len(W)} words in {speech:.1f}s)",
            f"{lo}–{hi} wpm")
    # One segment per line (the book's segments are a scene's narration, 2–8 s): words as spoken ÷ time.
    fails, warns, rates = [], [], []
    for ln, (s, e) in zip(lines, spans):
        n = sum(1 for w in W if s - 1e-6 <= w["s"] < e)
        if n < 4 or e <= s:
            continue
        r = n / (e - s) * 60
        rates.append(r)
        slow_ok = ln["text"].rstrip(" \"”')").endswith("?") or ln.get("role") in ("payoff", "signoff", "rest")
        tag = f"line {ln.get('id')} {r:.0f} wpm"
        if r > WPM_SEG_FAIL:
            fails.append(tag)
        elif r > WPM_SEG_WARN:
            warns.append(tag)
        elif r < (WPM_SLOW_Q if slow_ok else WPM_SLOW):
            warns.append(tag + " (slow)")
    st = "fail" if fails else "warn" if warns else "pass"
    rep.add("pace.segmentWpm", "pacing", st,
            f"{min(rates):.0f}–{max(rates):.0f} wpm across {len(rates)} lines" if rates else "no lines",
            f"{WPM_SLOW}–{WPM_SEG_WARN}, fail above {WPM_SEG_FAIL} (questions, payoff, sign-off ≥ {WPM_SLOW_Q})",
            "; ".join(fails + warns) or None)


def check_last_word(rep, W, total):
    gap = total - W[-1]["e"]
    rep.add("timing.lastWord", "timing", "fail" if gap < LAST_WORD_GAP else "pass",
            f"\"{W[-1]['w']}\" ends {fmt(W[-1]['e'])}, {gap:.2f}s before the end",
            f"≥ {LAST_WORD_GAP} s")


def word_at(W, word, after=0.0):
    """Start of the first word matching `word` (one or more words) at or after `after`."""
    p = [norm(x) for x in word.split()]
    toks = [norm(w["w"]) for w in W]
    for i in range(len(toks) - len(p) + 1):
        if W[i]["s"] >= after - 1e-6 and toks[i:i + len(p)] == p:
            return W[i]["s"]
    return None


def check_cuts(rep, W, cuts, fps, total, source):
    if not cuts:
        rep.add("timing.boundaries", "timing", "pass", "no cuts", "cuts fall between words")
        return
    inside = []
    tol = 2 / fps
    for c in cuts:
        for w in W:
            if w["s"] + tol < c < w["e"] - tol:
                inside.append(f"{fmt(c)} inside \"{w['w']}\"")
                break
    sent_ends = [e for s, e, _, _ in sentences_from_words(W)]
    mid_clause = [c for c in cuts if not inside and sent_ends and
                  min(abs(c - e) for e in sent_ends) > 0.6 and
                  not any(w["e"] <= c <= w2["s"] and w2["s"] - w["e"] >= 0.25 for w, w2 in zip(W, W[1:]))]
    st = "fail" if inside else "warn" if mid_clause else "pass"
    rep.add("timing.boundaries", "timing", st, f"{len(cuts)} cuts ({source})",
            "on a sentence boundary or a pause, never inside a word",
            "; ".join(inside + [f"{fmt(c)} mid-clause" for c in mid_clause]) or None)
    marks = [0.0] + sorted(cuts) + [total]
    short = [(a, b) for a, b in zip(marks, marks[1:]) if b - a < MIN_SCENE]
    rep.add("timing.minScene", "timing", "warn" if short else "pass",
            f"shortest shot {min(b - a for a, b in zip(marks, marks[1:])):.2f}s", f"≥ {MIN_SCENE} s",
            "; ".join(f"{fmt(a)}–{fmt(b)}" for a, b in short) or None)


def check_holds(rep, numbers, labels=None):
    items = list(numbers or []) + list(labels or [])
    if not items:
        return
    bad = []
    for n in items:
        held = (n.get("next") or 0) - (n.get("in") or 0)
        if held < HOLD - 1e-6:
            bad.append(f"\"{n.get('text')}\" at {fmt(n.get('in', 0))} held {held:.2f}s")
    rep.add("timing.hold", "timing", "warn" if bad else "pass",
            f"{len(numbers or [])} on-screen numbers, {len(labels or [])} labels",
            f"≥ {HOLD} s before the next element", "; ".join(bad) or None)


def check_keyed(rep, W, keyed, cues, fps):
    rows = [dict(k, kind="picture") for k in keyed or []]
    rows += [{"at": c["t"], "word": c["word"], "after": c.get("after", 0.0), "what": c.get("note", c.get("src")),
              "kind": "sound"} for c in cues or [] if c.get("word")]
    if not rows:
        return
    worst, notes, missing = 0, [], []
    for r in rows:
        w = word_at(W, r["word"], r.get("after", 0.0))
        if w is None:
            missing.append(f"\"{r['word']}\" not spoken after {r.get('after', 0)}s")
            continue
        off = round((r["at"] - w) * fps)
        if abs(off) > abs(worst):
            worst = off
        if abs(off) > KEY_WARN:
            notes.append(f"{r['kind']} \"{(r.get('what') or '')[:30]}\" {off:+d} frames from \"{r['word']}\"")
    st = "fail" if missing or abs(worst) > KEY_FAIL else "warn" if notes else "pass"
    rep.add("sync.keyedEvents", "sync", st, f"{len(rows)} keyed events, worst {worst:+d} frames",
            f"±{KEY_WARN} frames of the word", "; ".join(missing + notes) or None)


def check_captions(rep, W, caps):
    if not caps:
        return
    late = []
    for c in caps:
        # the line's first two words as a phrase: one common word ("The") matched an earlier "the" inside the 1.5 s
        # window and called an on-time line 1.2 s late (the-missing-dollar, 2026-12-14)
        # three words since 2026-12-14 (two trains and a fly): "The gap" matched the previous line's "watch the gap."
        first = " ".join(words(c.get("text", ""))[:3])
        w = word_at(W, first, c["in"] - 1.5) if first else None
        if w is not None and c["in"] > w + 0.02:
            late.append(f"\"{c['text'][:30]}\" {c['in'] - w:+.2f}s late")
    rep.add("sync.captions", "sync", "fail" if late else "pass", f"{len(caps)} caption lines",
            "each line on screen no later than its first word", "; ".join(late) or None)


def is_bed(c):
    return bool(c.get("bed")) or bool(re.search(r"\bbed\b|whole film|ambien", c.get("note", ""), re.I))


def check_sfx(rep, cues, sensitive, total, cuts, fps, kind=render_checks.DEFAULT_KIND):
    if cues is None:
        return
    per10_max = SFX_DENSITY[kind]
    shots = sorted(c["t"] for c in cues if not is_bed(c))
    peak = max((sum(1 for u in shots if t <= u < t + 1.0) for t in shots), default=0)
    per10 = len(shots) / total * 10 if total else 0
    in_sens = [t for t in shots for a, b in (sensitive or []) if a <= t <= b]
    st = "fail" if peak > SFX_PER_S or in_sens else "warn" if per10 > per10_max else "pass"
    rep.add("timing.sfxDensity", "sound", st, f"{len(shots)} one-shots, peak {peak}/s, {per10:.1f} per 10 s",
            f"≤ {SFX_PER_S}/s, ≤ {per10_max:g} per 10 s ({kind}), none in sensitive scenes",
            f"in sensitive spans at {', '.join(fmt(t) for t in in_sens)}" if in_sens else None)
    whooshes = [c["t"] for c in cues if re.search(r"whoosh|swish|swoosh", c.get("src", "") + c.get("note", ""), re.I)]
    if cuts and whooshes:
        offs = []
        for c in cuts:
            near = [w for w in whooshes if abs(w - c) < 0.5]
            if near:
                offs.append(round((c - min(near, key=lambda w: abs(w - c))) * fps))
        bad = [o for o in offs if abs(o - WHOOSH_LEAD) > 2]
        if offs:
            rep.add("sync.transitionWhoosh", "sound", "warn" if bad else "pass",
                    f"{len(offs)} cut whooshes, leads {', '.join(map(str, offs))} frames",
                    f"starts {WHOOSH_LEAD} frames before the cut")


def ffprobe_duration(path):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                           capture_output=True, text=True, check=True)
        return float(r.stdout.strip())
    except (OSError, ValueError, subprocess.CalledProcessError):
        return None


def detect_cuts(path, threshold=0.4):
    try:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-an", "-vf",
                            f"select='gt(scene,{threshold})',showinfo", "-f", "null", "-"],
                           capture_output=True, text=True)
        return [float(m) for m in re.findall(r"pts_time:([0-9.]+)", r.stderr)]
    except OSError:
        return None


# ───────────────────────────── main ─────────────────────────────

def run(a):
    P = a.project
    pj = lambda *p: os.path.join(P, *p) if P else None
    pace = load(a.pace or pj("pace.json"))
    if not pace:
        print("qa: no pace.json (write it with the script: references/pacing.md)")
        return 2
    hooks = load(a.hooks or pj("hooks.json"))
    rep = Report()
    lines = check_lines(rep, pace)
    if not lines:
        return finish(rep, a)

    if a.stage == "script":
        wps, src = read_wps(a.wps)
        spans = estimate_lines(lines, wps)
        length = spans[-1][1] + 1.0
        print(f"QA (script)  {P}  ·  estimated at {wps} words/s ({src})  ·  ~{length:.1f}s")
        first = next((s for s in SENT_RE.findall(lines[0]["text"]) if words(s)), lines[0]["text"])
        check_first_sentence(rep, 0.2 + len(words(first)) / wps, first.strip())
        check_density(rep, lines, spans, length)
        check_rest(rep, lines, spans, length)
        check_loops(rep, pace, lines, spans, length, hooks)
        check_total(rep, pace, length, "estimated length")
        script_checks.run_script_checks(rep, a, pace, lines, spans, length)
        return finish(rep, a)

    W = load(a.words or pj("film", "src", "words.json"))
    if not W:
        print("qa: no words.json (render stage needs the aligned voice)")
        return 2
    facts_path, cues_path = a.facts or pj("film", "qa-facts.json"), a.cues or pj("film", "sound", "cues.json")
    facts = load(facts_path) or {}
    cues = load(cues_path)
    if not facts:
        rep.add("inputs.qaFacts", "timing", "warn", "missing", "film/qa-facts.json",
                f"no {facts_path}: cuts, number holds, keyed motion and captions not checked (`npm run build` writes it)")
    if cues is None:
        rep.add("inputs.cues", "sound", "warn", "missing", "film/sound/cues.json",
                f"no {cues_path}: sound cues not checked (`npm run build` writes it)")
    if isinstance(cues, dict):
        cues = cues.get("cues")
    fps = facts.get("fps") or a.fps
    video = a.video or pj("renders", "final.mp4")
    total = facts.get("total_s") or (ffprobe_duration(video) if video and os.path.exists(video) else None)
    if not total:
        total = W[-1]["e"] + 1.0
        rep.add("timing.source", "timing", "warn", "no render or total_s", "the render's length",
                "length taken as last word + 1 s")
    starts = load(a.line_starts or pj("vo", "line_starts.json"))
    spans = measure_lines(lines, W, starts if isinstance(starts, list) else None)
    print(f"QA (render)  {P}  ·  {len(W)} words  ·  {total:.1f}s  ·  {fps} fps")
    first = sentences_from_words(W)[0]
    check_first_sentence(rep, first[1], first[2])
    check_wpm(rep, W, lines, spans)
    check_density(rep, lines, spans, total)
    check_rest(rep, lines, spans, total)
    check_loops(rep, pace, lines, spans, total, hooks)
    check_total(rep, pace, total)
    check_last_word(rep, W, total)
    cuts, source = facts.get("cuts"), "qa-facts.json"
    if cuts is None and video and os.path.exists(video):
        cuts, source = detect_cuts(video), "scene detection"
    if cuts is not None:
        check_cuts(rep, W, sorted(cuts), fps, total, source)
    check_holds(rep, facts.get("numbers"), facts.get("labels"))
    check_keyed(rep, W, facts.get("keyed"), cues, fps)
    check_captions(rep, W, facts.get("captions"))
    kind = render_checks.film_kind(a, facts, pace)
    check_sfx(rep, cues, facts.get("sensitive"), total, cuts, fps, kind)
    lexicon = script_checks.load_lexicon(script_checks.lexicon_paths(P, pace, a.lexicon))
    render_checks.run_render_checks(rep, a, {
        "project": P, "pace": pace, "lines": lines, "spans": spans, "W": W, "facts": facts, "cues": cues,
        "fps": fps, "total": total, "video": video,
        "lexicon": lexicon})
    return finish(rep, a)


def finish(rep, a):
    mark = {"pass": "  ok", "warn": "WARN", "fail": "FAIL"}
    print("=" * 78)
    for r in rep.checks:
        print(f"{mark[r['status']]}  {r['id']:<22} {r['measured']}   [{r['threshold']}]")
        if r.get("note"):
            print(f"{'':>28}{r['note']}")
    count = {s: sum(1 for r in rep.checks if r["status"] == s) for s in ("pass", "warn", "fail")}
    print("-" * 78)
    print(f"{count['pass']} pass · {count['warn']} warn · {count['fail']} fail")
    out = a.report or (os.path.join(a.project, f"qa-{a.stage}.json") if a.project else None)
    if out:
        with open(out, "w", encoding="utf-8") as f:
            json.dump({"stage": a.stage, "summary": count, "checks": rep.checks}, f, indent=1, ensure_ascii=False)
            f.write("\n")
        print(f"wrote {out}")
    return 1 if count["fail"] else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", help="projects/<slug>: the default paths below are inside it")
    ap.add_argument("--stage", choices=["script", "render"], required=True)
    ap.add_argument("--pace"); ap.add_argument("--hooks"); ap.add_argument("--words")
    ap.add_argument("--facts"); ap.add_argument("--cues"); ap.add_argument("--video")
    ap.add_argument("--line-starts", dest="line_starts")
    ap.add_argument("--plan", help="script stage: plan.json (default <project>/plan.json)")
    ap.add_argument("--research", help="script stage: research.json (default <project>/research.json)")
    ap.add_argument("--lexicon", action="append", help="script stage: an extra lexicon (repeatable)")
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--wps", type=float, help="script stage: speaking pace, words per second")
    ap.add_argument("--report", help="where to write the report (default <project>/qa-<stage>.json)")
    ap.add_argument("--draft", action="store_true", help="render stage: a draft (sfx-01…28 warn instead of fail)")
    ap.add_argument("--kind", choices=sorted(render_checks.SFX_DENSITY),
                    help="render stage: film kind for the one-shot density (default qa-facts/pace `kind`, else explainer)")
    ap.add_argument("--stem-voice", dest="stem_voice", help="render stage: voice stem (default film/sound/work/stem_voice.wav)")
    ap.add_argument("--stem-music", dest="stem_music", help="render stage: ducked music stem (default film/sound/work/stem_music.wav)")
    ap.add_argument("--catalog", help="render stage: sfx catalog (default video-edit assets/sfx/catalog.json)")
    sys.exit(run(ap.parse_args()))


if __name__ == "__main__":
    main()
