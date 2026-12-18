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

## Lines and pictures (times are estimates until the voice exists)

| # | Time | Spoken line (role) | Card | Picture |
|---|---|---|---|---|
| 1 | 0.0 | Your microwave has no burner. It heats soup by shaking its water. (hook) | NO BURNER. JUST SHAKING WATER. | **s01** Inside the lit oven, low at the plate: the yellow bowl turns slowly, the soup surface shimmers; the first wisp of steam lifts on "shaking". Door holes soft in the foreground. Slow push. **s02** pull back out through the door to the mint oven on the counter, display counting down. |
| 2 | 5.4 | Hidden inside is a tube with a strong magnet. (parts) | | **s03 showpiece "the slice":** a cutting plane sweeps through the oven from the front; the camera falls toward the right bay as the tube appears. Label TUBE. **s04** closer on the tube: fins, the dark ring magnets lit; label MAGNET. |
| 3 | 8.4 | The magnet swings tiny electrons around in circles. (L1) | | **s05 showpiece "the pinwheel":** the tube cut open along its axis; inside the copper block, gold electrons stream out from the centre and whirl round in five curved spokes. Label ELECTRONS. |
| 4 | 11.5 | The electrons whirl past gaps in the metal, making waves you can't see. (mechanism) | WAVES DRAWN PINK | **s06** tight on the copper vanes and the pockets between them: each time a spoke sweeps past, a pink pulse blooms in the pocket; pink rings travel up the antenna. |
| 5 | 15.3 | The waves bounce around inside the metal box. (L2) | | **s07 showpiece "the bounce":** the cut oven, wide: pink wave fronts pour out of the duct through the mica and bounce off walls, floor and ceiling, criss-crossing over the soup. |
| 6 | 18.4 | The door has a metal sheet with tiny holes. (L2) | | **s08** the camera turns to the door from inside; the holey sheet fills the frame; a wave front heads for it. |
| 7 | 21.4 | The waves are too big for the holes, so they stay inside. (mechanism) | TINY HOLES, BIG WAVES | **s09 showpiece "the mesh":** macro of the holes, big as coins; a pink wave front much wider than a hole strikes the sheet and turns back; warm light streams out through the holes toward the camera. |
| 8 | 25.5 | Then the waves reach the soup. (rest) | | **s10** back inside, the pink fronts sweep over the bowl; the camera dives at the soup surface. |
| 9 | 27.6 | The waves push one way, then the other, billions of times a second. (mechanism) | 2.45 BILLION TIMES A SECOND | **s11 showpiece "inside the soup":** through the surface into green liquid; a big pink arrow (the push) swings up, down, up. |
| 10 | 32.0 | Each bit of water has a plus end and a minus end. (L4) | | **s12** one water bit, big: cobalt minus end, two white plus ends, signs on them. Label WATER BIT. |
| 11 | 35.7 | So every flip twists the water bits one way, then back. (L4) | | **s13** many bits; as the arrow flips, every bit's plus side turns to follow it, then back: a crowd rocking together. |
| 12 | 39.6 | The bits bump their neighbors. All that jiggling is heat! (L5) | | **s14** the bits knock into each other; where they bump, orange warmth glows and spreads until the crowd glows orange. Label HEAT. |
| 13 | 43.8 | The waves only reach about one inch into the soup. (limit) | ABOUT ONE INCH | **s15 showpiece "the half bowl":** the bowl and soup cut in half; pink waves come in from the sides and top and fade within the outer inch; a ruler mark shows one inch. |
| 14 | 47.2 | So the middle warms as heat spreads inward. (limit) | | **s16** same cut: orange creeps from the outer layer to the middle. |
| 15 | 50.6 | So a microwave heats food by shaking its water. (payoff) | | **s17** back to the s02 view: the oven on the counter, display reaching 0:00, light off, steam rising from the bowl seen through the window; slow pull back while the steam keeps rising. |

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
