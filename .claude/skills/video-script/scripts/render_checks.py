"""Render-stage checks for qa.py (rule audit 2026-12-14, "Move list → qa.py, render stage"; Matthew: every computable
rule becomes an automatic check). Imported by qa.py; run them with `qa.py --stage render`. Not a separate tool.
Thresholds and the reasons for them: animated-video references/review.md (Measured checks) and real-sfx
references/studio-sound.md (the sound items).

Checks (ids as they appear in qa-render.json):
  sync.transcript  ASR words.json says the spoken lines (pace.json `text`) word for word: 0 differences after
                   normalising case, punctuation, hyphens, apostrophes, digits ("20" = "twenty") and lexicon
                   respellings (the key, its `say`, or a listed `heard` form all count as the word)          fail
  mix.musicGap     voice stem minus music stem while a word is spoken (50 ms RMS windows): 10-12 dB passes,
                   8-14 passes with a note, outside 8-14 warns, beyond 20 dB (music inaudible) or below 0 dB
                   (music over the voice) fails. Stems: film/sound/work/stem_voice.wav + stem_music.wav
  sound.keyWords   no one-shot onset inside a key spoken word (± 2 frames). Key words: the words qa-facts
                   `keyed` events land on, qa-facts `key_words` [{word, after}], and pace.json lines' `key`
                   lists. A sound keyed to that same word (cues.json `word`) is its answer and is exempt     fail
  render.dead      blackdetect / freezedetect runs ≥ 0.5 s outside planned holds (qa-facts `holds`
                   [[from, to]]), silencedetect (-50 dB) runs ≥ 1 s                                         fail
  frame0.alive     frame 0 is not black (mean luma < 20) or near-uniform (luma std < 5), and frame 6 differs
                   from it (mean |Δ| ≥ 1.0 at 270 px wide)                                                   fail
  render.flicker   a frame-to-frame step in mean luma > 3.0 that is not within ± 1 frame of a qa-facts cut
                   (or inside a wipe: cut .. cut + wipe frames)                                             fail
  rights.sfx       a cue using sfx-01…sfx-28 (by id, or by file name via video-edit's catalog.json, rights
                   "unverified") fails unless the render is a draft (`--draft` or qa-facts `draft: true`),
                   which warns
Missing inputs are `warn` records under the check's own id (Ch 9 rule: auto-written inputs, missing = warn).

One table for the values that were scattered (rule audit, contradictions 17 and 18): HOLD_S and SFX_DENSITY below;
qa.py's `timing.hold` and `timing.sfxDensity` read them.
"""

import array
import bisect
import difflib
import hashlib
import json
import os
import re
import statistics
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.abspath(os.path.join(HERE, "..", ".."))
CATALOG = os.path.join(SKILLS, "video-edit", "assets", "sfx", "catalog.json")

# ───────────────────────────── the one table (rule audit: unify) ─────────────────────────────

HOLD_S = 1.5                     # s every on-screen label or number stays before the next element (key or not)
SFX_PER_S = 4                    # one-shots in any 1 s, every kind (fail)
SFX_DENSITY = {                  # one-shots per 10 s on average, by film kind (warn above)
    "explainer": 5.0,            # voice-led film with a music bed (Grand Canyon 01 ran 2.7: well under)
    "app-reel": 7.0,             # UI / screen reel where the sound carries the taps (the lab's app reel)
}
DEFAULT_KIND = "explainer"

# ───────────────────────────── thresholds ─────────────────────────────

GAP_PASS = (10.0, 12.0)          # dB voice over music while speaking (studio-sound: 10-12 dB under)
GAP_WARN = (8.0, 14.0)           # outside: warn
GAP_FAIL = 20.0                  # above: fail (Moon tides v1 measured 46 dB under and Matthew heard no music)
GAP_FAIL_LOW = 0.0               # below: the music is louder than the voice
KEY_TOL_FRAMES = 2               # sound.keyWords: a one-shot onset within the word ± 2 frames
DEAD_PICTURE_S = 0.5             # black or frozen picture
DEAD_SOUND_S = 1.0               # silence
SILENCE_DB = -50                 # silencedetect noise floor
BLACK_PIX = 0.10                 # blackdetect pixel threshold (share of the luma range)
FREEZE_NOISE = "-60dB"           # freezedetect noise (ffmpeg's default 0.001)
FRAME0_BLACK = 20.0              # mean luma (0-255; video black is 16)
FRAME0_UNIFORM = 5.0             # luma standard deviation
FRAME0_STILL = 1.0               # mean |frame 0 - frame 6| luma; the accepted bars measure 3.3 and 7.0
FLICKER_STEP = 3.0               # luma step; accepted bars: every step > 3 was a cut, the largest other 2.6
FLICKER_TOL_FRAMES = 1
ANALYSIS_W = 270                 # frames are analysed at quarter scale (the bar films' size)


def _status(rep, cid, cat, status, measured, threshold, note=None):
    rep.add(cid, cat, status, measured, threshold, note)


def _missing(rep, cid, cat, threshold, what):
    rep.add(cid, cat, "warn", "inputs missing", threshold, what)


def _join(items, limit=300):
    out = "; ".join(items)
    return out if len(out) <= limit else out[:limit - 1] + "…"


def fmt(t):
    return f"{t:.2f}s"


# ───────────────────────────── 1. sync.transcript ─────────────────────────────

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen " \
       "seventeen eighteen nineteen".split()
TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()


def num_words(n):
    """Cardinal words for 0 ≤ n < 10^12: 205 → two hundred five (no "and")."""
    if n < 20:
        return [ONES[n]]
    if n < 100:
        return [TENS[n // 10 - 2]] + ([ONES[n % 10]] if n % 10 else [])
    if n < 1000:
        return [ONES[n // 100], "hundred"] + (num_words(n % 100) if n % 100 else [])
    for size, name in ((10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if n >= size:
            return num_words(n // size) + [name] + (num_words(n % size) if n % size else [])
    return [str(n)]


def year_words(n):
    """1100-2099 said as a year: 2014 → twenty fourteen, 1905 → nineteen oh five; None otherwise."""
    if not (1100 <= n <= 2099) or n % 100 == 0 or 2000 <= n <= 2009:
        return None
    hi, lo = divmod(n, 100)
    return num_words(hi) + (["oh", ONES[lo]] if lo < 10 else num_words(lo))


def _clean(tok):
    return re.sub(r"[^a-z0-9]", "", tok.lower())


def tokenize(text):
    """Words, lower case, without punctuation or apostrophes; hyphenated words split."""
    text = (text or "").replace("’", "'").replace("—", " ").replace("–", " ")
    out = []
    for raw in re.split(r"[\s/-]+", text):
        if not raw:
            continue
        m = re.fullmatch(r"[^\w$]*(\$?)([\d,]*\d(?:\.\d+)?)(%?)[^\w]*", raw)
        if m:  # a number as digits: keep the digits for expand_numbers
            out.append(("$" if m.group(1) else "") + m.group(2).replace(",", "") + m.group(3))
            continue
        t = _clean(raw)
        if t:
            out.append(t)
    return out


def expand_numbers(toks, ref_joined):
    """Digits (as ASR writes them) to words; a year form is used when the script says it that way."""
    out = []
    for t in toks:
        m = re.fullmatch(r"(\$?)(\d+)(?:\.(\d+))?(%?)", t)
        if not m:
            out.append(t)
            continue
        n = int(m.group(2))
        words = num_words(n)
        yw = year_words(n)
        if yw and " ".join(yw) in ref_joined and " ".join(words) not in ref_joined:
            words = yw
        if m.group(3):
            words = words + ["point"] + [ONES[int(d)] for d in m.group(3)]
        if m.group(4):
            words = words + ["percent"]
        if m.group(1):
            words = words + ["dollars"]
        out += words
    return out


def lexicon_variants(lexicon):
    """Lexicon key → its token variants: the word as written, its `say`, the `say` joined, any `heard` forms."""
    out = []
    for key, v in (lexicon or {}).items():
        say = v.get("say") if isinstance(v, dict) else v
        heard = v.get("heard", []) if isinstance(v, dict) else []
        forms = [key] + ([say] if say else []) + ([re.sub(r"[\s-]+", "", say)] if say else []) + list(heard)
        seqs = {tuple(tokenize(f)) for f in forms if tokenize(f)}
        out.append((f"§{_clean(key) or key}", sorted(seqs, key=len, reverse=True)))
    return out


def apply_lexicon(toks, variants):
    """Replace every occurrence of a lexicon word's variants with one shared token, longest variant first."""
    if not variants:
        return list(toks)
    flat = sorted(((seq, tag) for tag, seqs in variants for seq in seqs), key=lambda x: -len(x[0]))
    out, i = [], 0
    while i < len(toks):
        for seq, tag in flat:
            if tuple(toks[i:i + len(seq)]) == seq:
                out.append(tag)
                i += len(seq)
                break
        else:
            out.append(toks[i])
            i += 1
    return out


def transcript_diff(lines, W, lexicon=None):
    """[(kind, script words, heard words, time)] for every difference between the lines and words.json."""
    variants = lexicon_variants(lexicon)
    ref = apply_lexicon([t for ln in lines for t in tokenize(ln.get("text", ""))], variants)
    ref_joined = " ".join(ref)
    hyp, times = [], []
    for w in W:
        exp = expand_numbers(tokenize(w.get("w", "")), ref_joined)
        hyp += exp
        times += [w.get("s", 0.0)] * len(exp)
    hyp_l = apply_lexicon(hyp, variants)
    # map back each lexicon-collapsed position to a time
    t_l, i = [], 0
    for tok in hyp_l:
        t_l.append(times[i] if i < len(times) else (times[-1] if times else 0.0))
        if tok.startswith("§"):
            seq_len = next((len(s) for tag, seqs in variants if tag == tok for s in seqs
                            if tuple(hyp[i:i + len(s)]) == s), 1)
            i += seq_len
        else:
            i += 1
    sm = difflib.SequenceMatcher(None, ref, hyp_l, autojunk=False)
    diffs = []
    show = lambda toks: " ".join(t.lstrip("§") for t in toks) or "—"
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op == "equal":
            continue
        at = t_l[b1] if b1 < len(t_l) else (t_l[-1] if t_l else 0.0)
        diffs.append((op, show(ref[a1:a2]), show(hyp_l[b1:b2]), at))
    return diffs, len(ref)


def check_transcript(rep, lines, W, lexicon):
    thr = "0 word differences from the spoken lines (case, punctuation, digits, lexicon normalised)"
    if not lines or not W:
        _missing(rep, "sync.transcript", "sync", thr, "no pace.json lines or no words.json")
        return
    diffs, n = transcript_diff(lines, W, lexicon)
    notes = [f"{fmt(t)} script \"{a}\" heard \"{b}\"" for _, a, b, t in diffs]
    _status(rep, "sync.transcript", "sync", "fail" if diffs else "pass",
            f"{len(diffs)} difference(s) in {n} script words", thr,
            _join(notes) + " (regenerate the line, or add a lexicon entry / fix words.json)" if diffs else None)


# ───────────────────────────── audio helpers ─────────────────────────────

def decode_audio(path, sr=16000):
    """Mono 16-bit samples, or None when ffmpeg can't read an audio stream."""
    try:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le",
                            "-"], capture_output=True)
    except OSError:
        return None
    if r.returncode or not r.stdout:
        return None
    a = array.array("h")
    a.frombytes(r.stdout[:len(r.stdout) // 2 * 2])
    return a


def window_rms(a, hop):
    out = []
    for i in range(0, len(a) - hop + 1, hop):
        seg = a[i:i + hop]
        out.append((sum(x * x for x in seg) / hop) ** 0.5 / 32768.0)
    return out


def db(x):
    import math
    return 20 * math.log10(x) if x > 0 else float("-inf")


# ───────────────────────────── 2. mix.musicGap ─────────────────────────────

def check_music_gap(rep, W, voice_path, music_path, sr=16000):
    thr = (f"music {GAP_PASS[0]:.0f}-{GAP_PASS[1]:.0f} dB under the voice while speaking (warn outside "
           f"{GAP_WARN[0]:.0f}-{GAP_WARN[1]:.0f}, fail beyond {GAP_FAIL:.0f} or music over the voice)")
    missing = [p for p in (voice_path, music_path) if not p or not os.path.exists(p)]
    if missing or not W:
        _missing(rep, "mix.musicGap", "sound", thr,
                 ("no " + ", ".join(str(p) for p in missing) if missing else "no words.json")
                 + ": write the stems (mix.py stem: sound/work/stem_voice.wav, stem_music.wav)")
        return
    v, m = decode_audio(voice_path, sr), decode_audio(music_path, sr)
    if not v or not m:
        _missing(rep, "mix.musicGap", "sound", thr, "a stem has no readable audio")
        return
    hop = int(sr * 0.05)
    rv, rm = window_rms(v, hop), window_rms(m, hop)
    n = min(len(rv), len(rm))
    starts = sorted((w["s"], w["e"]) for w in W)
    ss = [s for s, _ in starts]

    def speaking(t):
        i = bisect.bisect_right(ss, t) - 1
        return i >= 0 and starts[i][0] <= t <= starts[i][1]

    sp = [i for i in range(n) if speaking((i + 0.5) * 0.05)]
    sps = set(sp)
    pa = [i for i in range(n) if i not in sps]
    if not sp:
        _missing(rep, "mix.musicGap", "sound", thr, "no spoken window inside the stems")
        return
    lv = db(statistics.fmean(rv[i] for i in sp))
    lm = db(statistics.fmean(rm[i] for i in sp))
    gap = lv - lm
    lp = db(statistics.fmean(rm[i] for i in pa)) if pa else None
    if gap > GAP_FAIL or gap < GAP_FAIL_LOW:
        st = "fail"
    elif not (GAP_WARN[0] <= gap <= GAP_WARN[1]):
        st = "warn"
    else:
        st = "pass"
    note = None
    if st != "pass" or not (GAP_PASS[0] <= gap <= GAP_PASS[1]):
        note = ("music inaudible under the voice: raise it" if gap > GAP_PASS[1] else "music crowds the voice: lower it")
        note += f" (set the gain from this measurement; aim {sum(GAP_PASS) / 2:.0f} dB)"
    meas = f"{gap:.1f} dB (voice {lv:.1f}, music {lm:.1f} dBFS while speaking"
    meas += f"; music in pauses {lp:.1f})" if lp is not None and lp > float("-inf") else ")"
    _status(rep, "mix.musicGap", "sound", st, meas, thr, note)


# ───────────────────────────── 3. sound.keyWords ─────────────────────────────

def _n(w):
    return _clean(w.replace("’", "'"))


def word_index(W, word, after=0.0, lo=None, hi=None):
    """Index of the first words.json word starting a match of `word` at or after `after` (within [lo, hi))."""
    p = [t for t in (_n(x) for x in (word or "").split()) if t]
    toks = [_n(w.get("w", "")) for w in W]
    for i in range(len(toks) - len(p) + 1):
        if not p:
            break
        if W[i]["s"] < after - 1e-6 or (lo is not None and W[i]["s"] < lo - 1e-6):
            continue
        if hi is not None and W[i]["s"] >= hi:
            break
        if toks[i:i + len(p)] == p:
            return i, i + len(p) - 1
    return None


def key_words(W, facts, lines, spans):
    """Key spoken words as {(first, last): label}: keyed events, qa-facts key_words, pace lines' `key`."""
    out = {}
    for k in (facts or {}).get("keyed") or []:
        r = word_index(W, k.get("word"), k.get("after", 0.0))
        if r:
            out[r] = f"\"{k.get('word')}\" ({(k.get('what') or 'keyed')[:24]})"
    for k in (facts or {}).get("key_words") or []:
        k = {"word": k} if isinstance(k, str) else k
        r = word_index(W, k.get("word"), k.get("after", 0.0))
        if r:
            out[r] = f"\"{k.get('word')}\""
    for ln, sp in zip(lines or [], spans or []):
        for kw in ln.get("key") or []:
            r = word_index(W, kw, lo=sp[0] - 0.05, hi=sp[1] + 0.05)
            if r:
                out[r] = f"\"{kw}\" (line {ln.get('id')})"
    return out


def is_bed(c):
    return bool(c.get("bed")) or bool(re.search(r"\bbed\b|whole film|ambien", c.get("note", "") or "", re.I))


def check_key_words(rep, W, facts, lines, spans, cues, fps):
    thr = f"no one-shot onset inside a key spoken word (± {KEY_TOL_FRAMES} frames)"
    if cues is None or not W:
        _missing(rep, "sound.keyWords", "sound", thr, "no cues.json" if cues is None else "no words.json")
        return
    keys = key_words(W, facts, lines, spans)
    if not keys:
        _missing(rep, "sound.keyWords", "sound", thr,
                 "no key words: qa-facts keyed / key_words or pace.json lines' \"key\" name them")
        return
    tol = KEY_TOL_FRAMES / fps
    shots = [c for c in cues if not is_bed(c)]
    hits = []
    for c in shots:
        own = word_index(W, c["word"], c.get("after", 0.0)) if c.get("word") else None
        for (a, b), label in keys.items():
            if own == (a, b):
                continue
            if W[a]["s"] - tol <= c["t"] <= W[b]["e"] + tol:
                hits.append(f"{fmt(c['t'])} {(c.get('note') or c.get('src') or '')[:28]} on {label}")
    _status(rep, "sound.keyWords", "sound", "fail" if hits else "pass",
            f"{len(shots)} one-shots vs {len(keys)} key words, {len(hits)} on a key word", thr,
            _join(hits) + " (move the sound into the pause before or after)" if hits else None)


# ───────────────────────────── 4. render.dead ─────────────────────────────

def _spans(text, start_key, end_key, total):
    starts = [float(x) for x in re.findall(start_key + r":\s*(-?[0-9.]+)", text)]
    ends = [float(x) for x in re.findall(end_key + r":\s*(-?[0-9.]+)", text)]
    out = []
    for i, s in enumerate(starts):
        out.append((max(0.0, s), ends[i] if i < len(ends) else total))
    return out


def detect_dead(video, total):
    """(black, frozen, silent, has_audio) spans from one ffmpeg pass."""
    try:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", video,
                            "-vf", f"blackdetect=d={DEAD_PICTURE_S}:pix_th={BLACK_PIX},"
                                   f"freezedetect=n={FREEZE_NOISE}:d={DEAD_PICTURE_S}",
                            "-af", f"silencedetect=n={SILENCE_DB}dB:d={DEAD_SOUND_S}", "-f", "null", "-"],
                           capture_output=True, text=True)
    except OSError:
        return None
    err = r.stderr
    has_audio = bool(re.search(r"Stream #\S+.*Audio:", err))
    if not has_audio:  # no audio stream: run the picture filters alone
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-an",
                            "-vf", f"blackdetect=d={DEAD_PICTURE_S}:pix_th={BLACK_PIX},"
                                   f"freezedetect=n={FREEZE_NOISE}:d={DEAD_PICTURE_S}", "-f", "null", "-"],
                           capture_output=True, text=True)
        err = r.stderr
    black = [(float(a), float(b)) for a, b in re.findall(r"black_start:([0-9.]+) black_end:([0-9.]+)", err)]
    frozen = _spans(err, r"freeze_start", r"freeze_end", total)
    silent = _spans(err, r"silence_start", r"silence_end", total) if has_audio else []
    return black, frozen, silent, has_audio


def planned(span, holds, slack=0.1):
    a, b = span
    return any(h0 - slack <= a and b <= h1 + slack for h0, h1 in holds)


def holds_of(facts):
    out = []
    for h in (facts or {}).get("holds") or []:
        if isinstance(h, dict):
            h = (h.get("from", h.get("in")), h.get("to", h.get("out")))
        if h and h[0] is not None and h[1] is not None:
            out.append((float(h[0]), float(h[1])))
    return out


def check_dead(rep, video, facts, total):
    thr = (f"no black or frozen picture ≥ {DEAD_PICTURE_S} s outside qa-facts holds, no silence ≥ {DEAD_SOUND_S:.0f} s "
           f"(below {SILENCE_DB} dB)")
    if not video or not os.path.exists(video):
        _missing(rep, "render.dead", "visual", thr, f"no render ({video})")
        return
    d = detect_dead(video, total)
    if d is None:
        _missing(rep, "render.dead", "visual", thr, "ffmpeg not available")
        return
    black, frozen, silent, has_audio = d
    holds = holds_of(facts)
    bad = [f"black {fmt(a)}–{fmt(b)}" for a, b in black if b - a >= DEAD_PICTURE_S and not planned((a, b), holds)]
    bad += [f"frozen {fmt(a)}–{fmt(b)}" for a, b in frozen if b - a >= DEAD_PICTURE_S and not planned((a, b), holds)]
    bad += [f"silent {fmt(a)}–{fmt(b)}" for a, b in silent if b - a >= DEAD_SOUND_S]
    st = "fail" if bad else "warn" if not has_audio else "pass"
    meas = f"{len(black)} black, {len(frozen)} frozen, {len(silent)} silent run(s)"
    if holds:
        meas += f"; {len(holds)} planned hold(s)"
    _status(rep, "render.dead", "visual", st, meas, thr,
            _join(bad) if bad else ("the render has no audio stream: silence not checked" if not has_audio else None))


# ───────────────────────────── video helpers ─────────────────────────────

def probe_size(video):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", video], capture_output=True, text=True, check=True)
        w, h = (int(x) for x in r.stdout.strip().split(",")[:2])
        return w, h
    except (OSError, ValueError, subprocess.CalledProcessError):
        return None


def gray_frames(video, select=None, width=ANALYSIS_W):
    """Frames as gray bytes at `width` px wide (even height), or None."""
    size = probe_size(video)
    if not size:
        return None
    w, h = size
    hh = max(2, int(round(h * width / w / 2)) * 2)
    vf = (f"select='{select}'," if select else "") + f"scale={width}:{hh},format=gray"
    args = ["ffmpeg", "-v", "error", "-i", video, "-an", "-vf", vf]
    if select:
        args += ["-fps_mode", "vfr"]
    r = subprocess.run(args + ["-f", "rawvideo", "-"], capture_output=True)
    n = width * hh
    if r.returncode or len(r.stdout) < n:
        return None
    return [r.stdout[i:i + n] for i in range(0, len(r.stdout) - n + 1, n)]


# ───────────────────────────── 5. frame0.alive ─────────────────────────────

def check_frame0(rep, video):
    thr = (f"frame 0 not black (mean luma ≥ {FRAME0_BLACK:.0f}) or uniform (std ≥ {FRAME0_UNIFORM:.0f}); frame 6 "
           f"differs (mean |Δ| ≥ {FRAME0_STILL})")
    if not video or not os.path.exists(video):
        _missing(rep, "frame0.alive", "visual", thr, f"no render ({video})")
        return
    fr = gray_frames(video, r"eq(n\,0)+eq(n\,6)")
    if not fr or len(fr) < 2:
        _missing(rep, "frame0.alive", "visual", thr, "could not read frames 0 and 6")
        return
    a, b = fr[0], fr[1]
    mean, std = statistics.fmean(a), statistics.pstdev(a)
    diff = sum(abs(x - y) for x, y in zip(a, b)) / len(a)
    bad = []
    if mean < FRAME0_BLACK:
        bad.append("frame 0 is black")
    elif std < FRAME0_UNIFORM:
        bad.append("frame 0 is near-uniform (no picture or card)")
    if diff < FRAME0_STILL:
        bad.append("frame 6 is the same as frame 0 (the subject must already be moving)")
    _status(rep, "frame0.alive", "visual", "fail" if bad else "pass",
            f"frame 0 luma mean {mean:.1f}, std {std:.1f}; frame 0→6 Δ {diff:.2f}", thr, _join(bad) or None)


# ───────────────────────────── 6. render.flicker ─────────────────────────────

def luma_series(video):
    fr = gray_frames(video, width=64)
    return [sum(f) / len(f) for f in fr] if fr else None


def check_flicker(rep, video, facts, fps):
    thr = f"mean-luma steps > {FLICKER_STEP} only within ± {FLICKER_TOL_FRAMES} frame of a cut (or inside its wipe)"
    if not video or not os.path.exists(video):
        _missing(rep, "render.flicker", "visual", thr, f"no render ({video})")
        return
    facts = facts or {}
    if facts.get("cuts") is None:
        _missing(rep, "render.flicker", "visual", thr, "no qa-facts cuts: every step counts as unexplained")
        cuts = []
        missing = True
    else:
        cuts, missing = facts.get("cuts") or [], False
    wipes = {round(w.get("at", 0) * fps): w.get("frames", 0) for w in facts.get("wipes") or []}
    windows = []
    for c in cuts:
        f = round(c * fps)
        windows.append((f - FLICKER_TOL_FRAMES, f + wipes.get(f, 0) + FLICKER_TOL_FRAMES))
    v = luma_series(video)
    if not v:
        if not missing:
            _missing(rep, "render.flicker", "visual", thr, "could not read the frames")
        return
    steps = [(i, v[i] - v[i - 1]) for i in range(1, len(v)) if abs(v[i] - v[i - 1]) > FLICKER_STEP]
    bad = [(i, d) for i, d in steps if not any(a <= i <= b for a, b in windows)]
    if missing:
        rep.checks[-1]["measured"] = f"inputs missing; {len(steps)} step(s) > {FLICKER_STEP}"
        if bad:
            rep.checks[-1]["note"] = _join([f"frame {i} ({fmt(i / fps)}) {d:+.1f}" for i, d in bad])
        return
    _status(rep, "render.flicker", "visual", "fail" if bad else "pass",
            f"{len(steps)} luma step(s) > {FLICKER_STEP} over {len(v)} frames, {len(bad)} away from a cut", thr,
            _join([f"frame {i} ({fmt(i / fps)}) {d:+.1f}" for i, d in bad])
            + " (look at a strip around it: a state switching early, a flash, a camera clipping)" if bad else None)


# ───────────────────────────── 7. rights.sfx ─────────────────────────────

def load_catalog(path=CATALOG):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def unverified(entry):
    return "unverified" in (entry.get("rights_status") or "")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve_src(src, roots):
    if not src:
        return None
    for r in [""] + list(roots):
        p = os.path.join(r, src) if r else src
        if os.path.isfile(p):
            return p
    return None


def rights_hits(cues, catalog, roots=()):
    """[(cue, catalog entry)] for every cue whose sound is an unverified-rights library file."""
    by_id = {e["id"]: e for e in catalog}
    by_file = {}
    for e in catalog:
        f = (e.get("file") or "").lower()
        if f:
            by_file[f] = e
            by_file[os.path.splitext(f)[0]] = e
    hits = []
    for c in cues:
        src = c.get("src") or ""
        e = None
        for m in re.findall(r"\bsfx-(\d{2})\b", src + " " + (c.get("note") or ""), re.I):
            e = by_id.get(f"sfx-{m}")
            if e:
                break
        if e is None:
            base = os.path.basename(src).lower()
            cand = by_file.get(base) or by_file.get(os.path.splitext(base)[0])
            if cand:
                path = resolve_src(src, roots)
                # a different file that only shares the name is not the catalog's sound
                if not (path and cand.get("sha256") and sha256(path) != cand["sha256"]):
                    e = cand
        if e and unverified(e):
            hits.append((c, e))
    return hits


def check_rights(rep, cues, draft, catalog_path=CATALOG, roots=()):
    thr = "no sfx-01…sfx-28 (unverified rights) unless the render is a draft"
    if cues is None:
        _missing(rep, "rights.sfx", "sound", thr, "no cues.json")
        return
    catalog = load_catalog(catalog_path)
    if not catalog:
        _missing(rep, "rights.sfx", "sound", thr, f"no sfx catalog ({catalog_path})")
        return
    hits = rights_hits(cues, catalog, roots)
    names = [f"{fmt(c.get('t', 0))} {e['id']} ({e.get('file')})" for c, e in hits]
    if not hits:
        _status(rep, "rights.sfx", "sound", "pass", f"{len(cues)} cues, none with unverified rights", thr)
    elif draft:
        _status(rep, "rights.sfx", "sound", "warn", f"{len(hits)} unverified-rights cue(s) in a draft", thr,
                _join(names) + " (replace before publishing: CC0 sfx-29…61, own files or synthesized)")
    else:
        _status(rep, "rights.sfx", "sound", "fail", f"{len(hits)} unverified-rights cue(s)", thr,
                _join(names) + " (drafts only: swap for CC0 sfx-29…61, own files or synthesized, or mark --draft)")


# ───────────────────────────── entry point ─────────────────────────────

def film_kind(a, facts, pace):
    k = getattr(a, "kind", None) or (facts or {}).get("kind") or (pace or {}).get("kind") or DEFAULT_KIND
    return k if k in SFX_DENSITY else DEFAULT_KIND


def run_render_checks(rep, a, ctx):
    """ctx: project, pace, lines, spans, W, facts, cues (list or None), fps, total, video, lexicon."""
    P = ctx.get("project")
    pj = lambda *p: os.path.join(P, *p) if P else None
    facts, cues, W, fps = ctx.get("facts") or {}, ctx.get("cues"), ctx.get("W") or [], ctx.get("fps") or 30.0
    video = ctx.get("video")
    check_transcript(rep, ctx.get("lines"), W, ctx.get("lexicon"))
    check_music_gap(rep, W, getattr(a, "stem_voice", None) or pj("film", "sound", "work", "stem_voice.wav"),
                    getattr(a, "stem_music", None) or pj("film", "sound", "work", "stem_music.wav"))
    check_key_words(rep, W, facts, ctx.get("lines"), ctx.get("spans"), cues, fps)
    check_dead(rep, video, facts, ctx.get("total") or 0.0)
    check_frame0(rep, video)
    check_flicker(rep, video, facts if ctx.get("facts") else None, fps)
    roots = [p for p in (pj("film", "public"), pj("film", "sound"), pj("film"), P) if p]
    check_rights(rep, cues, bool(getattr(a, "draft", False) or facts.get("draft")),
                 getattr(a, "catalog", None) or CATALOG, roots)
