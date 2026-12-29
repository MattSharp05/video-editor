#!/bin/bash
# Renders one music version: ./render.sh NAME BPM TRACK.mp3 START_S  -> out/NAME.mp4 (-14 LUFS, under -1.5 dBTP, <50 MB)
# START_S is a downbeat in the track, so the film's beat grid (plan(bpm) in Film.tsx) lands on the music.
set -e; cd "$(dirname "$0")"; n=$1
npx remotion render out/b Film out/$n.raw.mp4 --props="{\"bpm\":$2}" --crf 17 --encoding-max-rate=9M --encoding-buffer-size=18M --concurrency=4 --log=error
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 out/$n.raw.mp4); fo=$(python3 -c "print($d-1.8)")
pre="afade=t=in:d=0.08,afade=t=out:st=$fo:d=1.7"
I=$(ffmpeg -nostats -ss $4 -t $d -i "$3" -af "$pre,ebur128" -f null - 2>&1 | awk '/I:/{i=$2}END{print i}')
g=$(python3 -c "print(-13.1-($I))")
ffmpeg -y -v error -i out/$n.raw.mp4 -ss $4 -t $d -i "$3" -map 0:v -map 1:a -c:v copy -af "$pre,volume=${g}dB,aresample=192000,alimiter=limit=0.66:attack=2:release=60:level=false,aresample=48000" -c:a aac -b:a 320k -movflags +faststart out/$n.mp4; rm out/$n.raw.mp4
echo "$n $d s $(($(stat -c%s out/$n.mp4)/1000000)) MB $(ffmpeg -nostats -i out/$n.mp4 -af ebur128=peak=true -f null - 2>&1 | awk '/I:/{i=$2}/Peak:/{p=$2}END{print i" LUFS "p" dBTP"}')"
