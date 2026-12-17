#!/bin/zsh
# r.sh LABEL ARGS...: scenes.py (or SCRIPT=look.py) through the shared GPU lock and log
cd ${0:h}; L=$1; shift
python3 ~/Matt-Studio/video-editor/lab/blender-science-run/metrics/gpu.py sci-game-controller $L -- /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P ${SCRIPT:-scenes.py} -- "$@" </dev/null 2>&1 | grep -i "error\|bsci\|line [0-9]\|\.py" 
