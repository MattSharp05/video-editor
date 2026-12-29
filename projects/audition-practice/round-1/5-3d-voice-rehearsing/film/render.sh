#!/usr/bin/env bash
# Finished film from the frames in public/f: sound, captions, mp4. Rough draft from public/d (6 a second): ./render.sh draft
set -e; cd "$(dirname "$0")"; python3 sound/mix.py; npx remotion bundle src/index.ts --out-dir=out/b --log=error
n=audition-practice-video-5; [ "$1" = draft ] && { n=draft; X='--props={"still":"","step":5} --scale=0.667'; }
npx remotion render out/b Film out/pic.mp4 --muted --crf 16 --concurrency 4 --log=error $X
ffmpeg -y -v error -i out/pic.mp4 -i sound/work/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart out/$n.mp4
