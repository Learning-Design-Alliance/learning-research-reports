# The test flights: the scripts that ran and scored them

The model's three test flights (flight 1 on KDD Cup 2010 Bridge to Algebra 2006-07, the re-flight on Algebra I
2006-07 half A, flight 2 on Algebra I 2006-07 half B; `model/flight.yaml`, `flights`) were run and scored by scripts
written in the programme's research repository. This folder holds those scripts, copied here on 28 Nov 2026 so that a
reader can rerun the flights from public code and the KDD Cup files alone. Flight 2's own driver and scorer were
already here (`model/flight2.py`, `model/score_flight2.py`); they import the files below.

No corpus is in this repository. The KDD Cup 2010 files are DataShop data (research use, no redistribution): a reader
obtains them from DataShop under its terms and points `$KDD_BRIDGE06` and `$KDD_ALGEBRA0607` at them. The scripts check
each file's size and MD5 before reading it (`reflight.FILE_ID`). Per-row data and predictions stay in the scratch
folders the variables below name; only aggregates are written.

| file | what it is | flight |
|---|---|---|
| `flight1_bridge06.py` | flight 1: counts, row cache, harness (IRT, Best-LR), E3 jobs, floor, analysis | flight 1 |
| `kt_check.py` | the Gervet et al. (2020) harness: encoding, folds, nested C | all |
| `dry_flight.py` | metrics (AUC, calibration, learner bootstrap, false mastery) and E3's forgetting variants | all |
| `retention_v2.py` | the retention statistic (version 3, ported to KDD row kinds) and its summary | all |
| `flown_forgetting.py` | E3's forgetting term as flown, as laws for `estimator.set_forgetting` | all |
| `reflight.py` | the re-flight's driver: load, jobs, manifest, gates, H0 | re-flight |
| `score_reflight.py` | the re-flight's scorer | re-flight (and flight 2, which calls it) |
| `reflight_rehearsal.py` | the loader's rehearsal on spent bridge06 (M6), and the AUC helper H0 uses | re-flight |
| `reflight_floor_v3_rehearsal.py`, `reflight_floor_v3_longbins.py` | the floor rule version 3 and its long gap bins | flight 2 (called by its scorer) |
| `flight2_secondaries.py` | the scoring of flight 2's secondary rivals | flight 2 |
| `run_harness.sh`, `run_rest.sh`, `run_analyse.sh` | flight 1's queues as flown | flight 1 |

## What changed in the copy

The registered logic and every verdict string are as flown. Three kinds of change were made, and nothing else.

**E0 here is E3's prior-only arm.** In flight 1, the re-flight and flight 2's primary
reading, E0 is the prior-only arm of E3's own model: it predicts each answer from the calibrated component means and
item parameters of the same calibration, and is never updated by the learner's answers (`flight1_bridge06.run_e3`,
`dry_flight.job_est`, `preflight2.run_e3`). It is computed as it flew, beside E1 (BKT) and E2 (Elo) from the same
calibration.

1. **Two secondary rivals are left out.** Flight 2's secondaries scored two rivals the release does not publish; they
   are left out of `flight2_secondaries.py`'s roster and registered predictions. Nothing else read them.
2. **E3 is `model/estimator.py`.** The flights ran E3 from the programme's study copies of the estimator, its item
   calibration and its filter step; the copies here call `model/estimator.py` and `model/e3_core.py`, with E3's
   forgetting term as flown installed from `flown_forgetting.py` (r = (1 + 0.1 t)^-0.5, t in days; `estimator.py`'s own
   default, ACT-R's law, came later). On synthetic answer logs the two give the same predictions bit for bit, for flight
   1's E3 in all three forgetting variants and for the re-flight's and flight 2's E3 (item pooling and the gap term).
3. **Paths and gates.** Outputs go to the scratch folders (`$FLIGHT1_SCRATCH`, `$FLIGHT1_OUT`, `$REFLIGHT_SCRATCH`), not
   to a study folder. The re-flight's gates read the programme's git history (its registration, review, code check and
   committed records), which this repository does not carry, so they cannot open on Algebra I here. `--reproduce` runs
   the spent half A the way the flown rehearsal ran spent bridge06: the gates hold as "spent corpus (reproduction)", the
   jobs are checked against the code as it is now (`reflight.PINNED` lists this repository's files), and H0 must still
   pass before the scorer reads. Flight 2's gates are unchanged and stay shut here; half B has been read once.

Not ported: the training of flight 2's secondary rivals (eleven knowledge-tracing models fitted through the
state-estimator benchmark's code, in process and on rented machines, with a sealed transport) and flight 2's roster
safeguard (G14), which runs that benchmark's code. The benchmark is a separate release. `flight2_secondaries.py` keeps
what turns a rival's predictions into its registered line, with the registered predictions and the scoring self-test.

## Rerunning

Flight 1 (about 10 core-hours; one core and about 1 GB per job):

    export KDD_BRIDGE06=<file> FLIGHT1_SCRATCH=<dir> FLIGHT1_OUT=<dir>/out
    python3 flight1_bridge06.py --rows && python3 flight1_bridge06.py --counts
    # every job of run_harness.sh and run_rest.sh (each: python3 flight1_bridge06.py --job <job>), then
    python3 flight1_bridge06.py --harness
    python3 flight1_bridge06.py --floor --version 1 && python3 flight1_bridge06.py --floor --version 2
    python3 flight1_bridge06.py --analyse --version 2

The re-flight (about 6 core-hours), after flight 1:

    export KDD_ALGEBRA0607=<file> KDD_BRIDGE06=<file> REFLIGHT_SCRATCH=<dir> FLIGHT1_SCRATCH=<flight 1's> FLIGHT1_OUT=<...>
    python3 reflight.py --reproduce --h0 --workers 2
    python3 reflight.py --reproduce --corpus algebra0607 --run --workers 2
    python3 score_reflight.py --reproduce          # writes $REFLIGHT_SCRATCH/records/reflight-RESULT.json
    python3 score_reflight.py --selftest-flight1   # the scorer's path on flight 1's outputs

Flight 2's scorer on the spent runs (from `model/`, with `LDA_SCRATCH_DIR` the folder holding `reflight/`):

    python3 score_flight2.py --selftest-flight1 --selftest-reflight --selftest-rename --selftest-units --selftest-sealed
    python3 flights/flight2_secondaries.py --selftest

## How a rerun is checked

`compare_aggregate.py <rerun.json> <published aggregate.json>` compares a rerun's output with the flight's published
aggregate (the version 1 release ships one per flight, less the two secondary rivals above, with the removed paths
listed):
every leaf must be equal, except the fields that record the run rather than its result (wall-clock times and dates,
code hashes, and the re-flight's gate reasons). The release's `reproduce.py` runs it in its `flight-reruns` step, and
its `REPRODUCE.md` records the reproduction made when the release was assembled.

The scripts were compared with the copies that flew (SHA-256 of each source below) by their syntax trees, docstrings
blanked: the functions that differ are the ones listed under "What changed" (the secondaries' roster and
predictions; `set_retention`; the E0 lines' filter
module, the flown study copy `gstate` imported as `model/e3_core.py`; the output and record paths; the gates'
reproduction mode; `PINNED`) and nothing else.

| file here | SHA-256 of the copy that flew |
|---|---|
| `flight1_bridge06.py` | 86f0919073a9dbb311fbd3e402f0932be844869d8dba9d28d23fde3aa21428fb |
| `kt_check.py` | 40379fff754a57866c922e7f7780376510f1ac9ebad9e40e51c65911ea21567d |
| `dry_flight.py` | ac79cb17724865dd5cea93018742996b32fae16c4e2d459fafbc10107a0f4331 |
| `retention_v2.py` | 992aa5e9d24cf793c6802ef324b4ff95d2d521ceacac727f6c9af804eafec9a8 |
| `reflight.py` | 777158a22cab01bb2f055e45d672013768e62e381706fd1136e0e8768c0ed073 |
| `score_reflight.py` | ca462e3e0f087cb9bfaa26d3f50daff500953beceb45155cf7024b191df3ed87 |
| `reflight_rehearsal.py` | e515232b893ca2adb00e3d2430b01e98a444d0a43c472967d2a8b2d506cb713a |
| `reflight_floor_v3_rehearsal.py` | f34f4fc018cd88bfef8aaaf63643d7c2eae52dda83a03d6568c10841ba527c7f |
| `reflight_floor_v3_longbins.py` | 77f48fcfba42efa3537c81f3d293fa71707c1e2c577aeea0ec503d5dd921909d |
| `flight2_secondaries.py` (its scoring part) | 7efad1fa44f3361cceda09848f012e39a811f4df14f7bc37284b30497166a8f2 |
