# Placement, Amendment 4 (the release fingerprints on the final base; written before the run)

150 patterns.py runs at N 1500 (base seeds 0-9, 28 arms x seeds 0-4), one job each. Measured: a patterns.main job at N
1500 on this machine took 390.7 s with five jobs at once and 1287 MB peak (diag/out/final-calibration/PLACEMENT.md,
smoke of 26 Nov), 305 s alone (row 408's record). Device: local, 4 cores, 15 GB (the bash cgroup sets no memory limit),
4 workers at nice 15: about 150 x 390 / 4 = 4.1 h, 4 x 1.3 GB peak. Rented machines clone only the private research
repository, so none is used; $0. Launched detached from a frozen copy (a git worktree at the pinned commit) with a
tracked watcher, restarted at its 2-hour limit until done; resumable from the per-run files.
