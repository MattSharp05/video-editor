#!/usr/bin/env bash
# Captioned review stills from public/s/t*.png: ./stills.sh OUTDIR SCALE
set -e; cd "$(dirname "$0")"; mkdir -p "$1"; npx remotion bundle src/index.ts --out-dir=out/b --log=error
for f in public/s/t*.png; do n=$(basename $f .png); fr=$(python3 -c "print(round(float('${n#t}')*30))"); npx remotion still out/b Film "$1/$n.jpg" --image-format=jpeg --jpeg-quality=92 --frame=$fr --scale=$2 --props="{\"still\":\"s/$n.png\"}" --log=error; done
