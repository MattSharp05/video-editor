#!/bin/zsh
# draft.sh [SHOTS]: every frame at quarter size, under the GPU lock
cd ${0:a:h}; BL=/Applications/Blender.app/Contents/MacOS/Blender
lockf -k ~/Matt-Studio/video-editor/.venv/gpu.lock $BL -b --factory-startup -P scenes.py -- --shot ${1:-all} --frames all --scale 25 --samples 8 --out $PWD/out/draft </dev/null 2>&1 | grep -E '"shot"|Error|error|Trace'
