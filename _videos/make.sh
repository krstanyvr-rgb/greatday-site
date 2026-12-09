#!/bin/bash
# Films one Great Day video, scores it and runs the pre delivery inspection.   _videos/make.sh gd-sixty [out dir]
# The page draws any frame from its time alone. gd-score.py writes the sound from the events the page lists.
cd "$(dirname "$0")"; name=$1; page=$name.html; out=${2:-/tmp/greatday-films}; w=$out/$name; R=/tmp/gd-render; mkdir -p $w $R
cp tools/rec.js gd-kit.js gdlogo.webp $page $R/
rm -rf $w/tall; FILM_OUT=$w FILM_PAGE=$page node $R/rec.js tall film || exit 1
ls $w/tall/*.mp4 | sed "s/^/file '/; s/$/'/" > $w/tall/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $w/tall/list.txt -c copy $w/picture.mp4 || exit 1
python3 gd-score.py $name $w/tall/meta.json $w/sound.wav || exit 1
G=$(ffmpeg -hide_banner -i $w/sound.wav -af loudnorm=print_format=json -f null - 2>&1 | python3 -c "import sys,json; t=sys.stdin.read(); j=json.loads(t[t.rindex('{'):]); print(round(min(14.0, -14-float(j['input_i'])),2))")
ffmpeg -v error -y -i $w/picture.mp4 -i $w/sound.wav -map 0:v -map 1:a -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -af "volume=${G}dB,alimiter=limit=0.89:level=false" -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart $w/$name.mp4 && echo "DONE $w/$name.mp4"
FILM_OUT=$w FILM_PAGE=$page node $R/rec.js tall cover
python3 tools/platform-check.py $w/$name.mp4 --name $name --out $w --meta $w/tall/meta.json $([ -f $w/tall/cover.png ] && echo --cover $w/tall/cover.png); code=$?
[ $code -eq 0 ] && echo "INSPECTION PASSED $name" || echo "INSPECTION FAILED $name"
exit $code
