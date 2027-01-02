#!/bin/bash
# waits for the 3D frames, shoots both films in 4 parts each, adds sound
cd /tmp/claude-0/s/744028979632/scratchpad/west; mkdir -p seg fin
while pgrep -f "src/jobs.py" >/dev/null; do sleep 5; done
for v in 1 2; do
 P=(0 290 580 870 1157)
 for k in 0 1 2 3; do node src/shoot.js $v seg/$v$k.mp4 4 ${P[k]} ${P[k+1]} & done; wait
 rm -f seg/$v.txt; for k in 0 1 2 3; do echo "file '$v$k.mp4'" >> seg/$v.txt; done
 N=WestFinest_$([ $v = 1 ] && echo 1_Bauleistungen || echo 2_Kurzzeitvermietung)
 ffmpeg -v error -y -f concat -i seg/$v.txt -vf "noise=alls=2:allf=t,format=yuv420p" -c:v libx264 -preset medium -crf 17 -maxrate 20M -bufsize 30M -movflags +faststart -colorspace bt709 -color_primaries bt709 -color_trc bt709 seg/$v.mp4
 ffmpeg -v error -y -i seg/$v.mp4 -i snd/mix$v.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart fin/$N.mp4
 ffmpeg -v error -y -i seg/$v.mp4 -i snd/fx$v.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart fin/${N}_ohne_Musik.mp4
done
ls -la fin
