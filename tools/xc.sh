#!/bin/bash
# usage: xc.sh <log name> [extra xcodebuild settings]; stops its own xcodebuild if disk gets low
. "$(dirname "$0")/config.sh"; cd work; L=logs/$1.log; shift
xcodebuild -project xcode/Unity-iPhone.xcodeproj -scheme Unity-iPhone -configuration Release -destination 'generic/platform=iOS' -derivedDataPath dd \
  ARCHS=arm64 ONLY_ACTIVE_ARCH=NO DEBUG_INFORMATION_FORMAT=dwarf GCC_GENERATE_DEBUGGING_SYMBOLS=NO COMPILER_INDEX_STORE_ENABLE=NO "$@" build > "$L" 2>&1 & P=$!
MIN=99999999
while kill -0 $P 2>/dev/null; do
  F=$(df -k /System/Volumes/Data | awk 'END{print $4}'); [ "$F" -lt "$MIN" ] && MIN=$F
  [ "$F" -lt 1048576 ] && { echo "LOW DISK: stopping xcodebuild"; kill $P; break; }
  sleep 3
done
wait $P; echo "xcodebuild rc=$? lowest free: $((MIN/1024)) MB"
grep -E 'error:|\*\* BUILD|Undefined symbol|ld: |duplicate symbol' "$L" | cut -c1-260 | sort | uniq -c | sort -rn | head -40
A=dd/Build/Products/Release-iphoneos; ls -d $A/*.app && for b in $A/*.app/Frameworks/UnityFramework.framework/UnityFramework; do lipo -archs "$b"; ls -lh "$b"; done
du -sh dd; df -h /System/Volumes/Data | tail -1
