#!/usr/bin/env python3
"""Tests for the render-stage checks (render_checks.py) on synthetic ffmpeg clips (lavfi: black, freeze, tones at set
levels, a flash, silence) and small JSON inputs. No network; needs ffmpeg. Run whenever a render check changes:

  python3 .claude/skills/video-script/scripts/test_render_checks.py [-v]

Exit status 1 when any case gets the wrong status.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qa  # noqa: E402
import render_checks as rc  # noqa: E402

VERBOSE = "-v" in sys.argv
FAILS = []
TMP = tempfile.mkdtemp(prefix="render-checks-")
FPS = 30


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)
    return args[-1]


def clip(name, vf_src, d=2.0, extra_vf=None, audio=None):
    """A 270x480 30 fps clip from a lavfi video source, optional filter and lavfi audio source."""
    out = os.path.join(TMP, name)
    sep = ":" if "=" in vf_src else "="
    args = ["-f", "lavfi", "-i", f"{vf_src}{sep}s=270x480:r={FPS}:d={d}"]
    if audio:
        args += ["-f", "lavfi", "-i", audio]
    if extra_vf:
        args += ["-vf", extra_vf]
    args += ["-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18"]
    if audio:
        args += ["-c:a", "aac", "-shortest"]
    return ff(*args, out)


def tone(name, freq, volume_db, d=3.0):
    return ff("-f", "lavfi", "-i", f"sine=f={freq}:d={d}:r=16000", "-af", f"volume={volume_db}dB", os.path.join(TMP, name))


def run(fn, *args):
    rep = qa.Report()
    fn(rep, *args)
    return rep.checks


def expect(case, checks, cid, status):
    got = next((c for c in checks if c["id"] == cid), None)
    ok = got is not None and got["status"] == status
    if VERBOSE or not ok:
        print(f"{'ok  ' if ok else 'MISS'} {case:<42} {cid} → {got['status'] if got else 'none'} (want {status})"
              + (f"  [{got['measured']}] {got.get('note', '')}" if got else ""))
    if not ok:
        FAILS.append(case)


# ───────────────────────────── sync.transcript ─────────────────────────────

def W_of(text, t0=0.0, dur=0.3):
    out, t = [], t0
    for w in text.split():
        out.append({"w": w, "s": round(t, 3), "e": round(t + dur, 3)})
        t += dur + 0.05
    return out


def test_transcript():
    lines = [{"id": "1", "text": "The Moon pulls twenty percent of the sea."},
             {"id": "2", "text": "Uber drivers know it's twenty fourteen."}]
    lex = {"Uber": {"say": "OO-ber", "heard": ["ooh bur"]}}
    same = W_of("the moon pulls 20% of the sea. uber drivers know its 2014.")
    expect("transcript: digits, %, year, apostrophe", run(rc.check_transcript, lines, same, lex), "sync.transcript", "pass")
    heard = W_of("The moon pulls twenty percent of the sea. Ooh bur drivers know it's twenty fourteen.")
    expect("transcript: lexicon heard form", run(rc.check_transcript, lines, heard, lex), "sync.transcript", "pass")
    say = W_of("The moon pulls twenty percent of the sea. Oober drivers know it's twenty fourteen.")
    expect("transcript: lexicon say form", run(rc.check_transcript, lines, say, lex), "sync.transcript", "pass")
    dropped = W_of("The moon pulls twenty percent of sea. Uber drivers know it's twenty fifteen.")
    ch = run(rc.check_transcript, lines, dropped, lex)
    expect("transcript: dropped and changed word", ch, "sync.transcript", "fail")
    if "2 difference" not in ch[0]["measured"]:
        FAILS.append("transcript: counts 2 differences")
        print("MISS transcript: counts 2 differences", ch[0])
    expect("transcript: no words.json", run(rc.check_transcript, lines, [], lex), "sync.transcript", "warn")


# ───────────────────────────── mix.musicGap ─────────────────────────────

def test_music_gap():
    W = W_of("one two three four five six", 0.2)
    voice = tone("voice.wav", 300, -10)
    for gap, status in ((11, "pass"), (13, "pass"), (6, "warn"), (16, "warn"), (30, "fail"), (-3, "fail")):
        music = tone(f"music{gap}.wav", 523, -10 - gap)
        expect(f"musicGap: {gap} dB under", run(rc.check_music_gap, W, voice, music), "mix.musicGap", status)
    expect("musicGap: stems missing", run(rc.check_music_gap, W, voice, os.path.join(TMP, "nope.wav")),
           "mix.musicGap", "warn")


# ───────────────────────────── sound.keyWords ─────────────────────────────

def test_key_words():
    W = W_of("the moon pulls the sea toward it", 0.0)   # "sea" 1.40–1.70
    facts = {"keyed": [{"at": 1.4, "word": "sea", "after": 0, "what": "sea bulge"}]}
    lines = [{"id": "1", "text": "the moon pulls the sea toward it", "key": ["moon"]}]   # "moon" 0.35–0.65
    spans = [(0.0, W[-1]["e"])]
    on_sea = [{"t": 1.5, "src": "sfx/pop.wav", "note": "pop"}]
    expect("keyWords: pop inside a keyed word", run(rc.check_key_words, W, facts, lines, spans, on_sea, FPS),
           "sound.keyWords", "fail")
    on_moon = [{"t": 0.60, "src": "sfx/pop.wav", "note": "pop"}]
    expect("keyWords: pop inside a pace `key` word", run(rc.check_key_words, W, facts, lines, spans, on_moon, FPS),
           "sound.keyWords", "fail")
    edge = [{"t": 1.40 - 1.5 / FPS, "src": "sfx/pop.wav", "note": "pop 1.5 frames early"}]
    expect("keyWords: onset 1.5 frames before the word", run(rc.check_key_words, W, facts, lines, spans, edge, FPS),
           "sound.keyWords", "fail")
    clear = [{"t": 1.0, "src": "sfx/pop.wav"}, {"t": 0.0, "src": "bed.wav", "bed": True},
             {"t": 1.41, "src": "sfx/drop.wav", "word": "sea", "after": 0}]
    expect("keyWords: off words, bed, keyed answer", run(rc.check_key_words, W, facts, lines, spans, clear, FPS),
           "sound.keyWords", "pass")
    expect("keyWords: no cues", run(rc.check_key_words, W, facts, lines, spans, None, FPS), "sound.keyWords", "warn")
    expect("keyWords: no key words", run(rc.check_key_words, W, {}, [{"id": "1", "text": "x"}], spans, clear, FPS),
           "sound.keyWords", "warn")


# ───────────────────────────── render.dead ─────────────────────────────

def test_dead():
    noise = "sine=f=440:sample_rate=48000"
    alive = clip("alive.mp4", "testsrc2", 3, audio=noise)
    expect("dead: moving picture with sound", run(rc.check_dead, alive, {}, 3.0), "render.dead", "pass")
    # 1 s of black in the middle
    black = clip("black.mp4", "testsrc2", 3, extra_vf="drawbox=enable='between(t,1,2)':color=black:t=fill", audio=noise)
    expect("dead: 1 s black", run(rc.check_dead, black, {}, 3.0), "render.dead", "fail")
    # 1 s freeze: the picture of second 1 held to second 2
    frozen = os.path.join(TMP, "frozen.mp4")
    ff("-f", "lavfi", "-i", f"testsrc2=s=270x480:r={FPS}:d=1", "-f", "lavfi", "-i", noise, "-vf",
       "tpad=stop_mode=clone:stop_duration=1", "-t", "2", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset",
       "ultrafast", "-c:a", "aac", frozen)
    expect("dead: 1 s freeze", run(rc.check_dead, frozen, {}, 2.0), "render.dead", "fail")
    expect("dead: freeze inside a planned hold", run(rc.check_dead, frozen, {"holds": [[0.9, 2.0]]}, 2.0),
           "render.dead", "pass")
    quiet = os.path.join(TMP, "quiet.mp4")
    ff("-f", "lavfi", "-i", f"testsrc2=s=270x480:r={FPS}:d=3", "-f", "lavfi", "-i", noise, "-af",
       "volume=enable='between(t,0.8,2.2)':volume=0", "-t", "3", "-pix_fmt", "yuv420p", "-c:v", "libx264",
       "-preset", "ultrafast", "-c:a", "aac", quiet)
    expect("dead: 1.4 s silence", run(rc.check_dead, quiet, {}, 3.0), "render.dead", "fail")
    mute = clip("mute.mp4", "testsrc2", 2)
    expect("dead: no audio stream", run(rc.check_dead, mute, {}, 2.0), "render.dead", "warn")
    expect("dead: no render", run(rc.check_dead, os.path.join(TMP, "none.mp4"), {}, 2.0), "render.dead", "warn")


# ───────────────────────────── frame0.alive ─────────────────────────────

def test_frame0():
    expect("frame0: moving test pattern", run(rc.check_frame0, clip("f0ok.mp4", "testsrc2", 1)), "frame0.alive", "pass")
    expect("frame0: black", run(rc.check_frame0, clip("f0black.mp4", "color=c=black", 1)), "frame0.alive", "fail")
    expect("frame0: uniform grey", run(rc.check_frame0, clip("f0grey.mp4", "color=c=gray", 1)), "frame0.alive", "fail")
    still = os.path.join(TMP, "f0still.mp4")   # the first frame held for 0.5 s, then moving
    ff("-f", "lavfi", "-i", f"testsrc2=s=270x480:r={FPS}:d=1", "-vf", "tpad=start_mode=clone:start_duration=0.5",
       "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "ultrafast", still)
    expect("frame0: static first 6 frames", run(rc.check_frame0, still), "frame0.alive", "fail")


# ───────────────────────────── render.flicker ─────────────────────────────

def test_flicker():
    smooth = clip("smooth.mp4", "testsrc2", 2)
    expect("flicker: smooth", run(rc.check_flicker, smooth, {"cuts": []}, FPS), "render.flicker", "pass")
    flash = clip("flash.mp4", "testsrc2", 2, extra_vf="drawbox=enable='eq(n,30)':color=white:t=fill")
    expect("flicker: one white frame, no cut", run(rc.check_flicker, flash, {"cuts": []}, FPS), "render.flicker", "fail")
    expect("flicker: white frame on a cut", run(rc.check_flicker, flash, {"cuts": [1.0]}, FPS), "render.flicker", "pass")
    expect("flicker: white frame 3 frames off a cut", run(rc.check_flicker, flash, {"cuts": [0.9]}, FPS),
           "render.flicker", "fail")
    step = clip("step.mp4", "testsrc2", 2, extra_vf="drawbox=enable='gte(n,20)':color=white@0.5:t=fill")
    expect("flicker: step inside a wipe", run(rc.check_flicker, step, {"cuts": [0.6], "wipes": [{"at": 0.6, "frames": 15}]},
                                             FPS), "render.flicker", "pass")
    expect("flicker: no qa-facts", run(rc.check_flicker, flash, None, FPS), "render.flicker", "warn")


# ───────────────────────────── rights.sfx ─────────────────────────────

def test_rights():
    cat = rc.load_catalog()
    assert cat, "catalog.json not found"
    unver = {e["id"] for e in cat if rc.unverified(e)}
    want = {f"sfx-{i:02d}" for i in range(1, 29)}
    if unver != want:
        FAILS.append("rights: catalog unverified set is sfx-01…28")
        print("MISS rights: unverified ids", sorted(unver ^ want))
    by_id = [{"t": 1.0, "src": "sound/sfx-03.wav", "note": "click"}]
    expect("rights: sfx-03 by id", run(rc.check_rights, by_id, False), "rights.sfx", "fail")
    expect("rights: sfx-03 in a draft", run(rc.check_rights, by_id, True), "rights.sfx", "warn")
    by_name = [{"t": 2.0, "src": "../../.claude/skills/video-edit/assets/sfx/vine-boom.wav"}]
    expect("rights: vine-boom.wav by file name", run(rc.check_rights, by_name, False), "rights.sfx", "fail")
    cc0 = [{"t": 1.0, "src": "sfx/whoosh-fast.flac"}, {"t": 2.0, "src": "sfx-46 whoosh"}]
    expect("rights: CC0 sfx-46", run(rc.check_rights, cc0, False), "rights.sfx", "pass")
    other = os.path.join(TMP, "ding.wav")       # same name as sfx-22, different sound
    tone("ding.wav", 880, -12, 0.3)
    expect("rights: own ding.wav (other hash)", run(rc.check_rights, [{"t": 1.0, "src": other}], False),
           "rights.sfx", "pass")
    expect("rights: no cues", run(rc.check_rights, None, False), "rights.sfx", "warn")


# ───────────────────────────── qa.py --stage render, end to end ─────────────────────────────

def test_qa_end_to_end():
    P = os.path.join(TMP, "proj")
    os.makedirs(os.path.join(P, "film", "src"))
    os.makedirs(os.path.join(P, "film", "sound", "work"))
    os.makedirs(os.path.join(P, "renders"))
    text = "The moon pulls the sea toward it every single day."
    json.dump({"target_s": 4, "lines": [{"id": "1", "text": text, "ideas": 1, "role": "hook"}]},
              open(os.path.join(P, "pace.json"), "w"))
    W = W_of(text, 0.2, 0.25)
    json.dump(W, open(os.path.join(P, "film", "src", "words.json"), "w"))
    json.dump({"fps": FPS, "total_s": 4.0, "cuts": [],
               "numbers": [{"text": "2", "in": 1.0, "next": 2.0}],
               "keyed": [{"at": 0.5, "word": "moon", "after": 0, "what": "moon glow"}]},
              open(os.path.join(P, "film", "qa-facts.json"), "w"))
    json.dump([{"t": 2.6, "src": "sound/sfx-20.wav", "note": "boom"}],
              open(os.path.join(P, "film", "sound", "cues.json"), "w"))
    clip("final.mp4", "testsrc2", 4, audio="sine=f=300:sample_rate=48000")
    os.replace(os.path.join(TMP, "final.mp4"), os.path.join(P, "renders", "final.mp4"))
    for name, f, v in (("stem_voice.wav", 300, -10), ("stem_music.wav", 523, -21)):
        ff("-f", "lavfi", "-i", f"sine=f={f}:d=4:r=16000", "-af", f"volume={v}dB",
           os.path.join(P, "film", "sound", "work", name))
    r = subprocess.run([sys.executable, os.path.join(HERE, "qa.py"), "--project", P, "--stage", "render"],
                       capture_output=True, text=True)
    rep = json.load(open(os.path.join(P, "qa-render.json")))
    checks = rep["checks"]
    for cid, st in (("sync.transcript", "pass"), ("mix.musicGap", "pass"), ("sound.keyWords", "pass"),
                    ("render.dead", "pass"), ("frame0.alive", "pass"), ("render.flicker", "pass"),
                    ("rights.sfx", "fail"), ("timing.hold", "warn"), ("timing.sfxDensity", "pass")):
        expect(f"qa.py render: {cid}", checks, cid, st)
    if r.returncode != 1:
        FAILS.append("qa.py exits 1 on a fail")
        print("MISS qa.py exit", r.returncode, r.stdout[-500:], r.stderr[-500:])
    subprocess.run([sys.executable, os.path.join(HERE, "qa.py"), "--project", P, "--stage", "render", "--draft"],
                   capture_output=True, text=True)
    expect("qa.py render --draft: rights", json.load(open(os.path.join(P, "qa-render.json")))["checks"],
           "rights.sfx", "warn")


def main():
    for t in (test_transcript, test_music_gap, test_key_words, test_dead, test_frame0, test_flicker, test_rights,
              test_qa_end_to_end):
        t()
    print(f"FAILED: {', '.join(FAILS)}  (clips kept in {TMP})" if FAILS else "all render-check cases pass")
    if not FAILS:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
