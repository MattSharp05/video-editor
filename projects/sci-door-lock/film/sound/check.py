"""Checks on a finished MP4's sound: speech recognition on the final mix (not the dry takes), loudness, peak, and voice
against music and effects from the stems.  .venv/py311/bin/python projects/sci-door-lock/film/sound/check.py <mp4>"""
import json
import os
import re
import subprocess
import sys
import tempfile
from difflib import SequenceMatcher

import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
ROOT = os.path.abspath(os.path.join(P, "../.."))
mp4 = sys.argv[1]
norm = lambda w: re.sub("[^a-z0-9]", "", w.lower())

tmp = tempfile.mkdtemp(dir=os.path.join(P, "film/out"))
wav = os.path.join(tmp, "mix16k.wav")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", mp4, "-ac", "1", "-ar", "16000", wav], check=True)

# 1 speech recognition on the final mix
A = WhisperModel("tiny.en", device="cpu", compute_type="int8", download_root=os.path.join(ROOT, ".venv/models"), local_files_only=True)
segs, _ = A.transcribe(wav, word_timestamps=True, beam_size=5)
heard = [(norm(w.word), round(w.start, 2)) for s in segs for w in s.words if norm(w.word)]
words = json.load(open(f"{P}/vo/words.json"))["words"]
said = [norm(w["w"]) for w in words if norm(w["w"])]
sm = SequenceMatcher(a=said, b=[h for h, _ in heard], autojunk=False)
miss = []
for op, a0, a1, b0, b1 in sm.get_opcodes():
    if op != "equal":
        miss.append({"op": op, "script": " ".join(said[a0:a1]), "heard": " ".join(h for h, _ in heard[b0:b1]),
                     "at_s": words[a0]["s"] if a0 < len(words) else None})
acc = sum(b.size for b in sm.get_matching_blocks()) / len(said)

# 2 loudness and true peak of the final file
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", mp4, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])

# 3 voice against music and effects, from the stems, while the voice speaks
st = os.path.join(P, "film/sound/work")
v, sr = sf.read(f"{st}/stem_voice.wav")
m, _ = sf.read(f"{st}/stem_music.wav")
fx, _ = sf.read(f"{st}/stem_fx.wav")
mono = lambda x: x.mean(1) if x.ndim > 1 else x
v, m, fx = mono(v), mono(m), mono(fx)
on = np.zeros(len(v), bool)
for w in words:
    on[int(w["s"] * sr):int(w["e"] * sr)] = True
rms = lambda x, k: 20 * np.log10(np.sqrt(np.mean(x[k] ** 2)) + 1e-12)
rep = {"file": os.path.relpath(mp4, P), "asr_model": "faster-whisper tiny.en on the final mix",
       "word_match": round(acc, 3), "differences": miss, "integrated_lufs": I, "true_peak_dbtp": TP,
       "voice_minus_music_db_while_speaking": round(rms(v, on) - rms(m, on), 1),
       "voice_minus_fx_db_while_speaking": round(rms(v, on) - rms(fx, on), 1),
       "music_in_pauses_vs_voice_db": round(rms(m, ~on) - rms(v, on), 1)}
json.dump(rep, open(f"{P}/film/sound/check.json", "w"), indent=1)
print(json.dumps({k: rep[k] for k in rep if k != "differences"}, indent=1))
print("differences:", json.dumps(miss, indent=0))
