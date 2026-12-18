#!/usr/bin/env bash
# v2: Kling footage plates + ElevenLabs music (take 3) + code-rendered motion design.
set -e; cd "$(dirname "$0")"
python3 mix_music.py
[ -d plates/s8 ] || ./prep_plates.sh
PAGE=film2.html OUT=out/silent2.mp4 node render.js video 30
ffmpeg -y -loglevel error -i out/silent2.mp4 -i assets/music.wav \
  -vf "noise=alls=5:allf=t+u,vignette=PI/5" -af "loudnorm=I=-14:TP=-1.5:LRA=11" \
  -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart \
  Ritachit-Mukherjee-Intro-v2.mp4
echo "done: Ritachit-Mukherjee-Intro-v2.mp4"
