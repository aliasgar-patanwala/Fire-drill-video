#!/bin/bash
# Full rebuild: timeline -> audio -> frames -> final MP4
set -e
cd "$(dirname "$0")"
[ -f clips/clips.js ] || build/clips.sh
node build/export.js
python3 build/audio.py
node build/render.js 4
ffmpeg -loglevel error -y -f concat -safe 0 -i build/segs.txt -c copy build/video_only.mp4
ffmpeg -loglevel error -y -i build/video_only.mp4 -i build/audio.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 \
  -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart Fire_Drill_Video.mp4
echo "Built Fire_Drill_Video.mp4"
