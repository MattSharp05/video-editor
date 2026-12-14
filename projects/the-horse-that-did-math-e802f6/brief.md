# The horse that did math

Broadcast Content Factory video `e802f6ec-71fe-4e43-be1a-6a798a26afce`, routine "MonDec14" slot 6
(post at 2026-12-14 14:35 UTC, approval: auto). One session (`STEP=all`), branch `factory/the-horse-that-did-math-e802f6`.

- **Account:** @storytimescroll.ai (no avatar, no brand kit).
- **Genre:** story. **Structure:** mystery-explanation-payoff. **Hook technique:** contradiction.
- **Platform / format:** Instagram Reels, 9:16, 1080×1920, aim 30–40 s.
- **Style:** realistic-3d.
- **Voice:** r3-m02 (Man: curious explainer). Credit: "Voice: AI (Qwen3-TTS)".
- **Music:** "Dreamer" by Kevin MacLeod. Credit: `Music: "Dreamer" by Kevin MacLeod (incompetech.com), CC BY 4.0`.
- **References (routine):** three Instagram reels for style, graphics, animations, colours (not downloadable here).

## Idea
In early-1900s Berlin a horse called Clever Hans seemed to answer arithmetic by tapping his hoof. In 1907
psychologist Oskar Pfungst showed Hans failed whenever the questioner didn't know the answer or was out of sight:
he was reading tiny, unconscious changes in posture and face when he reached the right number. That "Clever Hans
effect" is one reason experiments today are run blind.

- **Audience:** curious scrollers who like odd true stories about animals and science; no background needed.
- **Hook (slot draft, H1, contradiction):** "A horse kept getting the math right without knowing any math."
- **Mystery → explanation → payoff:** a horse taps out sums in front of crowds → the test where the questioner
  doesn't know the answer, and Hans fails → he was reading the questioner's tiny unconscious cues (lean, head lift)
  → why scientists now run experiments blind.
- **Planner note (keep):** Owner was Wilhelm von Osten. Don't claim the owner was a fraud: he believed it.

## Script (2026-12-14)
- **Hook:** H1 kept, verbatim from the slot (contradiction): "A horse kept getting the math right without knowing any
  math." It survives the facts (F10: 90–100% right when the questioner knew; F08: "he can neither count, nor read,
  nor solve problems in arithmetic"). Others: H2 hidden-mechanism, H3 dated-number. Visual V1 subject-alive (hoof
  mid-tap under a 3 + 2 chalkboard in a Berlin courtyard), card "RIGHT ANSWERS. NO MATH."
- **Judge (fresh `claude -p` agent, saw only hook-types + hooks.json + approved facts):** H1 × V1 (H1 11/12, H2 9/12,
  H3 rejected 7/12 for dropping the commission's caveat). Its catch also fixed line 3 ("found no cheating", not "no
  trick"). Promise / payoff: line 10 "Hans wasn't doing math. He was reading people."
- **Structure:** `mystery-explanation-payoff` (the slot's), 11 lines, 116 spoken words, ~41 s of speech at 2.8 w/s
  (qa estimate with pauses ~46 s).
- **Facts:** the researcher was a fresh `claude -p` agent (the Agent tool wasn't available in this subagent; the CLI
  gave an equally fresh context). Every Pfungst/Stumpf quote checked verbatim in Gutenberg #33936; APA Dictionary
  and Samhita & Gross 2013 added. Dating fix: the decisive finding is Stumpf's report of 9 Dec 1904; 1907 is
  Pfungst's German book, so the voice gives no year. Von Osten is never called a fraud (line 3 "no cheating", line 8
  "without knowing it"; his belief goes in the caption).
- **qa.py --stage script:** 22 pass / 4 warn / 0 fail. Warns kept: hook first sentence 4.1 s (the slot's hook,
  both halves of the contradiction needed); length est. 46.5 s with pauses (41 s of words); no `limit` line
  (round 1 found the owner line repeated the myth, so fairness moved into lines 3 and 8 and the caption); one line
  within 10% of its word budget.
- **Reviewer rounds:** r1 (fresh agent): 0 blocking, 4 major (L1 half said, "run blind" overclaimed, owner
  introduced late, myth rejected twice), 4 minor: all fixed. r2 (new fresh agent): 0 blocking, 0 major, 7 minor;
  the cheap ones fixed after it (wording of lines 4, 7, 8, 9, 11; F25 added for "to watch the hoof"). No blocker left.
- Lexicon: Pfungst → "Pfoongst", Hans → "Hahns" (German, as English documentaries say it), von Osten → "fon OSS-ten",
  Wilhelm → "VIL-helm" (name not spoken now; kept for the caption VO if ever needed).
- Files: research.json, plan.json, hooks.json, pace.json, lexicon.json, qa-script.json, review-script.r1.json,
  review-script.r2.json, script.md.

## Corrections outstanding
(none yet)

## Guidance read
- 2026-12-14 idea: broadcast-factory SKILL.md (from main), lab/playbook/factory-notes-script.md,
  lab/playbook/factory-notes-film.md.
- 2026-12-14 script: broadcast-factory SKILL.md §3 (script row) and §8 step 2; lab/playbook/factory-notes-script.md;
  video-script SKILL.md (Script); references/research.md, plan.md, structures.json, hook-types.md, hook-types.json,
  order.md, ear-rules.md, pacing.md, script-review.md, explainers.md, picture-first.md (§1–2, skimmed); profiles/video-script.md.
