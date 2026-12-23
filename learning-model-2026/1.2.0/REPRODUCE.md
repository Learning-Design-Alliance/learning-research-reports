# Reproducing release learning-model-2026

The results the article prints come from the simulator, LearnerSim, in its public repository
(<https://github.com/Learning-Design-Alliance/LearnerSim>), from the three test flights' aggregate outputs, from the
aggregates of the state estimation model's fits under the knowledge-tracing benchmark's protocol, and from the
program's studies, some of them on tutor logs, that the study cards name. What the package holds can be checked in
three ways, from the least to the most effort.

1. **The notebooks** (`notebooks/`, also downloadable from the report) recompute printed numbers of RQ1, RQ2 and RQ4
   from the outputs in the code package (`code/`). They need Python 3.9 or later and no data. Run them from the
   unzipped release or its `notebooks/` folder, or set `RELEASE_DIR`.
2. **`python3 reproduce.py`** runs the quick and the minutes-long steps: it checks the published copies of the
   simulator's files and the flight aggregates against their hashes, reruns the registry checks that give the
   settings counts, rebuilds the per-component appendix, and runs the simulator's fast tier, which checks that the
   release base is the simulator's default and reproduces its reference statistics.
3. **`python3 reproduce.py --long`** also reruns the re-read of the final calibration's readouts on the 1.1.0 release
   base and, when the reader supplies the KDD Cup 2010 files, the reruns of flight 1 and the re-flight
   (`flight-reruns`).

**Version 1.2.0.** This version reports its results as study cards and the claims they bear on (the snapshot,
`cards-snapshot.json`, beside the release file). Each card names, where the study recorded them, its registration, its
script and its outputs. Five of version 1.1.0's analyses (the final calibration, the fingerprints and held-out read,
the rival sort, the design advice on version 1's base and the world ensemble) are cited in this version only as version
1.1.0's results. Their steps are in version 1.1.0's `reproduce.py`, which reruns them against that version's package at
LearnerSim 0119d08. This version's package copies LearnerSim's files at 320fc29, the head of the 1.2.0 release branch:
ba917a6, the release branch with every correction made before the release, including D0076's V8E_PHI_U .976, which
changes the release base's outputs, plus a correction to the text of D0076's record (254685d), Lean files under
`formal/` with a changelog line (LearnerSim #551, cd94c79), which change no copied file, and D0079 (LearnerSim #556),
which ends the last practice day before the evaluator's delayed checks and changes `model/world.py` (3ee7025), and the
component appendix regenerated after it (LearnerSim #558, 7741750), and comments reworded in `model/world.py` and one
Lean file, with the appendix's hash of `world.py` rebuilt and no line of code changed (LearnerSim #587, 320fc29). So
those steps are not repeated here.

**The simulator.** Every simulator step checks out LearnerSim at the commit the release file records
(`1.2.0.yaml`, `analyses:`; 320fc29, except the 1.2.0 re-read and the occasion check at 3ee7025, whose code 320fc29 holds, and the flights' scripts at 0119d08) in a temporary worktree, runs the analysis there exactly as recorded, and compares each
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

**The observability study (Section 5.4).** Its scripts, map and outputs ship under
`code/studies/simulation/knowledge-topology-lab/`. Its exact, symbolic and solver rows read neither data nor the
simulator. The `ktl-regress` step copies that folder and runs `regress.py --only map-rows c2-noise-sparsity
c3-paired-worlds dx fiber`, which reruns each row's scripts and compares every output with the shipped one
(integers and strings exactly, floating-point values within each bundle's stated tolerance, run times ignored). It
needs `sympy`, `scipy`, `numpy` and `z3-solver`, and takes about 15 minutes, most of it the C3 row on four cores.
The rows on the route of a correct answer and on claims (map rows R6a to R6e, the guessing join among them, from
`prov/`; R7 and R8, from `claim/`) are not rerun from the package: their scripts read aggregates of two other
studies of the program, fitted on corpora under terms of use, which the package does not include, so their outputs
ship as records, which `ktl-paper-values` checks against the printed values. The study's two registered verdicts
can be rerun as well: `ktl-fixtures` reruns the eight pilot bundles its registration names (`regress.py --only
pilot01 pilot02 pilot03 pilot04 pilot05 labs-05-10 mastery-series scope-followon`; their scripts and committed
outputs ship under `code/docs/notes/`) and passes when every bundle reproduces, the verdict FIXTURES REPRODUCE
(`out/regress-fixtures.json`); `ktl-calibration` runs `calibration_feasibility.py`, which re-reads rows C1, C2 and
C3 from their shipped exact outputs, and compares `out/calibration.json` byte for byte. Map row C1 (a
prerequisite's direction under a fixed order) is a symbolic result from another study's formal screen, recorded in
`out/calibration.json` and not rerun. The `ktl-paper-values` step runs `paper_values.py`, which reads the shipped
outputs, rounds each value the article prints once, and stops if any differs from the printed string; its output is
compared byte for byte. The observing-system simulation (`osse/`) ran at LearnerSim d8f9dce on the development
branch; the three simulator files it imports (`model/world.py`, `model/response.py`, `model/release_base.py`) are
byte-identical at cd94c79 (at 320fc29 `world.py` adds only D0079's `end_of_day`, which the simulation does not
call, and rewords a comment), and `python3 osse/osse.py fixture`, with `LEARNERSIM_MODEL` pointing at a clone's
`model/` at d8f9dce, reproduces its fixture (at cd94c79 it does too, once the script's pinned commit is changed,
with only the recorded commit differing). Its reading took 12 fresh seeds of warm simulated worlds and is shipped
as records, not rerun. The Lean theorems the article cites are in LearnerSim's `formal/supports/` at 320fc29, in
`ObservationTies.lean`, `MultipleClaims.lean`, `RouteProvenance.lean` and `Lumpability.lean` (these four files are
unchanged since cd94c79), built and checked against Lean's standard axioms by that repository's continuous
integration (`lake build` in `formal/supports/`, then `check_axioms.py`).

**The two studies read on tutor logs (Sections 5.2 and 5.4).** The study of how long a unit's evidence stays
informative (`code/studies/measurement/unit-fade/`, reading XES3G5M) and the study of first attempts at skill sets not
met together (`code/studies/identifiability/structure-composition-bridge/`, reading KDD Cup 2010 Bridge to Algebra
2008-09, half A) ship with their registrations, aggregate outputs, per-world floor records and the modules they import.
The step that prepares the Bridge to Algebra 2008-09 file for the second study's reading needs three files of the
program that the package does not hold, so that reading cannot be run from the package even with the corpus. The two
studies' readings need the corpora, which do not ship, so they are not rerun from the package. The `unit-fade-floor`
and `composition-bridge-floor` steps copy each study's folder and the folders it imports, recompute the floor's summary
from the shipped per-world records (`fade.py floor-summary`; `floor_summary.py`) and compare `out/floor.json` byte for
byte. The first needs `numpy` and `scipy`, the second also `numba`; a step whose module is missing is skipped. The
bridge study's floor worlds import LearnerSim's development module `model/composability.py`, which 1.2.0 does not hold,
so the worlds themselves are not rerun.

The scripts of analyses of ASSISTments data that ship so that their algorithms are public (Section 7.5 of the article) were
not rerun from the package on the real data.

**Development records.** Some disclosures in Section 7.3 print readings made before version 1 with the program's
development simulator. The records behind Disclosures 4, 14, 22, 24 (the systematic share of wrong answers), 28 and 31
ship as aggregates under `code/studies/simulation/whole-model/`, each with the script that wrote it and that states its
registered rule. The development simulator is not packaged, so no step reruns them; `code/SHA256SUMS` covers them.

The cost column gives each step's run time. `reproduce.py --list` prints the same three classes under its own names:
`quick` for the steps listed here as seconds, `minutes` and `hours`. Every step runs whatever an earlier one did: a step
that raises is reported as FAILED and the run goes on. The run ends with each step's pass, fail or skip and exits 1 if
any step failed.

| step | reproduces | analysis | cost | compared |
| --- | --- | --- | --- | --- |
| `copies` | the published copies of the simulator's files | all | seconds | `FILES.tsv` hashes |
| `registries` | the process-model registry's check and the settings counts (Section 4.10) | `registries` | seconds | the printed counts in the checks' output |
| `fast-tier` | the release base B1 is the simulator's default and reproduces its reference (Section 4.4) | `fast-tier` | minutes | its BASE, IDENTITY, PLANTS, RULE and TARGETS checks |
| `component-appendix` | the appendix of process-model entries | `component-appendix` | seconds | `model/out/release/component-appendix.md` |
| `flights` | flight 1, the re-flight and flight 2 (claim CLM-e3-retention-after-break; Table 6 of version 1.1.0) | `flight1`, `reflight`, `flight2`, `flight2-secondaries` | seconds | the hashes in the release file |
| `e3-benchmark` | E3's row of Tables 7 and 8 of version 1.1.0, as flown (claim CLM-e3-edmcup-ranking) | `e3-benchmark-protocol` | seconds | the hash in the release file |
| `e3v1-edmcup` | version 1's form of E3 in Tables 7 and 8 and Figure 3 of version 1.1.0 (claim CLM-e3-edmcup-ranking) | `e3v1-edmcup` | seconds | the hash in the release file; then `collect.py` rebuilds the aggregate from the shipped per-job records, compared byte for byte |
| `release-1-1-0-reread` | the tuned readouts and the known-answer battery on the 1.2.0 release base (claims CLM-tuned-findings-1-1-0 and CLM-known-answer-battery-1-1-0) and on the 1.1.0 base (Table 3 of version 1.1.0) | `release-1-1-0-reread` | hours | `studies/simulation/release-1-1-0-reread/out/stage-c-b1-1.2.0.json` and `stage-c-b1-1.1.0.json`, byte for byte, from `reread.py run` and `report` on a copy of `code/` with LearnerSim at 3ee7025 and at e136119 (whose release base, digest `c6e49e9e1f3fa037`, is the one 650ff54 holds); its jobs resume from `REREAD_SCRATCH` after a stop |
| `pi-band-recount` | the 1.2.0 base's scored tuned findings under prediction-interval bands (claim CLM-tuned-findings-1-1-0); Table 3d of version 1.1.0; and the earlier recount of version 1's readings | `pi-band-recount` | seconds | `out/recount-1.2.0-base.json` (with `--stage-c` and `--ref 1.2.0-base`), `out/recount-1.1.0-base.json` (with `--stage-c`, the 1.1.0 base's readings) and `out/recount.json`, byte for byte, from a run on a copy of `code/` with a LearnerSim clone |
| `table3b-rescore` | the 1.2.0 base's tuned readings against the registry at 650ff54 (claim CLM-tuned-findings-1-1-0, 26 of 32) and at e136119; Tables 3b and 3c of version 1.1.0 and the counts of the target registry version 1.1.0 read (Section 4.3; claim CLM-tuned-findings-1-1-0), and the comparison of both bases' readings on the registry at e136119 | `table3b-rescore` | minutes | `rescore-3b3c-1.2.0-650ff54.json`, `rescore-3b3c-1.2.0.json`, `rescore-3b3c-1.1.0-650ff54.json`, `rescore-3b3c-1.1.0.json` and `rescore-3b3c-v1readings-e136119.json` (in `studies/simulation/release-1-1-0-reread/out/`), byte for byte, from runs on a copy of `code/` with a LearnerSim clone holding commits 650ff54 and e136119 |
| `d0072-rows` | the tuned target MF_longgap_drop's source estimate, band and spent-seed mean (Section 7.2) | `d0072-rows` | seconds | `studies/simulation/whole-model/out/release-next/d0072-rows.json`, byte for byte, from LearnerSim D0072 at 650ff54 |
| `occasion-check` | the clock disclosure's values (Section 7.4): `IL1_d30_minus_d1` on seed 0 with the shared occasion draw and with twenty fresh draws, and `IL1_d1`'s spread over them | `occasion-check` | minutes | `studies/simulation/release-1-1-0-reread/out/occasion-check-seed0.json`, byte for byte, from `occasion_check.py` on a copy of its folder with LearnerSim at 3ee7025 (about 8 minutes) |
| `flight-reruns` | flight 1 and the re-flight, and flight 2's scorer on their spent runs (claim CLM-e3-retention-after-break; Table 6 of version 1.1.0) | `flight1`, `reflight`, `flight2` | hours | the published aggregates, leaf by leaf; flight 2's scorer self-tests |
| `ktl-regress` | the observability map's exact rows (claims CLM-ktl-outcome-ties, CLM-ktl-claim-scope, CLM-ktl-separating-designs) | `ktl-observability-map` | minutes | each row's outputs, by `regress.py`'s comparator |
| `ktl-fixtures` | the observability study's registered verdict KTL-FIXTURES (card simulation/knowledge-topology-lab) | `ktl-observability-map` | minutes | each pilot bundle's outputs, by `regress.py`'s comparator (all eight pass) |
| `ktl-calibration` | the observability study's registered verdict KTL-CALIBRATION (card simulation/knowledge-topology-lab) | `ktl-observability-map` | seconds | `out/calibration.json`, byte for byte, from `calibration_feasibility.py` |
| `ktl-paper-values` | the values Section 5.4 prints for the four observability claims of RQ4 (the simulated designs from their shipped outputs) | `ktl-paper-values` | seconds | `out/paper-values.json`, byte for byte, and each value against its printed string |
| `unit-fade-floor` | the detection floor of claim CLM-unit-evidence-half-life (the reading needs XES3G5M and is not rerun) | `unit-fade` | seconds | `studies/measurement/unit-fade/out/floor.json`, byte for byte, from `fade.py floor-summary` on the shipped per-world records |
| `composition-bridge-floor` | the detection floor of claim CLM-unseen-skill-sets-compose (the worlds need LearnerSim development code and the reading needs Bridge to Algebra 2008-09; neither is rerun) | `structure-composition-bridge` | seconds | `studies/identifiability/structure-composition-bridge/out/floor.json`, byte for byte, from `floor_summary.py` on the shipped per-world records |

**Code checksums.** `code/SHA256SUMS` hashes each file as it is shipped. A packaged Markdown, YAML or text
file may carry one header-comment line its source does not; `reproduce.py` ignores that line when it compares a copy
with its source.

The drafting agent ran `copies`, `registries`, `component-appendix`, `fast-tier` and `flights` from a copy of this
folder alone, with a local clone of the simulator's development repository, on 28 Nov 2026: each read MATCH (`fast-tier` in 3 minutes 19
seconds on four cores, the others in seconds). `copies`, `registries`, `component-appendix` and `flights` were run again
at that repository's v1.0.0 tag (c79d80f) and read MATCH. For version 1.0.0 the long steps were not rerun end to end. For this version, independent agents reran
`release-1-1-0-reread` whole, and its 1.2.0 half again after that half changed; every output matched. No independent
agent has run `flight-reruns`; one reran flight 1's reading from the corpus with the program's development scripts and
got the published reading, apart from run times. At f95eea9 in LearnerSim (29 Nov 2026, the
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
LearnerSim (pull requests 445 and 446) and are superseded; the article reports none of them. The values the article
prints for arm BASE were read again with the last day of practice ended before each delayed check, as LearnerSim's
evaluator does from 1.2.0 (decision D0079): `studies/simulation/whole-model/diag/evaluator_dayend_1_2_0/run_cons.py
base` ran arm BASE at e412139 on the same seeds through a wrapper (`dayend_instr.py`) that calls the same day's end, and
checked that its reading without the wrapper equals the study's records. It wrote `out/consolidation-base-dayend.json`
there, which is shipped as a record and is not rerun by `reproduce.py`, for the same reasons as the study.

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
