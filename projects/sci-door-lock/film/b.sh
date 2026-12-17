#!/bin/zsh
# b.sh LABEL SCRIPT SHOTS FRAMES SCALE SAMPLES OUT [extra]: one Blender run through the logged GPU lock
cd ${0:h}
python3 ~/Matt-Studio/video-editor/lab/blender-science-run/metrics/gpu.py sci-door-lock $1 $3 -- /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P $2 -- --shot $3 --frames $4 --scale $5 --samples $6 --out $PWD/$7 ${@:8} </dev/null 2>&1 | grep -i "error\|bsci\|Traceback\|line " | grep -v Deprec
