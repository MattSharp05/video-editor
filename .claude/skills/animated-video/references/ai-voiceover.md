# AI voiceover (free, local)

When the user doesn't record the narration, generate it locally with open models, at no cost per
line. Prefer the user's recording whenever they will make one; their profile says which films get
which voice. Evidence and timings: `lab/voice-picker/README.md`; a full run:
`projects/grand-canyon-01/vo/`.

## Models (tested 2026-11-05/06, CPU only)

| Model | Kind | Licence | Verdict |
|---|---|---|---|
| Qwen3-TTS 12Hz 1.7B `Base` | clone from a reference clip + its transcript | Apache 2.0 | the pick: "fine for a clone" |
| Qwen3-TTS 1.7B `VoiceDesign` | a new voice from a written description | Apache 2.0 | picked for American male and female |
| Qwen3-TTS 1.7B `CustomVoice` | preset speakers (Aiden, Ryan) + an instruction | Apache 2.0 | not picked |
| Chatterbox / Turbo (Resemble AI) | clone; also a built-in voice | MIT | not picked; output carries an inaudible watermark |
| Kokoro-82M | stock voices | Apache 2.0 | not picked; seconds per line |

Setup (one venv per model family; `uv` with the CPU torch index):
`uv venv -p 3.12 .venv-qw && VIRTUAL_ENV=.venv-qw uv pip install qwen-tts soundfile --extra-index-url https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match`.
Chatterbox and Kokoro install lines and their gotchas are in the lab README.

- Cost: 20–30 s per line for any Qwen 1.7B model with the CPU to itself (4 cores). Run one CPU job at a time: never
  beside a render or another model (s3-jet-engine: 30–450 s a line and one run killed; s2-monty-hall: 140–500 s).
  Generate the next film's voice before starting a render, or between renders.
- Disk is tight in the cloud container: drop each Qwen model from the Hugging Face cache after use
  (`lab/voice-picker/run_r2.sh` has the `drop` helper).

## The voice can't drift: design once, clone every line

Generating each line from a description (VoiceDesign) or a preset changes the voice between lines;
the user heard it ("the explainers sound different"). So:
1. Get one approved reference clip: a clip the user picked, or one VoiceDesign render of a
   neutral sentence, or ~12 s of the user's own take (from a different part of the take than the
   test lines, so the clone can't copy that delivery).
2. Build the clone prompt once with the `Base` model
   (`create_voice_clone_prompt(ref_audio, ref_text)`) and clone every line from it with a fixed
   seed (`projects/grand-canyon-01/vo/gen_vo.py`). Re-generate a bad line alone with another seed.
3. Voices the user has already picked live in `lab/voice-picker/library/` (reference clip + its text
   per voice, `voices.json`); `library/say.py --voice <key>` does steps 1-2 for them. A newly picked
   voice gets its reference clip added there.

## Direction: every line has a tone (Matthew, 2026-12-15: "this needs to be standard for every voice")

Every library voice reads in five tones, defined once in `lab/voice-picker/library/tones.json`: **hook**,
**explain** (misconception, parts, mechanism, evidence, limit), **question** (rest), **payoff** and **sign-off**. A
line's tone comes from its pace.json `role`, so a film is directed by writing its roles honestly; nothing else to
fill in. Each tone carries a direction in words, a target pace, the pauses around the line, and the settings the
directed engine (Chatterbox) receives. Hear every voice in every tone on Broadcast's **Voices** tab.

- **Pace per tone, always.** `fit_pace.py` reads tones.json by default: each line is paced to its tone's target
  (hook 165, explain 160, question 140, payoff 135, sign-off 150 wpm; ceiling +6) instead of one 162 for all, and
  writes `vo/tone_pauses.json`. Use those gaps when assembling (a line's `pause_after_s` plus the next line's
  `pause_before_s`, at least 0.15 s) instead of one fixed gap. Lines it lists as still fast at the 0.85 floor get
  shortened or a new seed: our Qwen clones read hooks and questions at 230-320 wpm (m5 on the sample script,
  2026-12-15), which is what sounds rushed and robotic.
- **Emotion is the open question.** Qwen3-TTS Base, the clone engine of our picked voices, takes no instruction: it
  copies the delivery of its reference clip. The only engine here with an emotion control is Chatterbox
  (`exaggeration`, `cfg_weight` per tone). The Voices tab plays both takes of every line ("Today's method" and
  "Directed"); until Matthew has compared them, films stay on Qwen with tone pacing, and a directed take is used
  only when he asks for it.
- **New voices and new tones** are added in the library (voices.json, tones.json), then
  `tone_samples.py` regenerates the takes and Broadcast's `scripts/sync-voices-library.mjs` mirrors them.

## Spoken text and the lexicon

The voice reads the **spoken form**: pace.json's `text` (numbers in words, no symbols or abbreviations; `qa.py
--stage script` fails digits there), never the caption form with digits (video-script
[ear rules](../../video-script/references/ear-rules.md)). Feed `say.py` the pace.json itself (`--lines
projects/<slug>/pace.json` reads its `lines`). Names, abbreviations and heteronyms go in a pronunciation lexicon,
brand first, then the video's (later files win):
`python say.py --voice <key> --lines projects/<slug>/pace.json --out projects/<slug>/vo/ --lexicon profiles/lexicons/<brand>.json --lexicon projects/<slug>/lexicon.json`.
Each lexicon word (`{"Uber": {"say": "OO-ber"}}`) is swapped for its `say` in the text sent to the voice only; the
lines keep the original for the captions, the ASR check and `fit_pace.py`, and `vo/tts_text.json` records what was
sent. When a word comes out wrong, fix its lexicon entry and regenerate the whole line.

## Assemble, time, check

**Pace each line before assembling** (Explainer Playbook ch 2: never above ~170 wpm in a line). Inside a line our
cloned voices read 180–245 wpm (15 films measured 2026-12-13); the pauses between lines hid it in the overall
rate. After `say.py`, run
`uv run --with numpy --with soundfile python lab/voice-picker/library/fit_pace.py --lines projects/<slug>/pace.json --dir projects/<slug>/vo/`:
it slows each line above its tone's ceiling toward the tone's target ([Direction](#direction-every-line-has-a-tone-matthew-2026-12-15-this-needs-to-be-standard-for-every-voice); a line
with no role: above 168 toward 162) with a pitch-keeping `atempo`, never more than 15% (keeping the
original as `<id>.raw.wav`), and lists any line still too fast: shorten it or regenerate it with another seed. Then
assemble. Listen for stretch artefacts on the first film that uses it (Matthew's ear decides the floor).

1. Trim each line's silence (RMS envelope, threshold about -42 dB, small pre-roll and tail) and
   join with the tone pauses from `vo/tone_pauses.json` (without roles: about 0.25–0.55 s, longer at the turns of the argument); keep each line's
   start in `line_starts.json` (`projects/grand-canyon-01/vo/assemble.py`).
2. Word timings with faster-whisper (`small.en`, int8, `word_timestamps=True`, audio at 16 kHz)
   into `words.json`; the template's `align.py` does it for a recording.
3. Check the transcript against the script (the spoken `text`) word for word. A generated line that drops or changes
   words gets regenerated; a mispronounced name gets a lexicon entry first. ASR also mishears (Smart Add → "smart at", travel → "treble") and writes numbers as digits ("twenty" → "20",
   "two hundred" → one word "200", which must be split back into two timed words for the captions): when
   only the transcript is off, fix `words.json` with a kept script; when the audio might be,
   list the line for the user to listen to.
4. Measure the pace (AI voices ran 2.8 words/s in full sentences, slower than in short test
   lines) and update the runtime estimate before timing the picture.

`words.json` is the timing spine: [beats.json](remotion-pipeline.md#timing-spine-beatsjson).

## Running a voice picker

When the user hasn't picked a voice for this kind of film, run a picker like
`lab/voice-picker/` (`build_r2.py`, `voices_r2.json`, `picker2.src.html`): the same two lines (the
hook and an explainer line) in each candidate, trimmed and matched to -16 LUFS, grouped by category
(their clone, other voices they asked for), one pick per category, notes saved per category. The
first round can be blind with their real take as a control. Hide pace until the reveal; it gives
the real take away. Record picks in `lab/voice-picker/README.md` and the profile.

Lock the voice before timing the picture. The same 160-word script ran 56.5–69.0 s across ten
voices on code-history-01; every beat times off the narration, so a voice change later is a full
re-render, while a music change is a one-minute remix.

## Rights

Qwen3-TTS and Kokoro are Apache 2.0; Chatterbox MIT (watermarked). A clone of the user's voice is
for the user's own videos only. Label AI narration in the delivery notes.
