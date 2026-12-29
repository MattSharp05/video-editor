# Audition Practice: marketing content

**Stage now:** the kit (`kit/kit.md`, phone page `kit/phone.html`) is waiting for Matthew's approval, with five decisions at its end.
**After approval:** scripts for his approval, then one format at a time.

## A round of content (Matthew, 2026-12-29)
1. Carousel of photos
2. 2D graphics, music and captions, no voiceover
3. 2D graphics, voiceover, no music (captions suggested; he hasn't decided)
4. 3D in Blender, music and captions, no voiceover
5. 3D in Blender, voiceover and captions, no music

This replaces the earlier "no voiceovers" plan. He asked for Blender by name: don't swap in three.js without asking.

## Rules
- The app isn't built: say "we're building". No fake app screens, reviews, user counts or results.
- Practice scenes are original. No rivals' names in public content. No famous film scripts.
- Nothing is posted, uploaded or queued. The Instagram account doesn't exist yet and is Matthew's to create.
- Paid generation: quote first, wait for his yes. Peekly and ScrapeCreators are not approved.
- Commit and push only to `claude/audition-practice-content`. No pull request unless he asks.

## Sources
- Brand, first content plan, landing page: `MattSharp05/signal`, branch `claude/kind-archimedes-ax2yy6`, `campaigns/audition-practice/`.
- Rival research to 2026-12-23: same branch, `data/scout/001/deep-dives/`.
- Research for this kit: `research/rivals.md`, `research/organic.md`, `research/actors.md`.

## Blender check (2026-12-29)
Blender 5.3.1 installs here as a Python package (`bpy`, 428 MB, free) and renders without a screen.
The test was a very simple scene (a slab, a glass ball, two lights), so real scenes will be slower. Script: `research/blender_speed_test.py`.

| Setting (Cycles, 4 processors) | Seconds a frame | 15 s of film at 24 frames a second |
|---|---|---|
| 1080x1920, 64 samples | 43 to 48 | about 4.5 hours |
| 1080x1920, 16 samples | 20 | about 2 hours |
| 720x1280, 24 samples | 12 | about 1.2 hours |
| 540x960, 32 samples (drafts) | 8 | about 50 minutes |

- The film-length column is worked out from the test, not measured.
- Eevee, Blender's quick engine, needs a graphics card. It ran in software only after installing `libegl1` and took 24.5 s for one
  540x960 frame (first frame, with other work running), so Cycles is the better choice here.
- Drawing at 12 pictures a second (a stop-motion feel) halves the time.

## Guidance read for the kit
CLAUDE.md; video-script `SKILL.md`, `hook-types.md` and `.json`; broadcast-factory 4a and 4b; animated-video `styles/README.md`;
real-sfx `studio-sound.md`; all four profiles except asset-library; `lab/TASTE.md`, `lab/PRINCIPLES.md`, `lab/3d-skills-research.md`.
Not read yet, for the script and build steps: picture-first, pacing, ear-rules, three.md, motion-graphics and realistic-3d packs.
