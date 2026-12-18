#!/bin/zsh
# run.sh LABEL SHOTS FRAMES SCALE [SAMPLES] [OUT]: one gpu.py call (one lock turn) per shot, resumable
cd ${0:h}
label=$1; frames=$3; scale=$4; samples=${5:-}; out=${6:-$PWD/out/frames}
for s in ${(s:,:)2}; do
  python3 ~/Matt-Studio/video-editor/lab/blender-science-run/metrics/gpu.py sci-watch-tick $label $s -- /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scenes.py -- --shot $s --frames $frames --scale $scale ${=samples:+--samples $samples} --out $out --resume </dev/null 2>&1 | grep -v Deprec | grep "bsci\|rror\|File \"\|line [0-9]"
done
