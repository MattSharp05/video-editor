# Motion principles

How a film moves, whatever it shows. Proven in the motion lab on app videos (9:16) and carried
into the Grand Canyon explainer; the evidence, verdicts and studies are in `lab/PRINCIPLES.md`,
`lab/TASTE.md` (the user's words) and `lab/round-0*/`. Principles are a vocabulary for inventing
shots, never shots to copy.

## Scenes, the brand wipe and the camera (Matthew, 2026-12-13; supersedes the older rules where they differ)

Every new film, every style (3D included), moves like this ([families](families.md)). Films made before 2026-12-13
are not migrated.
- **Between scenes: one brand wipe, nothing else.** The incoming scene is revealed by a bar in the brand's accent
  (`signal`) crossing the frame over 15 frames, starting on the cut; the outgoing scene keeps playing underneath. Its
  whoosh starts 4 frames before the cut and is written into `sound/cues.json` by the build. No other transitions: no
  one continuous shot, fly-throughs, morphs, dips, flashes or hard cuts between scenes, and no carriers to design.
- **The cut lands in the pause before a scene's first word** (retime puts it there), never inside a word.
- **Camera: a slow push from 1.05 to 1.10 over the scene, a slow pan, or still.** No orbit, dolly, crane, drone,
  zoom, whip, shake or handheld drift; the film applies the move, scenes never move the camera.
- **Inside a scene the rest of this page still holds:** one lead with the one accent, the mechanism acting rather
  than a diagram, several things moving at once at different scales, the state of the world changing on the words.
  Those moves live in the scene's picture (`src/pictures/`), never in the camera.

## Inside a scene: one lead

- At every moment exactly one thing is **the lead**: it carries the accent and is the brightest,
  sharpest, most-moving thing in frame. Everything else supports it or waits.
- Inside a picture a thing changes by a named move: **transform** (it becomes something else), **travel** (it
  moves), **open** (it opens onto more of the world), **pull back** (it turns out to be part of something bigger,
  shown by the world rescaling, not by the camera), **split / merge**.
- Swapping a 3D scene for a flat overlay mid-scene is a hidden cut: it reads as one.
- Pace comes from changes of scale, speed and state landing on the words.
- A different world (inside a hull, the room behind a window) is its own scene after the wipe; the camera never
  flies through a solid to reach it.
- At the wipe, each scene is clean on its own (`src/kit/cut.ts` draws the wipe; `npm run test:cuts` checks every
  frame around every cut):
  - states switch on the cut frame (`t < CUT ? 1 : 0`): a ramp ending on the cut leaves a frame of the next state;
  - a scene that returns to an earlier picture (a loop to the cover) resets what grew: s3-taipei-damper's loop showed
    the tower 29 m off its base, still at typhoon sway;
  - no value is computed from neighbouring times across the cut (a speed by finite difference, a trail of past
    positions): s3-taipei-damper's pistons flashed white-hot for one frame.
- The push keeps the lead inside the safe area and never crops the thing being shown.

## A movie, not a presentation (Matthew, 2026-11-06)

"There are a few frames in the middle where the moon is shown next to the earth, and there are arrows showing the
tide. This is pretty boring because nothing changes in the frame except the arrows showing and disappearing. Feels
more like a presentation rather than a movie." (Moon tides 01, 16-29 s; motion_check flagged exactly those seconds.)

- **Show the mechanism acting, never a diagram with labels.** An explanation beat is an event in the world: the cause
  visibly moves the thing it acts on. Tides: water streams across the ocean toward the bulges while the pull grows,
  the ocean swells as you watch, the moon travels its orbit, Earth keeps turning. Arrows and labels are accents on a
  moving picture, never the event themselves.
- **Life comes from the world, not the camera.** The camera only pushes (1.05→1.10) or pans slowly; the parallax and
  life come from the world moving inside the picture (2026-12-13). A push alone is not enough if nothing in the world
  changes.
- **Several things move at once, at different scales:** the subject, the medium around it (water, air, particles), the
  background (stars, clouds). One mover at a time reads as slides.
- **No more than ~3 s where only overlays change.** If a line needs longer, the world must keep doing something
  that the line is about.
- **Each step changes the state of the world** (the ocean is a different shape after "two bumps" than before), so the
  picture at the end of a line is not the picture at its start with arrows added.
- **Check it, don't trust it:** before the full render, `npm run motion` renders a quarter-scale preview, runs
  `motion_check.py` on it and writes `motion-readout.json`; `npm run render`, `render.sh` and `render_chunks.sh` refuse
  without a fresh one (made from the current source) that passed or was accepted with a reason
  (`node scripts/motion.mts accept "why"`, only for a still that is on purpose). Every flagged second gets redesigned
  with the rules above, not patched with camera drift. Recalibrated 2026-12-14 for the push/pan camera: the readout
  first removes the push or pan from each frame pair, so only the world counts (camera-only clips of template stills
  read 16-39 movers/s raw when panning and 0 compensated; a push or pan raised the 2 s change to 0.06-0.83, enough to
  hide a hold). Bars: a hold is >= 2 s with <= 1 mover and the picture barely changing; sparse is >= 3 s with <= 2
  movers (the ~3 s rule above). Accepted bars, compensated: s3-jet-engine median 54 movers/s, s3-taipei-damper 19;
  neither has a sparse second. The numbers and how they were measured: `motion_check.py`'s header.

## One visual language per film

- Before building, declare the states things can be in (idle, being read, found, travelling,
  placed, pressed...) and exactly one look for each, as a short table (example:
  `lab/round-03/LANGUAGE.md`).
- Every item of one kind passes through the same states in the same order with the same look. A
  look never changes meaning during the film; the accent means "follow this / found / chosen".
- Show a new look clearly once before relying on it. A second idea that needs its own look ("not
  found") is cut from a short reel unless it is the point.
- Check: list every state change in the film and confirm each item of a kind goes through the
  same ones. One word highlighted without the accent read as "very obvious because it was
  inconsistent".

## Emphasis without boxes

- Emphasise by lifting, glow, weight or colour; never draw a box around a word.
- A scan must look like reading: it leaves highlighted words behind as it passes.
- Caption key words take the film's "found" look, so captions and picture speak one language.

## Material: real glass, fluid motion

- Interface layers are physical glass: thickness, a bright edge where light catches, frosted blur
  of what is behind, soft contact shadows. Panes that carry UI get a dark tint so text stays legible.
- 3D components have depth, light and shadow; not flat cards in space.
- Motion is fluid: no mechanical stops. Anything that leaves its place returns smoothly and lands.

## Panes never intersect

Glass cutting into what's behind it reads as broken. Keep each pane's gap to its neighbours larger
than its thickness plus half its width × sin(tilt) (`src/kit/panes.ts`: declare the panes and call `checkPanes`,
which throws so the still fails); folded panes rest a few px apart, never on one plane; moving pieces pass in front
of panes, never through them.

## The background is the film's world

Never an empty black slide (it reads as a presentation, and glass on black shows nothing).
- Same story, bigger scale: the foreground is the detail, the background the context (travel: the
  globe and the journey; finance: money flowing; fitness: terrain; messaging: a network). Finding
  this world is part of intake.
- It never competes: darker, blurred, lower contrast; the accent appears there only as a dim echo
  of what the lead does.
- About a fifth of the foreground's speed; drifts with the camera for depth.
- Continuous within a scene (it changes only at a wipe), and changes on the words.

## Sound follows the visual language

- Each state in the language table gets one sound, used every time it happens (found = a soft pop
  rising in pitch item by item; placed = a soft drop rising the same way); the wipe gets its whoosh, the push and
  pan stay silent.
- Times come from the code's own numbers (beats or exported events), never from the picture. A film's
  only cuts are its wipes (`qa-facts.json` `wipes`), so frame-analysis "sync" warnings anywhere else are false alarms.
- Each wipe's whoosh **starts 4 frames before the cut** (`qa.py` `WHOOSH_LEAD`; the build writes it). Beds of a
  place (cabin hum, wind) start and stop on the cut with fades of a few hundredths of a second, not long fades across
  it.
- Every sound has a visible cause; restraint (one density per film kind: [review](review.md#measured-checks-qapy));
  vary repeats by pitch or file.
- With no music, a quiet ambience bed from the background's world.
- Until a voiceover exists, deliver two versions: effects only, and effects over a ducked music bed.

## The user's ear picks; Claude places

Claude can't hear. Sound, music and voices are chosen by the user from a shortlist of level-matched
options, and placed by Claude from measurements. Sound: [studio sound](../../real-sfx/references/studio-sound.md).
Voices: [AI voiceover](ai-voiceover.md). Every round lists the moments the user should listen to.

## Where to look

- Reference films studied frame by frame: `lab/references.md`.
- Technique verdicts (exploded interface, component macro, under the hood, map becomes a floor,
  push-through, icon performs its verb): the table in `lab/PRINCIPLES.md`.
- A number becomes a rule after it holds in two films; record verdicts in `lab/TASTE.md` verbatim.
