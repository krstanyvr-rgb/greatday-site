#!/bin/bash
# Stills of one film before filming.   _videos3d/shots.sh gd3-sixty 1,5,9
cd "$(dirname "$0")/.."; rm -rf /tmp/gd3-shots/$1
FILM_ROOT=$(pwd) FILM_OUT=/tmp/gd3-shots/$1 FILM_PAGE=_videos3d/$1.html node _videos/tools/rec.js tall shots $2
