# How a microwave heats soup (sci-microwave-heat): script

Idea (one sentence): a tube makes invisible waves, the metal box and the door's holey sheet keep them in, and the waves
twist the water in food back and forth until it is hot. Goal: reach. 1080×1920, 30 fps, about 60 s. Voice Kokoro
`am_michael`, directed line by line (below and in `pace.json`). Structure `unexpected-fact-cause-implication`; hook H1 × V1
(`hooks.json`). Claim ids from `research.json`.

## Look sheet
- **Style:** the 3D science shorts look (toy-like models, cutaways opened in place, warm key, cool fill, narrow rim), rendered in
  Blender Cycles; captions by `assemble.py`; lens glow by `film/bloom.py`. 1 unit = 1 cm (`film/parts.py`).
- **World:** a bright kitchen: peach wall, cream tiles, cream counter. A mint microwave 50 × 38 × 30 cm; cooking box
  32 × 34 × 23 cm, metal walls; the tube (copper block, silver fins, two dark ring magnets) in the right bay, its antenna in a
  metal duct (the waveguide) that opens into the box behind a tan mica plate. Turning glass plate, yellow bowl, green soup.
- **Light:** kitchen: warm key from the upper left (#FFD6A8), cool fill right, narrow rim behind; the oven's lamp warm inside the
  box. Tube and soup macro sets: richly coloured, never black.
- **Colour meanings (all film):** mint = the oven; silver = metal that turns the waves back; **magenta-pink = the waves**
  (drawn: they can't be seen); gold = electrons; copper = the tube's block; cobalt blue = a water bit's minus end, white = its
  plus ends; **orange = heat**; green = soup; yellow = bowl. The kitchen carries no meaning.
- **Device names on screen, first time only:** TUBE, MAGNET, ELECTRONS, WATER BIT, PLUS / MINUS signs on the bits.
- **Safe areas:** lead between y 520 and 1500; captions at 78 % height; cards in the upper third.

## Lines and pictures (times from the recorded voice; 22 shots, `film/shots.json`)

| # | Time | Spoken line (role) | Cards | Picture |
|---|---|---|---|---|
| 1 | 0.0 | Your microwave has no burner. It heats your soup by shaking its water. (hook) | JUST SHAKING WATER., NO BURNER. | **s01** Hook: inside the lit oven, low at the plate. The soup shimmers; no pink yet. **s02** 'It heats your soup by shaking its water': close over the soup; steam lifts on 'shaking'. |
| 2 | 4.8 | Inside is a tube with a magnet. (parts) |  | **s03** showpiece "the slice": The slice: a cut sweeps through the closed oven from the front; the camera falls towards the tube's bay. |
| 3 | 7.6 | The magnet swings tiny bits of electricity, called electrons, in circles. (mechanism) | ELECTRONS, MAGNET | **s04** 'The magnet swings tiny bits of electricity': the tube, cut along its axis; push into the copper block as the electrons start. **s05** showpiece "the pinwheel": 'called electrons, in circles': end-on into the copper block; gold spokes whirl round the rod. |
| 4 | 12.0 | The electrons whirl past gaps in the metal, making waves you can't see. (mechanism) | WAVES DRAWN PINK | **s06** showpiece "the gaps": 'The electrons whirl past gaps in the metal': close on the vanes; each gap glows pink as a spoke tip sweeps past it. **s07** 'making waves you can't see': the tube and its metal pipe cut open; pink fronts leave the antenna, run down the pipe and out through the mica into the box. |
| 5 | 16.9 | The waves bounce off the microwave's metal walls. (mechanism) |  | **s08** showpiece "the bounce": The bounce: the cut oven; pink fronts pour from the mouth and bounce off every metal wall (mirror sources). |
| 6 | 20.1 | The door has a metal sheet with tiny holes. (mechanism) | TINY HOLES | **s09** 'The door has a metal sheet with tiny holes': from inside the box, looking at the door's holey sheet; fronts head for it. |
| 7 | 23.6 | The waves are too big for the holes, so they stay inside. (mechanism) | TINY HOLES, BIG WAVES | **s10** showpiece "the mesh": 'The waves are too big for the holes': macro of the sheet. A pink wave many holes wide comes in and turns back. **s11** 'so they stay inside': outside the door. Warm light streams out through the holes; pink stays behind the sheet. |
| 8 | 28.2 | Then the waves reach the soup. (rest) |  | **s12** 'Then the waves reach the soup': the cut oven; fronts sweep over the bowl; the camera dives at the soup. |
| 9 | 30.5 | The waves push one way, then the other, billions of times a second. (mechanism) | 2.45 BILLION TIMES A SECOND, PUSH, SLOWED DOWN | **s13** showpiece "inside the soup": 'The waves push one way, then the other': inside the soup. The pink push swings up, then down; the bits turn to follow. **s14** 'billions of times a second': wider in the soup, the push keeps swinging; many bits rock with it. |
| 10 | 35.5 | Each water bit has a plus end and a minus end. (mechanism) | WATER BIT | **s15** 'Each water bit has a plus end and a minus end': one bit, big; its plus and minus signs; slow turn to show both. |
| 11 | 39.7 | The push tugs the ends opposite ways, so the bits twist back and forth. (mechanism) |  | **s16** 'The push tugs the ends opposite ways': the big bit beside the arrow; plus ends swing towards its tip, minus end away. **s17** 'so the bits twist back and forth': the crowd, all rocking with each swing. |
| 12 | 45.0 | The twisting bits bump their neighbors. All that shaking is heat! (mechanism) | HEAT | **s18** 'The twisting bits bump their neighbors': closer, the bits jostle and knock; the first orange warmth where they meet. **s19** 'All that shaking is heat!': the whole crowd shakes and glows orange as 'heat' is said. |
| 13 | 49.1 | The waves only reach about one inch into the soup. (limit) | ABOUT ONE INCH | **s20** showpiece "the half bowl": 'The waves only reach about one inch into the soup': the bowl cut in half; pink only in the outer inch. |
| 14 | 53.0 | The middle warms later, as heat spreads toward it. (limit) |  | **s21** 'The middle warms later, as heat spreads toward it': same cut; orange creeps from the outer layer to the middle. |
| 15 | 56.8 | So a microwave heats food by shaking its water. (payoff) |  | **s22** 'So a microwave heats food by shaking its water': the oven on the counter; 0:00; the door swings open, steam rolls out. |

Claims per line: see `pace.json`. Post caption facts: `plan.json` → `post_caption`.

## Direction, line by line
Kokoro takes no emotion control: each line gets its tone's speed (hook 165 wpm, explain 160, payoff 135; never over 170),
the tone's pauses, and punctuation. The stressed words show in gold in the captions.

| # | Tone | Stress | Direction |
|---|---|---|---|
| 1 | hook | no burner, shaking | Friendly and a little sly. Plain on "no burner", a tiny stop, then lean on "shaking" like a surprise. |
| 2 | explain | tube, magnet | Like opening a secret door: hush a little on "Inside", then set "tube" and "magnet" down clearly. |
| 3 | explain | electrons, circles | Light and quick, as if tracing a circle in the air; round off "circles". |
| 4 | explain | gaps, can't see | Curious and careful; point at "gaps", then a small hush on "can't see", as if you wish you could. |
| 5 | explain | bounce, metal walls | Bouncy on "bounce", then firm and solid on "metal walls". |
| 6 | explain | tiny holes | Pointing something out: slow a touch and shrink your voice on "tiny holes". |
| 7 | explain | too big, stay inside | Matter of fact, a little pleased; close the door with your voice on "stay inside". |
| 8 | explain (rest) | soup | A turn in the story: slower, a breath before "soup", as the camera dives in. |
| 9 | explain | one way, the other, billions | Rock with the push on "one way" and "the other", then open wide and amazed on "billions". |
| 10 | explain | plus end, minus end | Clear and even, like naming two sides of a magnet; tap "plus" and "minus". |
| 11 | explain | opposite ways, twist | Pull the words apart on "opposite ways", then rock them on "back and forth". |
| 12 | explain | bump, heat | Busy and bumpy on the first sentence, then a happy little reveal on "heat". |
| 13 | explain | one inch | Calmer, a small "but" feeling; measure out "one inch" slowly. |
| 14 | explain | later, spreads | Warm and unhurried, letting "spreads toward it" drift in like the heat. |
| 15 | payoff | shaking its water | A beat before it. Slow and certain, the whole film in one line; drop the pitch on "water". |
