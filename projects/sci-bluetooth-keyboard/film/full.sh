#!/bin/zsh
# full.sh SHOTS...: full-size render, one lock turn per argument (comma lists allowed); finished frames are kept
cd ${0:h}
for s in $@; do
  lockf -k ~/Matt-Studio/video-editor/.venv/gpu.lock /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scenes.py -- --shot $s --frames all --scale 100 --resume </dev/null 2>&1 | grep -i "error\|bsci"
done
