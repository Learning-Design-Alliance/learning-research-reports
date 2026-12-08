# Flight aggregates for release learning-model-2026

**Asked.** Which of the three test flights' aggregate outputs can ship with the version 1 release of the learning
model (research/article/an-open-learning-model-specification.md, Sections 4.7 and 5.4, Table 6), and in what form?

**Done.** `flight_aggregates.py build` copies the five committed aggregate outputs of the flights (flight 1 on Bridge to
Algebra 2006-07 and its harness counts; flight 1 re-flown on Algebra I 2006-07 half A; flight 2 on half B, primary and
secondary rivals) into `out/`. No value is recomputed, rounded or renamed. Each output records the SHA-256 of its
source file and the paths removed. `verify` rebuilds them and compares byte for byte.

**Came back.** Five files. Four paths are removed from the secondaries' file alone (`/states/E0`, `/states/E5`,
`/rivals/E0`, `/rivals/E5`): two arms that are not E3's, which the maintainer left out of version 1 (R0720, 29 Nov 2026;
they had been masked on 20 Nov under R0553 and unmasked on 28 Nov under R0716). In flight 1's, the re-flight's and
flight 2's primary outputs the key E0 names E3's prior-only arm (predictions from the calibration alone, never updated
by the learner's answers), which is kept.

| file | from | flight |
| --- | --- | --- |
| `out/flight1-bridge06.json` | `studies/measurement/flight1-bridge06/out/flight1.json` | flight 1 |
| `out/flight1-bridge06-harness.json` | `studies/measurement/flight1-bridge06/out/harness.json` | flight 1's counts |
| `out/reflight-algebra0607-halfA.json` | `studies/simulation/whole-model/out/reflight-RESULT.json` | flight 1, re-flown |
| `out/flight2-algebra0607-halfB.json` | `studies/simulation/whole-model/out/flight2-RESULT.json` | flight 2 |
| `out/flight2-algebra0607-halfB-secondaries.json` | `studies/simulation/whole-model/out/flight2-secondaries-RESULT.json` | flight 2, rivals |

**Reads no corpus.** The inputs are aggregates already committed (per-fold and per-slice statistics). The corpora behind
them are the KDD Cup 2010 files (data/data-sources.json: `kddcup2010-bridge06`, `kddcup2010-algebra0607`), which are
not redistributed.

**Note on flight 2's raw keys.** In `flight2-algebra0607-halfB.json` the scorer's raw fields (`flight`,
`next_answers.*.string`) still read "FLIGHT 1 ..." because they are the scorer's values before the registered rename;
the registered output is `strings.*`, which reads "FLIGHT 2 ...". Quote only `strings.*`.

Memory read: MEMORY.md
