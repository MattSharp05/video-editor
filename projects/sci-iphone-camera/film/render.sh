#!/bin/zsh
# render.sh LABEL SCALE SAMPLES OUT SHOTS...: one GPU-lock turn per shot through metrics/gpu.py; finished frames are kept (--resume)
cd ${0:h}/../../..
L=$1; SC=$2; SA=$3; OUT=$4; shift 4
for s in $@; do
  python3 ~/Matt-Studio/video-editor/lab/blender-science-run/metrics/gpu.py sci-iphone-camera "$L $s" -- /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P projects/sci-iphone-camera/film/scenes.py -- --shot $s --frames all --scale $SC --samples $SA --resume --out projects/sci-iphone-camera/film/$OUT </dev/null 2>&1 | grep -i "error\|bsci"
done
