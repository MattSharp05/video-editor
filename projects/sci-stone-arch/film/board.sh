#!/bin/zsh
# board.sh SHOTS FRAMES [SCALE] [SAMPLES] [OUT]: quick stills, GPU lock held per call
cd ${0:a:h}; BL=/Applications/Blender.app/Contents/MacOS/Blender; O=${5:-board}; mkdir -p out/$O
lockf -k ~/Matt-Studio/video-editor/.venv/gpu.lock $BL -b --factory-startup -P scenes.py -- --shot $1 --frames $2 --scale ${3:-25} --samples ${4:-10} --out $PWD/out/$O </dev/null 2>&1 | grep -E '"shot"|Error|error|Trace'
