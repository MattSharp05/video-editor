# Script v1: Chameleons aren't hiding

@storytimescroll.ai · Instagram Reel 9:16 · myth-buster · structure `misconception-correction-demo` · voice r3-m02
(curious explainer) · music "Immersed" (Kevin MacLeod) · style `realistic-3d` (three.js realism kit, no hero assets) ·
goal: reach · no avatar. 102 spoken words: about 38 s at the profile's 2.7 words/s (qa.py's estimate with pauses
~42 s; ~36-37 s at r3-m02's ~2.8), inside the 20-45 s target.

Idea: chameleons mostly change color to signal to each other (and sometimes to warm up), not to match what they sit
on; their resting color already blends in. In panther chameleons, excitement spreads apart tiny crystals in skin cells
called iridophores, which then reflect redder light: green flares yellow and orange.

Hook: H1 (`refutation`, the slot's hook kept word for word, qualified by "Mostly" in the next sentence) with V2
(`visual-contradiction`), see `hooks.json`. Line ids, roles, claims and idea units: `pace.json`. Captions = the spoken
words (no numbers in this script). American spelling "color" throughout.

## Look sheet (starting values; the style step tunes them)

- Style: `realistic-3d` pack + realism kit (sky, sun, haze, leaf cards). Camera only pushes 1.05->1.10 or pans slowly;
  scenes join with the brand wipe.
- World: a sunlit rainforest-edge canopy: one mossy diagonal branch (~6 cm thick) through layered green leaves, soft
  late-morning sun ~40 deg from frame-left behind camera, green bounce. 1 unit = 1 m; the chameleon is ~0.4 m nose to
  tail (an adult male panther chameleon), shot at macro-ish distance (~0.9 m, 50 mm).
- The male: panther chameleon, calm state leaf-green with faint pale bars; excited state yellow and orange flanks
  (the pack's warm accent), head and bars brighter. The rival: a second male, a cooler blue-green, enters from
  frame-right along the branch.
- Skin cutaway (its own scene, entered only by the wipe): a stylised slab of skin, a thin yellow pigment layer on top
  (F08, shown), below it a neat grid of glinting crystal plates inside one cell; light rays bounce off the grid, their
  colour showing what is reflected (blue at rest, sliding to orange when spread). Word card TINY CRYSTALS beside it.
- Colour meanings: leaf-green = calm/blending in; yellow-orange = the signal; the rival's blue-green = the other
  chameleon. No numbers on screen in this film.
- Safe areas: cards in y 520-700 (upper third), captions y 250-470, lead in y 520-1500, clear of the right rail.

## Script

| Time | Spoken line | On-screen text | What the viewer sees | Capture |
|---|---|---|---|---|
| 0.0-3.7 | Chameleons don't change color to match what they're sitting on. | NOT MATCHING THE BRANCH | Frame 0: a male panther chameleon on the mossy branch, flank already flaring from green to bright yellow and orange (head first, tail still green), the one thing in the green canopy that clearly doesn't match it. The flare spreads along the body; slow push 1.05. | Code: canopy set, chameleon, color ramp |
| 4.0-6.6 | Mostly, they're sending signals to each other. | | The camera pans a little: at the far end of the branch a second chameleon's head turns toward him (the "each other"). | Code: second chameleon |
| 6.9-11.0 | This calm male panther chameleon is green, and already blends in. | | Brand wipe: the same male, calm and leaf-green, mid-step on the branch, nearly lost against the leaves; his eye swivels. | Code: calm state |
| 11.3-15.3 | His skin cells, called iridophores, hold tiny crystals in a grid. | TINY CRYSTALS | Brand wipe into the skin cutaway: yellow pigment layer on top, under it the crystal grid inside a cell, glinting; one blue ray bounces back off it. | Code: cutaway |
| 15.6-18.2 | Then a rival climbs onto his branch. | | Brand wipe back to the branch: the blue-green rival walks in from frame-right toward the calm male. | Code: rival walk |
| 18.5-22.2 | The first male gets excited, and his crystals spread apart. | | The first male's casque lifts and body flattens sideways; wipe into the cutaway: the crystal grid widens, plates drifting apart. | Code: posture, grid spread |
| 22.5-27.0 | Wider gaps reflect redder light, so his green flares yellow and orange. | | In the cutaway the reflected ray slides from blue to orange; wipe back to the branch: his whole flank flares yellow and orange, facing the rival. | Code: ray color, flare |
| 27.3-31.4 | Across dwarf chameleons, the best color changers show the boldest displays. | | A row of small dwarf chameleons on separate twigs in one light: each flashes its display; the ones that change most flash brightest. | Code: dwarf row |
| 31.7-35.4 | Changing color can also help chameleons warm up, or hide. | | The male alone in low cool morning light turns darker as the sun reaches him (warming), then pales back toward leaf-green among the leaves (hiding). | Code: dark/pale states |
| 35.7-40.5 | So that bright flash isn't a disguise. It's a message to his rival. | A MESSAGE, NOT A DISGUISE | The two males face off on the branch, the first fully flared yellow and orange, the rival backing off. Hold ~1 s on the card. | Code: face-off |

## Draft post caption

Chameleons don't change color to match their background. Mostly, the color show is for other chameleons.

In panther chameleons, excitement spreads apart tiny guanine crystals in skin cells called iridophores (at rest the
spacing is about 30% smaller, Teyssier et al. 2015, University of Geneva), so the skin reflects longer, redder light
and green turns yellow and orange. A deeper crystal layer reflects near-infrared sunlight and may help keep them cool.
Across southern African dwarf chameleons, the species with the biggest color changes use the boldest contest and
courtship displays, and researchers found no evidence the ability evolved for camouflage (Stuart-Fox & Moussalli
2008). Fair caveats: color change still helps some chameleons hide, their resting color does much of the blending in,
the warming role is less studied, and the bright crystal layer is fully developed only in adult males.

Did you think they were hiding?

Music: "Immersed" by Kevin MacLeod (incompetech.com), CC BY 4.0
Voice: AI (Qwen3-TTS)

Caption facts: F03, F10, F14 (POST CAPTION) and the caveats of F01, F05, F11, F12, F13.

## Claims (research.json)

F01-F03, F14: Stuart-Fox & Moussalli 2008, PLoS Biology 6(1): e25 (read at PMC). F04-F10: Teyssier et al. 2015,
Nature Communications 6: 6368 (read at PMC; nature.com redirected to a login). F11: Stuart-Fox & Moussalli 2009, Phil.
Trans. R. Soc. B 364: 463-470. F12-F13: National Geographic, 2 Aug 2018 (press, quoting Milinkovitch and Stuart-Fox;
F12 medium confidence, secondary). Not opened: Walton & Bennett 1993 (404), Major et al. 2025 (access denied): both
in `excluded`.

## Notes for the next steps

- Planner note honoured: no octopus or cuttlefish anywhere; the angle is the rival signal and the crystals.
- Frame maths: a 0.4 m chameleon at 0.9 m on 50 mm (vertical FOV ~27 deg on 9:16 -> frame height ~0.43 m, width
  ~0.24 m) fills the frame height-wise; for the two-male lines pull back to ~1.8 m (frame ~0.86 x 0.48 m) so both fit
  on the diagonal branch in y 520-1500.
- The demo must start calm (line 3) after the flaring frame 0, via the wipe, so the flare in lines 6-7 reads as cause
  and effect, not a repeat.
- qa.py warns left, with reasons: `hook.firstSentence` 3.9 s (the slot's hook word for word, 10 words; ~3.6 s at
  r3-m02's pace); `script.readingLevel` grade 5.0 (names that must stay: iridophores, panther chameleon, dwarf
  chameleons; every sentence <= 12 words).
