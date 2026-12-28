#!/bin/bash
# usage: build.sh <n>: export from Unity, then compile and sign. The phone is not touched.
. "$(dirname "$0")/config.sh"; N=$1
tools/export.sh ship$N; grep -q 'FURBYBUILD Succeeded' work/logs/ship$N.log || exit 1
tools/compile.sh $N
