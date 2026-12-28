#!/bin/bash
# usage: open.sh <run> <slot 1-3>: wait for launch, then go from the title to that save's dashboard (no-Furby mode)
. "$(dirname "$0")/config.sh"; cd work; X=(0 278 588 902)
for i in $(seq 70); do grep -qs FURBYTEST logs/run$1.log && break; sleep 1; done; sleep 5
WAIT=8 ../tools/touch.sh o0 "121 1473 1180 1473 0.8" >/dev/null; WAIT=6 ../tools/touch.sh o1 "588 1600 588 1600 0.15" >/dev/null
WAIT=6 ../tools/touch.sh o2 "${X[$2]} 1693 ${X[$2]} 1693 0.15" >/dev/null; WAIT=9 ../tools/touch.sh o3 "340 1590 340 1590 0.15"
