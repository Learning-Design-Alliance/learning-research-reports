#!/bin/sh
# Stage 3, once: --analyse (refuses if out/flight1.json exists or the harness did not pass). Detached.
: "${FLIGHT1_SCRATCH:?set FLIGHT1_SCRATCH}"; V="${1:-1}"
cd "$(dirname "$0")"
setsid nohup python3 flight1_bridge06.py --analyse --version "$V" >> "$FLIGHT1_SCRATCH/logs/analyse.log" 2>&1 < /dev/null &
echo "started analyse (version $V); log $FLIGHT1_SCRATCH/logs/analyse.log"
