#!/usr/bin/env bash
# Full render: voice timeline -> sound -> picture -> mp4. Voices: see ../vo (say.py, fit_pace.py, assemble.py).
set -e; cd "$(dirname "$0")"
python3 sound/mix.py; npx remotion bundle src/index.ts --out-dir=out/b --log=error
npx remotion render out/b Film out/pic.mp4 --muted --crf 16 --concurrency 3 --log=error
ffmpeg -y -v error -i out/pic.mp4 -i sound/work/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart out/yellow-line.mp4
