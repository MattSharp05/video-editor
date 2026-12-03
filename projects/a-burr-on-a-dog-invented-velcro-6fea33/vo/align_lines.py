# Word timings per line: whole-file ASR skipped a stretch (l07-l08), so each line is transcribed on its own slice of
# vo.wav (from its start in line_starts.json to the next) and offset back. Writes ../film/src/words.json.
import json, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("small.en", compute_type="int8")
st = json.load(open('line_starts.json'))
pcm = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "vo.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
W = []
for i, s in enumerate(st):
    a = max(0, s - 0.1); b = st[i + 1] - 0.05 if i + 1 < len(st) else len(pcm) / 16000
    segs, _ = m.transcribe(pcm[int(a * 16000):int(b * 16000)], word_timestamps=True, initial_prompt="George de Mestral, Velcro, burrs")
    W += [{"w": w.word.strip(), "s": round(a + w.start, 3), "e": round(a + w.end, 3)} for x in segs for w in x.words]
json.dump(W, open('../film/src/words.json', 'w'), indent=0)
print(len(W), " ".join(w["w"] for w in W))
