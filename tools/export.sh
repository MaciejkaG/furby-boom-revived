#!/bin/bash
# usage: export.sh <log name>: Unity project to Xcode project in work/xcode
. "$(dirname "$0")/config.sh"; tools/unity.sh "$1" -executeMethod FurbyBuild.ExportIOS > work/logs/$1.out 2>&1
grep -E '^ *[0-9]+ CS|errors:|rc=|LOW' work/logs/$1.out
grep -E 'FURBYBUILD|Error building|BuildFailed|Exception:|Shader error|^Error|IL2CPP error|error:' work/logs/$1.log | cut -c1-260 | sort | uniq -c | sort -rn | head -40
du -sh port/Library work/xcode 2>/dev/null; du -sh work/xcode/* 2>/dev/null | sort -rh | head -5; df -h /System/Volumes/Data | tail -1
