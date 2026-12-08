# Trim each cloned line (say.py, voice r3-m02), join with pauses, write vo.wav + line_starts.json, then time the
# words: faster-whisper per line (small.en, word timestamps), mapped onto the script's own tokens so cue() phrases
# and on-screen numbers ("100", "9.58") match the script. Prints each line's transcript for the word-for-word check.
# usage (from vo/): ~/.venv-fw/bin/python assemble.py
import json, subprocess, difflib, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
LINES = json.load(open('../film/lines.json'))
GAP = [0, 0.45, 0.3, 0.4, 0.35, 0.55, 0.3, 0.4, 0.4, 0.45, 0.5]   # pause before line i (longer at the turns)
out, starts, t, SR = [], [], 0.25, None
segs = []
for i, l in enumerate(LINES):
    x, sr = sf.read(f"lines/{l['id']}.wav", dtype='float32'); SR = SR or sr; assert sr == SR
    if i == 0: out.append(np.zeros(int(0.25 * SR), np.float32))
    hop = SR // 100; env = np.array([np.sqrt(np.mean(x[k:k + hop] ** 2)) for k in range(0, len(x) - hop, hop)])
    on = np.where(20 * np.log10(env + 1e-9) > -42)[0]; a, b = max(0, on[0] * hop - SR // 40), min(len(x), (on[-1] + 1) * hop + SR // 10)
    if i: out.append(np.zeros(int(GAP[i] * SR), np.float32)); t += GAP[i]
    seg = x[a:b]; starts.append(round(t, 3)); segs.append(seg); out.append(seg); t += len(seg) / SR
out.append(np.zeros(int(1.0 * SR), np.float32))
y = np.concatenate(out); sf.write('vo.wav', y, SR)
json.dump(starts, open('line_starts.json', 'w')); print('total', round(len(y) / SR, 2), 'starts', starts)

norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())
m = WhisperModel('small.en', compute_type='int8')
words, report = [], []
for l, seg, t0 in zip(LINES, segs, starts):
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ar', '16000', '-f', 'f32le', '-'],
                         input=seg.tobytes(), capture_output=True, check=True).stdout
    ss, _ = m.transcribe(np.frombuffer(pcm, np.float32), word_timestamps=True, initial_prompt='Sabastian Sawe, Usain Bolt, metres, kilometres')
    hw = [{'w': w.word.strip(), 's': w.start, 'e': w.end} for s in ss for w in s.words]
    toks = l['text'].split()
    heard = ' '.join(w['w'] for w in hw); ok = [norm(x) for x in heard.split()] == [norm(x) for x in toks]
    report.append((l['id'], ok, heard))
    # map script tokens to heard words: equal tokens take their times; others are spread over the gap between
    sm = difflib.SequenceMatcher(a=[norm(x) for x in toks], b=[norm(w['w']) for w in hw], autojunk=False)
    tm = [None] * len(toks)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size): tm[blk.a + k] = (hw[blk.b + k]['s'], hw[blk.b + k]['e'])
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op in ('replace', 'delete') and a2 > a1:
            s = hw[b1]['s'] if b1 < len(hw) and b2 > b1 else (tm[a1 - 1][1] if a1 else 0)
            e = hw[b2 - 1]['e'] if b2 > b1 else (hw[b1]['s'] if b1 < len(hw) else len(seg) / SR)
            for k in range(a1, a2): tm[k] = (s + (e - s) * (k - a1) / (a2 - a1), s + (e - s) * (k - a1 + 1) / (a2 - a1))
    for tok, (s, e) in zip(toks, tm): words.append({'w': tok, 's': round(t0 + s, 3), 'e': round(t0 + e, 3)})
json.dump(words, open('../film/src/words.json', 'w'), indent=0)
for r in report: print(r[0], 'OK ' if r[1] else 'DIFF', r[2])
# mouth/level envelope at 30 fps (template align.py's vo_env.json)
env = [float(np.sqrt(np.mean(y[i:i + SR // 30] ** 2))) for i in range(0, len(y), SR // 30)]
pk = sorted(env)[int(len(env) * 0.98)] or 1
json.dump([round(min(1, e / pk), 3) for e in env], open('../film/src/vo_env.json', 'w'))
