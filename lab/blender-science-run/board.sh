#!/bin/zsh
# board.sh PROJECT_FILM_DIR SHOTS FRAMES [SCALE] [SAMPLES]: quick stills into film/out/board, then a sheet
cd $1; BL=/Applications/Blender.app/Contents/MacOS/Blender
$BL -b --factory-startup -P scenes.py -- --shot $2 --frames $3 --scale ${4:-33} --samples ${5:-16} --out $PWD/out/board </dev/null 2>&1 | grep -v Deprec | grep "bsci\|Error\|error\|File\|Trace" 
