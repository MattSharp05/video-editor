#!/bin/zsh
# usage: full.sh LABEL SHOTS   (resumable: rerun the same line to continue)
cd "$(dirname $0)"
python3 ~/Matt-Studio/video-editor/lab/blender-science-run/metrics/gpu.py sci-microwave-heat "final $1" -- /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scenes.py -- --shot $2 --frames all --scale 100 --samples 16 --resume --out out/frames > out/full_$1.log 2>&1
grep -c "Error" out/full_$1.log
grep "\[bsci\]" out/full_$1.log | cut -c1-160
