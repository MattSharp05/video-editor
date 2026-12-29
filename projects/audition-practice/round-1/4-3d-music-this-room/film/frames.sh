#!/usr/bin/env bash
# Renders the film's 832 frames; safe to stop and run again (finished frames are skipped). ./frames.sh PYTHON ASSETS [FROM:TO]
cd "$(dirname "$0")"; n=$(ls -t public/f 2>/dev/null | head -1); [ -n "$n" ] && ! ffprobe -v error -i "public/f/$n" >/dev/null 2>&1 && rm "public/f/$n"
"$1" scene.py --assets "$2" --out public/f --range ${3:-0:832} --fps 30 --pct 67 --samples 8 2>&1 | grep -E "^f[0-9]|rror"; echo "$(ls public/f | wc -l) frames"
