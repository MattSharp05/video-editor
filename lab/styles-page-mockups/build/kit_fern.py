# "Faceless 3D documentary": the Fern-style kit Matthew supplied on 2026-12-15 (Nico, @nicoovance, MIT),
# vendored in lab/kits/fern-style-kit. The card frames were rendered here from the kit's Antwerp demo
# shotlist (silent, its saved timing; headless Chromium + SwiftShader, our own stills driver, not the
# kit's render.mjs). Nothing below is a measurement of ours unless it says so.
K = 'lab/kits/fern-style-kit/fern-style/'

FERN = {
 'Faceless 3D documentary': dict(
  summary='A calm narrator over dark 3D sets built from code: blank-faced mannequins, red-glowing culprits, paper tags pinned in space, typewriter date stamps.',
  suits=['True stories with a place, a date, a plan and one mistake: heists, scams, escapes',
         'History told through people without showing anyone\'s face',
         'Numbers people can feel: a count, a sum, a sentence'],
  avoid=['Stories with no people or no physical place', 'Bright, warm or product subjects',
         'Anything that needs a real face, logo or a recognisable building to read'],
  signature='A white faceless mannequin in a dark set under one hard light; the people who did it are black silhouettes with a red outline and red haze.',
  failure='A counter\'s red subtitle sits on bright grey steel and the caption repeats the counter: "160 / SAFE DEPOSIT BOXES" over "160 SAFE DEPOSIT".',
  failure_img='img/x/fern-antwerp-02.jpg',
  failure_note='Antwerp demo, shot 3 at 3.0 s (our render of the kit\'s shotlist).',
  examples=[],
  made=dict(
   skill='fern-style (kit, MIT): vendored in lab/kits, not wired into animated-video yet',
   pages=[K + 'SKILL.md', K + 'scenes.md', K + 'prompts/stories.md'],
   kit=[K + 'engine/fern.js (9 scenes, the mannequin and suspect rigs, tags, stamps, counters, captions; 437 lines)',
        K + 'engine/render.mjs', K + 'engine/fit_vo.mjs', K + 'projects/antwerp/shotlist.json'],
   tools=['three.js in headless Chrome (SwiftShader works)', 'shotlist.json: one shot per script line, a scene name and its options',
          'fit_vo.mjs: cuts at the voiceover\'s sentence pauses (FFmpeg silencedetect)', 'FFmpeg: grain + vignette, brown-noise room tone'],
   palette=['#04060A', '#E9E7E2', '#E3DCAE', '#FF3B2F', '#FFFFFF'],
   type='Special Elite (typewriter) for stamps, tags and counter labels; Archivo Black captions, 3 words at a time, centred at 65% height',
   light='Near-black sets, one hard spot or two, deep shadows; red is the only accent',
   camera='Every shot moves a little: push in, drift or pan; 3–7 s shots, hard cuts, fades only at the ends',
   fps='1080×1920, 30 fps; the demo runs 58 s in 12 shots',
   sound='Voiceover (ElevenLabs or recorded) over a synthesized low room tone; no music or effects',
   cost='Free locally. Measured here: 12 stills in 9.4 s including browser start (0.2–1.3 s a frame on CPU); a full film not timed yet'),
  refs=[
   dict(img='img/x/fern-antwerp-10.jpg', title='Example: the 2003 Antwerp diamond heist',
        note='The kit\'s demo: 12 shots, 58 s, vault, boxes, pen camera, suspects, diamonds, map, evidence board, cell. Its narration (vo.mp3) is not in the kit.'),
   dict(img='img/x/fern-antwerp-07.jpg', title='Counters over the scene',
        note='"$100,000,000 / ESTIMATED HAUL" counts up over raining diamonds; the amount is hard-coded in the scene, not the shotlist.'),
   dict(img=None, title='The look it imitates: the Fern YouTube channel',
        note='The kit is a free imitation of Fern\'s 3D documentaries. Use it as a genre, not a copy: our own palette, title treatment and stories.')],
  brief=('Open with the date and the place in fragments ("February 2003. Antwerp."). Short sentences, one idea per line, '
         'a concrete number every second or third line. The turn starts with "But": the mistake or the clue. End on one '
         'flat, cold line: no moral, no question, no call to action. 110–160 words for 45–60 s; every name, date, number '
         'and quote in facts.md with two sources; real people only as the record describes them.'),
  brief_title="Script pattern (from the kit's SKILL.md)",
  shotplan_title="Scene for each line (from the kit's SKILL.md)",
  shotplan=[['The line is about', 'Scene', 'Extras'],
            ['A date and a place', 'city: a wet night street, a man in a hat walking away', 'Typewriter stamp, second line red'],
            ['A building, a corridor, someone walking in', 'vault: concrete corridor to a round steel door', 'Walker, guards, paper tags'],
            ['A count of things', 'boxes: a wall of 160 steel boxes', 'Doors swing open, counter'],
            ['A secret tool or recording', 'pen: macro on a blinking pen camera, pulling back', 'REC viewfinder'],
            ['The people who did it', 'suspects: red-glowing silhouettes appear one by one', 'A name tag per person'],
            ['Money, the haul', 'diamonds: gems raining onto velvet, or one turning in the dark', 'Counter'],
            ['Where something went', 'map: a red route drawn across a dark street map', 'A tag at the drop point'],
            ['The evidence', 'board: pinned photo cards and red string', 'Tags'],
            ['The sentence, the ending', 'cell: the man seated behind bars', 'Stamp']],
  rules=['Faces are smooth and blank: never draw eyes or mouths',
         'Culprits are black silhouettes with a red glow; everyone else is a white mannequin in real clothes',
         'Red is the only accent: map lines, pins, string, the second line of a stamp',
         'On-screen text is a typewriter stamp, a paper tag, a counter or the caption, nothing else',
         'Check stills: captions clear of faces and tags, tags on screen, every shot reads in one second',
         'A set the library lacks (ship, plane, courtroom) is new scene code: simple shapes, dark, one or two strong lights'],
  versions=[],
  issues=[dict(text='Counter label in red on bright steel is hard to read, and the caption repeats the counter (see typical failure).', who='Claude', date='2026-12-15', img='img/x/fern-antwerp-02.jpg'),
          dict(text='Scenes hold the demo\'s own data: the map names Antwerp and Brussels, the diamond counter is fixed at $100M. A new story edits fern.js, not just the shotlist.', who='Claude', date='2026-12-15', img=None)],
  lessons=['Candidate. New to us: the faceless mannequin rig (walk, stand, sit) and the red inverted-hull silhouette, a cheap way to show people without the uncanny faces that sank our realistic 3D.',
           'New to us: paper tags pinned to 3D points (projected each frame) and cuts placed at the voiceover\'s sentence pauses.',
           'Weak where our skills are strong: primitive geometry (capsule people, box buildings), no sound design, hard-coded scenes. Port the parts, not the pipeline.'],
 )
}
