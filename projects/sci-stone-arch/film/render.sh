#!/bin/zsh
# render.sh [SHOTS...]: full-size frames, one shot per turn of the shared GPU lock; picks up where it stopped
cd ${0:a:h}; BL=/Applications/Blender.app/Contents/MacOS/Blender
[ $# -eq 0 ] && set -- $(python3 -c "import json;print(*[r['id'] for r in json.load(open('shots.json'))['shots']])" | tr ' ' '\n')
for s in $@; do
  lockf -k ~/Matt-Studio/video-editor/.venv/gpu.lock $BL -b --factory-startup -P scenes.py -- --shot $s --frames all --resume --out $PWD/out/frames </dev/null 2>&1 | grep --line-buffered -E '"shot"|Error|error|Trace'
done
