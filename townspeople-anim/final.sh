#!/bin/bash
# final.sh clip loops : checks, final sheets and the game-speed video; everything independent runs at once
cd "$(dirname "$0")"; K=$1; O=_work/final_$K; mkdir -p $O; P=/c/Users/anasl/anaconda3/python.exe
./b.sh clip=$K check >$O.txt & for v in side front three; do ./b.sh clip=$K $v step=0.5 res=100 spp=10 out=final_$K $([ $v = side ] && echo save) >${O}_$v.log & done; wait
n=$(ls $O/side_*.png | wc -l)
for v in side front; do mkdir -p ${O}_3$v; for i in $(seq 0 6 $((n-1))); do cp $O/${v}_$(printf %03d $i).png ${O}_3$v/; done
$P sheet.py ${O}_3$v $v ${K}_sheet_$v.png 3 "Townsperson $K, $v view. Every 3rd frame of a $((n/2))-frame loop at 30 fps" 340 & done
ffmpeg -v error -y -framerate 60 -i $O/side_%03d.png -framerate 60 -i $O/front_%03d.png -framerate 60 -i $O/three_%03d.png -filter_complex "[0][1][2]hstack=3,loop=loop=$(($2-1)):size=$n:start=0,setpts=N/60/TB" -r 60 -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart ${K}_game_speed.mp4 & wait
grep -h "Error" ${O}_*.log; cat $O.txt
