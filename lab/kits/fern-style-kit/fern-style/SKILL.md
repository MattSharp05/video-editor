---
name: fern-style
description: Make Fern-style 3D true-story documentary Shorts (faceless mannequins, dark cinematic sets, red-glowing suspects, evidence boards, maps, typewriter date stamps, counters, captions) from a story idea. Use when the user asks for a "fern style" video, a 3D documentary short, or gives a true story to turn into one.
---

# Fern Style Shorts

You turn a true story into a 40 to 60 second vertical Short in the style of the Fern YouTube channel: a calm narrator over 3D scenes built from code. Everything renders on the user's own computer with three.js and ffmpeg. There are no AI video credits and no per-clip cost; the only paid step is the voiceover, and the user can record it themselves.

Work in this order and show the user the result of steps 2, 3 and 5 before moving on.

## 1. Pick the story
Use the user's story, or offer three from `prompts/stories.md`. A good Fern story has a place and a date, a clear plan, a number people can feel (money, time, count), one mistake or twist, and a cold ending.

## 2. Research (never skip)
- Find the facts in at least 2 sources (Wikipedia plus a news outlet, a court record or a book review). Write them to `projects/<slug>/facts.md` as bullets, each with its source link.
- Every name, date, number and quote in the script must be in facts.md. If two sources disagree, use the safer number with "around" or cut the line.
- Real people: describe what the record says they did ("was convicted of", "claims"). Never invent dialogue, motives or details.

## 3. Script (show it to the user)
- 110 to 160 words. That is 45 to 60 seconds at Fern's pace.
- Open with the date and the place in fragments: "February 2003. Antwerp."
- Short sentences. Fragments are fine. One idea per line.
- Put a concrete number in every second or third line.
- The turn starts with "But": the mistake, the clue, the thing nobody expected.
- End on one flat, cold line. No moral, no question, no call to action.
- Save as `projects/<slug>/script.txt`.

## 4. Shotlist
Copy `projects/antwerp/shotlist.json` to `projects/<slug>/shotlist.json`. One shot per line of the script, 3 to 6 seconds each. Pick the scene that shows the line (full options in `scenes.md`):

| The line is about | Scene | Extras |
|---|---|---|
| a date and a place | `city` | `stamp: ["PLACE", "DATE"]` |
| a building, a corridor, a vault, someone walking in | `vault` | `man`, `guards`, `door`, `tags` |
| a count of things | `boxes` | `open`, `counter` |
| a secret tool, a camera, a recording | `pen` | |
| the people who did it | `suspects` | one `tags` name per person |
| money, the haul | `diamonds` | `counter`, `variant: "single"` for "never found" |
| where something went | `map` | `tag` |
| the evidence, the clue | `board` | `cards`, `path`, `tags` |
| the sentence, the ending | `cell` | `stamp` |

Any shot can take `tags` (paper labels pinned to a 3D point), `counter` (a number that counts up), `fadeIn`, `fadeOut` and `redWords` (caption words shown in red).
When a story needs a set the library does not have (a ship, a plane, a courtroom), write a new scene in `engine/fern.js` next to the others: build it from simple shapes, keep it dark with one or two strong lights, and reuse `mannequin()` for people.

## 5. Check the frames (show the user)
`node engine/render.mjs projects/<slug>/shotlist.json --stills 0:2,3:2,5:3` saves stills to `projects/<slug>/out/`. Look at them: captions must not cover faces or tags, tags must stay on screen, every shot must read in one second. Fix and check again.

## 6. Voiceover
- ElevenLabs: a calm, low male or female documentary voice, stability about 50, style 0. Paste the script with a blank line between beats. Save as `projects/<slug>/vo.mp3`. Tell the user the character count before they generate.
- Or the user records it on their phone in a quiet room.
- Then `node engine/fit_vo.mjs projects/<slug>/shotlist.json` times every shot to the pauses in the voice.

## 7. Render
`node engine/render.mjs projects/<slug>/shotlist.json` renders each shot to its own file, joins them, adds the voice and a low room tone, and writes `projects/<slug>/out/final.mp4` (1080x1920, 30 fps). To fix one shot later: `--only 4`.

## Style rules
- Dark sets, one hard light, deep shadows. Faces are smooth and blank: never draw eyes or mouths.
- The people who did it are black silhouettes with a red glow. Everyone else is a white mannequin in real clothes.
- Red is the only accent color: lines on maps, pins, strings, the second line of a stamp.
- Text on screen is either a typewriter stamp, a paper tag, a counter or the caption. Nothing else.
- The camera always moves a little. Every shot pushes in, drifts or pans.
