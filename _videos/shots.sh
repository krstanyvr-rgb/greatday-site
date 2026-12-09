#!/bin/bash
# Still frames to look at before filming.   _videos/shots.sh <page.html> 1,5,9
cd "$(dirname "$0")"; rm -rf /tmp/gd-shots/${1%.html}; R=/tmp/gd-render; mkdir -p $R; cp tools/rec.js gd-kit.js gdlogo.webp $1 $R/
FILM_OUT=/tmp/gd-shots/${1%.html} FILM_PAGE=$1 node $R/rec.js tall shots $2
