# Animated-video profile

- Default format: 1080×1920, 30 fps, 9:16 vertical for social.
- Voiceover: Matthew records it for Trip (and his own product) videos. Build on stand-in word timings
  from the script until it arrives, then align the real take and re-time. Other videos may use the free
  AI voice from his Voice Picker picks (see `~/.video-script/profile.md`); ask per video.
- Route: made in code (Remotion). No paid AI video generation unless he asks; the exception is avatar cut-ins below.
- Avatar cut-ins (Matthew, 2026-11-12: "a technique or skill that we use with all our videos"): when the account has
  an avatar profile, the animation carries the film and the avatar cuts in for short bursts (hook, turns, reaction,
  call to action), 20–30 % of the runtime (`face_slots.py`; no A/B tests: video-script `references/insights.md#testing`). Skill:
  `.claude/skills/avatar-cutins/`. Goals he named: save time, tokens and cost. Always disclosed as AI (he: "i dont
  want to deceive anyone or break any rules"). Quote paid face clips before generating; stay within the avatar's cap.
- Hero assets (Matthew, 2026-11-12): a focal object with a real shape (the Sphere, a PS5, a sneaker) may be an
  AI-generated 3D model via fal (he picks Meshy, Tripo or Hunyuan by price). Always build the three.js version first,
  propose with stills and a quote, generate only on his pick, compare, and log his reason
  (`.claude/skills/hero-assets/`, `lab/hero-assets/decisions.md`).
- Reusing a hit on another account (2026-11-12): remake, don't repost; keep the story structure, kits and sound,
  change the wording, hook, voice and look (`lab/ugc-research.md`). A same-video share between accounts goes through a
  Collab post.
- Product films draw the real app's UI from its design rules and his screenshots; the product must
  be recognisably itself.
- Show a key-frame board before full animation; short pieces still get concept approval first.
- 3D explainer series (Matthew, 2026-11-19, after turbulence-seat-01: "they must all be 3d animation like this. They
  must all use this voice and song"): realistic three.js like `projects/turbulence-seat-01`, voice m5
  (`library/voices/m5/`, cloned from `ref_m5.wav`, never redesigned), music Floating Cities (`library/music/`), scenes
  joined by the brand wipe like every film (since 2026-12-13). Series sessions run fully unsupervised: the
  board and concept approvals go to fresh judge agents instead of him, and he gets the finished videos.
- Delivery (Matthew, 2026-11-16, "a rule for every reel"): every Reel file is under 50 MB.
- Unsupervised by default (Matthew, 2026-11-16: "the idea is for this process to happen without my supervision"):
  checks he would otherwise do (mute test, stills review, framing) are run by fresh judges, not left to his review.
  Reviewing key frames one or two at a time was for code-history-01 only.
- Sourcing (Matthew, 2026-11-16): free sources only, no paid models or paid generation for now. The accounts are
  non-commercial tests, so CC BY-NC assets are allowed, each logged so it can be swapped if an account turns
  commercial. Prefer controllable (rigged/animated) models when the object must move; static is fine for
  close-ups, stills, props and whole-object moves.
- Sound: effects CC0 or synthesized for anything that will be published (see repo CLAUDE.md); music may be
  credited CC BY (Floating Cities, Kevin MacLeod). His sound taste: `~/.video-edit/profile.md`.

- 3D look (Matthew, 2026-11-06, "going forward our graphics will all have these upgrades"): every three.js film gets
  the look pass (`.claude/skills/animated-video/references/look-pass.md`); real places start from the terrain kit
  (public elevation data + public-domain imagery). Measure render cost per upgrade and report it with the stills.

## New films: spec, families, brand wipe (Matthew, Explainer Playbook upgrade, 2026-12-13)
- A new film is data: `film/src/spec.json` of scene families (hook, mechanism, number, comparison, steps, object,
  signoff; `place` specified, not built), built and validated by the template (`npm run build`); times come from the
  voice. Existing films are not migrated.
- One brand wipe between every scene (accent bar, 15 frames, whoosh 4 frames early); the camera only pushes
  1.05→1.10 or pans. This holds for every film and every style, 3D included, and replaces the old one-shot,
  hard-cut and free-camera rules.
- The account's brand kit (Broadcast `video.brand`) wins over the style pack on colours, typefaces, signature and
  never-list; the pack keeps the technique.
- Before a version goes out: review stills, visual checks pass, and a fresh agent's visual score ≥ 12/14 with no 0.

## Motion (Matthew, lab rounds 1–3, 2026-11-04/05; rules in `.claude/skills/animated-video/references/motion-principles.md`, his words in `lab/TASTE.md`)
- A single point of focus guides the eye inside each scene; scenes join only by the brand wipe (the 2026-11 "one
  shot, no cuts" rule was replaced on 2026-12-13).
- Glass: interface layers look like real glass, and 3D components look a bit more real (depth, light, shadow).
- Fluid motion; anything that leaves its place returns smoothly ("make sure the transition is smooth").
- The push keeps components fully on screen: "Don't cut any parts off when zooming in".
- Emphasise words without boxes; a scan must look like actually reading.
- Consistency: one look per state for the whole film (an inconsistent highlight was "very obvious").
- No empty black background ("feels more like a presentation rather than a reel"): subtle background
  storytelling from the film's world, kept in the background.
- Glass must never cut into the component behind it.
- Blender is a tool for its strengths, not a replacement for the Remotion pipeline.
- Animations are a design philosophy reused as concept, never copy-paste shots.
- Water (Matthew, Water Picker 2026-11-06): rated rivers, rapids, ocean, beach and waterfall 5/5 as built by the water
  kit (`references/water.md`); underwater clear 4, muddy 3, flood front 2 (revised, awaiting re-rating).
- Movie, not presentation (Matthew, 2026-11-06): explanation beats must show the mechanism acting, the world
  moving (the camera only pushes or pans); no static diagram where only arrows/labels appear (`references/motion-principles.md`). Run motion_check on a
  preview before every full render.
