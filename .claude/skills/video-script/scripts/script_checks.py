"""Script-stage checks for qa.py (Explainer Playbook ch 3, 5, 6; Matthew's decisions 2026-12-13).
Imported by qa.py; run them with `qa.py --stage script`. Not a separate tool.

Checks (ids as they appear in qa-script.json):
  order.structure  pace.json/plan.json name one structure from references/structures.json
  order.roles      every line has a role and the roles follow the explanation order
                   (hook → misconception → parts → mechanism → evidence → limit → payoff → signoff),
                   with the structure's relaxations (references/order.md)
  order.required   hook, mechanism and payoff exist (fail); parts, evidence, limit (warn)
  order.myth       the misconception is named once (role misconception or `"myth": true`), in the first third
  order.links      mechanism lines walk the plan's cause chain in order, one link per line, every link covered
  spoken.form      no digits, %, symbols or abbreviations in spoken text (a lexicon word is allowed)
  caption.match    each line's caption says the spoken words, numbers in digits allowed
  ear.sentences    spoken sentences ≤ 20 words (fail), ≤ 12 (warn)
  ear.pronouns     a line opening on a pronoun whose referent may be a line away (warn)
  facts.research   research.json has every field (claims, excluded with reasons, questions answered)
  facts.claims     every spoken, caption or card number is in a cited, approved claim; every cited id exists
  facts.cited      misconception, mechanism and evidence lines cite claims (warn)
  facts.company    a line citing a company-authored claim names the company aloud (warn)
  plan.schema      plan.json: objective, misconception, 3–6 link chain with claims, budget, structure
  plan.facts       every claim sorted; qualifications SAY; SAY cited by a line; CUT never cited; LABEL via say|show
  plan.analogies   each analogy has a mapping card with a row where it breaks, and a decision
  plan.budget      spoken words against the plan's word budget (seconds × 160 ÷ 60)
"""

import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
STRUCTURES = os.path.join(HERE, "..", "references", "structures.json")
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))

SENT_HARD, SENT_SOFT = 20, 12          # spoken words per sentence (ear rule 3)
CHAIN_MIN, CHAIN_MAX = 3, 6            # links in the cause chain
BUDGET_WPM = 160                       # words = seconds × 160 ÷ 60
BUDGET_WARN, BUDGET_FAIL = 1.10, 1.30  # spoken words over the budget
MYTH_BY = 1 / 3                        # the myth line starts in the first third

SOURCE_TYPES = {"academic", "company-authored", "company page", "press", "other"}
CONFIDENCE = {"high", "medium", "low"}
VERIFICATION = {"primary", "secondary"}
OUTCOMES = {"SAY", "SHOW", "LABEL", "POST CAPTION", "CUT"}
DECISIONS = {"narration", "on screen only", "post caption only", "drop"}
CLAIM_FIELDS = ("id", "claim", "quote", "source", "source_type", "accessed", "confidence", "caveat",
                "verification")

# ───────────────────────────── numbers ─────────────────────────────

UNITS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
    "sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * (i + 2) for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}
BIG = {"thousand": 1e3, "million": 1e6, "billion": 1e9, "trillion": 1e12}
ORD = {w: i + 1 for i, w in enumerate(
    "first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth "
    "fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth".split())}
ORD.update({"thirtieth": 30})
SUFFIX_SCALE = {"k": 1e3, "m": 1e6, "bn": 1e9}


def _prep(text):
    t = (text or "").lower().replace("’", "'").replace("‘", "'")
    t = re.sub(r"per cent\b", "percent", t)
    t = re.sub(r"(\d)\s*%", r"\1 percent ", t).replace("%", " percent ")
    for sym, word in (("$", "dollars"), ("£", "pounds"), ("€", "euros")):
        t = re.sub(re.escape(sym) + r"\s*(\d[\d,]*(?:\.\d+)?(?:\s*(?:k|m|bn|thousand|million|billion)\b)?)",
                   r"\1 " + word, t)
    t = re.sub(r"(\d)\s*[x×]\b", r"\1 times", t).replace("×", " times ")
    t = re.sub(r"(?<=\d),(?=\d{3})", "", t)
    t = re.sub(r"[-–—/]", " ", t)
    return re.findall(r"\d+(?:\.\d+)?(?:st|nd|rd|th|k|m|bn)?\b|[a-z']+", t)


def _small(toks, i):
    """A number from 0 to 99 in words at toks[i], or None."""
    if i >= len(toks):
        return None
    t = toks[i]
    if t in TENS:
        if i + 1 < len(toks) and toks[i + 1] in UNITS and 1 <= UNITS[toks[i + 1]] <= 9:
            return TENS[t] + UNITS[toks[i + 1]], i + 2
        if i + 1 < len(toks) and toks[i + 1] in ORD and ORD[toks[i + 1]] <= 9:
            return None  # "twenty first": an ordinal, handled by the caller
        return TENS[t], i + 1
    if t in UNITS:
        return UNITS[t], i + 1
    if t == "a" and i + 1 < len(toks) and (toks[i + 1] == "hundred" or toks[i + 1] in BIG):
        return 1, i + 1
    return None


def _number(toks, i):
    """(value, next index, n_words) for a number spelled in words at toks[i], or None."""
    r = _small(toks, i)
    if r is None:
        return None
    v, j = r
    if v >= 10 and toks[i] != "a":  # year style: "twenty fourteen", "nineteen eighty four"
        nxt = j < len(toks) and (toks[j] in TENS or (toks[j] in UNITS and UNITS[toks[j]] >= 10))
        if nxt:
            r2 = _small(toks, j)
            if r2:
                return v * 100 + r2[0], r2[1], r2[1] - i
    total, group = 0.0, float(v)
    while j < len(toks):
        t = toks[j]
        if t == "hundred":
            group *= 100
            j += 1
            if j < len(toks) and toks[j] == "and" and _small(toks, j + 1):
                j += 1
            s = _small(toks, j)
            if s:
                group += s[0]
                j = s[1]
            continue
        if t in BIG:
            total += group * BIG[t]
            group = 0.0
            j += 1
            if j < len(toks) and toks[j] == "and" and _small(toks, j + 1):
                j += 1
            s = _small(toks, j)
            if s:
                group, j = float(s[0]), s[1]
            continue
        break
    value = total + group
    if j + 1 < len(toks) and toks[j] == "point" and toks[j + 1] in UNITS and UNITS[toks[j + 1]] < 10:
        digits = ""
        j += 1
        while j < len(toks) and toks[j] in UNITS and UNITS[toks[j]] < 10:
            digits += str(UNITS[toks[j]])
            j += 1
        value = float(f"{int(value)}.{digits}")
        if j < len(toks) and toks[j] in BIG:
            value *= BIG[toks[j]]
            j += 1
    return value, j, j - i


def tokens(text):
    """Words with numbers folded: ("N", value, n_words), ("O", ordinal), ("W", word)."""
    toks, out, i = _prep(text), [], 0
    while i < len(toks):
        t = toks[i]
        m = re.fullmatch(r"(\d+(?:\.\d+)?)(st|nd|rd|th|k|m|bn)?", t)
        if m:
            v = float(m.group(1))
            suf = m.group(2)
            if suf in ("st", "nd", "rd", "th"):
                out.append(("O", v))
            else:
                if suf:
                    v *= SUFFIX_SCALE[suf]
                if i + 1 < len(toks) and toks[i + 1] in BIG:
                    v *= BIG[toks[i + 1]]
                    i += 1
                out.append(("N", v, 0))
            i += 1
            continue
        if t in TENS and i + 1 < len(toks) and toks[i + 1] in ORD and ORD[toks[i + 1]] <= 9:
            out.append(("O", TENS[t] + ORD[toks[i + 1]]))
            i += 2
            continue
        if t in ORD:
            out.append(("O", ORD[t]))
            i += 1
            continue
        r = _number(toks, i)
        if r:
            out.append(("N", r[0], r[2]))
            i = r[1]
            continue
        out.append(("W", t))
        i += 1
    return out


def _key(tok):
    if tok[0] == "N":
        return f"#{tok[1]:g}"
    if tok[0] == "O":
        return f"#ord{tok[1]:g}"
    return tok[1]


def quantities(text):
    """Numbers that state a quantity, with ratios ("one in four") also as a percentage.
    A lone "one" spelled as a word is an article ("one concert") unless it opens a ratio; digits always count."""
    toks = tokens(text)
    out, dens = [], set()
    for k, t in enumerate(toks):
        if t[0] != "N" or k in dens:
            continue
        nxt = [x[1] if x[0] == "W" else None for x in toks[k + 1:k + 3]]
        ratio_den = None
        if nxt[:1] == ["in"] and k + 2 < len(toks) and toks[k + 2][0] == "N":
            ratio_den = toks[k + 2][1]
            dens.add(k + 2)
        elif nxt[:2] == ["out", "of"] and k + 3 < len(toks) and toks[k + 3][0] == "N":
            ratio_den = toks[k + 3][1]
            dens.add(k + 3)
        if t[1] == 1 and t[2] == 1 and ratio_den is None:
            prev = toks[k - 1] if k else None
            if not (prev and prev[0] == "N"):
                continue
        out.append({"value": t[1], "ratio": (t[1] / ratio_den * 100) if ratio_den else None, "digits": t[2] == 0})
    return out


def same(a, b):
    return abs(a - b) <= 1e-6 * max(1.0, abs(a), abs(b))


def traced(q, pool):
    """A quantity is traced when the pool holds the same value, or the same share as a ratio or a percentage
    ("one in four" and "25 percent")."""
    if any(same(q["value"], p["value"]) for p in pool):
        return True
    if q["ratio"] is not None:
        return any(abs(q["ratio"] - p["value"]) <= 1.0 or (p["ratio"] is not None and abs(q["ratio"] - p["ratio"]) <= 1.0)
                   for p in pool)
    return any(p["ratio"] is not None and abs(q["value"] - p["ratio"]) <= 1.0 for p in pool)


# ───────────────────────────── helpers ─────────────────────────────

SENT_RE = re.compile(r"[^.!?]+(?:[.!?]+|$)")


def sentences(text):
    return [s.strip() for s in SENT_RE.findall(text or "") if re.search(r"[A-Za-z0-9]", s)]


def spoken_words(text):
    """Words as spoken: a hyphenated word or a contraction counts as one."""
    return [w for w in re.split(r"\s+", text or "") if re.search(r"[A-Za-z0-9]", w)]


def load_json(path):
    if path and os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return None


def load_structures():
    with open(STRUCTURES, encoding="utf-8") as f:
        return json.load(f)


def load_lexicon(paths):
    """Merge lexicons (brand first, then the video's): word → {"say", "note"?} or word → "say"."""
    lex = {}
    for p in paths:
        d = load_json(p)
        if isinstance(d, dict):
            for k, v in d.items():
                if not k.startswith("_"):
                    lex[k] = v
    return lex


def lexicon_paths(project, pace, extra):
    paths = []
    brand = (pace or {}).get("brand")
    if brand:
        paths.append(os.path.join(REPO, "profiles", "lexicons", f"{brand}.json"))
    paths += list(extra or [])
    if project:
        paths.append(os.path.join(project, "lexicon.json"))
    return paths


def lid(ln):
    return str(ln.get("id"))


def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


# ───────────────────────────── spoken form, captions, ear ─────────────────────────────

SYMBOL_RE = re.compile(r"[%&$€£@#+=/\\~×°*^<>|_\[\]{}]")
DOTTED_ABBR = re.compile(r"\b(?:e\.g|i\.e|etc|vs|approx|Dr|Mr|Mrs|Ms|St|Jr|Inc|Ltd|Co|No)\.(?!\w)")
BARE_ABBR = re.compile(r"\b(?:db|mins?|hrs?|secs?|km|kg|mph|kph|lbs?|ft|cm|mm|ml|vs|etc|approx|aka|asap)\b", re.I)
CAPS_RE = re.compile(r"\b[A-Z]{2,}(?:'?s)?\b")
CAPS_OK = {"OK", "I"}


def check_spoken(rep, lines, lexicon):
    bad = []
    lex_lower = {k.lower() for k in lexicon}
    for ln in lines:
        text = ln.get("text") or ""
        found = []
        if re.search(r"\d", text):
            found.append("digits " + ", ".join(dict.fromkeys(re.findall(r"\d[\d.,:]*", text))))
        sym = dict.fromkeys(SYMBOL_RE.findall(text))
        if sym:
            found.append("symbols " + " ".join(sym))
        abbr = [m.group(0) for m in DOTTED_ABBR.finditer(text)] + [m.group(0) for m in BARE_ABBR.finditer(text)]
        abbr += [m.group(0) for m in CAPS_RE.finditer(text)
                 if re.sub(r"'?s$", "", m.group(0)) not in CAPS_OK
                 and m.group(0) not in lexicon and re.sub(r"'?s$", "", m.group(0)).lower() not in lex_lower]
        if abbr:
            found.append("abbreviations " + ", ".join(dict.fromkeys(abbr)))
        if found:
            bad.append(f"line {lid(ln)}: {'; '.join(found)}")
    rep.add("spoken.form", "script", "fail" if bad else "pass",
            f"{len(bad)} of {len(lines)} lines with digits, symbols or abbreviations" if bad else f"{len(lines)} lines",
            "spoken text says numbers in words, no symbols or abbreviations (a lexicon word is allowed)",
            ("; ".join(bad) + ". Spell it as said (\"one in four\", \"twenty fourteen\"); put a name "
             "that must stay in the lexicon") if bad else None)


def check_captions(rep, lines):
    missing, bad = [], []
    for ln in lines:
        cap = ln.get("caption")
        if cap is None:
            missing.append(lid(ln))
            continue
        a = [_key(t) for t in tokens(ln.get("text"))]
        b = [_key(t) for t in tokens(cap)]
        if a != b:
            k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
            said = " ".join(a[k:k + 3]) or "(end)"
            shown = " ".join(b[k:k + 3]) or "(end)"
            bad.append(f"line {lid(ln)}: says \"{said}\", caption \"{shown}\"")
    st = "fail" if bad else "warn" if missing else "pass"
    rep.add("caption.match", "script", st,
            f"{len(lines) - len(missing)} captions, {len(bad)} differ from the voice",
            "caption = the spoken words; digits allowed for numbers",
            "; ".join(bad + ([f"no caption on line(s) {', '.join(missing)}"] if missing else [])) or None)


PRONOUN_RE = re.compile(r"^(?:it|they|them|he|she|its|their)\b|^(?:this|that|these|those)\b"
                        r"(?=\s+(?:is|was|are|were|means|makes|does|did|can|will|happens|happened|"
                        r"isn't|wasn't|causes|works|has|had)\b|[,.!?]|$)|^(?:this|that)'s\b(?!\s+(?:why|how)\b)", re.I)


def check_ear(rep, lines):
    fails, warns, longest = [], [], 0
    for ln in lines:
        for s in sentences(ln.get("text")):
            n = len(spoken_words(s))
            longest = max(longest, n)
            if n > SENT_HARD:
                fails.append(f"line {lid(ln)} {n} words: \"{s[:50]}…\"")
            elif n > SENT_SOFT:
                warns.append(f"line {lid(ln)} {n} words")
    rep.add("ear.sentences", "script", "fail" if fails else "warn" if warns else "pass",
            f"longest sentence {longest} spoken words",
            f"≤ {SENT_HARD} words (hard), ≤ {SENT_SOFT} (soft)",
            ("; ".join(fails + warns) + ". One idea per sentence: split it") if fails or warns else None)
    orphans = []
    for k, ln in enumerate(lines):
        sents = sentences(ln.get("text"))
        if not sents:
            continue
        m = PRONOUN_RE.match(sents[0])
        if m and (k == 0 or ln.get("role") != "rest"):
            where = "opens the script" if k == 0 else "opens the line"
            orphans.append(f"line {lid(ln)} \"{m.group(0)}\" {where}")
    rep.add("ear.pronouns", "script", "warn" if orphans else "pass",
            f"{plural(len(orphans), 'line')} opening on a pronoun",
            "a pronoun points to the sentence just before (heuristic)",
            ("; ".join(orphans) + ": its referent may sit a line (and a picture change) away; "
             "say the noun unless the previous sentence's subject is clear") if orphans else None)


# ───────────────────────────── order ─────────────────────────────

def resolve_structure(rep, pace, plan, catalogue):
    ids = {s["id"]: s for s in catalogue["structures"]}
    a, b = (pace or {}).get("structure"), (plan or {}).get("structure")
    if a and b and a != b:
        rep.add("order.structure", "script", "fail", f"pace.json {a}, plan.json {b}", "one structure",
                "record the same structure id in both")
        return None
    sid = a or b
    if not sid:
        rep.add("order.structure", "script", "warn", "no structure recorded",
                "pace.json `structure`: an id from structures.json",
                "checked against the default order; record the structure (Broadcast stores it)")
        return {"id": None, "order": {"misconception": "optional", "relax": []}}
    if sid not in ids:
        rep.add("order.structure", "script", "fail", f"unknown structure '{sid}'",
                ", ".join(ids))
        return None
    rep.add("order.structure", "script", "pass", sid, "an id from structures.json")
    return ids[sid]


def names_myth(ln):
    return ln.get("role") == "misconception" or ln.get("myth") is True


CONTENT_STOP = set("this that with from they them their there what when where which about would could should "
                   "have been were your just only than then into most people think thinks like really".split())


def content(text):
    return {w for w in re.findall(r"[a-z']+", (text or "").lower()) if len(w) >= 4 and w not in CONTENT_STOP}


def check_order(rep, pace, plan, lines, spans, length, catalogue):
    """The explanation order (references/order.md)."""
    if pace.get("explainer") is False:
        rep.add("order.structure", "script", "pass", "not an explainer (explainer: false)", "order checks skipped")
        return
    st = resolve_structure(rep, pace, plan, catalogue)
    if st is None:
        return
    eo = catalogue["explanation_order"]
    relax = set(st["order"].get("relax", []))
    rank = {r: i for i, r in enumerate(eo["roles"])}
    if "evidence-in-mechanism" in relax:
        rank["evidence"] = rank["mechanism"]
    if "candidates" in relax:
        rank["candidate"] = rank["misconception"]
    neutral = set(eo["neutral"])

    # order.roles
    problems, last_r, last_ln = [], -1, None
    for ln in lines:
        role = ln.get("role")
        if role in neutral:
            continue
        if role is None:
            problems.append(f"line {lid(ln)} has no role")
            continue
        if role not in rank:
            problems.append(f"line {lid(ln)} role '{role}' isn't in the order"
                            + (" (candidate lines need the question structure)" if role == "candidate" else ""))
            continue
        if rank[role] < last_r:
            problems.append(f"line {lid(ln)} ({role}) comes after line {lid(last_ln)} ({last_ln.get('role')})")
        else:
            last_r, last_ln = rank[role], ln
    if "evidence-in-mechanism" in relax:
        first_mech = next((i for i, ln in enumerate(lines) if ln.get("role") == "mechanism"), None)
        early = [lid(ln) for i, ln in enumerate(lines) if ln.get("role") == "evidence"
                 and (first_mech is None or i < first_mech)]
        if early:
            problems.append(f"evidence before the first mechanism line: line(s) {', '.join(early)}")
    rep.add("order.roles", "script", "fail" if problems else "pass",
            f"{len(lines)} lines" + (f", {plural(len(problems), 'problem')}" if problems else ", in order"),
            " → ".join(eo["roles"]) + (f" (relaxed: {', '.join(sorted(relax))})" if relax else ""),
            "; ".join(problems) if problems else None)

    # order.required
    have = {ln.get("role") for ln in lines}
    req = list(eo["required"]) + [r for r in st["order"].get("require", []) if r not in eo["required"]]
    missing_req = [r for r in req if r not in have]
    missing_exp = [r for r in eo["expected"] if r not in have and r not in req]
    rep.add("order.required", "script", "fail" if missing_req else "warn" if missing_exp else "pass",
            "missing " + ", ".join(missing_req + missing_exp) if missing_req or missing_exp else "all steps present",
            f"{', '.join(req)} required; {', '.join(eo['expected'])} expected",
            "a limit or objection is where fairness goes; evidence is one sourced number or case"
            if missing_exp and not missing_req else None)

    # order.myth
    myth_lines = [ln for ln in lines if names_myth(ln)]
    cands = [ln for ln in lines if ln.get("role") == "candidate"]
    plan_myth = (plan or {}).get("misconception")
    plan_has_myth = bool(plan_myth) and str(plan_myth).strip().lower() not in ("none", "")
    need = st["order"].get("misconception") == "required" or plan_has_myth
    notes, status = [], "pass"
    if len(myth_lines) > 1:
        status = "fail"
        notes.append(f"named {len(myth_lines)} times (lines {', '.join(lid(l) for l in myth_lines)}): "
                     "name it once; repeating the myth reinforces it")
    elif not myth_lines and need and not cands:
        status = "fail"
        notes.append("never named: plan.json has a misconception (or the structure needs one); "
                     "name it once, plainly, as the viewer would say it")
    if len(cands) > 2:
        status = "fail"
        notes.append(f"{len(cands)} candidate answers (at most two)")
    if myth_lines and length:
        i = lines.index(myth_lines[0])
        at = spans[i][0] / length
        if at > MYTH_BY + 1e-6:
            status = "fail" if status == "fail" else "warn"
            notes.append(f"named at {at:.0%} (in the first third)")
        base = content(myth_lines[0].get("text"))
        for ln in lines:
            if ln is myth_lines[0] or names_myth(ln) or len(base) < 3:
                continue
            shared = base & content(ln.get("text"))
            if len(shared) >= 3 and len(shared) >= 0.6 * len(base):
                status = "fail" if status == "fail" else "warn"
                notes.append(f"line {lid(ln)} seems to restate the myth ({', '.join(sorted(shared))})")
    rep.add("order.myth", "script", status,
            f"named {len(myth_lines)} time(s)" + (f", {len(cands)} candidate(s)" if cands else ""),
            "the misconception named once, in the first third",
            "; ".join(notes) or None)

    # order.links
    chain = (plan or {}).get("chain") or []
    counter = (plan or {}).get("counterfactual") or []
    if not chain:
        return
    pos = {str(c.get("id")): k for k, c in enumerate(chain)}
    cpos = {str(c.get("id")): k for k, c in enumerate(counter)}
    probs, warns, seq, cseq, covered = [], [], [], [], set()
    for ln in lines:
        if ln.get("role") != "mechanism":
            continue
        link = ln.get("link")
        if isinstance(link, list):
            if len(link) > 1:
                warns.append(f"line {lid(ln)} carries {len(link)} links (one link per scene)")
            link = link[0] if link else None
        if link is None:
            warns.append(f"mechanism line {lid(ln)} names no chain link")
            continue
        link = str(link)
        covered.add(link)
        if link in pos:
            seq.append((pos[link], ln))
        elif link in cpos:
            cseq.append((cpos[link], ln))
        else:
            probs.append(f"line {lid(ln)} link '{link}' isn't in plan.json's chain")
    for s in (seq, cseq):
        for (a, la), (b, lb) in zip(s, s[1:]):
            if b < a:
                probs.append(f"line {lid(lb)} explains link {b + 1} after line {lid(la)} explained link {a + 1}")
    gaps = [str(c.get("id")) for c in chain if str(c.get("id")) not in covered]
    if gaps:
        probs.append(f"chain link(s) {', '.join(gaps)} have no mechanism line: the chain breaks there")
    rep.add("order.links", "script", "fail" if probs else "warn" if warns else "pass",
            f"{len(chain)} links, {len(covered & set(pos))} explained",
            "mechanism lines walk the chain in order, one link per line",
            "; ".join(probs + warns) or None)


# ───────────────────────────── research and claims ─────────────────────────────

def check_research(rep, research):
    if research is None:
        rep.add("facts.research", "facts", "warn", "no research.json",
                "research.json (references/research.md)", "every number will fail facts.claims without it")
        return {}
    claims = research.get("claims") or []
    probs, warns, seen = [], [], set()
    for c in claims:
        cid = str(c.get("id", "?"))
        miss = [f for f in CLAIM_FIELDS if not str(c.get(f, "")).strip()]
        if miss:
            probs.append(f"{cid} missing {', '.join(miss)}")
        if not re.fullmatch(r"F\d{2,}", cid):
            probs.append(f"id '{cid}' isn't F01-style")
        if cid in seen:
            probs.append(f"{cid} twice")
        seen.add(cid)
        if c.get("source_type") and c["source_type"] not in SOURCE_TYPES:
            probs.append(f"{cid} source_type '{c['source_type']}'")
        if c.get("confidence") and c["confidence"] not in CONFIDENCE:
            probs.append(f"{cid} confidence '{c['confidence']}'")
        if c.get("verification") and c["verification"] not in VERIFICATION:
            probs.append(f"{cid} verification '{c['verification']}'")
        if c.get("source_type") == "company-authored" and not c.get("org"):
            warns.append(f"{cid} is company-authored with no `org` (the name said aloud)")
        if c.get("approved") is True and c.get("confidence") == "low":
            probs.append(f"{cid} approved at low confidence")
        # stats only: digits, and numbers past nine in words ("the two waves" is wording, not a statistic)
        nums = [n for n in quantities(c.get("claim", "")) if n["value"] >= 10 or n.get("digits")]
        qnums = quantities(c.get("quote", ""))
        for n in nums:
            if not traced(n, qnums):
                probs.append(f"{cid} claim number {n['value']:g} isn't in its quote (change the wording, not the quote)")
                break
    for e in research.get("excluded") or []:
        if not str(e.get("reason", "")).strip():
            probs.append(f"excluded \"{str(e.get('item', '?'))[:40]}\" has no reason")
    qs = research.get("questions") or []
    unanswered = [str(q.get("id", "?")) for q in qs if not q.get("answer")]
    if not qs:
        warns.append("no research questions (write them before searching)")
    if unanswered:
        probs.append(f"question(s) {', '.join(unanswered)} have no answer (claim ids or \"not found\")")
    rep.add("facts.research", "facts", "fail" if probs else "warn" if warns else "pass",
            f"{len(claims)} claims, {len(research.get('excluded') or [])} excluded, {len(qs)} questions",
            "every claim: quote, source, source type, access date, confidence, caveat, verification; "
            "every exclusion a reason",
            "; ".join(probs + warns) or None)
    return {str(c.get("id")): c for c in claims}


def approved(c):
    return c.get("approved", True) is not False and c.get("confidence") != "low"


def check_claims(rep, lines, claims):
    probs, uncited_factual, company = [], [], []
    numbers_seen = 0
    for ln in lines:
        cited = [str(x) for x in (ln.get("claims") or [])]
        for cid in cited:
            if cid not in claims:
                probs.append(f"line {lid(ln)} cites {cid}, not in research.json")
            elif not approved(claims[cid]):
                probs.append(f"line {lid(ln)} cites {cid}, not approved (approved false or low confidence)")
        good = [claims[c] for c in cited if c in claims and approved(claims[c])]
        pool = []
        for c in good:
            pool += quantities(c.get("claim", "")) + quantities(c.get("quote", ""))
        found = []
        for field in ("text", "caption", "card"):
            for q in quantities(ln.get(field) or ""):
                found.append((field, q))
        for field, q in found:
            numbers_seen += 1
            if not traced(q, pool):
                where = "spoken" if field == "text" else field
                if not cited:
                    probs.append(f"line {lid(ln)} {where} number {q['value']:g} cites no claim")
                else:
                    probs.append(f"line {lid(ln)} {where} number {q['value']:g} isn't in {', '.join(cited)}")
        if not cited and ln.get("role") in ("misconception", "mechanism", "evidence", "candidate"):
            uncited_factual.append(lid(ln))
        for c in good:
            if c.get("source_type") == "company-authored":
                org = c.get("org") or ""
                said = (ln.get("text") or "").lower()
                if not org or not any(w.lower() in said for w in re.findall(r"[A-Za-z][\w'-]+", org)):
                    company.append(f"line {lid(ln)} cites {c.get('id')} ({org or 'company-authored'}) "
                                   "without naming it aloud")
    dedup = list(dict.fromkeys(probs))
    rep.add("facts.claims", "facts", "fail" if dedup else "pass",
            f"{numbers_seen} numbers, {plural(len(dedup), 'problem')}",
            "every spoken, caption and card number is in a cited, approved claim's claim or quote",
            "; ".join(dedup) or None)
    rep.add("facts.cited", "facts", "warn" if uncited_factual else "pass",
            f"{len(uncited_factual)} factual lines without claim ids",
            "misconception, mechanism and evidence lines cite claim ids",
            f"line(s) {', '.join(uncited_factual)}: cite the claim or cut the line" if uncited_factual else None)
    if company or any(c.get("source_type") == "company-authored" for c in claims.values()):
        rep.add("facts.company", "facts", "warn" if company else "pass",
                f"{len(company)} company-authored citations unnamed",
                "a company's own study is named aloud in the line that uses it",
                "; ".join(company) or None)


# ───────────────────────────── plan ─────────────────────────────

def check_plan(rep, plan, lines, claims, catalogue):
    if plan is None:
        rep.add("plan.schema", "script", "warn", "no plan.json", "plan.json before the lines (references/plan.md)")
        return
    probs, warns = [], []
    obj = str(plan.get("objective", ""))
    if not obj:
        probs.append("no objective")
    elif not obj.lower().startswith("after watching, the viewer can explain"):
        warns.append("objective doesn't start \"After watching, the viewer can explain\"")
    if not str(plan.get("misconception", "")).strip():
        probs.append("no misconception (the viewer's words, or \"none\")")
    chain = plan.get("chain") or []
    if not CHAIN_MIN <= len(chain) <= CHAIN_MAX:
        probs.append(f"chain has {len(chain)} links ({CHAIN_MIN}–{CHAIN_MAX})")
    for c in chain + (plan.get("counterfactual") or []):
        cl = [str(x) for x in c.get("claims") or []]
        if not cl:
            probs.append(f"link {c.get('id')} cites no claim")
        for x in cl:
            if claims and x not in claims:
                probs.append(f"link {c.get('id')} cites {x}, not in research.json")
    b = plan.get("budget") or {}
    sec, wpm, w = b.get("seconds"), b.get("wpm", BUDGET_WPM), b.get("words")
    if not isinstance(sec, (int, float)) or not isinstance(w, (int, float)):
        probs.append("budget needs seconds and words")
    elif abs(w - sec * wpm / 60) > 1.5:
        probs.append(f"budget words {w} ≠ {sec} s × {wpm} ÷ 60 = {sec * wpm / 60:.0f}")
    if not plan.get("structure"):
        warns.append("no structure")
    elif plan["structure"] not in {s["id"] for s in catalogue["structures"]}:
        probs.append(f"unknown structure '{plan['structure']}'")
    rep.add("plan.schema", "script", "fail" if probs else "warn" if warns else "pass",
            f"{len(chain)}-link chain, budget {w} words" if w else f"{len(chain)}-link chain",
            "objective, misconception, 3–6 linked claims, budget = seconds × 160 ÷ 60, structure",
            "; ".join(probs + warns) or None)

    # plan.facts
    facts = plan.get("facts") or []
    probs, warns = [], []
    cited = {}
    for ln in lines:
        for x in ln.get("claims") or []:
            cited.setdefault(str(x), []).append(lid(ln))
    sorted_ids = set()
    for f in facts:
        cid, out = str(f.get("claim", "?")), f.get("outcome")
        sorted_ids.add(cid)
        if out not in OUTCOMES:
            probs.append(f"{cid} outcome '{out}' (SAY, SHOW, LABEL, POST CAPTION, CUT)")
            continue
        if claims and cid not in claims:
            probs.append(f"{cid} isn't in research.json")
        if f.get("qualification") and out not in ("SAY", "LABEL"):
            probs.append(f"{cid} is a qualification sorted {out}: qualifications are SAY, never cut")
        if out == "LABEL":
            via = f.get("via")
            if via not in ("say", "show"):
                probs.append(f"{cid} LABEL without via say|show (no on-screen labels: say it or show it)")
            elif via == "say" and cid not in cited:
                probs.append(f"{cid} LABEL via say, but no line cites it")
        if out == "SAY" and cid not in cited:
            probs.append(f"{cid} is SAY, but no line cites it")
        if out == "CUT" and cid in cited:
            probs.append(f"{cid} is CUT, but line(s) {', '.join(cited[cid])} cite it")
        if out == "POST CAPTION" and cid in cited:
            warns.append(f"{cid} is POST CAPTION, but line(s) {', '.join(cited[cid])} cite it")
    unsorted = [c for c in claims if c not in sorted_ids]
    if unsorted:
        warns.append(f"claim(s) {', '.join(unsorted)} have no outcome")
    stray = [c for c in cited if c not in sorted_ids and facts]
    if stray:
        warns.append(f"line citations {', '.join(stray)} aren't in plan.json facts")
    rep.add("plan.facts", "script", "fail" if probs else "warn" if warns else "pass",
            f"{len(facts)} facts sorted",
            "one outcome per fact; qualifications SAY; SAY cited by a line; CUT nowhere",
            "; ".join(probs + warns) or None)

    # plan.analogies
    analogies = plan.get("analogies") or []
    probs = []
    for a in analogies:
        name = a.get("name", "?")
        card = a.get("card") or []
        if len(card) < 2:
            probs.append(f"'{name}' card has {len(card)} row(s) (map every relationship)")
        if any(not r.get("part") or not r.get("real") for r in card):
            probs.append(f"'{name}' card row without part or real thing")
        if not any(r.get("maps") is False and str(r.get("breaks", "")).strip() for r in card):
            probs.append(f"'{name}' card has no row where it breaks")
        if a.get("decision") not in DECISIONS:
            probs.append(f"'{name}' decision '{a.get('decision')}' ({', '.join(sorted(DECISIONS))})")
    if analogies:
        rep.add("plan.analogies", "script", "fail" if probs else "pass", f"{len(analogies)} analogies",
                "each: part → real thing rows, at least one where it breaks, a decision",
                "; ".join(probs) or None)

    # plan.budget
    if isinstance(w, (int, float)) and w > 0:
        n = sum(len(spoken_words(ln.get("text"))) for ln in lines)
        r = n / w
        st = "fail" if r > BUDGET_FAIL else "warn" if r > BUDGET_WARN else "pass"
        rep.add("plan.budget", "script", st, f"{n} spoken words of {w:g} budgeted ({r:.0%})",
                f"≤ {BUDGET_WARN:.0%} of the budget (fail over {BUDGET_FAIL:.0%})",
                "cut a SAY fact to SHOW or POST CAPTION; never speed the voice up" if st != "pass" else None)


def run_script_checks(rep, a, pace, lines, spans, length):
    """Called by qa.py --stage script after the pacing checks."""
    P = a.project
    pj = (lambda *p: os.path.join(P, *p)) if P else (lambda *p: None)
    catalogue = load_structures()
    plan = load_json(getattr(a, "plan", None) or pj("plan.json"))
    research = load_json(getattr(a, "research", None) or pj("research.json"))
    lexicon = load_lexicon(lexicon_paths(P, pace, getattr(a, "lexicon", None)))
    check_order(rep, pace, plan, lines, spans, length, catalogue)
    check_spoken(rep, lines, lexicon)
    check_captions(rep, lines)
    check_ear(rep, lines)
    claims = check_research(rep, research)
    check_claims(rep, lines, claims)
    check_plan(rep, plan, lines, claims, catalogue)
