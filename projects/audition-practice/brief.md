# Audition Practice: marketing content

**Stage now:** the whole first round (carousel and videos 2 to 5) is finished. Video 4's final (27.7 s, -14.3 LUFS, -2.1 dBTP, 27.8 MB, motion check passed) was sent to Matthew on 2026-12-29; rebuild it with `film/frames.sh` then `film/render.sh`. Video 5's final (33.2 s, 997 frames, -14.0 LUFS, -3.0 dBTP, 39.8 MB, motion check passed) was sent on 2026-12-30; rebuild it the same way in its own `film/`.
**Next:** videos 4 and 5 are not scheduled; Matthew decides who uploads them (video 4's slot: 2026-12-30, 12:00 New York).
**Three posts a day until Friday 1 January** (Matthew, in the parent session, 2026-12-29). Video 4 is wanted for Wednesday 30 December, 12:00 New York. Broadcast makes kit ideas 24, 39, 7, 37, 34 and 18: don't make those here.

## A round of content (Matthew, 2026-12-29)
1. Carousel of still graphics (ads explaining what the product is)
2. 2D graphics, music and captions, no voiceover
3. 2D graphics, voiceover, no music and captions
4. 3D in Blender, music and captions, no voiceover
5. 3D in Blender, voiceover and captions, no music

This replaces the earlier "no voiceovers" plan. He asked for Blender by name: don't swap in three.js without asking.

## What we sell (Matthew, 2026-12-29, on kit version 1)
> This looks good so far but let's emphasize the main thing we are selling. We are selling more than just the app. We are selling being more
> prepared for auditions. We are selling getting an edge over other actors. We are selling getting roles being famous. Working towards a future.
> We are selling that other apps have issues like the timing is off. They need something better

Kit version 2 answers this: "Be the most prepared actor in the room". Sell the dream without promising roles; bad timing is a problem some apps
have; ours is "being built", never "better", until tested. The brand kit in signal still has the old promise ("without a reader").

## Every ad ends on a call to action (Matthew, 2026-12-29)
> We also need these videos and carousels to have call to actions. [...] at the end of each video, we need to say like, interested in this app, or show the
> app, click the link in my bio today, something like that, like a strong call to action at the end of each ad.

Used on every piece: heading "WANT THIS APP?", button "Tap the link in my bio today", small "Coming soon". Voice videos say "Want this app? Tap the link
in my bio today." The app isn't shown because it isn't built. The videos share `Cta.tsx`. The bio link's page is
https://sharpstudios.app/audition-practice (made by the parent session; reported live 2026-12-29).

## His answers (2026-12-29, on kit version 2)
> 1. no we need to use a model's voice. look at my video editor repo for that.
> 2. yes add captions.
> 3. no the carousels are not supposed to be taken photos or stock images. they are supposed to be still graphics /ads explaining what the product is

So: an AI voice from `lab/voice-picker/library/voices.json` for formats 3 and 5 (suggested `design-f2`, his choice open), captions on format 3,
and every carousel is designed graphics.

## Rules
- The app isn't built: say "we're building". No fake app screens, reviews, user counts or results.
- Practice scenes are original. No rivals' names in public content. No famous film scripts.
- This session posts, uploads and queues nothing. The parent session does the scheduling, at Matthew's request. It reported on
  2026-12-29: @audition.practice exists and is connected; on Broadcast at 12:00 New York time are the carousel (30 Dec),
  video 2 (31 Dec) and video 3 (1 Jan). Videos 4 and 5 are not scheduled yet. Don't queue 1 to 3 again.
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
For the scripts: picture-first, ear-rules, pacing, script-review, motion-principles. The scripts had two rounds of fresh review. They are ads, so the
explainer files (research.json, plan.json, hooks.json, hook judge) were not made; Matthew chose the hooks.
For video 2: remotion-pipeline, families, direct, review (order, checks, motion), studio-sound, motion-graphics pack. Built by hand in the template's
Remotion versions, not as a spec: spec films time from a voice, and this one has none. No picture brainstorm: the pictures were in the approved script.
For video 3: ai-voiceover; reused video 2's setup. Every spoken word passed a speech check. One fresh sound-off review: no blocking, two majors
(the tag "Timed video, not the app" can sound like the app exists; no "follow" line at the end). Both are approved wording, so left for Matthew.
For video 4: look-pass, assembly, sourcing, motion-principles, the first 80 lines of the realistic-3d pack. Known departure: the approved script is one shot
where the room itself opens, so there are no brand wipes and the camera moves forward 12 cm over the film.
For video 5: look-pass and assembly again. Free Poly Haven models: desk_lamp_arm_01, dining_chair_02, potted_plant_02; surface: painted_brick (plus video 4's).
