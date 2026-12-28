#!/bin/bash
# usage: ship.sh <n> [seconds]: build, install, launch quietly, collect log and crash report
. "$(dirname "$0")/config.sh"; N=$1
tools/build.sh $N && tools/install.sh && tools/launch.sh $N ${2:-45}
