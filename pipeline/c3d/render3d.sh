#!/bin/bash
# render3d.sh episodes/epNN [still T1 T2 ...]
#   still: writes EP/c3d/still_<T>.png at 540x960 with the text layer (look at them before the full render)
#   (no args): full 1080x1920 render in 2 parallel parts -> EP/final.mp4 (≈30-40 min for 2:00; run it with
#   run_in_background and keep checking with sleep, do NOT end your turn while it runs or it gets killed)
set -e
EP=$(cd "$1" && pwd); shift
P=$(cd "$(dirname "$0")" && pwd)
python3 "$P/make_tl.py" "$EP"
g++ -std=c++20 -O3 -ffast-math -march=native -w -include "$P/binstdout.h" -I "$EP/c3d" -I "$P" "$P/main.cpp" -o "$EP/c3d/render"
if [ "$1" == "still" ]; then shift
  for T in "$@"; do F=$(python3 -c "print(int(round($T*30)))")
    "$EP/c3d/render" q 1080 1920 $F 1 | python3 "$P/overlay.py" "$EP" $F 1 | ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s 1080x1920 -i - -frames:v 1 -vf scale=540:-1 "$EP/c3d/still_$T.png"
    echo "$EP/c3d/still_$T.png"; done; exit 0; fi
[ -f "$EP/_mix.wav" ] || python3 "$P/../audio.py" "$EP"
N=$(python3 -c "import json,math;print(math.ceil(json.load(open('$EP/timeline.json'))['total']*30))")
H=$(( (N+1)/2 ))
part(){ "$EP/c3d/render" q 1080 1920 $1 $2 | python3 "$P/overlay.py" "$EP" $1 $2 | ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s 1080x1920 -r 30 -i - -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p "$EP/c3d/$3.tmp.mp4" && mv "$EP/c3d/$3.tmp.mp4" "$EP/c3d/$3.mp4"; }
part 0 $H A & part $H $((N-H)) B & wait
[ -f "$EP/c3d/A.mp4" ] && [ -f "$EP/c3d/B.mp4" ] || { echo "render failed"; exit 1; }
printf "file 'A.mp4'\nfile 'B.mp4'\n" > "$EP/c3d/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$EP/c3d/list.txt" -c copy "$EP/c3d/video.mp4"
ffmpeg -v error -y -i "$EP/c3d/video.mp4" -i "$EP/_mix.wav" -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -shortest "$EP/final.mp4"
rm -f "$EP/c3d/A.mp4" "$EP/c3d/B.mp4" "$EP/c3d/video.mp4" "$EP/c3d/list.txt"
echo "DONE $EP/final.mp4"
