#!/usr/bin/env bash
# Finished film from the frames in public/f: captions, then music. ./render.sh MUSIC.mp3 (library/music/fetch.sh downloads "Unwritten Return")
set -e; cd "$(dirname "$0")"; npx remotion bundle src/index.ts --out-dir=out/b --log=error
npx remotion render out/b Film out/pic.mp4 --muted --crf 16 --concurrency 4 --log=error
ffmpeg -y -v error -i out/pic.mp4 -ss 0.02 -i "$1" -filter_complex "[1:a]atrim=0:27.73,asetpts=PTS-STARTPTS,afade=t=in:d=0.08,afade=t=out:st=25.9:d=1.85,volume=4.8dB,aresample=192000,alimiter=limit=0.7:attack=5:release=80:level=false,aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 320k -movflags +faststart out/this-room.mp4
