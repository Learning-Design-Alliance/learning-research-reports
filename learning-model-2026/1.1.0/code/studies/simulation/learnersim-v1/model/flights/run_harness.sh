#!/bin/sh
# The harness only (Amendment 1 C5): builds the row cache, then the ten main-variant fits and the ten no10 fits on
# $FLIGHT1_WORKERS workers (default 3, one core each), then --harness. Resume-safe: finished jobs are skipped.
: "${KDD_BRIDGE06:?set KDD_BRIDGE06}"; : "${FLIGHT1_SCRATCH:?set FLIGHT1_SCRATCH}"
W="${FLIGHT1_WORKERS:-3}"
mkdir -p "$FLIGHT1_SCRATCH/logs" "$FLIGHT1_SCRATCH/jobs"
cd "$(dirname "$0")"
[ -f "$FLIGHT1_SCRATCH/rows-main.npz" ] || python3 flight1_bridge06.py --rows > "$FLIGHT1_SCRATCH/logs/rows.log" 2>&1
J=""
for v in main no10; do for m in Best-LR IRT; do for f in 0 1 2 3 4; do J="$J harness:$v:$m:$f"; done; done; done
nohup sh -c "echo $J | tr ' ' '\n' | xargs -P $W -I{} sh -c 'python3 flight1_bridge06.py --job {} >> \"$FLIGHT1_SCRATCH/logs/\$(echo {} | tr : -).log\" 2>&1'; python3 flight1_bridge06.py --harness >> \"$FLIGHT1_SCRATCH/logs/harness.log\" 2>&1" > "$FLIGHT1_SCRATCH/logs/queue.log" 2>&1 &
echo "started harness queue pid $! ; logs $FLIGHT1_SCRATCH/logs"
