#!/bin/bash
# Stills of the film at the given seconds + a contact sheet, from one bundle.
# usage: ./snap.sh <outdir> <sec> [sec...]   (SCALE=0.5 for layout checks)
set -e; cd "$(dirname "$0")"; out=$1; shift; mkdir -p "$out"
b=out/bundle_snap; rm -rf $b; npx remotion bundle src/index.ts --out-dir "$b" --log=error >/dev/null
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c 'npx remotion still "$0" film "$1/t{}.png" --frame=$(python3 -c "print(round({}*30))") --scale=${SCALE:-0.5} --log=error >/dev/null' "$b" "$out"
python3 sheet.py "$out/sheet.png" $(for s in "$@"; do echo "$out/t$s.png"; done)
echo "$out/sheet.png"
