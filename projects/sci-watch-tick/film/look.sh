#!/bin/zsh
# look.sh SHOTS [SCALE] [SAMPLES]: look-development stills through the GPU log
cd ${0:h}
python3 ~/Matt-Studio/video-editor/lab/blender-science-run/metrics/gpu.py sci-watch-tick test look $1 -- /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P look.py -- --shot $1 --shots look.json --frames 0 --scale ${2:-50} --samples ${3:-24} --out $PWD/out/look </dev/null 2>&1 | grep -v Deprec | grep "bsci\|rror\|File\|line"
