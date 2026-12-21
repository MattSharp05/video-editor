"""Speech recognition on a file, word differences from the script. hear.py WAV (repo root, .venv python)"""
import difflib, json, re, sys
from faster_whisper import WhisperModel
A = WhisperModel("tiny.en", device="cpu", compute_type="int8", download_root=".venv/models", local_files_only=True)
n = lambda s: re.sub(r"[^a-z0-9' ]", " ", s.lower().replace("10", "ten")).split()
w = json.load(open("projects/sci-car-engine/film/src/words.json"))
ref = n(" ".join(x["w"] for x in (w if isinstance(w, list) else w["words"])))
for b in (1, 5):
    got = n(" ".join(s.text for s in A.transcribe(sys.argv[1], beam_size=b)[0]))
    d = [(ref[i:j], got[k:l]) for t, i, j, k, l in difflib.SequenceMatcher(None, ref, got).get_opcodes() if t != "equal"]
    print("beam", b, len(ref), "words, differences:", d)
