#!/bin/zsh
# Full-size render, one gpu.py call per shot, resumable (--resume skips frames on disk).  zsh full.sh LABEL s01 s02 ...
# To re-render a shot, move its old frames to out/old/ first.
cd "${0:A:h}"
L=$1; shift
for s in $@; do
  python3 ~/Matt-Studio/video-editor/lab/blender-science-run/metrics/gpu.py sci-toilet-flush "$L $s" -- \
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scenes.py -- --shot $s --frames all --scale 100 --samples 16 --resume --out out/frames > out/full_$s.log 2>&1
  echo "$s $(grep -c Saved out/full_$s.log) frames $(grep -ci 'error' out/full_$s.log) errors $(date +%T)"
done
