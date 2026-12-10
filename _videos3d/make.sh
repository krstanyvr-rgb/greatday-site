#!/bin/bash
# Films one 3D Great Day video, scores it and runs the pre delivery inspection.   _videos3d/make.sh gd3-sixty [out dir]
cd "$(dirname "$0")/.."; name=$1; out=${2:-/tmp/greatday-films3d}; w=$out/$name; mkdir -p $w
export FILM_ROOT=$(pwd) FILM_OUT=$w FILM_PAGE=_videos3d/$name.html
rm -rf $w/tall; node _videos/tools/rec.js tall film || exit 1
ls $w/tall/*.mp4 | sed "s/^/file '/; s/$/'/" > $w/tall/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $w/tall/list.txt -c copy $w/picture.mp4 || exit 1
python3 _videos/gd-score.py $name $w/tall/meta.json $w/sound.wav _videos3d/scores.json || exit 1
G=$(ffmpeg -hide_banner -i $w/sound.wav -af loudnorm=print_format=json -f null - 2>&1 | python3 -c "import sys,json; t=sys.stdin.read(); j=json.loads(t[t.rindex('{'):]); print(round(min(14.0, -14-float(j['input_i'])),2))")
ffmpeg -v error -y -i $w/picture.mp4 -i $w/sound.wav -map 0:v -map 1:a -c:v libx264 -crf 19 -preset veryfast -pix_fmt yuv420p -af "volume=${G}dB,alimiter=limit=0.89:level=false" -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart $w/$name.mp4 && echo "DONE $w/$name.mp4"
node _videos/tools/rec.js tall cover
python3 _videos/tools/platform-check.py $w/$name.mp4 --name $name --out $w --meta $w/tall/meta.json $([ -f $w/tall/cover.png ] && echo --cover $w/tall/cover.png); code=$?
[ $code -eq 0 ] && echo "INSPECTION PASSED $name" || echo "INSPECTION FAILED $name"
exit $code
