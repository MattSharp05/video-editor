#!/usr/bin/env python3
"""Check a short-form script table, or a set of hook options, before it is delivered.

Script mode reads the Markdown table in a script (columns: Time, Spoken line, On-screen text,
What the viewer sees, Capture; matched by header words, any order) and estimates each line's
speaking time at the creator's pace. It flags:
  - the second sentence ending after 10 s (the first ending after 3 s is a warning);
  - a line that takes longer to say than its time slot;
  - no on-screen text column, no hook card at frame 0, a card over 6 words, a card that only
    repeats the spoken line word for word;
  - a spoken number that the same row's on-screen text or picture doesn't show (or shows
    differently), and a spoken name the row's picture or text never mentions;
  - a row holding longer than 4 s (confirm the picture changes inside it; a default, the
    creator's findings override it).
Hook mode (--hooks FILE) has two forms:
  - hooks.json (references/hook-types.md): verbal and visual hooks, the matrix and the chosen pair.
    Flags: fewer than three of either, two on one technique or approach, an unknown id, over 25
    words, setup words or a banned phrase, a missing or long card, a
    number not in the hook's facts, no promise (with --script: a promise not found in the script),
    a missing matrix cell, no chosen pair, and a rubric score with a 0 or under 9 of 12.
  - a text file, one option per line as `spoken | on-screen card` (creator formulas): times each
    hook, names its formula from references/hooks.json, and flags setup words, nothing
    checkable, a card over 6 words, two options on the same formula.
A first sentence past 3 s is a warning in every mode (Matthew 2026-12-13).
It never ranks hooks: the fresh judge, the findings and the proof each hook can show decide.
--list-hooks prints every technique id (explainer set and creator formulas).

Timings are word counts at a words-per-second pace: --wps, else the profile's "Draft at N",
else script_checks.DEFAULT_WPS (2.7). Exit status 1 when anything is flagged.

Usage
  python3 check_script.py projects/x/script.md
  python3 check_script.py script.md --wps 2.7
  python3 check_script.py --hooks projects/x/hooks.json --script projects/x/script.md
  python3 check_script.py --hooks hooks.txt
  python3 check_script.py --list-hooks

Timing and beat checks adapted from beats.py, and the formula bank from hooks.json, in
Jakeschincariol/instagram-agent-skill (MIT, (c) 2026 Jake Schincariol; see
references/hooks.LICENSE).
"""

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import script_checks  # noqa: E402  (DEFAULT_WPS: the one fallback pace, shared with qa.py)

HERE = os.path.dirname(os.path.abspath(__file__))
HOOKS_JSON = os.path.join(HERE, "..", "references", "hooks.json")
HOOK_TYPES_JSON = os.path.join(HERE, "..", "references", "hook-types.json")
HOOK_MAX_WORDS = 25  # spoken words in one verbal hook
PROFILE = os.path.expanduser("~/.video-script/profile.md")

HOOK_END = 3.0       # s: the first sentence should be finished
SECOND_END = 10.0    # s: the second sentence should be finished
MAX_HOLD = 4.0       # s: one row with nothing changing on screen (a default, not a finding)
CARD_WORDS = 6       # words per on-screen card
SLOT_SLACK = 0.3     # s of tolerance before a line "doesn't fit" its slot

WORD_RE = re.compile(r"[A-Za-z0-9$%'’.,-]*[A-Za-z0-9%]")
SENT_RE = re.compile(r"[^.!?]+(?:[.!?]+|$)")
SETUP_RE = re.compile(
    r"\b(?:hey guys|hi everyone|in this video|today i(?:'m| am)? (?:going to|gonna)|"
    r"welcome back|let me tell you|before we (?:start|begin)|my name is)\b", re.I)

UNITS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
    "fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * (i + 2) for i, w in enumerate(
    "twenty thirty forty fifty sixty seventy eighty ninety".split())}
SCALES = {"hundred": 100, "thousand": 1e3, "k": 1e3, "million": 1e6, "m": 1e6,
          "billion": 1e9, "bn": 1e9, "b": 1e9}
NAME_SKIP = {"I", "I'm", "I've", "I'll", "I'd", "OK", "So", "And", "But", "Or", "The", "A",
             "An", "This", "That", "It", "It's", "You", "Your", "We", "My", "Then", "Now"}


def words(text):
    return [w for w in WORD_RE.findall(strip_md(text)) if re.search(r"[A-Za-z0-9]", w)]


def strip_md(text):
    text = re.sub(r"<br\s*/?>", " / ", text)
    return re.sub(r"[*_`]", "", text)


def numbers(text):
    """Every number in the text, digits or words, as floats ("forty" -> 40, "1.8 billion")."""
    toks = re.findall(r"\d[\d,]*(?:\.\d+)?|[A-Za-z]+", strip_md(text).lower())
    out, cur, seen, i = [], 0.0, False, 0
    yearable = False
    while i < len(toks):
        t = toks[i]
        if t[0].isdigit():
            if seen:
                out.append(cur)
                cur, seen = 0.0, False
            v = float(t.replace(",", ""))
            if i + 1 < len(toks) and toks[i + 1] in SCALES:
                v *= SCALES[toks[i + 1]]
                i += 1
            out.append(v)
        elif t in UNITS or t in TENS:
            v = UNITS.get(t, TENS.get(t, 0))
            if seen and yearable and v >= 10:  # year style: "nineteen nineteen", "twenty fourteen"
                cur = cur * 100 + v
                yearable = False
            else:
                cur += v
                yearable = (not seen or yearable) and cur >= 10 and cur < 100
            seen = True
        elif t in SCALES and seen and t not in ("k", "m", "b", "bn"):
            cur = (cur or 1) * SCALES[t] if t != "hundred" else (cur or 1) * 100
            seen, yearable = True, False
        elif t == "and" and seen:
            pass
        elif seen:
            out.append(cur)
            cur, seen = 0.0, False
        i += 1
    if seen:
        out.append(cur)
    return out


def num(v):
    for scale, word in ((1e9, " billion"), (1e6, " million")):
        if v >= scale:
            return f"{v / scale:g}{word}"
    return f"{v:,.0f}" if v == int(v) else f"{v:g}"


def names(text):
    """Runs of capitalised words, skipping a lone sentence start: product, place, people names."""
    found = []
    for sent in SENT_RE.findall(strip_md(text)):
        ws = re.findall(r"[A-Za-z][\w'’-]*", sent)
        run = []
        for i, w in enumerate(ws + [""]):
            if w and w[0].isupper() and w not in NAME_SKIP:
                run.append((i, w))
                continue
            if run and not (len(run) == 1 and run[0][0] == 0):
                found.append(" ".join(x for _, x in run))
            run = []
    return found


def mentions(name, text):
    """A name counts as shown when any of its words (stemmed) appears in the text."""
    for w in name.split():
        stem = re.sub(r"(?:'s|’s|s)$", "", w.lower())[:6]
        if len(stem) > 2 and stem in text.lower():
            return True
    return False


def parse_time(cell):
    """'0.0–2.5' or '0:02–0:05.5' -> (start, end) in seconds, or None."""
    parts = re.split(r"\s*[–—-]\s*", cell.strip())
    if len(parts) != 2:
        return None

    def sec(s):
        s = s.strip().rstrip("s")
        if ":" in s:
            m, x = s.split(":", 1)
            return int(m) * 60 + float(x)
        return float(s)
    try:
        return sec(parts[0]), sec(parts[1])
    except ValueError:
        return None


def read_pace(arg):
    if arg:
        return arg, "--wps"
    try:
        text = open(PROFILE, encoding="utf-8").read()
        m = re.search(r"[Dd]raft (?:scripts? )?at (\d+(?:\.\d+)?)", text)
        if m:
            return float(m.group(1)), "profile"
    except OSError:
        pass
    return script_checks.DEFAULT_WPS, "default (no profile pace)"


def find_table(md):
    """Return (header cells, rows) of the first table whose header names a spoken column."""
    lines = md.splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith("|") and re.search(r"spoken|voice|line", line, re.I) \
                and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            head = [c.strip() for c in line.strip().strip("|").split("|")]
            rows = []
            for row in lines[i + 2:]:
                if not row.strip().startswith("|"):
                    break
                cells = [c.strip() for c in row.strip().strip("|").split("|")]
                rows.append(cells + [""] * (len(head) - len(cells)))
            return head, rows
    return None, None


def column(head, *keys):
    for k in keys:
        for i, h in enumerate(head):
            if re.search(k, h, re.I):
                return i
    return None


def cards(cell):
    cell = strip_md(cell).strip()
    if not cell or cell in ("-", "—", "–"):
        return []
    quoted = re.findall(r"[\"“]([^\"”]+)[\"”]", cell)
    parts = quoted if quoted else re.split(r"\s+/\s+|\s*→\s*", cell)
    return [p.strip() for p in parts if p.strip()]


def check_script(path, wps, pace_src):
    md = open(path, encoding="utf-8").read()
    head, rows = find_table(md)
    if not head:
        print(f"{path}: no script table found (a header row naming the spoken line)")
        return 1
    c_time = column(head, r"^time")
    c_spoken = column(head, r"spoken", r"voice", r"line")
    c_text = column(head, r"screen text|on-screen text|text on screen|^text|card")
    c_pic = column(head, r"sees|picture|visual|on-screen|screen")
    if c_pic == c_text:
        c_pic = column(head, r"sees|picture|visual")
    c_cap = column(head, r"capture|build|source")

    flags, notes, out = [], [], []
    clock = 0.0
    sentences = []           # (end time estimate, sentence)
    for n, r in enumerate(rows, 1):
        spoken = strip_md(r[c_spoken]) if c_spoken is not None else ""
        slot = parse_time(r[c_time]) if c_time is not None else None
        start = slot[0] if slot else clock
        say = len(words(spoken)) / wps
        t = start
        for s in SENT_RE.findall(spoken):
            if words(s):
                t += len(words(s)) / wps
                sentences.append((t, s.strip()))
        clock = (slot[1] if slot else start + say)
        dur = (slot[1] - slot[0]) if slot else say
        text = r[c_text] if c_text is not None else ""
        pic = r[c_pic] if c_pic is not None else ""
        cap = r[c_cap] if c_cap is not None else ""
        row_flags = []

        if slot and say > dur + SLOT_SLACK:
            row_flags.append(f"takes {say:.1f}s to say in a {dur:.1f}s slot")
        if c_pic is not None and not strip_md(pic).strip():
            row_flags.append("no picture")
        for card in cards(text):
            nw = len(words(card))
            if nw > CARD_WORDS:
                row_flags.append(f"card \"{card}\" is {nw} words (max {CARD_WORDS})")
            elif nw >= 4 and card.lower().strip(" .!?") in spoken.lower():
                row_flags.append(f"card \"{card}\" repeats the spoken line; compress or add to it")
        shown = " ".join([text, pic])
        near = " ".join(strip_md(rows[k][c]) for k in (n - 2, n - 1, n) if 0 <= k < len(rows)
                        for c in (c_text, c_pic) if c is not None)
        shown_nums = numbers(shown)
        for v in numbers(spoken):
            if not any(abs(v - s) <= 1e-9 * max(1, v) for s in shown_nums):
                row_flags.append(f"spoken number {num(v)} isn't shown in this row's text or picture"
                                 + (f" (shows {', '.join(num(s) for s in shown_nums)})"
                                    if shown_nums else ""))
        for nm in dict.fromkeys(names(spoken)):
            if not mentions(nm, near):
                row_flags.append(f"name \"{nm}\" is spoken but not in the picture or text")
        if dur > MAX_HOLD:
            notes.append(f"row {n} holds {dur:.1f}s: the picture column should say what changes "
                         f"inside it (a cut, a move, a new element)")

        out.append((n, start, dur, say, spoken, row_flags))
        flags += [(n, f) for f in row_flags]

    total_say = sum(o[3] for o in out)
    print(f"\nSCRIPT CHECK  {path}")
    print(f"pace {wps} words/s ({pace_src})  ·  {sum(len(words(o[4])) for o in out)} words  ·  "
          f"~{total_say:.1f}s of speech  ·  table ends at {clock:.1f}s")
    print("=" * 78)
    for n, start, dur, say, spoken, row_flags in out:
        print(f"{n:>2}  {start:5.1f}s  slot {dur:4.1f}s  say {say:4.1f}s  {spoken[:52]}")
        for f in row_flags:
            print(f"{'':>22}FLAG {f}")
    print("-" * 78)

    if c_text is None:
        flags.append((0, "no On-screen text column (the hook card and other cards)"))
    elif not cards(rows[0][c_text]):
        flags.append((1, "no hook card at frame 0"))
    if sentences:
        if sentences[0][0] > HOOK_END:  # a warning, not a flag (Matthew 2026-12-13)
            notes.append((f"first sentence ends at ~{sentences[0][0]:.1f}s (aim for {HOOK_END:.0f}s): "
                             f"\"{sentences[0][1][:60]}\""))
        if len(sentences) > 1 and sentences[1][0] > SECOND_END:
            flags.append((1, f"second sentence ends at ~{sentences[1][0]:.1f}s "
                             f"(by {SECOND_END:.0f}s)"))
    for n, f in flags:
        if n == 0 or f.startswith(("no hook", "first", "second")):
            print(f"FLAG {f}")
    for note in notes:
        print(f"note {note}")
    print(f"\n{len(flags)} flag(s). Fix each, or say in the delivery why it stays.")
    return 1 if flags else 0


def load_hooks():
    with open(HOOKS_JSON, encoding="utf-8") as f:
        bank = json.load(f)
    by_id = {h["id"]: h for h in bank["hooks"]}
    return [by_id[i] for i in bank["classify_order"]]


def formula(line, ordered):
    for h in ordered:
        if re.search(h["match"], line, re.I):
            return h
    return None


def check_hooks(path, wps, pace_src):
    ordered = load_hooks()
    opts = [l.strip() for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")]
    print(f"\nHOOK CHECK  {path}  ·  pace {wps} words/s ({pace_src})")
    print("=" * 78)
    used, nflags = {}, 0
    for i, opt in enumerate(opts, 1):
        spoken, _, card = (p.strip() for p in opt.partition("|"))
        first = (SENT_RE.findall(spoken) or [spoken])[0]
        say = len(words(first)) / wps
        h = formula(spoken, ordered)
        fl = []
        warn = (f"first sentence takes {say:.1f}s (aim for {HOOK_END:.0f}s; about "
                f"{int(HOOK_END * wps)} words)") if say > HOOK_END else None
        if SETUP_RE.search(spoken):
            fl.append("setup words: start at the sentence you'd reach at second six")
        if not numbers(spoken) and not names(spoken) and not re.search(r"\bthis\b|\bwatch\b", spoken, re.I):
            fl.append("nothing checkable: no number, name or on-screen thing to point at")
        if not card:
            fl.append("no on-screen card (write it as `spoken | card`)")
        elif len(words(card)) > CARD_WORDS:
            fl.append(f"card is {len(words(card))} words (max {CARD_WORDS})")
        if h:
            used.setdefault(h["name"], []).append(i)
        print(f"{i}. [{h['name'] if h else 'no formula matched'}]  {say:.1f}s  {spoken}")
        if card:
            print(f"   card: {card}")
        if h:
            print(f"   trap: {h['trap']}")
        if warn:
            print(f"     warn {warn}")
        for f in fl:
            print(f"   FLAG {f}")
        nflags += len(fl)
    if len(opts) < 3:
        print(f"FLAG {len(opts)} option(s): write three, each from a different formula")
        nflags += 1
    for name, idx in used.items():
        if len(idx) > 1:
            print(f"FLAG options {', '.join(map(str, idx))} are all {name}: use different formulas")
            nflags += 1
    print(f"\n{nflags} flag(s). This checks dealbreakers only; it doesn't rank the hooks.")
    return 1 if nflags else 0


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def hook_catalogue():
    """(explainer verbal ids, visual ids, creator formula keys, the hook-types JSON)."""
    with open(HOOK_TYPES_JSON, encoding="utf-8") as f:
        types = json.load(f)
    with open(HOOKS_JSON, encoding="utf-8") as f:
        creator = {slug(h["name"]): h for h in json.load(f)["hooks"]}
    return ({v["id"]: v for v in types["verbal"]}, {v["id"]: v for v in types["visual"]},
            creator, types)


def list_hooks():
    verbal, visual, creator, _ = hook_catalogue()
    print("Explainer verbal techniques (hook-types.json):")
    for k, v in verbal.items():
        print(f"  {k:<22} {v['code']:<4} {v['name']}")
    print("Visual approaches (hook-types.json):")
    for k, v in visual.items():
        print(f"  {k:<26} {v['code']:<5} {v['name']}")
    print("Creator formulas, avatar accounts only (hooks.json):")
    for k, v in creator.items():
        print(f"  {k:<26} {v['template']}")
    return 0


def check_hooks_json(path, wps, pace_src, script=None):
    verbal_ids, visual_ids, creator, types = hook_catalogue()
    with open(path, encoding="utf-8") as f:
        h = json.load(f)
    hset = h.get("set", "explainer")
    known = creator if hset == "creator" else verbal_ids
    banned = [b.lower() for b in types["banned"]]
    rubric = types["rubric"]
    script_text = ""
    if script:
        script_text = re.sub(r"\s+", " ", strip_md(open(script, encoding="utf-8").read())).lower()

    print(f"\nHOOK CHECK  {path}  ·  set {hset}  ·  pace {wps} words/s ({pace_src})")
    print("=" * 78)
    flags = []

    def flag(where, msg):
        flags.append(f"{where}: {msg}")
        print(f"   FLAG {msg}")

    verbal, visual = h.get("verbal", []), h.get("visual", [])
    for v in verbal:
        vid, tech = v.get("id", "?"), v.get("technique", "")
        spoken, card = v.get("spoken", ""), v.get("card", "")
        first = (SENT_RE.findall(spoken) or [spoken])[0]
        say = len(words(first)) / wps
        print(f"{vid} [{tech or 'no technique'}]  {say:.1f}s first sentence, {len(words(spoken))} words")
        print(f"   {spoken}")
        print(f"   card: {card or '-'}")
        if tech not in known:
            flag(vid, f"technique '{tech}' isn't in the {hset} set (--list-hooks)")
        if say > HOOK_END:  # a warning, not a flag (Matthew 2026-12-13)
            print(f"   warn first sentence takes {say:.1f}s (aim for {HOOK_END:.0f}s; about {int(HOOK_END * wps)} words)")
        if len(words(spoken)) > HOOK_MAX_WORDS:
            flag(vid, f"{len(words(spoken))} words (max {HOOK_MAX_WORDS})")
        if SETUP_RE.search(spoken):
            flag(vid, "setup words: start at the sentence you'd reach at second six")
        low = spoken.lower() + " " + card.lower()
        for b in banned:
            if b in low:
                flag(vid, f"banned phrase '{b}'")
        if not card:
            flag(vid, "no on-screen card")
        elif len(words(card)) > CARD_WORDS:
            flag(vid, f"card is {len(words(card))} words (max {CARD_WORDS})")
        facts = " ".join(v.get("facts", []))
        fact_nums = numbers(facts)
        bare = re.compile(r"\bone\b", re.I)  # "every one", "the one that": not a quantity
        for n in numbers(bare.sub(" ", spoken)) + numbers(card):
            if not any(abs(n - m) < 1e-9 for m in fact_nums):
                flag(vid, f"the number {num(n)} isn't in this hook's facts")
        promise = (v.get("promise") or "").strip()
        if not promise:
            flag(vid, "no promise: quote the script line that pays this hook off")
        elif script_text:
            p = re.sub(r"\s+", " ", strip_md(promise)).lower().strip(" .\"'")
            if p not in script_text:
                flag(vid, "promise not found in the script (quote the payoff line exactly)")
        sc = v.get("scores")
        if sc:
            missing = [c for c in rubric["criteria"] if c not in sc]
            total = sum(int(sc.get(c, 0)) for c in rubric["criteria"])
            zeros = [c for c in rubric["criteria"] if c in sc and int(sc[c]) == 0]
            print(f"   rubric {total}/12")
            if missing:
                flag(vid, f"rubric is missing {', '.join(missing)}")
            if zeros:
                flag(vid, f"rubric 0 on {', '.join(zeros)}: rewrite")
            if total < rubric["pass_total"]:
                flag(vid, f"rubric {total}/12 (pass {rubric['pass_total']})")
    for v in visual:
        vid, app = v.get("id", "?"), v.get("approach", "")
        print(f"{vid} [{app or 'no approach'}]  {v.get('frame0', '')}")
        if app not in visual_ids:
            flag(vid, f"approach '{app}' isn't in hook-types.json (--list-hooks)")
        if not v.get("frame0"):
            flag(vid, "no frame0: what is on screen at frame 0")
        if not v.get("moves"):
            flag(vid, "no moves: what is already moving at frame 0")

    print()
    for kind, items, key, label in (("verbal", verbal, "technique", "technique"),
                                    ("visual", visual, "approach", "approach")):
        if len(items) < 3:
            flags.append(f"{kind}: only {len(items)}")
            print(f"FLAG {len(items)} {kind} hook(s): write three, each on a different {label}")
        seen = {}
        for it in items:
            seen.setdefault(it.get(key), []).append(it.get("id", "?"))
        for k, ids in seen.items():
            if len(ids) > 1:
                flags.append(f"{kind}: {k} twice")
                print(f"FLAG {', '.join(ids)} all use {k}: use different {label}s")
    cells = {(c.get("verbal"), c.get("visual")) for c in h.get("matrix", [])
             if c.get("fit") and c.get("risk")}
    gaps = [f"{a['id']}×{b['id']}" for a in verbal for b in visual
            if (a.get("id"), b.get("id")) not in cells]
    if gaps:
        flags.append("matrix gaps")
        print(f"FLAG matrix cells missing fit or risk: {', '.join(gaps)}")
    sel = h.get("selected") or {}
    vids, wids = {v.get("id") for v in verbal}, {v.get("id") for v in visual}
    if sel.get("verbal") not in vids or sel.get("visual") not in wids:
        flags.append("no selected pair")
        print("FLAG no chosen pair: selected.verbal and selected.visual must name hooks above")
    elif not sel.get("why"):
        flags.append("selected without why")
        print("FLAG selected pair has no why")
    else:
        print(f"chosen: {sel['verbal']} × {sel['visual']}  ({sel.get('judge', 'no judge named')})")

    print(f"\n{len(flags)} flag(s). This checks dealbreakers only; the fresh judge picks the pair.")
    return 1 if flags else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("script", nargs="?", help="script.md with the script table")
    ap.add_argument("--hooks", help="hooks.json, or a text file of options (spoken | card)")
    ap.add_argument("--list-hooks", action="store_true", help="print every hook technique id")
    ap.add_argument("--script", dest="script_opt", help="with --hooks: the script, to find each promise in")
    ap.add_argument("--wps", type=float, help="speaking pace, words per second")
    a = ap.parse_args()
    wps, src = read_pace(a.wps)
    a.script = a.script_opt or a.script
    if a.list_hooks:
        sys.exit(list_hooks())
    if a.hooks and a.hooks.endswith(".json"):
        sys.exit(check_hooks_json(a.hooks, wps, src, a.script))
    if a.hooks:
        sys.exit(check_hooks(a.hooks, wps, src))
    if not a.script:
        ap.error("give a script file or --hooks FILE")
    sys.exit(check_script(a.script, wps, src))


if __name__ == "__main__":
    main()
