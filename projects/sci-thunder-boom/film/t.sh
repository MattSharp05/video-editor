#!/bin/zsh
# t.sh SHOTS FRAMES [SCALE] [SAMPLES]: quick stills and a strip at out/board/strip.png
cd ${0:a:h}; rm -rf out/board; BL=/Applications/Blender.app/Contents/MacOS/Blender
$BL -b --factory-startup -P scenes.py -- --shot $1 --frames $2 --scale ${3:-33} --samples ${4:-12} --out $PWD/out/board </dev/null 2>&1 | grep -E "bsci|Error|error|Trace"
L=(out/board/s*/*.png)
../../../.venv/py311/bin/python strip.py out/board/strip.png ${5:-6} $L
