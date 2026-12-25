#!/bin/sh
# Joins the rendered frames and the score into out/pi-blood.mp4.
set -e
cd "$(dirname "$0")/out"
mkdir -p seg
x264="-c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -r 24"
for n in stairs study crypt; do
  # The dark rooms have candles near the edges, which a strong vignette turns grey.
  v=PI/12; [ $n = stairs ] && v=PI/5
  ffmpeg -v error -y -framerate 12 -pattern_type glob -i "seq/${n}_*.png" -vf "fps=24,scale=1920:1080:flags=lanczos,unsharp=5:5:.5,noise=alls=5:allf=t,vignette=$v" $x264 seg/$n.mp4
done
for n in title opens memory size end; do
  ffmpeg -v error -y -framerate 24 -i neon/${n}_%04d.jpg -vf "scale=in_range=pc:out_range=tv,noise=alls=3:allf=t" $x264 seg/$n.mp4
done
for n in stairs title study opens memory size crypt end; do echo "file $n.mp4"; done > seg/list.txt
ffmpeg -v error -y -f concat -i seg/list.txt -i score.wav -c:v libx264 -preset medium -crf 18 -maxrate 14M -bufsize 20M -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart pi-blood.mp4
