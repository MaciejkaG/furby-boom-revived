#!/bin/bash
# usage: install.sh: put the last build on the iPhone. Saves are kept.
. "$(dirname "$0")/config.sh"
xcrun devicectl device install app --device $FURBY_DEVICE $APP 2>&1 | grep -E 'App installed|ERROR|error' | tee /dev/stderr | grep -q 'App installed'
