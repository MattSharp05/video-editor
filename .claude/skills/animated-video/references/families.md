# Scene families (2026-12-13)

A film made from the template is a list of scenes in `film/src/spec.json`, and every scene is one of a
fixed set of **families**. A family owns the layout, the text, the camera, the timing on words and the
look in every style pack (2D and 3D); the spec only gives it content. The film's own ideas go in the
**picture slot** (a film-registered picture), not in new one-off layouts. Source of truth:
`templates/remotion-film/src/spec/schema.ts` (`FAMILIES`, props) and `src/families/`.

## The catalogue

| Family | For | Props (anchored fields land on their spoken `word`) | Built |
| --- | --- | --- | --- |
| `hook` | frame 0: the subject already moving, the claim in one line; always scene 1 (the validator refuses another family first) | `headline`, `highlight` (part of the headline, takes the signal colour), `kicker`, `num`, `picture` or `object` | yes |
| `mechanism` | the cause acting on the thing, one link of the chain | `headline`, `picture` (required), up to 4 `labels`, `source` | yes |
| `number` | one number the narration stresses | `headline`, `num`, `label`, `compare` {label, num} (bars on a zero baseline), `source` | yes |
| `comparison` | myth vs fact, before vs after | `headline`, `left` / `right` {label, num?, word}, `verdict` {word} (the loser is struck, the winner takes the accent) | yes |
| `steps` | a process in 2-5 steps | `headline`, `items` [{text, word}] | yes |
| `object` | a three.js object showcase with labels on its parts | `headline`, `object` (shape, or `models/*.glb` with its `triangles`), up to 3 `labels` {text, point [x,y,z], word}, `spin` | yes |
| `signoff` | the brand wordmark, its signature, one closing line | `line`, `word` | yes |
| `place` | a real place on a map or globe | `headline`, `lat`, `lon`, `label` | **specified only**: the validator refuses it until it is built from the globe / terrain parts |

Every scene also has `id`, `from` {word, nth} (scene 2 onward: the word it starts on), `window` (written by
retime), `camera` (`push` default, `pan-left|right|up|down`, `still`), `sensitive` (no sound effects), `hold` (still on
purpose: qa-facts `holds`),
`cues` [{id, word, what}] (named moments for its picture) and `sfx` [{src, word, gain?, note?}].

Numbers on screen only appear inside a `num` entry `{text, value?, claim, key?, word}`: the claim id must be in
`research.json` (and not on its excluded list); a digit anywhere else is refused. On-screen text is at most 60
characters per scene and 6 words per card (each headline, label, item, side, line); a scene lasts at least 1 s.
3D objects: a `.glb` declares `triangles` (`node scripts/glb.mts public/models/x.glb` prints it; the validator reads
the file and refuses a mismatch), at most 300k per object; procedural shapes are measured (`layout.ts`).
The spec also says `kind` (`explainer` default, `app-reel`) and `draft` (true until the published render).

## What every family does (the contract)

- Reads **tokens only** (`src/brand/tokens.ts`: colours by role, the two typefaces, type sizes, space, line widths,
  motion durations, layout bands, style technique). No literal colours, pixel sizes or font names: the token lint
  (`visual_check.py`) flags them. A literal that must stay carries a `lint-ok` comment with the reason.
- Lands every anchored element on its word (`at` from retime), text first-readable within 0.3 s of the word.
- Keeps text and the lead inside the lead band (x 60–1020, y 520–1500) and out of the caption band (y 250–470):
  tokens `bands`, anchors from `layout` and `src/spec/layout.ts` (`KICKER_TOP`, `headlineTop`, `OBJECT_PLACE`,
  `objectPoint`, `screenOf`), the same numbers `npm run validate` checks at every sampled point of the camera move.
  Marks text `qa-text` and its graphics `qa-graphic` (the visual checks render with each hidden to measure contrast).
- Uses one accent (the `signal` role) for the one thing that matters in the scene; colour only for meaning.
- Never moves the camera itself: the film applies the scene's `camera` move (a 1.05→1.10 push or a slow pan).
- Never transitions: the film's one brand wipe joins every pair of scenes (motion principles). Draws only from its
  own scene clock (`useScene`: never a frame before its cut; `npm run test:cuts`).
- 3D: places objects with `OBJECT_PLACE` and the stage camera (`STAGE_CAM`, `NEAR`); a film picture with its own 3D
  props calls `assertCameraClear(move, CAM, [{name, center, radius}])` once, and stacked glass panes `checkPanes`
  (`src/kit/panes.ts`), so a still fails rather than a frame showing the camera inside a prop.
- Draws itself per style pack from `tokens.style`: `dimension` 2d/3d (3D packs render the family inside the
  shared three.js stage), `ground` (flat, board, grain, fog, sky), `surface` (flat, paper, drawn, glass), `twos`
  (animate on twos), `finish` (grain/vignette). The same spec renders in all five packs.

## Pictures: the film's own idea

`mechanism` (and optionally `hook`) shows a **picture**: a component registered in `src/pictures/index.ts` as
`{d2, d3}`. It gets the scene time, its `cues` by id (absolute seconds) and the stage rectangle; it reads tokens and
draws the mechanism acting (motion principles: "show the mechanism acting"). It never sets the camera, changes scene,
or draws text outside its labels. The example `flow` picture is replaced per film. Inventing pictures is where a film
is creative; the families keep everything around them consistent.

## Adding or changing a family (a studio change)

A new family is a reviewed change to the studio, not a project shortcut. When no family fits a beat:

1. First try the picture slot of `mechanism` or `hook`: most "new layouts" are a picture.
2. Otherwise write the family's spec here (purpose, props, behaviour per pack) and add it to `FAMILIES` with
   `built: false`, so specs can name it but the validator refuses it.
3. Build it in the template (`src/families/<name>.tsx`, props in `schema.ts`, `FAMILY_COMPONENTS`), tokens only, the
   contract above (new fixed positions go in `layout.ts` so the band check covers them), and render it in a 2D and a
   3D pack (`npm run stills`) with `visual_check.py` and `npm test` passing.
4. Flip `built: true`, add a broken fixture to `scripts/fixtures/` if it has new rules, record it in
   `.claude/skills/UPSTREAM.md` and in this table. Project films copy the new family from the template.
