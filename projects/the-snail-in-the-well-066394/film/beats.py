# beats.json from the voiceover's word timings: the one source of timing for picture, captions and sound.
# usage: python3 beats.py            (run from the film folder; reads src/words.json, optional ../vo/line_starts.json)
#   -> src/beats.json {name: seconds}. The film imports it; the sound script (mix.py / events.py) reads the same file.
# Edit B below: one entry per beat, named for what happens there. A phrase the new VO no longer says stops the
# script by name, so a re-recorded take re-times everything or tells you what moved.
import json, os, re, sys
W = json.load(open('src/words.json'))
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
toks = [norm(w['w']) for w in W]


def at(phrase, after=0.0, end=False):
    """Start (or end) time of the first occurrence of `phrase` starting at or after `after` seconds."""
    p = [norm(x) for x in phrase.split()]
    for i in range(len(toks) - len(p) + 1):
        if W[i]['s'] >= after and toks[i:i + len(p)] == p:
            return round(W[i + len(p) - 1]['e'] if end else W[i]['s'], 3)
    sys.exit(f'not found: "{phrase}" after {after}s')


B = {}
if os.path.exists('../vo/line_starts.json'):   # generated VO (ai-voiceover.md): one beat per line start
    B.update({f'l{i}': round(s, 3) for i, s in enumerate(json.load(open('../vo/line_starts.json')))})
B.update({
    'well': at('It sits'), 'ten': at('ten meter'),
    'day1': at('Each day'), 'climb1': at('climbs three meters'), 'night1': at('Each night'), 'slide1': at('slides back'),
    'ask': at('How many days'), 'guess': at('Pause and guess'), 'guess_end': at('Pause and guess', end=True),
    'most': at('Most people'), 'three_up': at('three up'), 'oneday': at('one meter a day'), 'oneday_end': at('one meter a day', end=True),
    'count': at("Let's count"), 'seven_days': at('After seven days'), 'seven_m': at('seven meters'), 'seven_m_end': at('seven meters', end=True),
    'day8': at('On day eight'), 'from7': at('from seven'), 'to10': at('to ten'), 'to10_end': at('to ten', end=True),
    'out': at("It's out"), 'night8': at('before night'), 'never': at('never slips'),
    'eight': at('Eight days'), 'notten': at('not ten'), 'ask2': at('What was'),
    # 'hook': at('first words'),
    # 'payoff': at('key phrase'), 'payoff_end': at('key phrase', end=True),
    # 'again': at('said twice', after=at('first time it is said') + 0.1),
    'end': round(W[-1]['e'], 3),
})
B['total'] = round(B['end'] + 1.4, 3)   # tail after the last word
json.dump(B, open('src/beats.json', 'w'), indent=1)
for k, v in B.items(): print(f'{k:12s} {v:7.2f}')
