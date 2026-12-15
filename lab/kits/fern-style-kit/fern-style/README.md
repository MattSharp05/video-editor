# Fern Style Kit, free from Nico (@nicoovance)

Claude makes Fern-style 3D true-story Shorts on your own computer: faceless mannequins, dark sets, red-glowing suspects, evidence boards, maps, typewriter stamps, counters and captions. The 3D is built from code with three.js and rendered with Chrome and ffmpeg, so there are no AI video credits. The demo in `projects/antwerp` is the 2003 Antwerp diamond heist.

## Setup
1. Install Node.js 18+, ffmpeg and Google Chrome.
   - Windows (PowerShell): `winget install OpenJS.NodeJS.LTS; winget install Gyan.FFmpeg; winget install Google.Chrome`
   - Mac: `brew install node ffmpeg` and install Chrome
2. In the `engine` folder run `npm install` (one small package that drives Chrome).
3. Open the `fern-style` folder in Claude Code and say: `make a 60 second fern style short about the 1911 theft of the Mona Lisa`
4. Claude researches, shows you the script, checks the frames, then renders `projects/<story>/out/final.mp4`.

## Commands
- Test frames: `node engine/render.mjs projects/antwerp/shotlist.json --stills 0:2,5:3`
- Time shots to your voiceover: `node engine/fit_vo.mjs projects/antwerp/shotlist.json`
- Full render: `node engine/render.mjs projects/antwerp/shotlist.json`
- Re-render one shot: add `--only 4`
- Chrome somewhere else: add `--chrome "C:\path\to\chrome.exe"`

## What's inside
- `SKILL.md`: the workflow Claude follows (research, script, shotlist, checks, voice, render)
- `scenes.md`: the 9 scenes and their options
- `prompts/stories.md`: 40 ready story prompts
- `engine/`: the renderer (three.js scenes, caption system, ffmpeg pipeline)
- `projects/antwerp/`: the demo shotlist

MIT licence. three.js is MIT. Fonts: Special Elite and Archivo Black (SIL Open Font License).
