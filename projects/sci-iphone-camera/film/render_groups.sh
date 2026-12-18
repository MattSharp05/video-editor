#!/bin/bash
# render_groups.sh LABEL SCALE SAMPLES OUT "s04,s05,..." "s09,..." ...: one GPU-lock turn per group of shots (each group
# ~10-15 min of rendering, run4.md's limit), finished frames kept (--resume). Fewer lock turns = less waiting.
cd "$(dirname "$0")/../../.."
L=$1; SC=$2; SA=$3; OUT=$4; shift 4
for g in "$@"; do
  python3 ~/Matt-Studio/video-editor/lab/blender-science-run/metrics/gpu.py sci-iphone-camera "$L ${g//,/+}" -- /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P projects/sci-iphone-camera/film/scenes.py -- --shot "$g" --frames all --scale "$SC" --samples "$SA" --resume --out "projects/sci-iphone-camera/film/$OUT" </dev/null 2>&1 | grep -i "error\|^\[bsci\]"
done
