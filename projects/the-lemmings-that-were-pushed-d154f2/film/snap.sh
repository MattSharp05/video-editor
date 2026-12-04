#!/bin/bash
# Render stills of the film at the given seconds and a contact sheet (ffmpeg tile, 4 across).
# usage: ./snap.sh <outdir> <sec> [sec...]   -> <outdir>/t<sec>.png + <outdir>/sheet.jpg
set -e; cd "$(dirname "$0")"; out=$1; shift; mkdir -p "$out"; rm -f "$out"/t*.png
npx tsc -p .
b=$(mktemp -d)/bundle; npx remotion bundle src/index.ts --out-dir "$b" --log=error >/dev/null
printf '%s\n' "$@" | xargs -P 3 -I{} sh -c 'npx remotion still "$0" Film "$1/t{}.png" --frame=$(python3 -c "print(round({}*30))") --log=error >/dev/null' "$b" "$out"
ls "$out"/t*.png | sort -t t -k2 -g > "$out/list.txt"
ffmpeg -v error -y -pattern_type glob -i "$out/t*.png" -vf "scale=270:480,tile=4x$(( ($#+3)/4 )):padding=4" -frames:v 1 "$out/sheet.jpg" 2>/dev/null || true
rm -rf "$(dirname "$b")"; echo "$out/sheet.jpg"
