# Video-script profile

- Creator: Matthew (who voices what: "Voiceover" below).
- Platform: Instagram Reels (9:16) first; others later. Confirm per video.
- Default goal: reach, unless the brief says otherwise.
- Pace: measured on trip-social-01 take 1: 89 words in 32.7 s, about 2.7 words a second including
  pauses (about 3.1 while speaking). Draft at 2.7.
- Voice: unknown yet. Note his rewrites of drafted lines here as they happen.
- Video library and findings: none yet. Once videos are posted, keep one entry per video in
  `library/videos/` and lessons in `library/findings.md` (video-script's library format).
- Backlog: `library/backlog.md`.

## Voiceover (pipeline: `.claude/skills/animated-video/references/ai-voiceover.md`)
- Trip videos: Matthew records his own VO (South African accent).
- Other videos may use the free AI voice (Qwen3-TTS); ask per video. His Voice Picker picks (2026-11-06,
  `lab/voice-picker/README.md`): clone = `qwen-clone-s2` (his voice), American male = `design-m2` (low,
  understated, 30s), American female = `design-f2` (calm, low, 30s).
- Round 3 (2026-11-13): he added 9 more designed voices to Broadcast's library: men r3-m02 (curious explainer),
  r3-m04 (high-energy creator), r3-m06 (friendly founder), r3-m07 (British documentary), r3-m09 (crisp analyst),
  r3-m10 (relaxed Australian); women r3-f03 (close and quiet), r3-f05 (low and mysterious), r3-f08 (warm older
  storyteller). Reference clips: `lab/voice-picker/library/`.
- Grand Canyon 01 used the American male, cloned for every line from the hook clip he liked
  (`projects/grand-canyon-01/vo/ref_design-m2_hook.wav`): never design per line (it drifts).
- design-m2 ran about 2.8 words/s in full sentences (77 s VO): draft scripts for it at that pace.
- Reading level (Matthew, 2026-11-06, moon tides): keep explainer scripts at about a 3rd-grade reading level: short
  sentences (~10 words), plain words. `qa.py --stage script` measures it (`script.readingLevel`, Flesch-Kincaid, warns above 3). This is
  the aim; the checked limits are the ear rules (12 words soft, 20 hard: `references/ear-rules.md`).
- Hooks (Matthew, 2026-11-06): he likes the curiosity format "Most people think... but actually...". "Most" is a
  claim: keep it only with a poll in the facts, else "Lots of people think..." (`references/hook-types.md`).
- Hooks (Matthew, 2026-12-13, Explainer Playbook Ch 1): every account writes hooks from the explainer set
  (`.claude/skills/video-script/references/hook-types.md`): 3 verbal techniques × 3 visual approaches, a matrix, a
  promise per hook, a fresh judge picks, done in the script step. Avatar accounts keep the creator formulas
  (`references/hooks.json`). No source or caveat line on screen: caveats go in the caption. No A/B hook tests; each
  video's technique is recorded in Broadcast so Tracking can show which do well.
- Script stage (Matthew, 2026-12-13, Explainer Playbook Ch 3, 5, 6): explainers are built as files in order:
  `research.json` (claim ids F01…, quotes, source types, excluded with reasons) → `plan.json` (objective, the viewer's
  misconception, a 3–6 link cause chain, the word budget, every fact SAY / SHOW / LABEL / POST CAPTION / CUT, an
  analogy mapping card) → `hooks.json` → lines → `pace.json` → `qa.py --stage script` → a fresh reviewer (two rounds).
  Strict explanation order (hook → misconception once → parts → mechanism → evidence → limit → payoff), relaxed only
  as each structure says (`references/order.md`); the structure is recorded. **No on-screen labels** ("Simplified"):
  simplifications pass the expert test; qualifications are said. Each line has a spoken form (numbers in words) and a
  caption form (digits); names go in a lexicon (`profiles/lexicons/<brand>.json`, `projects/<slug>/lexicon.json`).
  Factual lines and on-screen numbers cite claim ids; a company's own study is named aloud.

## Avatar accounts (2026-11-12; `.claude/skills/avatar-cutins/`)
- When the account has an avatar profile, mark each script line FACE or ANIM (a column in the script table). FACE: the
  hook (spoken to camera by 3 s), turns in the argument, a reaction to the reveal, the call to action; under ~12 words;
  in the avatar's speaking style. Explanations are ANIM. Aim for about 20-30 % of the runtime as face.
- The avatar explains, reacts and presents; it never claims to be human or to have used a product.
