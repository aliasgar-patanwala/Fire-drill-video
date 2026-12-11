#!/bin/bash
# usage: pexels_find.sh <id> -> prints first working 1080p/720p file URL
id=$1
for res in 1920_1080 2048_1080 1280_720 1080_1920 2560_1440 uhd_3840_2160 uhd_2560_1440; do
 for fps in 25 30 24 50 60 29.97 23.98 120; do
  pre=hd; [[ $res == uhd_* ]] && { pre=""; }
  r=${res#uhd_}; name="${id}-${pre:+$pre_}${res}_${fps}fps.mp4"
  [[ $res == uhd_* ]] && name="${id}-uhd_${r}_${fps}fps.mp4" || name="${id}-hd_${res}_${fps}fps.mp4"
  u="https://videos.pexels.com/video-files/${id}/${name}"
  c=$(curl -s -o /dev/null -I -w "%{http_code}" -m 8 "$u")
  if [ "$c" = 200 ]; then echo "$u"; exit 0; fi
 done
done
echo "NONE $id"
