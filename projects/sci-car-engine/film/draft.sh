#!/bin/zsh
# Third-size draft of every shot, one gpu.py call per shot, resumable.  [D=draft2] zsh draft.sh [s01 s02 ...]
cd "${0:A:h}"
SHOTS=(${@:-$(python3 -c "import json;print(' '.join(s['id'] for s in json.load(open('shots.json'))['shots']))")})
for s in ${=SHOTS}; do
  python3 ~/Matt-Studio/video-editor/lab/blender-science-run/metrics/gpu.py sci-car-engine "draft $s" -- \
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scenes.py -- --shot $s --frames all --scale 33 --samples 10 --resume --out out/${D:-draft} > out/draft_$s.log 2>&1
  echo "$s $(grep -c Saved out/draft_$s.log) frames $(grep -ci 'error' out/draft_$s.log) errors"
done
