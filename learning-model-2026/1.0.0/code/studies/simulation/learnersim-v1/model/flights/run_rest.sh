#!/bin/sh
# Stage 2 of flight 1 (after HARNESS PASS; main session's go, 5 Nov): the E3 jobs (cur, none, fast x 5 folds), the six
# floor worlds and E3 on the three null worlds, then `--floor --version 1`. Stops there: the floor's verdict decides
# whether a version 2+ is written (Amendment 1 C4) before `--analyse` (run_analyse.sh). Resume-safe: each job writes
# $FLIGHT1_SCRATCH/jobs/<job>.json when done and is skipped on a re-run. Detached: setsid nohup.
: "${KDD_BRIDGE06:?set KDD_BRIDGE06}"; : "${FLIGHT1_SCRATCH:?set FLIGHT1_SCRATCH}"
W="${FLIGHT1_WORKERS:-3}"
mkdir -p "$FLIGHT1_SCRATCH/logs" "$FLIGHT1_SCRATCH/jobs"
cd "$(dirname "$0")"
J=""
for v in cur none fast; do for f in 0 1 2 3 4; do J="$J est:$v:$f"; done; done
for w in null-a null-b null-c phi0.15 phi0.3 phi0.6; do J="$J floor-world:$w"; done
for w in null-a null-b null-c; do for f in 0 1 2 3 4; do J="$J floor-est:$w:$f"; done; done
setsid nohup sh -c "echo $J | tr ' ' '\n' | xargs -P $W -I{} sh -c 'python3 flight1_bridge06.py --job {} >> \"$FLIGHT1_SCRATCH/logs/\$(echo {} | tr : -).log\" 2>&1'; python3 flight1_bridge06.py --floor --version 1 >> \"$FLIGHT1_SCRATCH/logs/floor.log\" 2>&1" > "$FLIGHT1_SCRATCH/logs/rest-queue.log" 2>&1 < /dev/null &
echo "started stage-2 queue; logs $FLIGHT1_SCRATCH/logs"
