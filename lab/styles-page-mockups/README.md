# Styles page mockups (2026-12-15)

Mockups for a Styles library tab in Broadcast: one card per style, its name above, example frames inside.

- `styles-mockup-A.jpg` … `E.jpg`: five static layouts. Matthew picked C (one cover per style).
- `carousel/`: layout C as a clickable page. Each card is a carousel: arrows appear on hover, dots underneath as on an
  Instagram carousel post, and the label under the dots names the video the slide came from. Published privately as
  https://claude.ai/artifact/YECer7A62GJFgiLBhTFG2K

The frames are stills from our projects (code-history-01, grand-canyon-01, moon-tides-01, trip-social-01) standing in
for example videos. Candidate styles are 9:16 frames captured from the demos in doorlessai/explainer-video (MIT).

## Style pages (2026-12-15)
Clicking a card opens that style's page: overview (suits, avoid, signature, typical failure), examples with Insights
slots, how it's made (skill pages, kit parts, tools, look, sound, render cost), references and the style brief,
versions (test brief slot plus history from past work), open issues, lessons and a scorecard. In-use styles are filled
from our briefs, analytics, TASTE.md and the skill pages (`build/data_inuse.py`); candidates are parsed from the
explainer-video STYLE.md and style.json (`build/cand.py`, needs a clone at /home/user/doorlessai/explainer-video).
Rebuild with `cd build && python3 build.py`.

## Kits as candidates (2026-12-15)
Kits Matthew supplies are vendored in `lab/kits/` and added as candidates with frames we render ourselves:
`build/kit_sci.py` (3D science shorts) and `build/kit_fern.py` (Faceless 3D documentary, the Fern-style kit;
frames from its Antwerp demo shotlist, silent, headless Chromium + SwiftShader). Without the explainer-video clone,
`build.py` reuses the last `library.json` entry for those candidates.
