# Hooks for explainers: technique, frame 0, matrix, promise

Read this before writing the hooks of any video that isn't on an avatar account. Avatar accounts (a creator persona
speaking) use the creator formulas in [hooks.json](hooks.json) instead, with the same promise check and frame-0 rules.

Source: *The Explainer Playbook* Ch 1 (pp. 24-60), adopted with Matthew on 2026-12-13; notes in
`lab/playbook/notes-A.md`. The catalogue (13 verbal techniques, 14 visual approaches, frame-0 rules, banned phrases,
rubric) lives in [hook-types.json](hook-types.json): read it in full before writing. Its ids are what the script
checkpoint and Broadcast record for each video.

## What a hook is

A hook has two jobs: stop the thumb, and promise an answer this video really gives. It is a **pair**: a verbal
technique (the first spoken line and its card) and a visual approach (what frame 0 shows and what moves). The payoff
must be at least as good as the promise; a question the video answers also helps the answer stick.

What the evidence says, so we don't over-learn it:
- Curiosity peaks when the viewer is about half sure of the answer: pick a gap they can feel the edges of.
- The eye goes where something **starts** to change. One change at frame 0, not many.
- Question hooks aren't better by default, and clickbait costs credibility a little every time.
- Famous numbers ("1.7 seconds", "63% in 3 seconds", the goldfish) describe ads or are myths. There is no proven ideal
  hook length. Our target stays: **the gap is open by about 3 s** (Instagram counts a skip in the first 3 s), and the
  first sentence finishing by 3 s stays a checker flag. A hook takes as many words as it needs, up to 25 in all, in
  sentences of 12 words or fewer ([ear rules](ear-rules.md)); its first sentence is the routine planner's `hook`, under
  12 words.

## Facts first

A hook uses only facts that were checked at their source. Write the facts the hook relies on next to it; a number in a
hook that isn't in its facts is a dealbreaker. The planner's hook (routines) is a draft: the script step re-checks it
against the facts and rewrites it when they don't support it, keeping its technique when the facts allow.

Choose the technique from the facts you have:
- a dated, surprising fact → state it (dated-number, counter-intuitive), and let the picture show it;
- an everyday experience → ask the specific question it raises (gap-question, everyday-explained, almost-know);
- a wrong belief people really hold → name it once, then contradict it (refutation; Matthew's favourite shape,
  "Most people think... but actually..."). "Most" is itself a claim: keep it only when a poll in the facts supports
  it; otherwise "Lots of people think..." or "You might think..." (both s1 myth-busters were reworded this way).
  `script.absolutes` fails "most people think/believe" on a line without a claim id, and warns on any uncited only,
  never, all, always, every or most in a spoken line or card (where simplifications turn false, [plan](plan.md));
- none of these → there is no hook yet: go back to the research.

## Write three and three, then the matrix

1. **Three verbal hooks, three different techniques** from `verbal`. Each: the spoken line (≤ 25 words, each sentence
   ≤ 12, numbers spelled as spoken), the on-screen card (six words or fewer, works muted), the facts it uses, and its **promise**: the exact
   script line that pays it off, quoted. No payoff line, no hook.
2. **Three visual hooks, three different approaches** from `visual`. Each: what frame 0 shows, what is already moving,
   and the card's place. Design them in the film's style and world (most of ours are 3D; frame 0 is scene 1 on its slow push): a style frame of the
   chosen one comes later in the `style` step.
3. **The 3×3 matrix**: every verbal × visual pair, one sentence on fit and one on risk. The best pairs show the same
   thing the words say at the same moment. Watch for two classic failures:
   - the picture answers the question before the words finish asking it (a split screen often does);
   - a big number on screen before the voice says it: sound-off and sound-on viewers get different stories.
   If every cell reads the same, the hooks are too alike: rewrite one with another technique.
4. **Score** each verbal hook on the rubric (`rubric` in the JSON: six criteria, 0-2 each). Rewrite any hook with a 0
   or under 9 of 12.
5. **A fresh judge picks the pair.** Give a fresh agent the facts, the script's payoff, the account's description and
   `hooks.json` (not your reasoning). It re-scores the hooks, reads the matrix and picks one pair with a one-line reason;
   it may send back a hook that fails. Its pick is final in unattended runs.
6. Run `python3 SKILL_DIR/scripts/check_script.py --hooks projects/<slug>/hooks.json --script projects/<slug>/script.md`
   and fix every flag. The chosen pair's spoken line opens the script; its card is the frame-0 card.

## The frame-0 rules

From `frame0_rules`: the subject is on screen and already moving at frame 0 (no logo, title card, black or fade-in);
one point of change; at most one line of text, read in under a second; picture and words show the same thing at the same
moment. The board judge and the `STEP=all` self-check score the frame-0 still against them. **No source line on
screen** (Matthew, 2026-12-13): caveats and sources go in the post caption. `script.sourceOnScreen` fails a card or
burned-in caption carrying `source:`, `via` + a name, handle or address, a URL, or a parenthetical year or citation
("(Acme, 2024)", "(Smith et al.)"); a company's own study is named aloud instead ([research](research.md)).

## Variety

Using the same opening trick on every video wears off; keep the brand constant and rotate the technique. On a routine,
the planner spreads techniques across each account like genres: never the same verbal technique twice in a row on one
account, and no technique on more than about a third of a plan.

## `projects/<slug>/hooks.json`

```json
{
  "set": "explainer",
  "verbal": [
    { "id": "H1", "technique": "refutation",
      "spoken": "Bats aren't blind. Some see better in the dark than you do in daylight.",
      "card": "BATS AREN'T BLIND",
      "facts": ["All 1,400+ bat species have working eyes (Bat Conservation International, read 2026-12-01)"],
      "promise": "Their eyes are tuned for dusk, and many species see in colour.",
      "scores": { "specificity": 2, "grounding": 2, "promise": 2, "honesty": 2, "sound_off": 2, "contiguity": 1 } }
  ],
  "visual": [
    { "id": "V1", "approach": "subject-alive",
      "frame0": "A bat's closed eye in macro, a moth crossing behind it.",
      "moves": "The eye opens on 'blind'.", "card_place": "upper third, left of the eye" }
  ],
  "matrix": [ { "verbal": "H1", "visual": "V1", "fit": "The eye opens on the word.", "risk": "Macro needs context by 2 s." } ],
  "selected": { "verbal": "H1", "visual": "V1", "why": "Names a belief nearly everyone holds and shows it fail.",
                "judge": "fresh agent, 2026-12-13" }
}
```

Avatar accounts: `"set": "creator"` and `technique` is a creator formula's `key` from the checker's listing
(`check_script.py --list-hooks`).

## When hooks go wrong

| Symptom | Likely cause | Fix |
|---|---|---|
| High early skip despite a good line | Frame 0 unrelated to the words (title card, black, logo) | Subject visible and moving at frame 0 |
| Comments say "clickbait" | Promise bigger than the payoff | Rewrite to the payoff you have; re-read the promise |
| Attention, but the topic feels vague | Generic gap ("ever wondered") | Name the object, moment or number |
| The answer is given away in two seconds | Picture concludes before the words open the gap | Delay the visual answer |
| Sound-off viewers miss the topic | Meaning only in the narration | One card at frame 0 |
| Same opening every video | Habituation | Rotate techniques; keep the brand constant |
| A number in the hook can't be traced | Hook written before the facts | Facts first; the checker refuses untraced numbers |
