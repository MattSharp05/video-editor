# "3D science shorts": the kit Matthew supplied on 2026-12-15, vendored in lab/kits/3d-science-shorts-kit (MIT).
# The card frames were rendered here from the kit's two example stories at their silent draft timing
# (one frame per shot, 55% in, headless Chromium + SwiftShader). Nothing below is a measurement of ours
# unless it says so.
K = 'lab/kits/3d-science-shorts-kit/3d-science-shorts/'

SCI = {
 '3D science shorts': dict(
  summary='Toy-like 3D models built in code: a cutaway opens in place, the same view returns at the end to show what changed.',
  suits=['Science and history stories with one visible cause (a crack, a crust, a full pipe)',
         'Before/after and "test it two ways" comparisons',
         'Machines, animals and crews doing a physical job'],
  avoid=['Abstract ideas with nothing to show', 'Real people, brands or logos', 'Talking-head or UI stories'],
  signature='A clean section through the subject, opened in place while the outside edge stays visible.',
  failure='A near object covers the subject: in the turtle draft a white coat fills half the frame on "off the ground".',
  failure_img='img/x/sci-turtle-05.jpg',
  failure_note='Draft timing, frame 55% into shot 5 of the turtle story.',
  examples=[
   dict(title='How a giraffe drinks', date='2026-12-16', length='31 s', format='9:16, 1080×1920, 30 fps',
        img='img/x/sci-giraffe-ex.jpg', stats=None, cost='Free (local render and voice)',
        note='Our first film in the style (projects/sci-giraffe-drinks). The giraffe, waterhole, heart and vein-valve blocks '
             'were written in code this session, in the kit\'s manner, on its unchanged lighting. 15 shots, 92 words, Kokoro am_michael. '
             'Not published.'),
   dict(title='The turtle that needed wheels (kit example)', date='2026-12-15', length='30 s', format='9:16, 1080×1920, 30 fps',
        img='img/x/sci-turtle-04.jpg', stats=None, cost='Free (local render and voice)',
        note='The kit\'s own turtle story, rendered here end to end with its scripts (907 frames, CPU). The models are the kit author\'s, not ours.'),
  ],
  made=dict(
   skill='3d-science-shorts (kit, MIT): vendored in lab/kits, not wired into animated-video yet',
   pages=[K + 'SKILL.md', K + 'reference/procedural.md', K + 'reference/look.md', K + 'reference/story_format.md',
          K + 'reference/moves.md', K + 'reference/alive.md', K + 'reference/compare.md'],
   kit=[K + 'renderer/blocks/ (30 scene and object types, 110 named views)', K + 'renderer/engine.js',
        K + 'scripts/render.py', K + 'scripts/voice.py', K + 'scripts/edit.py'],
   tools=['three.js r160 in a headless browser (SwiftShader fallback)', 'story.json: shots, views, layers, camera moves',
          'Kokoro local voice + tiny.en word timing', 'FFmpeg encode, -14 LUFS'],
   palette=[],
   type='Bold white sentence-case captions with outline and shadow, 1–3 words, centred near 78% height',
   light='Warm key, cool fill, narrow rim; a moving highlight on the part being named',
   camera='New view every 1.3–2 s; wide → working distance → one tight detail → wide result; whip, match and push transitions',
   fps='1080×1920, 30 fps',
   sound='Narration only by default (Kokoro am_michael); optional whoosh you supply',
   cost='Free locally. Measured here: about 4 s per still on CPU (23 stills in 96 s); a full film not timed yet'),
  refs=[
   dict(img='img/x/sci-harbour-05.jpg', title='Example: the harbour and the lava',
        note='23 shots, 45 s. Seawater cools an advancing lava flow (Heimaey, 1973). Sources: USGS OFR 97-724 and Wikipedia.',
),
   dict(img='img/x/sci-turtle-04.jpg', title='Example: the turtle that needed wheels',
        note='10 shots, 30 s, its own turtle rig with a shell cutaway, clasps and surgical wire.'),
   dict(img=None, title='Second route: living stills',
        note='Same scripts and plans, but pictures from an image app with local steam, water and lava motion (OpenCV). No frames yet: the kit ships no pictures.',
)],
  brief=('Start mid-action on the most extreme moment and name the danger in the first caption. '
         'Someone tries it; "But" shows a setback the camera can see; "You see" explains the cause with a section '
         'and an everyday comparison; "So" shows the fix; "That\'s why" ends on a verified fact. Finish by returning '
         'to an earlier view to show what changed, with the person who did the work and the result still visible. '
         'About 85–90 words for 30 s; two reliable sources per claim in sources.md.'),
  brief_title="Brief pattern (from the kit's SKILL.md)",
  shotplan_title='Shot pattern (from the kit\'s look.md)',
  shotplan=[['View', 'What changes', 'Phone check'],
            ['Opening', 'Follow a moving subject from its own height', 'A hand belongs to an arm; the path gives scale'],
            ['Inside', 'Open a clean section in place for 2–4 s', 'Rim, inner layer and cavity read apart'],
            ['Work', 'Establish the bench, go over a shoulder, close in on contact', 'Fingertips meet the part without passing through'],
            ['Test', 'Drop to ground level and carry the motion through the change', 'A wheel meets its shadow; a foot stays planted'],
            ['Return', 'Match the earlier view, show the result, pull away while moving', 'The result reads above the captions']],
  rules=['A visible change about every half second; a new view every 1.3–2 s',
         'Extreme close views at most about a quarter of the film',
         'Keep faces and the key action clear of the caption band near 69–78% height',
         'Same actor, wardrobe, scale and contact point through a cut; one ground and water owner',
         'Check three small details per shot at 216×384 and full size',
         'Original designs only: no logos, gore or downloaded art; label schematic views and compressed time'],
  versions=[
   dict(label='Kit example: turtle', date='2026-12-15', img='img/x/sci-turtle-04.jpg',
        change='Ran the kit unchanged on its turtle story to see the ceiling: the best-looking 3D we have rendered.'),
   dict(label='v1: giraffe (ours)', date='2026-12-16', img='img/x/sci-giraffe-ex.jpg',
        change='First film with our own blocks: giraffe rig (splayed legs, bending neck, coat fixed to the skin), waterhole with ripples, '
               'X-ray neck with blood pulses, heart and vein-valve sections. Same lighting as the turtle; less detail and no people.'),
  ],
  issues=[dict(text='Foreground coat covers the turtle in shot 5 of the draft (see typical failure).', who='Claude', date='2026-12-15', img='img/x/sci-turtle-05.jpg'),
          dict(text="The kit's encoder rejects narration it can't bring to -14 LUFS under its peak limit (turtle: -15.8 LUFS); both films were encoded with a compressor before loudnorm instead.", who='Claude', date='2026-12-15', img=None),
          dict(text='Giraffe heart section looks plasticky: flat cut face, dull red. Needs a rounder shape and muscle texture.', who='Claude', date='2026-12-16', img='img/x/sci-giraffe-heart.jpg'),
          dict(text='Giraffe opening holds almost still for 3 s, and the closed-valve shot near 25 s is static (the kit\'s check flagged it).', who='Claude', date='2026-12-16', img=None)],
  lessons=['New subjects can be written in the same code style in one session (giraffe: about 400 lines, three render-and-fix rounds); detail and acting are what separate it from the kit\'s turtle.',
           'Candidate: render our test brief with the blocks route, then decide whether to port its blocks or its rules into animated-video.',
           'Its look is stylised, not photoreal, and it renders readable frames on CPU: the opposite of what failed in our realistic 3D.'],
 )
}
