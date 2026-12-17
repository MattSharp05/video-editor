"""Try spoken variants of a line: .venv/py311/bin/python film/try_say.py SPEED 'text' ..."""
import sys, numpy as np
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
M = "/Users/jdai2/Matt-Studio/video-editor/.venv/models/"
K = Kokoro(M + "kokoro-v1.0.onnx", M + "voices-v1.0.bin")
A = WhisperModel("tiny.en", device="cpu", compute_type="int8", download_root=M, local_files_only=True)
for t in sys.argv[2:]:
    x, sr = K.create(t, voice="am_michael", speed=float(sys.argv[1]), lang="en-us")
    y = np.interp(np.arange(int(len(x) * 16000 / sr)) * sr / 16000, np.arange(len(x)), x).astype(np.float32)
    seg, _ = A.transcribe(np.pad(y, (3200, 8000)), language="en", beam_size=5, condition_on_previous_text=False)
    print(f"{len(x)/sr:.2f}s", t, "->", " ".join(s.text for s in seg))
