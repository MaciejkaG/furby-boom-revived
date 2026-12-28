#!/bin/bash
# usage: compile.sh <n>: compile and sign the last Unity export (enough after changing only .mm files in work/xcode)
. "$(dirname "$0")/config.sh"; N=$1
tools/xc.sh xcship$N -allowProvisioningUpdates DEVELOPMENT_TEAM=$FURBY_TEAM CODE_SIGN_STYLE=Automatic
grep -q 'BUILD SUCCEEDED' work/logs/xcship$N.log
