---
name: animated-video
description: >-
  Make animated videos in code with Remotion (React, SVG, three.js): explainers, character
  stories, motion graphics, kinetic typography, paper collage and animated infographics, in 2D or 3D, from a
  script or voiceover, in any aspect ratio. Use when asked to animate a script, make an
  animated video or Reel, or motion graphics. Not for editing camera footage (video-edit); AI-avatar
  talking-head cut-ins inside a film use avatar-cutins.
---

# Animated video

Turn a brief into a finished animated video in which every image is made in code: drawn
procedurally, or built from approved sourced assets rendered deterministically. Footage from
image or video generators is a separate route (step 2). Read `~/.animated-video/profile.md` first
if it exists: the user's stated preferences come before the defaults here.

## Read before each step

Before starting a step, read its pages in full, and only those: the script step never needs 3D
pages, and a 2D film never needs `three.md`. Every rule in them comes from a failure that cost a
render; working from memory repeated them (code-history-01 rediscovered six documented fixes).
When a step goes to another agent, its brief names the pages to read.

| Step | Read first | Only if |
| --- | --- | --- |
| 1. Pictures and concept | [direct](references/direct.md), [motion principles](references/motion-principles.md) | |
| | [picture first](../video-script/references/picture-first.md) | the script is (or should be) picture-first |
| 2. Format and style | [styles](styles/README.md) and the chosen style's pack | |
| | [look pass](references/look-pass.md) | 3D |
| 3. Audio spine | [AI voiceover](references/ai-voiceover.md), [pacing](../video-script/references/pacing.md), [pipeline: timing spine, captions](references/remotion-pipeline.md), [studio sound](../real-sfx/references/studio-sound.md) | |
| | [avatar cut-ins](../avatar-cutins/SKILL.md) | the account has an avatar |
| 4–5. Skeleton and build | [pipeline](references/remotion-pipeline.md) (a video is data), [families](references/families.md), [parts](templates/parts/README.md) | |
| | [sourcing](references/sourcing.md) | before modelling any object: search the free sources first |
| | [hero assets](../hero-assets/SKILL.md) | the user asks for a paid generated model |
| | [three.js](references/three.md) | 3D |
| | [characters](references/characters.md) | characters, hands or limbs |
| | [water](references/water.md), [compositing](references/compositing.md) | water; a presenter on camera |
| 6. Before any full render | [review](references/review.md) | |
| Fixes, revisions, music or voice swaps | [handoffs](references/handoffs.md), [review: partial re-render](references/review.md#fix-by-partial-re-render) | |

**Template first.** Before writing a script, tool or component, check the template's list
([pipeline](references/remotion-pipeline.md#template-templatesremotion-film-style-neutral-infrastructure))
and [parts](templates/parts/README.md). Use what exists; if it falls short, improve it in the
template rather than writing a project-only copy.

**Log it.** In the project's `brief.md`, keep a `Guidance read` line per step (date, pages) so a
reflection can see what was skipped.

## What makes the film

**Be as inventive as the idea allows.** For every concept the film shows, look for the most
surprising picture that still makes it click. Wacky, impossible, funny or beautiful ideas are
welcome, and each is judged by one test: does the viewer understand the mechanism faster, or
remember it longer, than with the literal picture? The literal picture is the fallback that wins
only when nothing beats it. Accuracy checks an idea; a metaphor the narration grounds stays.

**The picture explains; the voice confirms.** With the sound off, a viewer learns each step from
what happens on screen: the mechanism is performed as cause and effect (cut, sent, hit, copied),
each line's idea visible by its word, with labels supporting the event rather than replacing it
([motion](references/review.md#motion)).

**Colour points the eye.** Decide what each colour means early: the thing the viewer follows
carries the accent and is the brightest, most saturated thing in frame, and a colour keeps its
meaning for the whole film. Give each other role its own colour and let everything that carries
no meaning stay quiet. To match a reference look, sample its colours from its frames and give
animators the numbers: lights, fog and grading drift a named colour toward grey.

**Design fresh for each brief.** Style packs, parts and past films are head starts. A past film
the user liked sets the bar for finish and pace, never the ideas, devices or look.

**Motion follows the [motion principles](references/motion-principles.md):** one lead at a time and
scenes joined only by the brand wipe, the camera on a slow push or pan, one visual language declared before building,
emphasis without boxes, and a background from the film's own world.

**Feedback narrows a picture, never the imagination.** When the user rejects an idea, write down
what was wrong with that idea (it confused, felt forced, looked cheap) and find a better one of
any kind. It becomes a rule about a whole category only when the user states it as one, and the
briefs you write for other agents carry only the rules the user stated.

**Ask with a recommendation,** so "yes" is a complete reply. Say once at the start that the skill
works best with the strongest available model at high effort.

## Scale the production to the piece

- **Tokens:** a watcher agent reads render chunks and fresh agents take one-off big reviews; stills fix rounds stay
  in the main session ([token budget](references/production-analytics.md#token-budget-octopus-01-2026-11-07)).
- **Short or simple:** one agent can carry it, checking stills. The brainstorm still goes to a
  fresh agent and the mute test still runs.
- **Longer, or many acts:** keep the pictures, concept and look with one agent until the user
  approves them, then parallelise the build as suits it. The board fixes each beat's idea;
  whoever animates owns how it moves and proposes a better picture when they see one. Keep one
  cue sheet for the whole film so the sound stays intentional. On long runs, send status with a
  still and the overall time left; have agents stamp status lines with the machine clock, since
  self-reported times can drift by hours.
- **A revision of a finished film:** ask which sections to rebuild, recommending the weakest;
  keep the rest and [splice](references/handoffs.md#splicing-new-parts-into-a-finished-film)
  the new parts in.
- **An insert for someone else's timeline** (an animated shot inside a camera edit, which
  video-edit owns): [inserts](references/handoffs.md#inserts-for-another-timeline). When
  it's unclear who owns the timeline, ask once.
- **A presenter on camera in the film:** [compositing](references/compositing.md) before those
  shots are planned.

## 1. Find the pictures and the concept

Pick the spine in [directing](references/direct.md): a story (someone who wants something) or an
explainer (how something works, why, what a number means). The pictures come from a fresh
brainstorm agent that sees no production rules, judged by a separate picker
([find the pictures](references/direct.md#find-the-pictures)); then concepts that genuinely
differ, your recommendation, and the chosen one as a timed beat sheet with each beat's picture. A
finished script settles the words, not the pictures. With the video-script skill installed,
check the narration against its checklist.

Get the user's approval of the concept and its pictures before building, short pieces included.

When the script came from video-script's [picture first](../video-script/references/picture-first.md)
(a plan, an asset scout, a look sheet and shot notes), start from it: its pictures are the concept,
the brainstorm runs only for beats it left open, and its look sheet is the written look for step 2.

## 2. Lock the format and the style

- When the video's account has a brand kit (Broadcast `video.brand`), save it as `film/src/brand.json`: its
  colours, typefaces, signature and never-list win over the style pack's; the pack keeps the technique.
- When the request names the format and style, confirm it in one line. Otherwise show styles that
  genuinely differ as style frames of the same beat ([styles](styles/README.md)) and get a pick;
  read the chosen style's pack when it has one.
- Ask about the route and its cost: made in code is free per shot and consistent; AI video costs
  per clip and drifts.
- Look up photos of the real objects, places and interfaces the film shows. If a real person
  appears, ask where their footage lives and pull frames from it.

## 3. Build the audio spine

Every beat times off the narration (without one, off the music bed, chosen first). Prefer the
user's recording; before it exists, build on
[stand-in word timings](references/remotion-pipeline.md#before-the-vo-exists), labelled.
`templates/remotion-film/align.py` gives word timestamps and a loudness envelope; derive every
cue from words with `cue("phrase")`, so a new VO re-times the film. Captions are hand-written
sense units checked against the transcript. Music and effects ship with the first cut: the
user's files, the asset library or samples on disk before synthesis
(`templates/parts/audio/designed.py`), and anything synthetic is labelled.

Without the user's recording, generate the narration with [AI voiceover](references/ai-voiceover.md)
(one approved reference, every line cloned from it). `beats.py` turns the words into `beats.json`,
the [timing spine](references/remotion-pipeline.md#timing-spine-beatsjson) that picture, captions
and sound all read. The user's ear picks sounds and music; Claude places them
([studio sound](../real-sfx/references/studio-sound.md)).

When the video's account has an avatar profile, the film gets [avatar cut-ins](../avatar-cutins/SKILL.md):
FACE lines in the script, the narration in the avatar's voice, face slots from `beats.json`, a free
placeholder draft on the board, then quoted face clips composited with `AvatarSlot`.

## 4. Skeleton and board

Copy `templates/remotion-film/` and write the film as data (since 2026-12-13): `src/spec.json` lists the scenes,
each a [scene family](references/families.md) with its text, numbers (with claim ids) and the words they land on;
the style pack and the account's brand kit (`src/brand.json`) give the tokens. `npm run build` makes the tokens,
times every scene and cue from `words.json` (length comes from the voice), validates the spec with readable errors,
and writes `qa-facts.json` and `sound/cues.json` ([pipeline: a video is data](references/remotion-pipeline.md#a-video-is-data-specjson)).
Never write times or one-off layouts: a beat no family fits becomes a picture (`src/pictures/`) or a proposed new
family. Scenes join with the one brand wipe; the camera only pushes or pans ([motion principles](references/motion-principles.md)).
Render the review stills (`npm run stills`). Existing hand-built films keep their acts and are not migrated. Unverified facts stay out of the film.
A fresh agent [fact-checks](references/review.md#fact-check) every claim as worded, spoken and on
screen, before the board.

Show the user a **key-frame board** before the full animation: a still per beat in the chosen
style, built in the real scene files so it grows into the finished shots. Approved stills don't
show whether anything happens between them; when meaning lives in motion, an **animatic** (rough
shapes performing the beats over the VO) shows it cheaply.

## 5. Build the assets and shots

Search the asset library first when it's installed. Recurring pieces hold at every scale the
story needs: drawn characters per [characters](references/characters.md);
Before modelling an object, search the free sources ([sourcing](references/sourcing.md)): a found model, static or
controllable, often beats building one. [parts](templates/parts/README.md) has a globe, an iMessage iPhone, designed sounds, a realism kit,
a terrain kit for real places from elevation data and satellite imagery, and a motion kit for dense three.js
motion. Restyle what you take. Every 3D film gets the [look pass](references/look-pass.md), measured per upgrade.
Anything built from parts follows [assembly](references/assembly.md): a written joint list, parts sunk into
each other and anchored on real surfaces (never a bounding box), the joint check, and a colour-per-part turntable
sheet with joint close-ups read before the board. Water: choose it with [water](references/water.md), build it from the water kit.
A focal object with a real, recognisable shape or fine detail, on screen ~2-3 s or more or in close-up (a landmark, a
product, a sneaker): search the free sources first ([sourcing](references/sourcing.md)) and fit what you find with
`../hero-assets/templates/HeroModel.tsx`; build it in three.js when nothing fits. A paid generated model
([hero assets](../hero-assets/SKILL.md)) only when the user asks for one: the user's rule is free sources only for now.

When several agents animate, give them one written look and bar, taken from the style pack and
the anchor frames (the reference film's frame for each beat, or the board). In every style, a
real object, interface, company or place is recognisably itself, and a stand-in gets the same
care. Derive each act's [sound events](references/remotion-pipeline.md#sound-events) from the
constants that draw it, so moving a beat moves its sound.

## 6. Review and deliver

Agents see frames, not playback: check motion as strips of consecutive frames
([temporal checks](references/review.md#temporal-checks)) and audio by measurement, and say what
was only measured. When you can't trust your own eye, have independent fresh agents judge
([review](references/review.md)); stop iterating when a round gains little or the top issue
needs the user.
Spec films: [review stills](references/review.md#review-stills-spec-films) with masks, then the
[visual checks](references/review.md#visual-checks) (`npm run visual`; contrast, flashing, safe area, text length,
token lint) must pass, and a fresh agent writes the [scored visual review](references/review.md#scored-visual-review)
(`visual-score.json`, pass ≥ 12/14 with no 0).
Check [stills](references/review.md#stills-before-renders) at every beat before each full render,
and fix after it by [partial re-render](references/review.md#fix-by-partial-re-render).

A fresh judge runs the [mute test](references/review.md#mute-test) (the sound-off test) twice: on a still per
second with captions off before the first full render, and on the first full cut (caption band blacked out,
`mute_sheets.py`) before it goes to the user; fix what it can't follow or calls broken. A rejected whole cut
restarts from the pictures ([restart](references/review.md#restart-after-a-rejected-cut)).

Render the final (`render.sh` normalises loudness; long films in chunks) and check the first
frame, the last second and the loudness. Report the path, open issues, skipped checks, sourced
images, and anything synthetic or invented. Commit each version in the project's git repo. With
the asset library installed, close its catalog.

On request, reflect with [the reflection protocol](references/reflection.md).
On request, measure time and tokens per step: [production analytics](references/production-analytics.md).
