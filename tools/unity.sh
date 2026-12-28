#!/bin/bash
# usage: unity.sh <log name> [extra Unity args]; stops its own Unity if disk gets low
. "$(dirname "$0")/config.sh"; W=$ROOT; L=$W/work/logs/$1.log; shift
"$FURBY_UNITY" -batchmode -quit -accept-apiupdate -buildTarget iOS -projectPath "$W/port" -logFile "$L" "$@" & P=$!
while kill -0 $P 2>/dev/null; do
  F=$(df -k /System/Volumes/Data | awk 'END{print $4}')
  [ "$F" -lt 1572864 ] && { echo "LOW DISK: stopping Unity"; kill $P; break; }
  sleep 3
done
wait $P; echo "unity rc=$?"
grep -E 'error CS[0-9]+' "$L" | sort -u > "$L.err"; echo "errors: $(wc -l < "$L.err")"
sed -E 's/.*error (CS[0-9]+).*/\1/' "$L.err" | sort | uniq -c | sort -rn; head -60 "$L.err" | cut -c1-260
echo '-- tail'; tail -15 "$L" | cut -c1-250; df -h /System/Volumes/Data | tail -1
