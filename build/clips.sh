#!/bin/bash
# Reads clips/list.txt (<name> <pexels id> <start s> <length s>), downloads the clips from Pexels
# and writes clips/<name>/f_0001.jpg... plus clips/clips.js, which video.html loads.
set -e
cd "$(dirname "$0")/.."
mkdir -p clips/dl
# 1) download any missing source clips from Pexels (free licence: https://www.pexels.com/license/)
while read n id st len; do
  [ -z "$n" ] && continue
  ls clips/dl/${id}-*.mp4 >/dev/null 2>&1 && continue
  u=$(build/pexels_find.sh $id); [[ $u == NONE* ]] && { echo "could not find Pexels clip $id"; exit 1; }
  echo "downloading $id"; (cd clips/dl && curl -sfLO "$u")
done < clips/list.txt
# 2) cut each into a 30 fps 1920x1080 JPEG frame sequence
echo "window.CLIPS={" > clips/clips.js
while read n id st len; do
  [ -z "$n" ] && continue
  src=$(ls clips/dl/${id}-*.mp4 | head -1); mkdir -p "clips/$n"; rm -f "clips/$n"/f_*.jpg
  ffmpeg -nostdin -loglevel error -y -ss $st -i "$src" -t $len -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,eq=saturation=1.12:contrast=1.06" -q:v 4 "clips/$n/f_%04d.jpg"
  c=$(ls "clips/$n" | wc -l); echo "  '$n':{name:'$n',frames:$c}," >> clips/clips.js; echo "$n $c"
done < clips/list.txt
echo "};" >> clips/clips.js
