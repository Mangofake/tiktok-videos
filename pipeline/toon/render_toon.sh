#!/bin/bash
# render_toon.sh episodes/epNN [still T1 T2 ...]
#   Needs: episodes/epNN/{script.json,timeline.json,voice.wav} (pipeline/timeline.py) and episodes/epNN/toon/scene.js.
#   still: writes episodes/epNN/toon/still_<T>.jpg (+ sheet.jpg with no times) at 1080x1920.
#   (no args): full render -> episodes/epNN/final.mp4 with our music mix and captions (≈30-40 min for 2:30; start it with
#   run_in_background and keep checking with sleep; never end the turn while it runs).
set -e
EP=$(cd "$1" && pwd); shift
P=$(cd "$(dirname "$0")" && pwd); KIT=/tmp/toonkit
mkdir -p $KIT; find $KIT -mindepth 1 -maxdepth 1 ! -name node_modules -exec rm -rf {} +; cp -r "$P/kit/." $KIT/
[ -d $KIT/node_modules/three ] || (cd $KIT && npm install --silent)
python3 "$P/voice_from_timeline.py" "$EP" $KIT
cp "$EP/toon/scene.js" $KIT/scenes/ep.js
cd $KIT
if [ "$1" == "still" ]; then shift
  npm run --silent still -- ep "$@" --size 1080x1920
  cp out/ep_*.jpg "$EP/toon/" 2>/dev/null || true; exit 0; fi
[ -f "$EP/_mix.wav" ] || python3 "$P/../audio.py" "$EP"
npm run --silent render -- ep --size 1080x1920
python3 "$P/captions.py" "$EP" $KIT/out/caps.ass
ffmpeg -v error -y -i out/ep.mp4 -i "$EP/_mix.wav" -map 0:v:0 -map 1:a:0 -vf "ass=out/caps.ass" -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -shortest "$EP/final.mp4"
echo "DONE $EP/final.mp4"
