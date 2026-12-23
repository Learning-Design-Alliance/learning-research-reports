# Placement table (written before the run; stages J and C are expected to exceed an hour)

Registration: `diag/final_calibration.py`. Device: this machine (4 cores, 15 GB; the bash cgroup's memory limit is
9223372036854771712, i.e. none, so the host's 15 GB binds). No other study shares the cores. Nice 10, 4 workers. A
CPU-bound numpy job gains nothing from a GPU, and rented machines clone only the private research repository (no route to
this repository), so every job is local; $0 of the rented-compute cap is spent.

Times "smoke" were measured on 26 Nov on this machine, one job of each readout run 5 at once (so slightly high), at
seed 0 on the current base (code test; no value read).

| job | count | time per job | peak memory | source | device | limit |
|---|---|---|---|---|---|---|
| W412 (row 412's world, N 1500, 180 days) | stage S: 5 cells x 10 (+1 secant cell); stage C: 2 x 10 (+ up to 4 x 10 re-solve) | 41.6 s | 247 MB | smoke | local | 15 GB, 4 cores |
| TGT (C2 rows, N 1500) | J: 64 + 8 + 1; C: 4 | 217.6 s | about 700 MB (row 408 record) | smoke | local | same |
| PAT (patterns.main, N 1500) | J: 64 + 8 + 1; C: 4 | 390.7 s (305 s alone, row 408) | 1287 MB | smoke | local | same |
| W423 (row 414's world, 180 days, N 1500, pooled rNG) | J: 64 + 8 + 1; C: 20 + 12 | 65.5 s | 444 MB | smoke | local | same |
| KA (known-answer battery, N 400) | C: 2 x 10; B: 7 x 10 | 29.9 s | about 150 MB (row 408 record) | smoke | local | same |

PROJECTION: stage S about 2,500 core-s (10 min). Stage J 73 x (218 + 391 + 66) = about 49,000 core-s, about 3.4 h on 4
workers. Stage C about 5,500 core-s (25 min). Stage B about 2,100 core-s. Peak memory 4 x 1.3 GB against 15 GB.
Launch: `CAL_SCRATCH=<scratch> python3 diag/final_calibration.py <stage>-run`, detached (setsid), with a tracked watcher
(`while pgrep -f "final_calibration.py <stage>-run"; do sleep 120; done`, timeout 7200000, restarted at its limit until
the driver ends). Resumable: clone_lab's per-job records are the checkpoint; a restarted driver skips what is done.
