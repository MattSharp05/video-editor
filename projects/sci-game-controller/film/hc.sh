#!/bin/zsh
# hc.sh NAME 'GRIP json': pose check plot -> out/look/hc_NAME.png
cd ${0:h}; GRIP=$2 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P handcheck.py -- /tmp/sgc_$1.npz 2>&1 | grep -i "error\|Trace" ; ../../../.venv/py311/bin/python handplot.py /tmp/sgc_$1.npz out/look/hc_$1.png
