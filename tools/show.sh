#!/bin/bash
# usage: show.sh <file of compiler errors>: print each error with its source lines
F=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); . "$(dirname "$0")/config.sh"; cd port
grep -v 'Script Updater' "$F" | while IFS= read -r l; do f="${l%%(*}"; n=$(echo "$l" | sed -E 's/^[^(]*\(([0-9]+),.*/\1/'); echo "$l" | sed 's|Assets/Scripts/Assembly-CSharp/||' | cut -c1-230; echo "     > $(sed -n "$((n-1)),$((n+1))p" "$f" | tr -s '\t\n' ' ' | cut -c1-260)"; done
