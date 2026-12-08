# Stand-in word timings (no VO yet): the script's lines at 2.7 words/s with 0.35 s between lines.
# The render step replaces src/words.json with the aligned Qwen3-TTS voice; cue() then re-times the film.
import json, re
LINES = json.load(open('lines.json'))
t, out = 0.3, []
for l in LINES:
    for w in l['text'].split():
        d = 0.37 * (1.3 if len(re.sub(r'\W', '', w)) > 7 else 1.0)
        out.append({'w': w, 's': round(t, 3), 'e': round(t + d * 0.9, 3)}); t += d
    t += 0.35
json.dump(out, open('src/words.json', 'w'))
json.dump([0.0] * int((t + 2) * 30), open('src/vo_env.json', 'w'))
print(f'{len(out)} words, ends {out[-1]["e"]:.2f}s')
