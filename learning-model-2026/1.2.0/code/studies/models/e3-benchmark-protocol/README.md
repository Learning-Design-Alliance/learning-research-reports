# E3 under the knowledge-tracing benchmark's protocol (release learning-model-2026)

**Asked.** Where can a reader recompute the numbers that Tables 7 and 8 of
`research/article/an-open-learning-model-specification.md` (Section 5.4) print for E3 as flown in flight 2 (E3-A12),
beside the published rows of release knowledge-tracing-benchmark-2026? Reproduction 1 (O1) found that no shipped file
held them: they lived in the benchmark's per-job aggregates and in a per-rival table that also carries the two masked
benchmark arms (E0 and E5; R0553), which could not ship.

**Done.** `e3_benchmark_protocol.py build` collects E3-A12's committed per-job aggregates with the benchmark's own
collector (`studies/models/state-estimator-benchmark/rivals/collect.py`, its model list narrowed to E3-A12, so its
counting rules hold) and computes what the benchmark's `rivals/tables.py` computes for every published row: the mean
AUC over the five learner folds of the all-learner fits with its lowest and highest fold, the mean log loss, and each
thinning regime's mean AUC and its difference from the all-learner mean. It adds E3-A12's five F1 prediction floors
under the benchmark's Amendment 6, with the limit the EDM Cup lane records. It checks every all-learner mean against
the per-rival table and stops on a difference. `verify` rebuilds the output and compares it byte for byte.

**Came back.** `out/e3a12-benchmark.json`: 70 scored fits on each corpus (5 all-learner, 5 at 25%, 25 at 10%, 25 at
2%, 5 each with histories cut to 50 and 20 answers) and five floors, all PASS.

| corpus | AUC, mean [lowest, highest fold] | log loss | 25% | 2% | first 20 answers |
| --- | --- | --- | --- | --- | --- |
| Algebra I 2006-07, half A | 0.8027 [0.7996, 0.8053] | 0.414 | −0.026 | −0.097 | −0.121 |
| Bridge to Algebra 2006-07 | 0.8008 [0.7978, 0.8031] | 0.364 | −0.026 | −0.080 | −0.091 |
| EDM Cup 2023 | 0.8320 [0.8288, 0.8352] | 0.454 | −0.014 | −0.060 | −0.047 |

The thinning columns are the change in mean AUC from the all-learner fits. The EDM Cup floors ran on a local route
whose equivalence with the rented machines on synthetic fits is not established (Amendment 6, section 4), and the
output carries that limit.

**Reads no corpus.** Every input is a committed aggregate over one fold's test learners; no learner, row or prediction
is read or written. The corpora behind them are KDD Cup 2010 Algebra I 2006-07 half A and Bridge to Algebra 2006-07
and EDM Cup 2023 (`data/data-sources.json`: `kddcup2010-algebra0607`, `kddcup2010-bridge06`, `edmcup2023`); none is
redistributed.

Memory read: MEMORY.md
