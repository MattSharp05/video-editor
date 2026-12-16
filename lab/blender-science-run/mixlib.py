"""Sound for a science-run film: voice + music + effects -> film/out/mix.wav, stems and sound/cues.json.

    from mixlib import Mix;  m = Mix(PROJECT_DIR); m.sfx(...); m.bed(...); m.render()

Effects are the CC0 set (sfx-29 .. sfx-61) or synthesized here with a fixed seed. Nothing here was listened to:
levels come from measurement (music 11 dB under the voice while it speaks, up 5 dB in pauses; -14 LUFS, limited).
"""
import json
import os
import re
import subprocess

import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "../..")
SFX = os.path.join(REPO, ".claude/skills/video-edit/assets/sfx")
MUSIC = os.path.join(REPO, ".venv/music/floating-cities.mp3")     # Floating Cities, Kevin MacLeod, CC BY 4.0


def load(path, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).astype(np.float64)


def save(path, x):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-c:a", "pcm_s24le", path],
                   input=x.astype(np.float32).tobytes(), check=True)


def lufs(path):
    e = subprocess.run(["ffmpeg", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    e = e[e.rindex("Summary"):]
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", e)[1]), float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", e)[1])


db = lambda x: 10 ** (x / 20)


def filt(x, lo=None, hi=None):
    if lo:
        x = sosfilt(butter(2, lo, "highpass", fs=SR, output="sos"), x, axis=0)
    if hi:
        x = sosfilt(butter(2, hi, "lowpass", fs=SR, output="sos"), x, axis=0)
    return x


def env(n, a, r):
    e = np.ones(n)
    a, r = max(1, int(a * SR)), max(1, int(r * SR))
    e[:a] = np.linspace(0, 1, a) ** 1.5
    e[-r:] *= np.linspace(1, 0, r) ** 1.8
    return e


def noise(dur, seed, lo, hi, a=.05, r=.3):
    """Steam, sizzle, air: stereo band noise."""
    n = int(dur * SR)
    x = filt(np.random.default_rng(seed).normal(0, 1, (n, 2)), lo, hi) * env(n, a, r)[:, None]
    return x / np.abs(x).max() * .5


def pop(seed=1, f=230, dur=.16):
    """A popcorn pop: a short falling thump with a breath of air on top."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.exp(-t / .012))) / SR) * np.exp(-t / .035)
    air = filt(np.random.default_rng(seed).normal(0, 1, n), 500, 3200) * np.exp(-t / .018)
    x = body + .5 * air / np.abs(air).max()
    x *= env(n, .001, .03)
    return np.stack([x, x], 1) / np.abs(x).max() * .7


def rumble(dur, seed, f=70, a=.4, r=.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) * .5 + filt(np.random.default_rng(seed).normal(0, 1, n), 45, 170) * 1.2
    x = np.stack([x, x], 1) * env(n, a, r)[:, None]
    return x / np.abs(x).max() * .5


class Mix:
    def __init__(self, project):
        self.p = project
        self.words = json.load(open(f"{project}/vo/words.json"))["words"]
        sh = json.load(open(f"{project}/film/shots.json"))
        self.fps, self.dur = sh["fps"], sh["total"] / sh["fps"]
        self.cuts = {r["id"]: r["start"] / self.fps for r in sh["shots"]}
        self.n = int(round(self.dur * SR))
        self.fx = np.zeros((self.n, 2))
        self.cues = []

    def w(self, word, nth=1):
        k = 0
        for x in self.words:
            if re.sub(r"[^a-z']", "", x["w"].lower()) == word.lower():
                k += 1
                if k == nth:
                    return x["s"]
        raise KeyError(word)

    def put(self, at, x, gain, pan=0.0):
        i = int(round(at * SR))
        if i < 0:
            x, i = x[-i:], 0
        x = x[:max(0, self.n - i)] * db(gain)
        self.fx[i:i + len(x)] += x * np.array([min(1, 1 - pan), min(1, 1 + pan)])

    def sfx(self, at, name, gain, hi=3000, lo=None, word=None, pan=0.0, rate=1.0, dur=None, lead=0.0, bed=False, what=""):
        """name: a file in the CC0 set, or (label, array) for synthesized sound. gain is dB on the -3 dBFS source."""
        if isinstance(name, tuple):
            label, x = name
        else:
            label, x = name + ".flac", load(f"{SFX}/{name}.flac")
        if rate != 1:
            idx = np.arange(0, len(x) - 1, rate)
            x = np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
        if dur and len(x) > dur * SR:
            x = x[:int(dur * SR)] * env(int(dur * SR), .002, min(.4, dur / 2))[:, None]
        x = filt(x, lo, hi)
        self.put(at - lead, x, gain, pan)
        c = {"t": round(at - lead, 3), "src": label, "gain": gain, "note": what}
        if word:
            c["word"] = word
            hits = [x["s"] for x in self.words if re.sub(r"[^a-z']", "", x["w"].lower()) == word.lower()]
            near = min(hits, key=lambda h: abs(h - at))
            if near != hits[0]:                 # qa.py: which time the word is said
                c["after"] = round(near - .05, 3)
        if bed:
            c["bed"] = True
        self.cues.append(c)

    def render(self, music_in=20.0, gap=11.0, pause_up=5.0):
        work = f"{self.p}/film/sound/work"
        v = np.zeros((self.n, 2))
        x = load(f"{self.p}/vo/vo.wav")[:self.n]
        v[:len(x)] = x
        save(f"{work}/v.wav", v)
        v *= db(-16 - lufs(f"{work}/v.wav")[0])
        on = np.zeros(self.n)
        for q in self.words:
            on[int(max(0, q["s"] - .06) * SR):int((q["e"] + .10) * SR)] = 1
        sp = on > 0
        k = int(.18 * SR)
        duck = np.convolve(np.pad(on, (k, k), "edge"), np.ones(k) / k, "same")[k:-k]
        m = load(MUSIC)[int(music_in * SR):][:self.n]
        m *= (env(len(m), 1.2, 2.2) * db(pause_up * (1 - duck)))[:, None]
        rms = lambda a: 20 * np.log10(np.sqrt((a[sp] ** 2).mean()) + 1e-9)
        m *= db(rms(v) - gap - rms(m))
        save(f"{work}/stem_voice.wav", v), save(f"{work}/stem_music.wav", m), save(f"{work}/stem_fx.wav", self.fx)
        tot = v + m + self.fx
        out = f"{self.p}/film/out/mix.wav"
        g = 2.0
        for _ in range(4):
            save(f"{work}/pre.wav", tot * db(g))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{work}/pre.wav", "-af",
                            "aresample=192000,alimiter=limit=0.767:attack=3:release=60:level=disabled,aresample=48000", "-c:a", "pcm_s24le", out], check=True)
            i, pk = lufs(out)
            if abs(i + 14) < .15:
                break
            g += -14 - i
        os.makedirs(f"{self.p}/film/src", exist_ok=True)       # where qa.py --stage render looks for the words
        json.dump(self.words, open(f"{self.p}/film/src/words.json", "w"))
        self.cues.sort(key=lambda c: c["t"])
        json.dump({"cues": self.cues, "music": "Floating Cities, Kevin MacLeod, CC BY 4.0"}, open(f"{self.p}/film/sound/cues.json", "w"), indent=1)
        print(f"mix {i} LUFS, peak {pk} dBTP, {len(self.cues)} cues")
