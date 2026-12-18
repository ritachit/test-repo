#!/usr/bin/env bash
# Slow each 5 s Kling clip to its slot length with motion-interpolated frames at 30 fps -> plates/sN/####.jpg
set -e; cd "$(dirname "$0")"
declare -A D=([1]=7.4 [2]=7.9 [3]=8.0 [4]=7.4 [5]=6.8 [6]=7.45 [7]=8.3 [8]=6.2)
job(){ i=$1; d=${D[$i]}; n=$(python3 -c "print(round($d*30))"); f=$(python3 -c "print($d/5.0417)")
  rm -rf plates/s$i; mkdir -p plates/s$i
  ffmpeg -loglevel error -y -i assets/s$i.mp4 -vf "setpts=$f*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" -frames:v $n -q:v 3 plates/s$i/%04d.jpg
  echo "s$i $(ls plates/s$i | wc -l)/$n"; }
for i in 1 2 3 4 5 6 7 8; do job $i & done; wait
