# Render lines in a Broadcast library voice: clone each line from the voice's reference clip (Qwen3-TTS 1.7B Base),
# so every line sounds like the voice Matthew picked. Runs in the Qwen venv (see ai-voiceover.md for the install line).
# Usage: python say.py --voice r3-m02 --lines lines.json --out ../../projects/<slug>/vo/ [--lexicon brand.json --lexicon lexicon.json]
#   lines.json: a JSON list of strings, or of {"id","text"}, or a pace.json ({"lines": [...]}: its spoken `text`).
#   Writes <out>/line_00.wav ... (or <id>.wav).
#   --only 3,5 --seed 11 re-renders just those lines with another seed (when a line drops or changes words).
#   --lexicon FILE (repeatable; brand first, then the video's, later files win): {"word": {"say": "how to say it"}} or
#   {"word": "how to say it"}. Each word is replaced by its `say` in the text sent to the voice only; the lines file
#   (and so the captions, the ASR check and fit_pace) keeps the original. What was sent is in <out>/tts_text.json.
import argparse, json, os, re, time

HERE = os.path.dirname(os.path.abspath(__file__))


def load_lexicon(paths):
    lex = {}
    for p in paths or []:
        for k, v in json.load(open(p, encoding='utf-8')).items():
            if k.startswith('_'): continue
            say = v.get('say') if isinstance(v, dict) else v
            if say: lex[k] = say
    return lex


def apply_lexicon(text, lex):
    # Longest entry first, whole words; an all-lowercase entry matches any case, others match as written.
    for k in sorted(lex, key=len, reverse=True):
        flags = re.I if k == k.lower() else 0
        text = re.sub(r'(?<![\w-])' + re.escape(k) + r'(?![\w-])', lambda m: lex[k], text, flags=flags)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--voice', required=True); ap.add_argument('--lines', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--only', default=''); ap.add_argument('--seed', type=int, default=None)
    ap.add_argument('--lexicon', action='append', help='pronunciation lexicon (repeatable; later files win)')
    a = ap.parse_args()
    lib = json.load(open(os.path.join(HERE, 'voices.json')))
    if a.voice not in lib['voices']:
        raise SystemExit(f"Unknown voice {a.voice}. Library voices: {', '.join(lib['voices'])}")
    v = lib['voices'][a.voice]
    if v.get('engine', 'qwen') != 'qwen' or 'ref' not in v:
        raise SystemExit(f"{a.voice} is a {v.get('engine')} voice with no Qwen reference clip; say.py clones Qwen voices only.")
    lines = json.load(open(a.lines))
    lines = lines.get('lines', lines) if isinstance(lines, dict) else lines
    lines = [l if isinstance(l, dict) else {'id': f'line_{i:02d}', 'text': l} for i, l in enumerate(lines)]
    lex = load_lexicon(a.lexicon)
    only = {int(x) for x in a.only.split(',') if x}
    os.makedirs(a.out, exist_ok=True)
    sent_path = os.path.join(a.out, 'tts_text.json')
    sent = json.load(open(sent_path)) if os.path.exists(sent_path) else {}

    import soundfile as sf, torch  # the Qwen venv only; the lexicon helpers above import without it
    from qwen_tts import Qwen3TTSModel
    m = Qwen3TTSModel.from_pretrained(lib['model'], device_map='cpu', dtype=torch.float32)
    prompt = m.create_voice_clone_prompt(ref_audio=os.path.join(HERE, v['ref']), ref_text=v['ref_text'])
    for i, l in enumerate(lines):
        if only and i not in only: continue
        text = apply_lexicon(l['text'], lex)
        torch.manual_seed(a.seed if a.seed is not None else lib['seed']); t = time.time()
        w, sr = m.generate_voice_clone(text=text, language='English', voice_clone_prompt=prompt)
        sf.write(os.path.join(a.out, f"{l['id']}.wav"), w[0], sr)
        sent[str(l['id'])] = text
        print(l['id'], f'{time.time() - t:.0f}s', round(len(w[0]) / sr, 2), '' if text == l['text'] else f'(said: {text})', flush=True)
    json.dump(sent, open(sent_path, 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
