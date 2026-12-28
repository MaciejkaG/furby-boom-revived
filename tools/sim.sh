#!/bin/bash
# usage: sim.sh export | compile | run <simulator> [host:port] | touch <simulator> <shot> "x1 y1 x2 y2 secs" ...: test the game in the iOS Simulator against a local server
# "export" takes Unity, the others don't. The build goes to work/xcode-sim and allows plain http; never put it on a phone.
. "$(dirname "$0")/config.sh"; P=work/dd-sim/Build/Products/Release-iphonesimulator/FurbyBoom.app
case $1 in
export) FURBY_SIMULATOR=1 tools/export.sh sim;;
compile)
  xcodebuild -project work/xcode-sim/Unity-iPhone.xcodeproj -scheme Unity-iPhone -configuration Release -destination 'generic/platform=iOS Simulator' -derivedDataPath work/dd-sim \
    ARCHS=arm64 ONLY_ACTIVE_ARCH=NO DEBUG_INFORMATION_FORMAT=dwarf GCC_GENERATE_DEBUGGING_SYMBOLS=NO COMPILER_INDEX_STORE_ENABLE=NO CODE_SIGNING_ALLOWED=NO build > work/logs/xcsim.log 2>&1
  grep -E 'error:|\*\* BUILD' work/logs/xcsim.log | sort -u | cut -c1-260; grep -q 'BUILD SUCCEEDED' work/logs/xcsim.log;;
run)
  [ -n "$2" ] || { echo "usage: sim.sh run <simulator name or UDID> [host:port]" >&2; exit 1; }
  B=$(/usr/libexec/PlistBuddy -c 'Print CFBundleIdentifier' "$P/Info.plist") || exit 1
  xcrun simctl boot "$2" 2>/dev/null; xcrun simctl bootstatus "$2" >/dev/null; xcrun simctl install "$2" "$P" || exit 1
  SIMCTL_CHILD_FURBY_TEST=1 SIMCTL_CHILD_FURBY_VOLUME=$FURBY_VOLUME SIMCTL_CHILD_FURBY_SERVER=${3:-127.0.0.1:8080} \
    xcrun simctl launch --terminate-running-process --stdout="$ROOT/work/logs/sim.log" --stderr="$ROOT/work/logs/sim.err" "$2" "$B";;
touch) # like touch.sh: play touches (screenshot pixels), wait WAIT seconds, save work/shots/<shot>.png and _s.png
  S=$2; O=work/shots/$3; shift 3
  B=$(/usr/libexec/PlistBuddy -c 'Print CFBundleIdentifier' "$P/Info.plist") || exit 1
  if [ $# -gt 0 ]; then
    D=$(xcrun simctl get_app_container "$S" "$B" data) || exit 1
    n=$(($(date +%s) % 1000000 * 10)); for t in "$@"; do n=$((n+1)); echo "$n $t"; done > "$D/Documents/cmd.tmp"; mv "$D/Documents/cmd.tmp" "$D/Documents/cmd.txt"
  fi
  sleep ${WAIT:-4}; xcrun simctl io "$S" screenshot "$O.png" >/dev/null 2>&1; sips -Z 800 "$O.png" --out "${O}_s.png" >/dev/null 2>&1; ls "${O}_s.png";;
*) sed -n 2,3p "$0"; exit 1;;
esac
