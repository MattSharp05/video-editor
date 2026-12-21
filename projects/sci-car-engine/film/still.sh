#!/bin/zsh
# still.sh SCRIPT SHOTS FRAMES [SCALE] [SAMPLES] [OUT]: test stills through gpu.py
cd "${0:A:h}"
python3 ~/Matt-Studio/video-editor/lab/blender-science-run/metrics/gpu.py sci-car-engine "test $2" -- /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P $1 -- --shot $2 --frames $3 --scale ${4:-40} --samples ${5:-16} --out ${6:-out/board} ${=7} </dev/null 2>&1 | grep -v Deprec | grep "bsci\|Error\|error\|Trace\|line "
