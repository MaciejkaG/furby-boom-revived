#!/bin/bash
# usage: launch.sh <n> [seconds]: run the game with its console attached, then summarise
. "$(dirname "$0")/config.sh"; cd work; N=$1; D=$FURBY_DEVICE; B=$FURBY_BUNDLE_ID; L=logs/run$N.log
xcrun devicectl device process launch --console --terminate-existing -e "{\"FURBY_TEST\":\"1\",\"FURBY_VOLUME\":\"$FURBY_VOLUME\"}" --device $D $B > $L 2>&1 & P=$!
for i in $(seq ${2:-45}); do kill -0 $P 2>/dev/null || break; case $i in 7|16|28|40) xcrun devicectl device capture screenshot --device $D --destination shots/r${N}_$i.png >/dev/null 2>&1; sips -Z 800 shots/r${N}_$i.png --out shots/r${N}_${i}_s.png >/dev/null 2>&1;; esac; sleep 1; done
if kill -0 $P 2>/dev/null; then echo "STILL RUNNING after ${2:-45}s"; kill $P; else echo "EXITED"; tail -4 $L | cut -c1-300; fi
grep -v 'memorysetup' $L | sed -E 's/^[0-9-]+ [0-9:.]+ FurbyBoom\[[0-9:]+\] //' | cut -c1-220 > logs/run$N.clean; wc -l < logs/run$N.clean
grep -E 'Exception|Error|ERROR|not found|missing|Unable' logs/run$N.clean | sort | uniq -c | sort -rn | head -40
echo '-- first lines'; awk '!s[$0]++' logs/run$N.clean | head -70
F=$(xcrun devicectl device info files --device $D --domain-type systemCrashLogs 2>/dev/null | grep -ioE 'FurbyBoom[^ ]*\.ips' | sort -u | tail -1)
[ -n "$F" ] && [ ! -e "crash/$F" ] && xcrun devicectl device copy from --device $D --domain-type systemCrashLogs --source "$F" --destination crash/ >/dev/null 2>&1 && python3 -I ../tools/ips.py "crash/$F"
