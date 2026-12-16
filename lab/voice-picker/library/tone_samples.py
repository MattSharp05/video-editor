# The Voices tab's takes: every library voice reads sample-script.json, one line per tone, two ways.
#   today     how our films sound now: Qwen3-TTS Base cloned from the voice's reference (seed 7), then fit_pace's rule
#             (slow a line above 168 wpm toward 162, never below 0.85x). No direction: Qwen Base takes none.
#   directed  the tone applied: Chatterbox cloned from the same reference with the tone's exaggeration and cfg_weight,
#             then the speed step toward the tone's target_wpm (0.85-1.10x, pitch-keeping atempo) and its pauses.
# Stock voices: cb-default uses Chatterbox for both (today = its defaults 0.5/0.5); am_puck uses Kokoro for both
# (Kokoro has no emotion control, so its directed take differs only in speed and pauses).
# am_michael's raw takes came from kokoro_onnx_takes.py (kokoro-onnx, the same Kokoro v1.0 weights the 3D science
# shorts kit narrates with) instead of gen-kokoro; post shapes them the same way.
# One model per call, one CPU job at a time (ai-voiceover.md):
#   .venv-qw/bin/python tone_samples.py gen-qwen    [--voices k1,k2] [--only 1,3] [--seed 11]
#   .venv-cb/bin/python tone_samples.py gen-cb      [...]
#   .venv-kk/bin/python tone_samples.py gen-kokoro
#   .venv-qw/bin/python tone_samples.py post        [--voices ...]   shape, loudness, measure, ASR, reads, samples/index.json
# (venvs in lab/voice-picker, install lines in its README). Raw takes go to ../work/tones/ (git-ignored); the mp3s and
# index.json in samples/ are committed and mirrored by Broadcast's scripts/sync-voices-library.mjs.
import argparse, json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, '..', 'work', 'tones')
OUT = os.path.join(HERE, 'samples')
lib = json.load(open(os.path.join(HERE, 'voices.json')))
tones = {t['id']: t for t in json.load(open(os.path.join(HERE, 'tones.json')))['tones']}
script = json.load(open(os.path.join(HERE, 'sample-script.json')))
LINES = script['lines']

ap = argparse.ArgumentParser()
ap.add_argument('stage', choices=['gen-qwen', 'gen-cb', 'gen-kokoro', 'post'])
ap.add_argument('--voices', default=''); ap.add_argument('--only', default=''); ap.add_argument('--seed', type=int, default=7)
ap.add_argument('--take', default='', help='gen-cb only: today or directed (default both)')
a = ap.parse_args()
keys = [k for k in lib['voices'] if not a.voices or k in a.voices.split(',')]
only = set(a.only.split(',')) - {''}
todo = [l for l in LINES if not only or l['id'] in only]


def raw(key, lid, take): return os.path.join(WORK, key, f'{lid}-{take}.raw.wav')


def ref(v): return os.path.normpath(os.path.join(HERE, v['ref']))


def log(*x): print(*x, flush=True)


if a.stage == 'gen-qwen':
    import soundfile as sf, torch
    from qwen_tts import Qwen3TTSModel
    m = Qwen3TTSModel.from_pretrained(lib['model'], device_map='cpu', dtype=torch.float32)
    for k in keys:
        v = lib['voices'][k]
        if v.get('engine') != 'qwen': continue
        os.makedirs(os.path.join(WORK, k), exist_ok=True)
        prompt = m.create_voice_clone_prompt(ref_audio=ref(v), ref_text=v['ref_text'])
        for l in todo:
            torch.manual_seed(a.seed); t = time.time()
            w, sr = m.generate_voice_clone(text=l['text'], language='English', voice_clone_prompt=prompt)
            sf.write(raw(k, l['id'], 'today'), w[0], sr)
            json.dump({'seed': a.seed}, open(raw(k, l['id'], 'today') + '.json', 'w'))
            log('qwen', k, l['id'], f'{time.time() - t:.0f}s')

if a.stage == 'gen-cb':
    import torch, torchaudio as ta
    from chatterbox.tts import ChatterboxTTS
    m = ChatterboxTTS.from_pretrained(device='cpu')
    builtin = m.conds  # generate() keeps the last reference it was given; restore this for the built-in voice
    for k in keys:
        v = lib['voices'][k]
        if v.get('engine') == 'kokoro': continue
        os.makedirs(os.path.join(WORK, k), exist_ok=True)
        prompt = ref(v) if 'ref' in v else None
        takes = ['directed'] + (['today'] if v.get('engine') == 'chatterbox' else [])
        takes = [x for x in takes if not a.take or x == a.take]
        for take in takes:
            for l in todo:
                cb = tones[l['tone']]['chatterbox'] if take == 'directed' else {'exaggeration': 0.5, 'cfg_weight': 0.5}
                torch.manual_seed(a.seed); t = time.time()
                if prompt is None: m.conds = builtin
                wav = m.generate(l['text'], audio_prompt_path=prompt, **cb)
                ta.save(raw(k, l['id'], take), wav, m.sr)
                json.dump({'seed': a.seed, **cb}, open(raw(k, l['id'], take) + '.json', 'w'))
                log('chatterbox', take, k, l['id'], f'{time.time() - t:.0f}s')

if a.stage == 'gen-kokoro':
    import numpy as np, soundfile as sf, shutil
    from kokoro import KPipeline
    p = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M')
    for k in keys:
        if lib['voices'][k].get('engine') != 'kokoro': continue
        os.makedirs(os.path.join(WORK, k), exist_ok=True)
        for l in todo:
            audio = np.concatenate([x for _, _, x in p(l['text'], voice=k, speed=1.0)])
            sf.write(raw(k, l['id'], 'today'), audio, 24000)
            shutil.copyfile(raw(k, l['id'], 'today'), raw(k, l['id'], 'directed'))
            for take in ('today', 'directed'): json.dump({'speed': 1.0}, open(raw(k, l['id'], take) + '.json', 'w'))
            log('kokoro', k, l['id'])

if a.stage == 'post':
    import numpy as np, soundfile as sf, librosa
    from faster_whisper import WhisperModel
    asr = WhisperModel('small.en', device='cpu', compute_type='int8')

    def trim(x, sr):
        hop = sr // 100
        env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, max(1, len(x) - hop), hop)])
        on = np.where(20 * np.log10(env + 1e-9) > -42)[0]
        if not len(on): return x
        return x[max(0, on[0] * hop - int(0.05 * sr)):min(len(x), (on[-1] + 1) * hop + int(0.1 * sr))]

    def words(s): return re.findall(r"[a-z0-9']+", s.lower().replace('-', ' '))

    def ffmpeg(*args): subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *args], check=True)

    def measure(path, text):
        x, sr = sf.read(path, dtype='float32')
        sp = len(trim(x, sr)) / sr - 0.15
        n = len(words(text))
        y = librosa.resample(x, orig_sr=sr, target_sr=16000)
        f0, vf, _ = librosa.pyin(y, fmin=60, fmax=400, sr=16000, frame_length=1024)
        f0 = f0[vf & ~np.isnan(f0)]
        st = 12 * np.log2(f0 / np.median(f0)) if len(f0) else np.array([0.0])
        heard = ' '.join(s.text for s in asr.transcribe(y.astype(np.float32), language='en', beam_size=5)[0]).strip()
        hw, sw = words(heard), words(text)
        num = {'thirty': '30'}
        ok = [num.get(w, w) for w in hw] == [num.get(w, w) for w in sw]
        return {'wpm': round(n / sp * 60), 'pitch_range_st': round(float(np.percentile(st, 90) - np.percentile(st, 10)), 1),
                'seconds': round(sp, 2), 'words_ok': ok, 'heard': heard}

    index_path = os.path.join(OUT, 'index.json')
    index = json.load(open(index_path)) if os.path.exists(index_path) else {}
    for k in keys:
        v = lib['voices'][k]
        if not os.path.isdir(os.path.join(WORK, k)): continue
        os.makedirs(os.path.join(OUT, k), exist_ok=True)
        entry = index.setdefault(k, {})
        for take in ('today', 'directed'):
            parts = []
            for l in LINES:
                src = raw(k, l['id'], take)
                if not os.path.exists(src): break
                gen = json.load(open(src + '.json')) if os.path.exists(src + '.json') else {}
                x, sr = sf.read(src, dtype='float32')
                if x.ndim > 1: x = x.mean(axis=1)
                x = trim(x, sr)
                tmp = os.path.join(WORK, k, f"{l['id']}-{take}.trim.wav"); sf.write(tmp, x, sr)
                wpm0 = len(words(l['text'])) / (len(x) / sr - 0.15) * 60
                tone = tones[l['tone']]
                if take == 'today':
                    f = max(162 / wpm0, 0.85) if wpm0 > 168 else 1.0
                else:
                    f = min(max(tone['target_wpm'] / wpm0, 0.85), 1.10)
                    if abs(f - 1) < 0.03: f = 1.0
                shaped = os.path.join(WORK, k, f"{l['id']}-{take}.wav")
                af = (f'atempo={f:.3f},' if f != 1.0 else '') + 'loudnorm=I=-16:TP=-1.5:LRA=11'
                ffmpeg('-i', tmp, '-af', af, '-ar', '24000', '-ac', '1', shaped)
                mp3 = os.path.join(OUT, k, f"{l['id']}-{take}.mp3")
                ffmpeg('-i', shaped, '-b:a', '64k', mp3)
                m = measure(shaped, l['text'])
                xs_, _ = sf.read(shaped, dtype='float32')
                b = np.array_split(np.abs(xs_), 56)
                pk = np.array([float(c.max()) if len(c) else 0.0 for c in b])
                m['peaks'] = [round(float(q), 2) for q in pk / (pk.max() or 1)]
                applied = {'engine': ('qwen' if take == 'today' and v.get('engine') == 'qwen' else
                                      'kokoro' if v.get('engine') == 'kokoro' else 'chatterbox'),
                           **gen, 'speed': round(f, 3),
                           'pause_before_s': tone['pause_before_s'] if take == 'directed' else 0,
                           'pause_after_s': tone['pause_after_s'] if take == 'directed' else 0.35}
                entry.setdefault(l['id'], {})[take] = {'file': f"{k}/{l['id']}-{take}.mp3", 'raw_wpm': round(wpm0), 'applied': applied, **m}
                parts.append((shaped, applied))
                log(k, l['id'], take, f'{round(wpm0)}->{m["wpm"]} wpm', f'{m["pitch_range_st"]} st', 'ok' if m['words_ok'] else f'HEARD: {m["heard"]}')
            if len(parts) == len(LINES):
                xs, srr = [], 24000
                for i, (pth, ap_) in enumerate(parts):
                    x, srr = sf.read(pth, dtype='float32'); xs.append(x)
                    if i < len(parts) - 1:
                        gap = 0.35 if take == 'today' else max(0.15, ap_['pause_after_s'] + parts[i + 1][1]['pause_before_s'])
                        xs.append(np.zeros(int(gap * srr), dtype='float32'))
                rd = os.path.join(WORK, k, f'read-{take}.wav'); sf.write(rd, np.concatenate(xs), srr)
                ffmpeg('-i', rd, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '24000', '-ac', '1', '-b:a', '64k',
                       os.path.join(OUT, k, f'read-{take}.mp3'))
                entry.setdefault('read', {})[take] = {'file': f'{k}/read-{take}.mp3', 'seconds': round(sum(len(x) for x in xs) / srr, 2)}
        json.dump(index, open(index_path, 'w'), indent=1)
    log('wrote', index_path)
