# Writing for the ear: the eight rules, spoken form and the lexicon

From The Explainer Playbook ch 5 (5.6) and ch 6 (6.7 steps 1–2, 6.8); notes in `lab/playbook/notes-C.md`. Adopted
with Matthew 2026-12-13: the rules live here, code checks what it can (`qa.py --stage script`: `ear.sentences`,
`ear.pronouns`, `spoken.form`, `caption.match`, `script.readingLevel`), the fresh script reviewer judges the rest. The voice reads exactly what
it is given, and the viewer hears each sentence once.

## The eight rules

1. **One idea per sentence.** A sentence that needs a list is two sentences.
2. **Subject first.** "Prices rise automatically, area by area…" before the detail, not after a clause.
3. **12 words soft, 20 hard** per spoken sentence (a hyphenated word or a contraction counts as one: "twenty-six",
   "don't"). `ear.sentences` fails over 20 and warns over 12. Our own reading level (profile: about 10 words, 3rd
   grade) is the **aim inside** those limits, not a third limit: `script.readingLevel` measures the Flesch-Kincaid
   grade of all the spoken text (the moon-tides formula) and warns above 3, naming the three hardest lines; it never
   fails. About 10 words a sentence and plain words usually land there.
4. **Causal joins:** so, but, because, without. No "but" or "so" anywhere usually means the script is a list (the
   And-But-Therefore test: "it broke, but surge does two jobs, therefore without it…").
5. **Numbers as people say them:** "one in four", not "twenty-five percent"; "about", with the range on screen, for an
   approximate number. The caption may show digits ("1 in 4") while the voice says the words.
6. **No orphan pronouns.** "It", "they", "this" point to the sentence just before; otherwise say the noun. A line
   that opens on a pronoun gets a warning (`ear.pronouns`): its referent is a line, and often a picture change, away.
   Keep the pronoun when the previous sentence's subject is plainly it.
7. **Concrete, then the label:** "Long, empty trips to far pickups" first, then "a wild goose chase".
8. **Read it aloud at speed.** Where you stumble, the voice engine will too. Time it aloud, never by reading silently.

## Spoken text and caption text

Every pace.json line carries both:

- `text`, the **spoken form**: what the voice says, word for word. Numbers spelled out ("twenty-six", "twenty
  fourteen", "one in four", "three point five"); no digits, `%`, `&`, `$`, `/`, `+`, `×` or other symbols; no
  abbreviations ("e.g.", "vs", "mins", "km", "dB", an all-caps "NASA" or "AI") unless the word is in a lexicon. Move
  clock times, exact dates and precise figures out of the voice, into the caption or the picture. Split a long
  sentence at a natural pause that lines up with a picture cue.
- `caption`, the **caption form**: the same words, with numbers in digits where that reads faster ("26 minutes", "1 in
  4", "2014", "25%", "4×"). `caption.match` fails a caption whose words differ from the voice in anything but number
  formatting. Spelling a number out in the caption is fine too.

The voice gets words; the screen gets digits. On-screen cards (`card`) are separate: six words or fewer, and every
number on them cites a claim like the spoken ones (`facts.claims`).

## The pronunciation lexicon

Names, abbreviations, units and heteronyms ("lead", "read") are where voices go wrong. Two lexicons, the same format:

- **per brand**: `profiles/lexicons/<brand>.json` (pace.json `"brand": "<brand>"` loads it): the brand name, its
  recurring terms ("AI" → "A I").
- **per video**: `projects/<slug>/lexicon.json`: this video's names and terms. It wins over the brand's.

```json
{
  "Uber": {"say": "OO-ber", "note": "check the voice doesn't read 'you-ber'"},
  "AI": {"say": "A I", "note": "letters"},
  "twenty fourteen": {"say": "twenty fourteen", "note": "never 'two thousand fourteen'"}
}
```

A lexicon word may stay as written in the spoken text (`spoken.form` allows it); `say.py --lexicon brand.json
--lexicon lexicon.json` sends its `say` to the voice and keeps the original text for the captions and the ASR check
(animated-video [ai-voiceover](../../animated-video/references/ai-voiceover.md)). When the ASR read-back mishears a
word, add or fix its entry and regenerate the whole line, never one patched word.
