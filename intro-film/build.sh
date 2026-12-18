#!/usr/bin/env bash
# Rebuild the film: score -> frames -> grade + mux.
set -e
cd "$(dirname "$0")"
python3 score.py
node render.js video 30
ffmpeg -y -loglevel error -i out/silent.mp4 -i score.wav \
  -vf "noise=alls=5:allf=t+u,vignette=PI/5" \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11" \
  -c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart \
  Ritachit-Mukherjee-Intro-v1.mp4
echo "done: Ritachit-Mukherjee-Intro-v1.mp4"
