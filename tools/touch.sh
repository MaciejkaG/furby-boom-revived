#!/bin/bash
# usage: touch.sh <shot-name> "x1 y1 x2 y2 secs" ...: play touches in the running game (screenshot pixels), then take a screenshot
. "$(dirname "$0")/config.sh"; cd work; D=$FURBY_DEVICE; O=$1; shift
n=$(date +%s); n=$((n % 1000000 * 10)); : > cmd.txt; for t in "$@"; do n=$((n+1)); echo "$n $t" >> cmd.txt; done
[ $# -gt 0 ] && xcrun devicectl device copy to --device $D --domain-type appDataContainer --domain-identifier $FURBY_BUNDLE_ID --source cmd.txt --destination Documents/cmd.txt 2>&1 | grep -iE 'error' 
sleep ${WAIT:-4}; xcrun devicectl device capture screenshot --device $D --destination shots/$O.png >/dev/null 2>&1; sips -Z 800 shots/$O.png --out shots/${O}_s.png >/dev/null 2>&1; ls shots/${O}_s.png
