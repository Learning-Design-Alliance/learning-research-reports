# Reproduction: learning-model-2026 1.2.0 after corrections-1.2.0-cards-42 (the last headline correction 09b82d4a1cd)

Independent reproduction agent, 22 Dec 2026. I had no part in the analyses, the draft, the release, any correction pass
or any earlier audit or reproduction.

**Commit.** Audited commit c2353331bdb0934231117e952cb8e136a16a1cad. It contains 09b82d4a1cd
(`git merge-base --is-ancestor`), which moved one claim's certainty from low to very low. The previous reproduction,
reproduction-1.2.0-cards-11.md, audited a97f2e052db.

**Method.** I extracted the release directory alone (`git archive`) and ran `reproduce.py` from the copy, with my own
clone of LearnerSim (`--ls`). The gate checks, the report build and the drift worlds ran in a sparse worktree. Python 3.13.18,
numpy 2.4.6, scipy 1.17.1, `OMP_NUM_THREADS=1`, on 4 cores shared with other sessions (load 7 to 11). Two `reproduce.py`
launches reached my own time limits (25 and 28 minutes). The steps they cut were rerun and completed.

**Result.** 0 unexplained mismatches. For the first time in a reproduction of this release, the unit-fade reading itself was
rerun from the corpus: the same verdict, estimate, interval and half-life.

## What changed in the release directory since a97f2e052db

24 files. The LearnerSim pin moves from 7741750 to 320fc29, and wording changes elsewhere. With docstrings removed, the
syntax tree of each changed packaged script (`read_extras.py`, `fade.py`, `ls_models.py`, `r1_arity.py`, `world.py`) equals
the old one. `snapshot.py` and `reproduce.py` differ also in the pin, and `reproduce.py` in one label. No output of any
study changed; `component-appendix.md` changed by `world.py`'s hash. In LearnerSim, 7741750 to 320fc29 changes four files
(one docstring in `model/world.py`, Lean comments, the model explorer page, the appendix), as the release says.

## (1) Steps run

| Step | Why | Result |
|---|---|---|
| `copies` | pin moved | MATCH (86 copies, all recorded at 320fc29) |
| `registries` | pin moved | MATCH |
| `fast-tier` | pin moved, `world.py` | MATCH |
| `component-appendix` | pin moved, file changed | MATCH |
| `flights` | `1.2.0.yaml` changed | MATCH (5 files, hashes; not the reruns) |
| `e3-benchmark`, `e3v1-edmcup` | same | MATCH (hashes; e3v1 also rebuilt from its per-job records) |
| `pi-band-recount` | quick | MATCH (three files) |
| `table3b-rescore` | minutes | MATCH (five files) |
| `d0072-rows` | quick | MATCH |
| `ktl-calibration`, `ktl-paper-values` | quick | MATCH, byte for byte |
| `unit-fade-floor` | **behind the changed claim** | MATCH (`out/floor.json`, byte for byte) |
| `composition-bridge-floor` | its folder changed | MATCH, byte for byte |
| `ktl-regress`, four of five bundles | `r1_arity.py`, `ls_models.py` changed | PASS: map-rows, c2-noise-sparsity, dx, fiber |
| `ktl-fixtures` | minutes | MATCH (8 bundles PASS) |
| `occasion-check` | minutes | MATCH (`occasion-check-seed0.json`, at 3ee7025) |

The four `ktl-regress` bundles ran with the step's own command (`regress.py --only ...`) on a second copy of `code/`, without
the fifth. So the step as a whole is not reported as run.

## (2) Steps not run, and what covers each

Not reproduced here. For each, `git diff` over its code, inputs and outputs is empty from the named reproduction's commit to
c2353331bdb, except where stated.

| Step | Why not run | Covered by |
|---|---|---|
| `ktl-regress`, bundle c3-paired-worlds | about 34 minutes at this load, over the 30-minute limit | reproduction-1.2.0-cards-11, addendum (step MATCH, five bundles, release directory as at a97f2e052db). `c3_paired_worlds.py`, `regress.py`, `ktl/`, `fixtures/` and `out/` unchanged |
| `release-1-1-0-reread`, 1.2.0 half | hours | reproduction-1.2.0-cards-10 (669d6479d8f): `stage-c-b1-1.2.0.json` byte-identical at 3ee7025. Unchanged since |
| `release-1-1-0-reread`, 1.1.0 half | hours | card-reproduction-1.2.0-10 (53613d7f46): MATCH. Its output is unchanged since; `reread.py` changed after it by a docstring amendment and a help string |
| `flight-reruns` | about 16 core-hours; KDD Cup files absent | **no reproduction.** Every reproduction report I searched skipped it. The aggregates are checked by hash only |
| the reading of the composition bridge | Bridge to Algebra 2008-09 absent | not rerun by the reproductions I read; its floor is |

## (3) The claim behind the correction, CLM-unit-evidence-half-life

**The reading, rerun.** I fetched XES3G5M with `data/data_sources.py --fetch xes3g5m` (MD5 checked), flattened it with
`data/ingest/xes3g5m/flatten.py`, and ran the packaged `fade.py read` on a copy without its `result.json` (978 s).
- Identical: verdict string, n 274,811, 7,340 learners, beta, delta and its interval, H* 60, h_hat 21, all bootstrap quantiles, the
  decision counts.
- Not byte-identical, explained: 21 other floating-point values (the profile's log-likelihoods, the age bands, the gain, the short-gap
  weight) differ in their last digits, by at most 1.3e-14 of their value. That is round-off. `seconds` differs, being the run's own time.

**The drift worlds, quoted from `studies/measurement/unit-fade-drift` (not in the package).** Counted from its committed
`out/old/xes/`, field `unit_fade`:

| Printed | Source, unrounded | Result |
|---|---|---|
| a fade in every one of 40 worlds | 40 of 40 with delta's lower end above 0; none negative | ok |
| mean fade term +0.96 | +.964449 | ok |
| against +0.739 read on the corpus | +.738891 (`result.json`); 38 of 40 worlds at or above it | ok |
| later model, one more term: half-life 15 to 45 days in 17 | 17 of 40, field `h_hat` | ok |
| 20 worlds without drift or fading: none | 0 of 20 (mean -.048492) | ok |
| measured drift, no unit-specific state, no fading | world settings: `dur_sd` 0, `tr_sd` 0, no `h`, `drift` = the matched point | ok |
| at least as much weight after a short gap as in the corpus | mean .7218 over the 40 worlds, .7466 on the calibration seeds, corpus .6750 | ok (a statement about the mean: 31 of the 40 worlds are at or above it) |
| the level does drift, less strongly and more slowly than in the PTADisc worlds | share .277 at r .98 a day here; one half at r .8 there (its `PLAN.md`) | ok |
| PTADisc worlds: a closely related model reported a fade | +.787 [+.603, +.971] (`DRIFT-0.150-1.0-230001.json`, no set term) | ok |

I also regenerated 17 of these 60 worlds from the corpus with the study's own code: 14 with drift (241100 to 241113) and 3
without (241000 to 241002). unit-fade's delta and interval, the later model's delta and its half-life equal the committed values
exactly in all 17. In the 14 with drift beta's lower end is above 0 as well, so they meet unit-fade's whole pass rule, which the
committed records alone do not show.

## (4) Other numbers changed since a97f2e052db

| Where | Printed | Source | Result |
|---|---|---|---|
| Article (Abstract, Discussion, Conclusion) and `1.2.0.yaml` | six moderate, ten low, three very low, none high | register and snapshot, 19 claims: 6, 10, 3, 0; the two agree on every claim | ok |
| `1.2.0.yaml` | one of the low and one of the very low contradicted | CLM-scoped-mastery-claim, CLM-mixed-practice-s30 | ok |
| Article, Table 2 | the claim very low, open, 1 card | register | ok |
| Register, claim page | "start high, three downgrades" | two for risk of bias, one for indirectness | ok |
| Claim statement and page | +0.739 [+0.451, +1.027]; 21 days, 15 to 45; floor to 60 days | .738891 [.450824, 1.026958]; 21, 15, 45; H* 60 | ok, unchanged |
| Article, release file, register, `REPRODUCE.md` | 320fc29 for 7741750 | LearnerSim; `FILES.tsv` | ok; the remaining mentions of 7741750 describe its history |
| Article 7.4 | three held-out targets twinned with tuned ones; `P8_pre_gain` held out | LearnerSim target files at 320fc29, role fields only | ok |
| Article 9 | the calibration's readings public since 1.0.0, a 1.1.0-base reading since 1.1.0 | `stage-c.json`, `stage-j.json`, `stage-c-b1-1.1.0.json`: SHA-256 equal to the published packages' | ok |
| Snapshot | seven cards' decision texts | no number in them changed | ok |

## (5) Package and report

- `package_code.py --check`: current (960 files). `sha256sum -c SHA256SUMS`: every file passes.
- `render_report.py --check`: current. I also rebuilt the report in full: 158 provenance numbers recomputed and matched, three
  notebooks executed, and every file it wrote is byte-identical to the committed one.

## (6) Mismatches

Unexplained: **0**. Explained: the last-digit round-off and run time in `result.json` (section 3).

## Notes (not counted)

- **N1. The packaged unit-fade reading does not run as shipped, even with the corpus.** `transfer-future/fcore.py` line 77 imports
  `controls`, and `shared/controls.py` is not in the package, so `fade.py read` stops with `ModuleNotFoundError`. I supplied that
  one file from the repository. The article and `REPRODUCE.md` say the reading needs XES3G5M; it needs this file too.
- **N2. Two targets the article calls held out have the role `diagnostic`.** Section 9 and `reproduce.py` list `P1_share` and
  `P8_pre_post` among "several held-out targets". In LearnerSim's target files at 320fc29 both are diagnostic; both are on its
  sealed list. For the scope audit to judge.

## After the audited commit

`git diff --stat c2353331bdb 8c2fffb4f2a -- research board` lists five files (31 insertions, 16 deletions): the article,
`research/limitations/register.yaml`, `corrections-1.2.0-cards-43.md`, `research/reports/cards/limitations/index.html` and the
rebuilt report. Nothing I reproduced is touched, apart from the report being rebuilt: the release directory, the claim
register, the snapshot and the unit-fade studies' files read here are identical at both commits. The article's
changed sentences alter no number I checked. The currency check and rebuild in section 5 hold for c2353331bdb; I did not repeat
them at 8c2fffb4f2a.

## Closing lines for card-audits-1.2.0.yaml and readiness.yaml

The reproduction part for measurement/unit-fade; its scope fields are the scope audit's:

```yaml
- {card: measurement/unit-fade, card_commit: f85e7332e360033531319dda4ba912cf205e675a, reproduction: pass, reproduction_note: 'reading rerun from XES3G5M with the packaged fade.py (shared/controls.py supplied, not in the package): verdict, delta +0.739 [+0.451, +1.027], h_hat 21 [15, 45], n 274,811 and 7,340 learners identical, 21 other values equal to within 1.3e-14 relative (round-off); unit-fade-floor from the package byte-identical, H* 60; code and out/ unchanged since the card commit; the drift worlds the claim cites recounted (40 of 40, mean +0.96, 17 of 40, 0 of 20) and 17 of 60 regenerated exactly', reproduction_report: reproduction-1.2.0-cards-12.md, reproduction_audited_commit: c2353331bdb0934231117e952cb8e136a16a1cad, by: agent, date: 2026-12-22}
```

```yaml
reproduction: {date: 2026-12-22, by: agent, report: reproduction-1.2.0-cards-12.md, unexplained_mismatches: 0, audited_commit: c2353331bdb0934231117e952cb8e136a16a1cad}
```
