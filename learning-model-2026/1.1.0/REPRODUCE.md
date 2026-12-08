# Reproducing release learning-model-2026

Everything the article prints comes from the simulator, LearnerSim, in its public repository
(<https://github.com/Learning-Design-Alliance/LearnerSim>), from the three test flights' aggregate outputs, or
from the aggregates of the state estimation model's fits under the knowledge-tracing benchmark's protocol.
It can be checked in three ways, from the least to the most effort.

1. **The notebooks** (`notebooks/`, also downloadable from the report) recompute the numbers of each research question
   from the outputs in the code package (`code/`). They need Python 3.9 or later and no data. Run them from the
   unzipped release or its `notebooks/` folder, or set `RELEASE_DIR`.
2. **`python3 reproduce.py`** runs the quick and the minutes-long steps: it checks the published copies of the
   simulator's files and the flight aggregates against their hashes, reruns the registry checks that give Table 2 and
   the settings and target counts, rebuilds the per-component appendix, and runs the simulator's fast tier, which
   checks that the release base is the simulator's default and reproduces its reference statistics.
   It also runs the first four stages of the world ensemble (`world-ensemble-quick`), which take the ensemble's frozen
   copy of the simulator and check it.
3. **`python3 reproduce.py --long`** also reruns the five simulator analyses that take hours: the final calibration,
   the fingerprints and held-out read, the rival sort, the design advice and the world ensemble, and, when the reader
   supplies the KDD Cup 2010 files, the reruns of flight 1 and the re-flight (`flight-reruns`).

**The simulator.** Every simulator step checks out LearnerSim at the commit the release file records
(`1.1.0.yaml`, `analyses:`) in a temporary worktree, runs the analysis there exactly as recorded, and compares each
file it writes, byte for byte, with the copy in `code/studies/simulation/learnersim-v1/` (the same path as in
LearnerSim; `FILES.tsv` there gives each copy's commit and SHA-256). Give it a clone with `--ls <dir>` or
`LS_DIR`; otherwise it clones the repository. Install the pinned packages first:
`python3 -m pip install -r model/requirements.txt` in the clone (Python 3.13, numpy 2.4.6, scipy 1.17.1, PyYAML 6.0.3,
pandas 3.0.5). Every run sets `OMP_NUM_THREADS=1`. The simulator reads no data, so no corpus is needed.

**The flights.** The three flights read the KDD Cup 2010 files, which PSLC DataShop's terms do not allow us to
redistribute (a reader can obtain them with a DataShop account; the release file gives their location and SHA-256).
The scripts that ran and scored them are in LearnerSim, ported from the scripts that flew
(`model/flights/`, whose README says what changed: E3 is the
simulator's `model/estimator.py` with the forgetting term that flew, and the re-flight's gates, which read the
programme's git records, give way to a reproduction mode for the spent half A). The `flights` step checks the
published aggregates (`code/studies/simulation/flight-aggregates/out/`) against the hashes in the release file. The
`flight-reruns` step, given `KDD_BRIDGE06` and `KDD_ALGEBRA0607`, reruns flight 1 and the re-flight from
LearnerSim at the recorded commit, compares each output with its published aggregate leaf by leaf
(`model/flights/compare_aggregate.py`; the run's own times, code hashes and gate reasons are not compared), and runs
flight 2's scorer on the two spent runs (its flight 1 and re-flight self-tests). It takes about 16 core-hours, with
`FLIGHT_WORKERS` (default 2) jobs at once of about 1 GB each. Flight 2 read its held-out half once and its scorer
refuses a second read, so flight 2's reading itself is not rerun, and its secondary rivals were trained through the
knowledge-tracing benchmark's code, which is not in LearnerSim. Each aggregate records the SHA-256 of the file
it came from and the paths removed: none, except two arms of flight 2's secondaries that are neither E3's nor a
published model, which this release leaves out (keys E0 and E5 of that file). In flight 1's, the re-flight's and
flight 2's primary outputs the key E0 names E3's prior-only arm, which the scripts compute.

**E3 under the benchmark's protocol.** Tables 7 and 8 set E3, as flown in flight 2, beside the published rows of the
knowledge-tracing benchmark (release knowledge-tracing-benchmark-2026). E3's fits ran in that benchmark's harness, which
is not in the code package, so they are not rerun here. Their aggregates
(`code/studies/models/e3-benchmark-protocol/out/e3a12-benchmark.json`) were computed from the benchmark's per-job
records by `e3_benchmark_protocol.py`, with the benchmark's own collector (`rivals/collect.py`), in the way the
benchmark computes its published rows; the `e3-benchmark` step checks them against the hash in the release file, and
the `rq4-flights` notebook recomputes the printed cells from them. The per-job records do not ship, so the aggregates
can be checked but not rebuilt.

**Development records.** Some disclosures in Section 7.3 print readings made before version 1 with the program's
development simulator. The records behind Disclosures 4, 14, 22, 24 (the systematic share of wrong answers), 28 and 31
ship as aggregates under `code/studies/simulation/whole-model/`, each with the script that wrote it and that states its
registered rule. The development simulator is not packaged, so no step reruns them; `code/SHA256SUMS` covers them.

The cost column gives each step's run time. `reproduce.py --list` prints the same three classes under its own names:
`quick` for the steps listed here as seconds, `minutes` and `hours`.

| step | reproduces | analysis | cost | compared |
| --- | --- | --- | --- | --- |
| `copies` | the published copies of the simulator's files | all | seconds | `FILES.tsv` hashes |
| `registries` | Table 2; the settings counts (Section 5.1); the target counts (Section 4.3) | `registries` | seconds | the printed counts in the checks' output |
| `fast-tier` | the release base B1 is the simulator's default and reproduces its reference (Section 4.4) | `fast-tier` | minutes | its BASE, IDENTITY, PLANTS, RULE and TARGETS checks |
| `component-appendix` | the appendix of process-model entries | `component-appendix` | seconds | `model/out/release/component-appendix.md` |
| `final-calibration` | the tuned rows on B1 (Section 5.2), Table 3, the verdict KEEP B1 | `final-calibration` | hours | `model/diag/out/final-calibration/stage-{s,j,c}.{json,md}` |
| `fingerprints` | the fingerprints and the held-out read (Section 5.2) | `fingerprints` | hours | `model/out/discrimination-v2/result-v4.json`, `heldout-v4.{json,md}` |
| `rival-sort` | the rival sort (Section 5.3) | `rival-sort` | hours | `model/diag/out/row417/`, `row425/`, `row426/` `report.json` |
| `advice-b1` | Table 4 | `advice-b1` | hours | `model/diag/out/row26-b1/report.json` |
| `world-ensemble-quick` | the world ensemble's frozen copy of the simulator and its checks (Section 4.5) | `world-ensemble` (stages freeze, check, trace and corners) | minutes | `model/emulator/out/v6/check.json`, `trace.json` and `corners.json`; `freeze.json` is expected to differ and is reported |
| `world-ensemble` | Section 4.5 and Table 5 | `world-ensemble` (every stage) | hours | the outputs its stages write (`model/emulator/out/v6/`), with the machine's measurements and the checkout's paths set aside; NOT COMPARABLE where this machine sizes the design below 344 points |
| `flights` | flight 1, the re-flight and flight 2 (Section 5.4, Table 6) | `flight1`, `reflight`, `flight2`, `flight2-secondaries` | seconds | the hashes in the release file |
| `e3-benchmark` | E3's row of Tables 7 and 8 as flown (Section 5.4) | `e3-benchmark-protocol` | seconds | the hash in the release file |
| `e3v1-edmcup` | version 1's form of E3 in Tables 7 and 8 and Figure 3 (Section 5.4) | `e3v1-edmcup` | seconds | the hash in the release file; then `collect.py` rebuilds the aggregate from the shipped per-job records, compared byte for byte |
| `release-1-1-0-reread` | the tuned readouts and the known-answer battery on the 1.1.0 release base (Section 5.2, Table 3) | `release-1-1-0-reread` | hours | `studies/simulation/release-1-1-0-reread/out/stage-c-b1-1.1.0.json`, byte for byte, from `reread.py run` and `report` on a copy of `code/` with LearnerSim at e136119 (whose release base, digest `c6e49e9e1f3fa037`, is the one 650ff54 holds); its jobs resume from `REREAD_SCRATCH` after a stop |
| `pi-band-recount` | Table 3d, the 1.1.0 base's scored tuned findings under prediction-interval bands (Section 5.2); and the earlier recount of version 1's readings | `pi-band-recount` | seconds | `out/recount-1.1.0-base.json` (with `--stage-c`, the 1.1.0 base's readings) and `out/recount.json`, byte for byte, from a run on a copy of `code/` with a LearnerSim clone |
| `table3b-rescore` | Tables 3b and 3c and the counts of the revised target registry (Sections 4.3 and 5.2), and the comparison of both bases' readings on the registry at e136119 | `table3b-rescore` | minutes | `rescore-3b3c-1.1.0-650ff54.json`, `rescore-3b3c-1.1.0.json` and `rescore-3b3c-v1readings-e136119.json` (in `studies/simulation/release-1-1-0-reread/out/`), byte for byte, from runs on a copy of `code/` with a LearnerSim clone holding commits 650ff54 and e136119 |
| `d0072-rows` | the tuned target MF_longgap_drop's source estimate, band and spent-seed mean (Abstract, Changes in version 1.1.0, Section 7.2) | `d0072-rows` | seconds | `studies/simulation/whole-model/out/release-next/d0072-rows.json`, byte for byte, from LearnerSim D0072 at 650ff54 |
| `flight-reruns` | flight 1 and the re-flight, and flight 2's scorer on their spent runs (Section 5.4, Table 6) | `flight1`, `reflight`, `flight2` | hours | the published aggregates, leaf by leaf; flight 2's scorer self-tests |

The long steps run through the simulator's lab, which writes the commit of the checkout it ran in into each output's
top-level `commit` field. A rerun at 0119d08 therefore records 0119d08 where the published output records the
development commit it ran at; `reproduce.py` compares such an output with that one field set aside, says so in its
MATCH line, and requires every other value to agree.

**The world ensemble's frozen copy.** The ensemble runs every simulation on a frozen copy of 22 simulator files, which
its first stage, `freeze`, writes into the scratch folder and records in `freeze.json` (each file's SHA-256 and the
commit). The run took that copy with `git show` at the stage C commit of the development history (1bc0d35), which
LearnerSim does not hold. At 0119d08 `freeze` copies the files from the clone's own working tree instead, so the
ensemble runs from LearnerSim alone. The two copies are equivalent: 18 files are byte-identical, `model/world.py`
only adds switches whose defaults are off, and `model/evaluator/compile.py` and `levers.yaml` read the same 35
evidence levels from `model/evaluator/levels.yaml`, which takes the place of the development repository's board file
in the copy. A rerun's `freeze.json` therefore differs from the published one by design (its commit, a `source`
field, the copy's path, `levels.yaml` in place of the board file, and the hashes of those three files), and
`reproduce.py` reports the differences rather than failing on them. That the copies are equivalent is shown by the
stages that test the copy: `world-ensemble-quick` runs `freeze`, `check` (the narrow entry point against the full
simulator, bit for bit, at two configurations), `trace` (every file a job opens comes from the copy, except the emulator's two helper modules, as below) and `corners`
(the input map and 264 builds of the world from the copy), and compares `check.json`, `trace.json` and `corners.json`
with the published ones. Two kinds of value are set aside, as the published files were written: `check.json` records
each job's wall-clock seconds, which are not compared; and `trace.json` lists the files a job opened from the
repository, which a rerun writes as absolute paths in its checkout and the published file records relative to the
repository root, so the rerun's paths are made relative to the checkout before comparing. The same comparison applies
to those three files in the full `world-ensemble` step, which reruns every stage, with each run stage's job-launching
deadline raised (`EMU4_HOURS`) so that it finishes in one pass where the published run ran in chunks. It compares the
files the stages write: `computed-in.json`, `design.json`, `floor.json`, `match.json`, `worlds.json` and `emulator.json`
besides the three above. Four published files are not compared after a rerun, because no stage writes them as published:
`freeze.json` (reported, as above); `placement.json`, the placement table committed by hand before the run;
`summary.json`, a summary of `emulator.json` made after the run; and `runs.json`, compacted after the run (a note added,
and the design and validation rows' unit-cube inputs removed). The `copies` step checks those against their published
hashes. In the files compared, the machine's measurements are set aside: the measured timings and planned hours in
`design.json`, and in `emulator.json` its timings and its copies of the freeze and check records. The `plan` stage sizes
the design from the measured job times: the published run fitted the full 344 points in its registered budget. On a
machine too slow to do the same, the design is cut and every later output differs for that reason alone, so the step
reports NOT COMPARABLE instead of a difference; below 176 points the stage stops, and the step reports FAILED. The full
ensemble needs about 10 to 11 hours at three workers on a machine like the one that ran it (the published placement
table estimates 10.9, and the design plans 10.5).

`trace.json` also lists the two helper modules of the emulator that a job loads from the repository rather than the
copy, as the published file does; and its compiled-file names carry the Python version (`cpython-313`), so the
comparison needs the pinned Python 3.13.

`reproduce.py --list` prints the steps. `reproduce.py --only <step> ...` runs the named steps, the long ones included.
A step whose inputs are absent is SKIPPED, not failed. The long steps' times and memory are in each script's
docstring (its placement table); the design advice is about 45 minutes on three workers, and the final calibration's
stage J alone about three hours on four.

**Code checksums.** `code/SHA256SUMS` hashes each file as it is shipped. A packaged Markdown, YAML or text
file may carry one header-comment line its source does not; `reproduce.py` ignores that line when it compares a copy
with its source.

The drafting agent ran `copies`, `registries`, `component-appendix`, `fast-tier` and `flights` from a copy of this
folder alone, with a local clone of the simulator's development repository, on 28 Nov 2026: each read MATCH (`fast-tier` in 3 minutes 19
seconds on four cores, the others in seconds). `copies`, `registries`, `component-appendix` and `flights` were run again
at that repository's v1.0.0 tag (c79d80f) and read MATCH. The long steps were not rerun end to end for this release;
each output was produced once by its own registered run, and is unchanged at 0119d08. At f95eea9 in LearnerSim (29 Nov 2026, the
correction agent, from this folder with a local clone), `copies`, `registries`, `fast-tier`, `component-appendix`,
`flights` and `e3-benchmark` read MATCH; the world ensemble could not run there, because its `freeze` stage copied the
release base from the stage C commit of the development history, which LearnerSim does not hold. At 0119d08, where
`freeze` copies from the repository's own files (30 Nov 2026, the correction agent, from a copy of this folder with a
local clone), `copies`, `registries`, `fast-tier`,
`component-appendix`, `world-ensemble-quick`, `flights`, `e3-benchmark` and `e3v1-edmcup` read MATCH. In
`world-ensemble-quick`, `corners.json` was byte-identical, `check.json` equal but for the jobs' wall-clock seconds
(24/24 bit-identical at both configurations, as published), `trace.json` equal once its paths were made relative, and
`freeze.json` differed as expected (its commit and `source`; `levels.yaml` in place of the board file; `world.py`,
`compile.py` and `levers.yaml` with other hashes; 18 of 22 hashes equal). The stages after `corners` were not rerun.

The 1.1.0 base's known limitations (Section 7.2) rest on the consolidation study
(`code/studies/simulation/consolidation/`) and the one-day-referenced retention band
(`code/studies/models/e3-gap-decomposition/out/bands-1d.json`). They are shipped as records and are not rerun by
`reproduce.py`: the study ran on rented machines on a development branch of LearnerSim (`consolidation`, commits
e412139 and 5cb9afa) with helper studies that are not packaged, and the band reads four tutor corpora that are not
redistributed (Table 1 of the article says where each can be obtained). The article reads only the study's arm BASE, the 1.1.0
base with the candidate repair's switch off. Its other arms were read before two fixes to that switch's rules in
LearnerSim (pull requests 445 and 446) and are superseded; the article reports none of them.

The numbers the article gives for the tuned target MF_longgap_drop (the source's estimate, its band and the 1.1.0
base's mean on spent seeds 0-3) are LearnerSim decision D0072's. The `d0072-rows` step reads D0072 at 650ff54 from a
LearnerSim clone (`studies/simulation/whole-model/out/release-next/d0072_rows.py`) and compares its JSON with the
shipped `d0072-rows.json` byte for byte; it runs no simulation.

The drafting agent's rerun of the flights from `model/flights/` (28 Nov 2026; not an independent reproduction):
flight 1 and the re-flight reproduced in full. `compare_aggregate.py` read EQUAL for `flight1-bridge06.json` (1,846
leaves), `flight1-bridge06-harness.json` (98) and `reflight-algebra0607-halfA.json` (1,253); flight 1's harness and
counts files were byte-identical to the flown ones and its floor file equal but for its date; the re-flight's half-A
cache had the flown MD5, H0 read PASS, and its strings are the flown ones. Flight 2's scorer read PASS on both spent
runs (`--selftest-flight1`; `--selftest-reflight`, 34 values). One setting matters for the last digits: the
re-flight's scorer ran with four BLAS threads, and with one its logistic recalibration slopes and intercepts differ
from the flown ones by up to 1.6e-10 relative (64 leaves; nothing else, and no string); `flight-reruns` sets four
threads for that scorer. The re-flight's jobs ran at the development repository's 7c300fc and were scored there, because its
read-open checks every job against the code that scores it; from 7c300fc to ce908a4 only the H0 and M6 loader calls
changed (H0 was rerun at ce908a4 and passed). That rerun was made before E0, the prior-only arm of E3's model, was
restored to the scripts and to the aggregates, so its leaf counts exclude E0.

After E0 was restored (83ad851 in the development repository, the tag candidate before c79d80f, which changed only the explorer and the appendix's wording; 29 Nov 2026, the correction agent, not an independent
reproduction): flight 1's five E3 jobs were rerun on Bridge to Algebra 2006-07 from the restored scripts (the other jobs of the
earlier rerun kept), and `--analyse --version 2` gave an output that `compare_aggregate.py` read EQUAL to the published
`flight1-bridge06.json` on all 2,044 leaves, E0's included. The re-flight's five E3 folds were run again on the spent
half A through the restored `preflight2.run_e3`: E3's predictions were identical to those of the re-flight's run above,
and E0's AUC and calibration on all answers, *U* and *U*-strict equal to the published values. The re-flight's full
`flight-reruns` path was not run again after the change. On synthetic answer logs, every output of flight 1's
`run_e3` and of `preflight2.run_e3` (E0, BKT, Elo, E3 and the mastery claims) equals the flown copies' bit for bit.
