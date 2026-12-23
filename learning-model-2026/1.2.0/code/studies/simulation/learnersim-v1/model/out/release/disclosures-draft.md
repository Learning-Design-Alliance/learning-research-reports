# Release disclosures: draft text pack (16 Nov 2026)

A draft for David and for the simulator's research release. Nothing here is published, and this file is not under
a private research file of the programme, because the release is not assembled yet. Fix-queue rows 158, 16, 17, 26, 15, 114, 127 and 43 (week-1
clone queue, item 4, in `out/audit/advice-impact-ranking-2026-11-16.md`). Each section gives the plain statement a
reader of the release needs, then the records it rests on. Paths are relative to `model/`
unless they start with `data/`. Line numbers are as in an earlier commit.

The text was written by one agent session. No second reader has checked it.

## 1. EdNet: what the simulator takes from it (row 158)

**Statement.** No setting of the simulator and no target it is calibrated or scored against is derived from EdNet.
EdNet KT1 (Riiid; CC BY-NC 4.0) appears in the programme's records only in the following ways:
- as report-only or diagnostic evidence cited beside a mechanism;
- as one bound of a quitting curve that has not been applied;
- as a candidate data source for future targets.

Any later EdNet-derived setting or target must be listed here before release, together with the licence route
David is deciding.

**What was checked.**
- The audit of 444 settings (every world.py module constant, in-function literal and numeric function default; the
  evaluator defaults; the spec defaults) found 9 dataset-derived settings. Their corpora are XES3G5M, ASSISTments
  2012-13, TIMSS 2019 and Eedi. None comes from EdNet (a file not in this repository lines 11-19, the
  table at lines 160-164). The audit's input list includes `data/data-sources.json` (`out/audit/constant-provenance.json`
  `inputs`).
- A search of the audit's JSON finds no record naming EdNet. A search of `targets.yaml` for `ednet`, `kt1`, `riiid`,
  `stopping-hazard` and `two-channel` returns nothing (run 16 Nov). `world.py` reads no data file.
- `estimator.py` (E3) reads no corpus: "its only input is a simulated answer log" (`estimator.py` line 5).

**Where EdNet does appear** (each by name and file):

| use | file and line | status |
|---|---|---|
| `stop_measured_edn`: EdNet's quitting position term and error-run step, offered as a bound on the candidate quit curve (gamma .19 against ASSISTments' .43) | `a working note not in this repository` lines 9-11, 38, 46, 59-61; source study the stopping-hazard study | not applied. Row 12 (heavy batch H2) would take the ASSISTments values; STOPPING-CURVE.md line 60 says use these values "in the simulator as research only" |
| antisymmetric residual on EdNet +0.020, cited as evidence for a coupling rival | `mechanisms.yaml` line 277 (from `a separate study`) | repo evidence beside a mechanism; sets nothing |
| memory trio: EdNet KT1 "report-only (adults)" | `mechanisms.yaml` line 1454 | specified, not registered |
| lag-forgetting v2: EdNet's re-attempt subset shows no decay (-0.005), "known in advance" | `mechanisms.yaml` line 1477 | context for a registration; sets nothing |
| S1-PC: the structure instrument over-produces structure on EdNet's known split | `findings.yaml` line 242 | a finding about an instrument (UNCALIBRATED) |
| candidate corpora for future targets (item ids, same-item repeats, gaps, attempt stream) | `subsystems.py` lines 183, 186, 188, 1730-1744; `tangle_classification.py` line 264; `rival_audit.yaml` lines 1128, 1689; `V5-DESIGN.md` line 17 | proposals only |
| design specs state that knowledge-state estimators were fitted in this repo on corpora including EdNet | `a working note not in this repository` line 105 (copied into `a working note not in this repository*` and `a working note not in this repository*`) | describes the KT benchmark, not the simulator. Should the release include the specs, this line is the place to name it |
| the EdNet dynamics replication | a separate study | a separate study, not part of this release |
| dashboard exports carrying EdNet-derived numbers from the above | a dashboard's exports (not in this repository) | ship only if the release includes the dashboards; check them then |

**The licence wording is settled (row 159; 21 Nov 2026).** EdNet KT1 is CC BY-NC 4.0 (github.com/riiid/ednet).
The licence forbids commercial use. It has no model-training term. The release states it that way. "No model training"
was a project rule, not a licence term, as `data/data-sources.json` (`ednet-kt1`, `licence`) already says; earlier
programme text that called it a licence term overstated the restriction.
- **Erratum for learning-graph-budget-2026.** That release is published (lift-1.0.0, lift-1.0.1), and its release files
  and code package call "no model training" a licence term. David decided on an erratum, not a new version. The
  published version folder is not edited; the erratum is a separate record. The error overstates the restriction, so
  nothing published used EdNet more widely than the licence allows.
- **Other programme drafts** that repeat the wording are corrected in place, each with a rebuilt report and an audit of the wording change. That work is outside this file.
- **The lifted footers stay.** ai-grader-reliability-2026 and learning-graph-budget-2026 keep their published report
  footers unchanged. The erratum corrects the licence wording only.
- **What this means for V1.** V1 uses no EdNet-derived setting or target (above). A later finding from EdNet needs only
  that EdNet itself is used non-commercially (row 159).

## 2. Item memory's short boost: dataset-derived and unpublished (row 16)

**Statement.** The simulator's item memory includes a short boost: `MEM_FAST` = 1.2 logits, fading with e-folding
`MEM_FAST_DAYS` = 1.2 days. It is on by default. The two values were sized on our own unpublished analysis of
XES3G5M (Chinese primary maths tutor logs), with ASSISTments 2012-13 as the second corpus. They do not come from a
published source.
- Of the 444 audited settings, these are the only two dataset-derived values read at the default configuration and
  on the current stacks.
- The run that produced 1.2 is not recorded.

**Records.**
- `world.py` line 381 (the values); `world.py` lines 93-94 (docstring: "matches the exposure study on XES3G5M").
- `constants.yaml` lines 955-969 (`MEM_FAST`). The registry labels it `role: sourced`, citing "programme exposure
  study on XES3G5M" at `read_level: SECONDARY`. That label should read dataset-derived; this is a registry fix for the
  main session.
- a file not in this repository lines 18-19, 162 (rank 1: the exposure study; XES3G5M
  "data licence unstated"), 214-216 ("Exactly which run produced 1.2 is not recorded"), 233-234.
- Advice weight: item memory changes E10 by x4.81 in the rival screen (item-memory/none;
  `out/audit/advice-impact-ranking-2026-11-16.md`, rank 2).

## 3. OPT0 and OPT_SLOPE: a stated calibration with no record (row 17)

**Statement.** The fading self-concept optimism, `OPT0` = 0.2 at age 8.5 falling by `OPT_SLOPE` = 0.04 a year, is
described in the simulator's docstring as "a calibration on Scherrer & Preckel 2019". No fit record exists. Both
values are judgement and are labelled as such. They are read only when adolescence is on (`w.adol`).

**Records.**
- `world.py` line 660 (values) and lines 297-298 (docstring claim).
- `constants.yaml` lines 8740-8775: `role: judgement`, `citation: NONE`, flag `unsourced`.
- a file not in this repository lines 80-81 and 212-213.

**Still to fix** (main session; world.py is pinned): the docstring's "a calibration on" wording.

## 4. Settings that are judgement (row 26)

**Statement.** Most of the simulator's settings are judgement: values chosen by the modellers, with no published
estimate behind them.
- Of 381 world.py module constants, 262 are judgement, and 150 of those are read at the default configuration.
- 177 of the judgement constants have not been audited past world.py and the programme's own notes.
- Eleven judgement constants measurably move the simulator's outputs (influence I of about 1 or more on a one-seed
  screen) and have no published estimate. They are listed below. Every design comparison the simulator reports
  depends on them to an extent not yet measured.

| constant | value | world.py line | screen influence I |
|---|---|---|---|
| `E_INNER` | 3.0 | 548 | 2.35 |
| `NOTICE_K` | 8.0 | 604 | 1.74 |
| `Q_RUN` | 0.5 | 609 | 1.37 |
| `SKIP_PAV` | 0.6 | 584 | 1.30 |
| `MIS_K` | 4.0 | 570 | 1.23 |
| `PK0` | 0.10 | 568 | 1.23 |
| `SC_MAX` | 1.6 | 663 | 1.22 |
| `G_UNANCHORED` | 1/8 | 571 | 1.20 |
| `G_LESSON` | 0.35 | 546 | 1.18 |
| `PROF_RATE` | 0.05 | 568 | 1.01 |
| `GAMMA_R` | 0.5 | 379 | 0.97 |

**Records.**
- `out/audit/judgement-parameters-2026-11-12.json`: each record's `rationale`, "no direct estimate, grade D; screen I
  ..., both levels". Rationale class `needs a source`.
- a file not in this repository: line 45 (counts), the table at line 54 (read at defaults), and line
  207 (177 unaudited).
- The starting-level literal `0.12 k_tilde exp(0.2 h)` has a switch in `diag/start_level.patch` (fix-queue row 70),
  which is not applied.

**Updated 23 Nov (row 26; section 26).** The table above is the screen as run. A later search at the sources found a
sourced range for Q_RUN, bounds for NOTICE_K, G_UNANCHORED, SKIP_PAV, GAMMA_R, PK0, G_LESSON and the starting level,
no estimate for MIS_K or PROF_RATE, and that E_INNER and SC_MAX are structural choices in units the model defines
, not constants a published estimate could fix. Section 26 gives each with its source and its read on the
advice. Line numbers in the table are as of an earlier commit and are stale.

## 5. Nine constants fitted to hazy targets (row 15)

**Statement.** Nine constants were fitted or tuned to literature targets whose bands are hazy or contested. Their
provenance is literature, but their values carry no more weight than judgement: `V8E2_A`, `V8E2_PSI`, `V8F_BV`,
`V8F_BI`, `V8F_AV`, `V8F_PHI_S`, `V8F_WC`, `V8F_CP` and `GAME_BASE`. The calibration treated those bands as hard
constraints. The release should label the nine as judgement-weight and say that their fit is not evidence that the
values are right.

**Records.**
- a file not in this repository lines 84-86.
- `out/audit/tuned-hazy-bands-2026-11-10.md`: target rows at lines 43-48, constant rows at lines 102 and 113, and
  section 5.
- `world.py` lines 489 (`V8E2_A`, `V8E2_PSI`), 525 (`V8F_WC`, `V8F_CP`, `V8F_PHI_S`), 528-529 (`V8F_BV`, `V8F_BI`,
  `V8F_AV`) and 582 (`GAME_BASE`).
- Fix-queue row 15 (calibration code: `score.py` line 1456, `history.py` line 66). The refit with soft bands is open.

## 6. "Insensitive" means "not detected at one seed" (row 114)

**Statement.** 104 judgement constants are labelled "insensitive across range: judgement is adequate at this
resolution". The label comes from a screen that ran each constant at one or two levels on one seed. Within that
screen:
- a shift was detectable only from about 2.6 full-size base SDs spread across the statistics, or about 5.2 SDs in a
  single statistic;
- 33 constants moved a single statistic beyond the 95th-percentile threshold, where about 7 would be expected by
  chance.

The release should say "not detected at one seed", not "insensitive". None of the 104 should be presented as having
no effect on design advice. Their share of advice uncertainty is unmeasured. The next step is a multi-seed paired
re-screen, or carrying them as wide priors in the ensemble.

**Records.**
- `out/audit/judgement-parameters-2026-11-12.md`: line 246 (the 104 and the label), section 2 at lines 59-78 (the
  detection limit and the 33), line 264 ("One seed per setting").
- `out/audit/judgement-parameters-2026-11-12.json`: 104 records with `rationale_class` "insensitive across range".

## 7. Design advice is simulator output, not an intervention claim (row 127)

**Statement.** When the simulator says one design beats another (the evaluator comparisons E1-E10), it reports what
the simulated learners did under the simulator's assumptions. It is not evidence that the design would cause the
same difference in real learners.
- Since 9 Nov 2026 the programme has ruled claims about what an intervention causes out of scope until an
  attribution gate passes.
- That gate has no targets yet: no randomised completion, non-monotonicity or pooled-bound targets exist. It cannot
  pass.
- The known-answer battery (B1-B9) checks the simulator against published effects. It does not validate the advice.
  Several known answers fail at the shipped defaults (see the advice-impact ranking, "What would block the release").

**Records.**
- `OVERVIEW.md` lines 31 and 583; `findings.yaml` line 193.
- `a working note not in this repository` (2026-11-09, `decided_by: human:david`, "intervention claims out of
  scope").
- `reviews/2026-11-10-system-model-drift-audit.md` line 114 (item 5, the gate has no targets).
- Fix-queue row 127 (the next action is the data-expert's).

## 8. The rival-audit codes are single-reader (row 43)

**Statement.** One AI session made every code in the rival audit, with no second coder and no human reference
sample. That covers whether each rival's pieces are present, partly present or absent in the simulator, how
buildable each rival is, and which targets "see" it. The codes are not validated. The release may use them to
describe the work done. It must not use them as evidence for or against a rival. Until a blind second reader has
coded a sample, they are not used as a predictor, target or gate (CLAUDE.md).

The same caution applies to the advice-impact grades that order the fix queue. Those grades are also single-reader
(`out/audit/advice-impact-ranking-2026-11-16.md`, "Caution").

**Records.**
- `RIVAL-AUDIT.md` lines 6-7; `rival_audit.yaml` lines 41-42.
- `out/audit/advice-impact-ranking-2026-11-16.md` (Method, "Caution").
- Fix-queue row 43.

## 9. Spacing's lead in the design advice, with quitting off and on (rows 12, 210; 19 Nov 2026)

**Statement.** In the simulator, spaced retrieval leads massed retrieval at 30 days with quitting off, and quitting
adds about a quarter of E1. The earlier wording, that E1 is carried by quitting, described a base the release no
longer uses.
- Quitting off (E2): spaced retrieval ahead by +.0362 in test accuracy (SE .0012), g +.186 [+.176, +.197], over 31
  spent seeds at N 400.
- Quitting on (E1): +.0482 (SE .0012), g +.254. Quitting's share, E1 - E2 = +.0120 (SE .0013), is .25 [.20, .29] of
  E1 with the measured quitting curve (`QUIT_CURVE` 2) and .24 [.19, .28] without it.
- Like section 7, this is simulator output under its assumptions, not an intervention claim. The measured quitting
  curve's constants are dataset-derived and unpublished (`QC_GAMMA`, `QC_KSTEP`); the share without the curve (.24) is
  the one a base without dataset-derived settings supports.

**Records.**
- `diag/README.md`, "Row 108" (the table and "Row 210 (E1's quitting share, H2 on)"); `diag/out/row108-advice/report.json`;
  `diag/row108_advice.py` (pre-registration).
- Fix-queue rows 12 and 210 (`a working note not in this repository`); decisions.

## [sealed] No expertise reversal: P4_expert misses its band (row 188; 20 Nov 2026)

**Superseded in part by section 22 (22-23 Nov 2026).** The release base now carries H2-KS, under which
P4_expert reads [sealed], inside its band, and P4_novice reads [sealed], below its band. The text below is the record of the base before
that change.

**Statement.** The simulator gives no expertise reversal. In the published pattern, assistance that helps novices hurts
learners who already know the material. In the simulator, assistance still helps the top prior third: P4_expert reads
+.296 (seed SE .021) against its band [-.80, -.10], 19 SE above the band's top edge. V1 discloses this miss and does not
fix it.
- Why: the only term that can make assistance hurt is the redundancy cost (an assisted attempt's gain is halved on
  automated components). It cannot reverse the sign, because overload relief offsets it even for the top third. With the
  mechanism's own inputs held it still reads +.059, above the band.
- The miss is in the world, not the readout. patterns.main and the vbc_55_57 readout agree exactly (C2, N 1500, spent
  seeds 0-3), and every committed registration run reads above the band (c2 .244, v8h .273, base-v8h .305).
- What would fix it: a sourced reversal mechanism, in which redundant study of a solution the learner already knows costs
  the expert (Kalyuga et al. 2001, 2003), tested on P4 and B6 together. The one measured candidate, row 55's level-1 code
  fix, moves P4_expert from [sealed] to [sealed], still outside the band.
- P4_novice reads [sealed], inside its band [[sealed], [sealed]]. Its target is held for David's decision, so it is reported,
  not judged.

**Records.**
- `diag/README.md`, "Row 103: P4_expert against patterns.main" (the comparison and its numbers); `diag/main_reads_103_104.py` (pre-registration);
  `diag/out/main-103-104/report.json`.
- `traces/cogload_rig1/README.md` lines 155-170 (the mechanism alone: no reversal, and why).
- `targets.yaml` `P4_expert` (held-out; Tetzlaff et al. 2025).
- Fix-queue rows 103, 188 and 55 (`a working note not in this repository`); decision.

## 11. Value and achievement at age 9-10: V8E_r_value_pre misses its band (row 33; 20 Nov 2026)

**Statement.** The simulator ties maths value to maths achievement a little too closely for children of about ten. In
Garon-Carrier et al. 2016's Grade 4 sample, intrinsic value in maths and a concurrent maths test correlate .22; the band,
projected to her instruments, is (.168, .271). The simulator reads .281 (seed SE .015) on that scale at the V1 base (row 250
adopted; .290 before it), .010 above the band's top edge (0.7 SE; .28117 - .271 = .0102, SE .01461). V1 discloses this miss and does not fix it.
- The band is contested. TIMSS 2023 Longitudinal gives .123 [.098, .168] for Grade 4, below Garon-Carrier's band, so
  the two sources disagree about where the target lies. The base is above both.
- The reading is the expected correlation at the source's reliabilities (value alpha .78, test alpha .81), with no
  readout draw: `V8E_r_value_pre_gc4`. The plain key, one readout draw at reliability .80, reads .304 (SE .021).
- This is the band and readout every registration since 4 Nov scored (v8h, flight 1). v8h read .285, also out of band.
  The band c2 and c3 scored, (.06, .32) on the plain key, came from before the band was restated, and the base
  is inside it.
- The v8h re-fit had this row in its objective, fitted to the union of the two sources' bands. The miss stays
  after that fit.

**Records.**
- `reviews/2026-11-20-row33-bands.md` (the three bands, the readings, the recommendation David accepted).
- `targets.py` `SCORED_ON`; `targets.yaml` `V8E_r_value_pre` (`band_basis`, `band_flag`); `patterns.py` `v8e_stats`
  (the `_gc4` key).
- Base readings: config C2, N 1500, spent seeds 0-3 (per seed .311, .287, .248, .313); the run reproduces the review's.
- Fix-queue rows 33 and 255 (`a working note not in this repository`); decisions.

## 12. Item memory's short boost fades more slowly than the corpus it was sized on (row 258; 20 Nov 2026)

**Statement.** The simulator's short item boost (section 2) halves in about 20 hours (`MEM_FAST_DAYS` = 1.2 days,
e-folding; half-life 1.2 x ln 2 = .83 days). In our own analysis of XES3G5M, the corpus the boost was sized on, the
item gain's fitted half-life is 13.9 h [9.7, 18.8] (exponential with a floor; 7.5 h [4.1, 12.6] on a power fit). The
same analysis recovered a planted 16.6 h half-life as 20.0-24.2 h, so it reads long; corrected for that, the corpus
half-life is about 9.6-11.6 h [6.7, 15.6] (out/release/halflife-correction.json; corrected 21 Nov from 9.5-11.6 [6.6, 15.7], which had been worked from rounded inputs). The simulator's 20 h lies above the corpus value on either scale. V1
discloses this and does not re-tune it.
- Why not re-tuned: the correction rests on one planted value, the analysis says its half-lives "describe the curves;
  they are not the parameters of a memory model", `MEM_FAST` (1.2 logits) was sized together with `MEM_FAST_DAYS`, and
  the second corpus points the other way (ASSISTments 2012-13 item gain 91 h [56, 144], though there the item rung adds
  nothing over the skill rung). Changing the constant would move the item-memory statistics and the design advice that
  item memory carries (section 2), a headline change after the targets were scored.
- What would settle it: a lag-binned re-fit of the fast trace on both corpora with a detection floor at the fitted
  value, then a re-baseline that re-scores the targets.

**Records.**
- the exposure study (floor table: planted 16.6 h, recovered 20.0-24.2 h; half-life table;
  "Forgetting curves fit neither family well"); the exposure study
  (`forgetting_item.fits.exponential.half_life_hours` 13.948 [9.74, 18.75]; power 7.524 [4.119, 12.648]).
- `out/audit/c1-drafts-2026-11-06/item-memory.md` (the correction, check gap 5); `mechanisms.yaml` item-memory
  falsification_signature; `constants.yaml` `MEM_FAST_DAYS`; `world.py` `MEM_FAST_DAYS`.
- Fix-queue row 258 (`a working note not in this repository`); decisions.

## 13. Rich-task scores barely change between occasions (row 258; 20 Nov 2026)

**FIXED IN V1 (row 263;-, adopted by David 20 Nov 2026).** world.py OCC_PT_SD 4.79 adds a draw per learner,
task setting and day to the rich-task score, sized by formula to the source's .508; the world now reads .472 (days
170/205, seeds 0-2). Only P5_rich_pt ([sealed] -> [sealed], in its band), P5_rich_p, P5_rich_t and P6_support move; no target,
band check or known answer changes (out/row263-occ-task-fit/result.json). Both later sources were then read in full:
Shavelson, Ruiz-Primo & Wiley 1999 Table 2 gives .65 / (.79 + .47) = .52 on a second design, and Ruiz-Primo, Baxter &
Shavelson 1993 Table 4 shows procedures agreeing across occasions only 24-60%. The article states this as a fix made
before the freeze; the text below is the record of the gap as it stood.

**Statement.** In the simulator, a learner's fit to a particular rich task is almost entirely stable from one sitting to
the next. In a crossed person x task x occasion design on the simulator's own rich tasks, the person x task variance is
about 40-54 times the occasion-varying remainder (person x task x occasion plus rating error). In the one published study
of that design, it is about half of it (.51). The simulator therefore treats as a stable person-by-task trait much of
what, in real performance assessments, changes from one occasion to the next. V1 discloses this and does not fix it.
- The source: Shavelson, Gao & Baxter (CSE Technical Report 361, Table 3, p. 12; published as Shavelson, Baxter & Gao
  1993): science notebooks, 26 grade 5-6 students, 2 tasks, 2 raters, May and October. pt .63 (32% of the variance),
  pto 1.16 (59%), prto,e .08 (4%). With one rating per cell, as the simulator scores, the comparable ratio is .63 / (1.16
  + .08) = .51. The study is small and homogeneous and reports no standard errors; two later analyses (Shavelson,
  Ruiz-Primo & Wiley 1999; Cronbach et al. 1997; abstracts read) say the same in words.
- Checked as a definitional mismatch first: the ratio is unitless, the facets are the same and the direction is the
  same way round in both (person x task over the occasion-varying part), so the factor of about 100 is real.
- The simulator's value: 54.2 / 52.3 / 51.4 with occasions 15 school days apart (days 300 and 315), 43.1 / 40.3 / 39.9
  at the source's spacing (days 170 and 205, across the summer), spent seeds 0-2. Its person x task term is dominated by
  each task's mix of components and the learner's different levels on them; the occasion-varying part is the daily state,
  the wrong turn and the rater's error (SD .3).
- Not fixed: closing the gap needs a new occasion-varying person x task term in the rich-task score, a mechanism change
  that would move P5's shares and the rich-task statistics. No target reads the ratio (the C1 rule records it for C4).
- What would settle it: an occasion-instability form (a fresh person x task draw per sitting, sized on the source),
  tested on P5 and 4a together; better, a registered two-occasion G study with intervals.

**Records.**
- `out/audit/c1-drafts-2026-11-06/task-class-rich-tasks.md` (4a; note of 20 Nov, row 258); `diag/c1_rich_occasion.py`
  (the computation; `<seed> 170 205` for the source's spacing); `mechanisms.yaml` task-class-rich-tasks rival
  occasion-instability; `world.py` `rich_score`.
- `a literature note` 1.1-1.3.
- Fix-queue row 258 (`a working note not in this repository`); decisions.

## 14. Familiarity forgets three times more slowly than recall: a judgement (row 262; 21 Nov 2026)

**Statement.** In the simulator, familiarity (what lets a learner recognise a right answer among options) fades three
times more slowly than recall (FAM_HALF_X = 3). No source gives this size, and the literature does not settle its
direction. Yonelinas (2002), the review the setting cites, finds that over a few seconds familiarity falls and
recollection holds; over delays up to 7 days the two fall at comparable rates; over delays of months recollection often
falls more, which the author cautions may be a floor effect; and one study (Mandler, Pearlstone & Koopmans, 1969)
suggests familiarity falls faster over 5 weeks. At the simulator's timescale (days to months) the best-supported
reading is a ratio of about 1. The value 3 is kept as a judgement. The test below shows that no verdict depends on it.

**What was checked.** The simulator was run with the ratio set to 1 instead of 3, everything else unchanged, on ten
seeds paired with the base runs of the release fingerprints (the same code, checked by file hash). The rule was
committed before any run: if no tuned or held-out target moves into or out of its band, keep 3 and disclose it here; if
any does, the choice goes to David before the freeze.
- No tuned or held-out target changed verdict (81 targets compared; 14 more cannot be computed from this readout under
  either setting).
- No statistic moved by 3 or more base-run standard deviations.
- The setting does reach the statistics that read familiarity: on seed 0, the standardised gap between multiple-choice
  and constructed-response scores on the same items (LA_diff) is [sealed] at 3 and [sealed] at [sealed]
- Three of the statistics the setting drives miss their bands under both values, so changing it does not repair them:
  LA_diff (held-out; band [sealed] to [sealed]; [sealed] at 3, [sealed] at 1), P8_pre_post (held-out; band [sealed] to [sealed]; [sealed] at 3, [sealed] at
  1) and H1_bottom (tuned; band .05 to .20; .2002 at 3, .2000 at 1, both within one standard error of the band's upper
  edge).

**Records.** `diag/row262_fam_half.py` (the pass rule, in an earlier commit; Amendment 1, before any result
was read, compares only the simulator's own modules in the code check); `out/row262-fam-half/result.json`;
`constants.yaml` FAM_HALF_X (source recorded, magnitude unsourced); Yonelinas, A. P. (2002), *Journal of Memory and
Language*, 46, 441-517, https://doi.org/10.1006/jmla.2002.2864, pp. 462-464.

**On the release base (22 Nov 2026).** The check above ran on the simulator's own defaults. Repeated on
the release base (ten paired seeds; `diag/v1_release_base_reread.py`, rule committed before any run), the ratio of 1
moves one tuned target across a band edge: H1_bottom goes from .1984 to .2003 against an upper edge of .20 (base
standard error .002). Nothing else moves by 3 or more base standard deviations. The value 3 is kept (David).

## 15. Learners stop according to a quitting curve measured on one dataset, not a published one (22 Nov 2026)

**Statement.** In V1 a learner's chance of stopping a sitting rises with how long they have been at it, and steps up
after two errors in a row (QUIT_CURVE on). Both sizes come from our own analysis of ASSISTments 2012-13 practice logs
(within-learner Mantel-Haenszel; growth exponent .433, step log 1.199 = .181), which is published with this release
(the stopping-hazard study) and not elsewhere. The step is applied as a change in quitting log-odds, a different
model from the one the odds ratio was estimated in.

**What was checked.** On the release base, ten seeds paired with and without the curve (`diag/v1_release_base_reread.py`,
rule committed before any run): two tuned targets move outside their bands. G2_share (the share of tutor attempts spent
gaming the system) goes from .0576 to .0612 against an upper edge of .06; V8E_ach_to_value (the link from achievement to valuing
the subject) goes from .0971 to .0872 against a lower edge of .09 (base standard error .009). Two known answers move
from fail to pass (B2, and B6 for novices); none gets worse. The check of design advice could not be read: its planted
effect was found at 2.6 standard errors, short of the 3 required, so whether any recommendation changes with the curve
is not established. The final joint calibration after the last V1 change is re-run with the curve on.

**Records.** `out/v1-release-base-reread/result.json` and `ka.json`; `world.py` QUIT_CURVE, QC_GAMMA, QC_KSTEP, QC_T0;
`constants.yaml` QC_GAMMA and QC_KSTEP (flag model-derived); `release_base.py` REL.

## 16. A wrong answer followed by the answer keeps one study's worth of fact memory (22 Nov 2026)

A fact answered wrongly and then shown the answer now keeps the stability of one study, below a correct recall. The
order comes from Kornell, Hays & Bjork (2009), *JEP:LMC* 35(4), 989-998, doi:10.1037/a0015729, and it holds for new and
studied facts across the model's whole grid. Two parts are judgements, not sourced sizes. First, the fix gives exactly one
study's worth, matching their Experiment 2 (.32 against .32, p. 992), not the 9-21 point advantage of a failed attempt
in Experiments 1 and 3-6 (pp. 991, 994-995). Second, a correct first answer on a fact never studied counts as a study
followed by a success (about 96 days of stability); only its order has a source, and it occurs in about 115 of 30,000
attempts per seed. KHB tested undergraduates on items never studied before, so applying the order to already-studied
facts is an extrapolation. On the release base no tuned or held-out target and no known answer changed verdict.

## 17. Pretesting uses the child-scaled size, and its second known answer drifts (22 Nov 2026)

A failed attempt before study now raises the study's gain by .112 (R56_POT .11248). This is the adult size, .317, the
mean of the ratios in the row 83 sources, times .355, the ratio St. Hilaire, Chan & Ahn (2024) report for grade-school
learners. Every simulated learner is aged 8.5 to 10.55, so the scaled form and this flat value are the same thing here;
a population over 12 would need the scaled form itself, which world.py does not hold. The pretesting known answer (B7)
moves from g .126 to .152, still a third of its published size. The productive-failure known answer (B8) drifts from
-.053 to -.017 and still passes. No tuned or held-out target changed verdict. The task-scoped form suggested by de Lima &
Jaeger (2020) and Carneiro et al. (2018), the gain only for an item-level prequestion followed by its answer, could not
be expressed: B7's pretest and B8's problem solving before instruction compile to the same operation.

## 18. Fact memory's success growth is set by the fit, and P9's band excludes its source's own size (row 266; 21 Nov 2026)

**Statement.** In the fact engine, a successful recall multiplies a fact's stability by a growth scale `FACT_G_STAB` = 15
(it was 3). No source gives this value. It was set by a fit: the setting on a grid that came closest to Roediger &
Karpicke's (2006) five one-week retained ratios (Exp 1 ST .747, SS .519, pp. 250-251; Exp 2 SSST .718, STTT .859, SSSS
.482, pp. 251-253), subject to the testing effect P9's d lying in [.30, .80]. The first-study stability
`FACT_G_S_STUDY` = 6.75 days was set by the same fit.
- **P9's band excludes the source's own size.** P9_testing's registered band is [.20, .90]. Roediger & Karpicke's own
  one-week d in Exp 2 is 1.26, outside it. Fitted to the source alone, SS at .519 needs about 4.9 days of stability, and
  P9's d is then 1.05-1.3, also outside the band. So the band, not the source, chose the setting.
- On the release base P9's d reads .779 (SE .012, seeds 0-9), inside its band. Every one-week direction is the source's
  (ST above SS by .117; STTT above SSSS by .166; STTT above SSST by .048). SS and SSSS still read .08-.12 above the
  source, and STTT .09 below it.

**Records.** `diag/README.md`, "Row 266, part 4: FACT_FIX_GROWTH"; `diag/row266_fact_growth.py` (pre-registration
); `out/row266-fact-growth/result.json`; `world.py` `FACT_G_STAB`; `targets.yaml` `P9_testing`; decision.

## 19. Split attention is a V1 miss (row 245; 22 Nov 2026)

**Statement.** The release base barely shows split attention. In the known answer SA1, learners who study an integrated
worked example beat learners who study the same example split across two places by g +.011 (SE .005) at 10 days. The
reference is the child-matched pooled size, g .46 (SE .24): Mwangi & Sweller (1998) Exps 2 and 3, all three arms, pooled
by inverse variance. The release base reads z -1.87 against it. V1 discloses this miss and does not fix it.
- **Which size.** Ginns (2006) gives .78 [.69, .87] (high element interactivity, k 43, Table 2, p. 32). It stays the
  adult reference. Ginns codes no delay and no learner expertise, so ".78 at 10 days" is printed nowhere. The on-age,
  10-day evidence is Mwangi & Sweller alone. read SA1 against .78; moved it to .46. On .46 the miss is
  smaller but stays.
- **Not yet in the code.** `diag/known_answers.py`'s SA1 block and the row 245 and 196 readouts still carry .78. The
  change is made with its own run.
- **What was tried.** Two forms were fitted: (a) a different reading of split presentation (best g +.232, SE
  .007) and (b) a cost of its own for split attention (best g +.276, SE .008). Against .78 neither came within |z| <= 1.
  A check that the two forms load working memory differently failed, so (a) was not read against (b). Neither was
  adopted. The rival `load/extraneous-design` was tested and disfavoured.
- **A likely cause.** One worked-example session carries too little to a delayed check: a practice-accuracy gap of
  g .75-.90 becomes a 10-day gap of .23-.28. That was opened as row 267 (section 21). Row 267's storage refit did not
  move SA1 (z -1.86 at the old base, -1.87 at the new one).
- **Self-explanation is not represented in V1.** Mwangi & Sweller's arms disagree on it (Exp 2 with self-explanation
  d 1.36; Exp 3 with self-explanation -.34, without .43). A switch waits for a source that sizes self-explanation by
  format.

**Records.** `diag/README.md`, row 245 and "What the six articles change (22 Nov)"; `diag/row245_split_attention.py`
(pre-registration); `out/row245-split-attention/result.json`; `diag/SOURCE-CHECKS.md` (Ginns 2006; Mwangi &
Sweller 1998); `diag/out/row267-refit/result.json` (`table.S16T2.summary.SA1`); decisions.

## 20. Sleep and interference: the default form and its rivals (row 401; 22-23 Nov 2026)

**Statement.** V1 adds an assumed night of sleep to the simulator's clock. How sleep acts on memory is not settled in
the literature, so the five forms David named (C1-C5) and five ablations of them were run on one base and scored by
probability on the sleep targets, with equal priors and a seed bootstrap. The most probable form, C3-ND, is the
default sleep form. It enters the release base only once its switch (`R401_CS`, default off) is built into
`world.py`; until then the release base runs without it. proposal weights are shown beside the scores. They are
held as proposals: V1's ensemble stays unweighted, so they do not weigh any reported result.

| form | what it is | proposal weight | P [95%] |
|---|---|---|---|
| C3-ND (default) | C3 without durability: all of the fast trace moves at the first sleep, and the stabilised share fades over about 1.9 days | - | .539 [.518, .559]; best in 100% of seed resamples |
| C1 slow-and-stabilise | the fast trace fades in waking and sleeping hours at near-equal rates; at the first sleep, most of it moves to a slower trace that fades over about 1.9 days | .40 | .174 [.169, .179] |
| C2-NB | C2 without its testing branch | - | .143 [.135, .151] |
| C1-NI | C1 without its novelty term | - | .135 [.127, .143] |
| C5 pause only (the null) | sleep stops the fast clock; no step | .10 | .009 [.008, .010] |
| C2 testing-conditioned | as C1, and an item whose last event before sleep was an unaided correct recall is stabilised for weeks | .25 | .0003 [.0003, .0003] |
| sleep-blind clock | the fast clock runs through sleep; no step | - | .0002 [.0001, .0002] |
| C4 temporal gradient | no step at sleep; waking vulnerability falls with time since learning (Wixted 2004; Mednick et al. 2011) | .15 | under .0001 |
| C1-NS | C1 without its sleep step | - | under .0001 |
| C4-NG | C4 without its gradient | - | under .0001 |
| C3 pause-and-freeze | the fast trace fades in waking hours only, and all of it is stabilised durably at the first sleep (fitted to Gais et al. alone) | .10 | under .0001 |

Whether sleep protects memory against later interference is a separate question with two forms. Its score is averaged
over the sleep forms above, weighted by their probability:

| form | what it is | proposal weight | P |
|---|---|---|---|
| I1 none (default) | new learning costs the same after sleep as after waking (Bailes et al. 2020; Pöhlchen et al. 2021) | .75 | .977 with equal priors; .991 with |
| I2 protection | the stabilised share is protected (Ellenbogen et al. 2006, 2009) | .25 | .023 with equal priors; .009 with; .003 at C3-ND |

- **The four leaders are one family.** C3-ND, C1, C2-NB and C1-NI each have a sleep step whose stabilised share fades
  over 1.4-1.9 days, and together they take 99% of the probability. The instrument does not separate them: taken as
  truth, each is recovered as itself with P only .31-.46. The seed bootstrap resamples simulation seeds, not the
  targets' uncertainty, so its narrow intervals overstate how well C3-ND is separated from the other three.
- **Of David's five named rivals, C1 leads.** Among C1-C5 alone C1 takes .949 with equal priors (.986 with);
  C5 .049, C2 .002, C3 and C4 under .001. A sleep step is needed (C1 against C1-NS); C2's testing branch and C3's
  durability are not.
- **Two results are not reproduced.** No form reproduces the testing-by-sleep interaction (about -10.6 points in Bäuml
  et al. 2014 and Abel et al. 2019): C3-ND reads -.5, and C2's branch reads the wrong sign (+2.9). No form reproduces
  Abel et al.'s 7-day result (-3.2, SE 2.8): C3-ND reads +.1, and only the durable forms move, the wrong way (C2 +4.5,
  C3 +5.6).
- **Wilhelm et al. (2008) is coded as a feedback protocol, and that coding is unverified.** Their methods (p. 373) do
  not say whether answers were shown at learning. The same laboratory's child protocol of the same year (Backhaus et
  al. 2008, p. 77) shows them, so Wilhelm is coded the same way. This is a judgement inferred from Backhaus, not a fact
  read from Wilhelm, and it stays unverified until Backhaus et al. (2008) pp. 78-80 are read. It moves Wilhelm from "no
  waking loss" to "ordinary waking loss", and with it no form needs a sleep gain.
- **None of the targets is held out.** The forms' settings were fitted to Gais et al., Payne et al., Bailes et al.,
  Ellenbogen et al. (2009) and Wilhelm et al., and the same studies are read again in the score. C3-ND's waking rate
  was fitted to Gais et al. alone.
- **The waking band** is restated as -27 to -7 points over 12 hours awake, counted from the 30-minute level.
- Most of the fitted studies are of adults. Only Wilhelm's children (ages 6-8) and Potkin (ages 10-14, out of the fit)
  are near the target ages.
- **The floor passed.** At C3-ND: 12 hours awake -14.1 points and 12 hours with sleep +8.2, both in band; the 24-hour
  sleep gap +5.3 (target +7.45, z -.89); the 7-day result +.1 (z +1.17); the testing-by-sleep interaction -.5 (z
  +3.42); the model's own day-1 and day-3 curve .378 (z -.71) and .132 (z +.99). B1 and B2 read the same under every
  form (z -.62 and -1.50): the evaluator's known-answer designs do not reach this term. C3-ND stays most probable
  without B1 and B2, with the 24-hour gap set from Gais et al. alone (where C5 rises to .14), without the interaction
  target, and with the day SEs doubled.
- Development evidence on spent seeds. The final calibration after the last V1 change covers the combination.

**Records.** `diag/out/row401-rivals/result.json` (`table`, `verdict`, `questions`, `five`, `sensitivity`),
`floor.json`; `diag/README.md`, "Row 401 rivals"; `diag/SOURCE-CHECKS.md`, "Row 401 rivals"; `diag/row401_rivals.py`
(pre-registration); `diag/CLOCK-SLEEP-JOINT.md` (sections 3 and 4, set C and set I); fix-queue row 401
(`a working note not in this repository`); decisions.

## 21. How much one study stores: the default and seven rivals not separated from it (row 267; 22 Nov 2026)

**Statement.** The release base's storage setting, S16T2, was chosen from 13 rivals by probability, and seven of them
are not separated from it. S16T2 sets study storage to 1/8 of row 102's calibration (`G9_R102_AS` .0625) and halves the
fast clock (`G9_T1` 1.74 days). Each rival was scored on four known answers and targets (B1, B2, P13 and SA1), with equal
priors and a seed bootstrap. The most probable rival became the default, and the rivals are disclosed.

| rival | P [95%] |
|---|---|
| S16T2 (default) | .146 [.122, .172]; best in 82% of seed resamples |
| K2 | .129 [.114, .147]; best in 17% |
| T2 | .121 [.112, .130] |
| S0 | .113 [.101, .123] |
| S16 | .106 [.090, .126] |
| T4 | .094 [.084, .102] |
| S16T4 | .084 [.074, .094] |
| K4 | .071 [.059, .082] |
| former release base (REL, row 102) | .048 [.042, .053] |
| NF (a failed recall stores nothing) | .046 [.040, .053] |
| CAP8 (storage keeps growing past four successes) | .042 [.037, .048] |
| RK (the rule from Roediger & Karpicke 2006) | .002 [.002, .003] |
| PR (the rule from Pyc & Rawson 2009) | inadmissible: wrong sign at a delay, B7 P .00, H1_bottom out of band |

- **What it changes.** B1 moves from z -1.72 (g +.246) to z -.64 (g +.524). B2 holds (z -1.48 to -1.47). P13 stays in
  band (.275 to .288). SA1 does not move (section 19).
- **None is held out.** B1, B2 and P13 were row 102's fitted readouts and are fitted again here.
- **Every AS and T1 level is unsourced.** The targets chose the levels. No source reports how fast restudy forgets,
  which is what AS and T1 encode. The two sourced scales (RK and PR) lose.
- **The probability does not concentrate.** The targets' published uncertainty (B1 about .26 in g) lets the score rank
  the rivals but not put most of the probability on one.
- Development evidence on spent seeds. The final calibration after the last V1 change covers the combination.

**Records.** `diag/out/row267-refit/result.json` (`table`, `verdict`), `floor.json`; `diag/README.md`, "Row 267 (storage
refit)"; `diag/row267_storage_refit.py` (pre-registration); `release_base.py` REL; decisions,

## 22. Worked examples: the redundancy cost's form, clear but inadequate for novices (rows 55, 188; 22-23 Nov 2026)

**Statement.** In the release base, a worked example's redundancy cost uses the H2-KS form: a step adds load only once
the learner can execute it (Kalyuga & Sweller 2004). The model's known state for that step decides whether it counts
(`R188_RED` 2, `R188_KNOWN` 4, `R188_TAU` 0, `R188_RED_C` 32). Fourteen families were scored on one base and the same
seeds, using the worked-example known answers (B6 and B6SRC), P4, SA1 and the rest of the battery. Three of them were
built from the five worked-example articles. The most probable family became the default, and the rivals are disclosed
. H2-KS replaced H2-THR, the form adopted on 22 Nov, when every family was rescored on the current base.

| family | best cell | p [95%] |
|---|---|---|
| H2-KS (default; a step counts once known) | KS32 | .55 [.47, .62]; top in 100% of resamples |
| H2-EI (element-interactivity weight) | EI4 | .12 [.09, .17] |
| H2-THR (threshold ramp; the 22 Nov default) | T25_4 | .11 [.08, .15] |
| H2-MAX | X4 | .06 [.04, .07] |
| H2-MEAN | MN4 | .05 [.03, .06] |
| H0-M1B (sum, after capacity) | B2 | .04 [.03, .05] |
| H0-M1A (sum, before capacity) | A4 | .03 [.02, .06] |
| H3-GAIN (the programme's earlier graded gain cost) | G1 | .03 [.02, .05] |
| H0-HALF (the base before 22 Nov), H4-MOT (motivational account), H0-NOCOST, H0-L1 | | about .001 each |

- **It misses P4 for novices.** At KS32, P4_novice reads [sealed], below its band [[sealed], [sealed]] (z [sealed]). P4_expert reads
  [sealed], inside its band [[sealed], [sealed]] (z [sealed]). Every load family misses P4_novice. The no-cost families and H4-MOT miss
  P4_expert. No family is adequate on both.
- **The charge is set inside its grid.** KS32 was the top of the first grid (8, 16, 32), so 64, 128 and 256 were
  screened on the same base and seeds. KS32 stays best (p .48 [.39, .57], top in 95% of resamples), against
  KS64 [sealed], KS128 [sealed] and KS256 [sealed]. A higher charge moves P4_novice further below its band (KS256 [sealed], z [sealed]).
- **The leader depends on how P4's band is read.** Read as measured, or as the on-age replication (Leahy & Sweller
  2005, preferred by), H2-KS leads. Under the primary-stratum reading of Tetzlaff et al. (2025) (novices -.29
  [-.84, .27]), H0-M1A leads (p .31). In the edge screen, the same reading puts KS256 on top (p .33).
- **P4 decides it.** With P4 dropped, H0-M1A leads at p .14: the worked-example designs alone do not choose a form.
  With the charge held to Rey & Buchwald's (2011) anchor (at most 3.04), H2-EI leads (p .27).
- **The worked-example designs fall short of their published sizes in every cell**, though inside their wide spreads.
- **H4-MOT is close to no cost.** Rey & Buchwald measured no motivation interaction (F(1, 100) .04, power .97). That null
  is disclosed, not scored.
- **Unsourced.** Every family's grid, the known-state scale behind H2-KS, the element-interactivity power and H4-MOT's
  settings.
- Development evidence on spent seeds 0-9 (P4 on 0-20 without 12). The final calibration covers this form
  combined with row 267's storage refit (section 21) and row 401's sleep form (section 20).

**Records.** `diag/out/row188-followup/result.json` and `floor.json`; `diag/out/row188-ks-edge/result.json` and
`floor.json`; `diag/README.md`, "Rows 55/188 follow-up" and "Rows 55/188 KS edge screen"; `diag/row188_followup.py`
(read rule) and `diag/row188_ks_edge.py` (read rule); `diag/SOURCE-CHECKS.md`, "Rows 55/188
follow-up"; `release_base.py` REL; decisions.

## 23. Help-seeking has no fingerprint of its own (row 221; 21 Nov 2026)

**Statement.** V1 makes no single-mechanism claim for help-seeking. The certainty board's help-seeking row cites the
goals arm's fingerprint (`no_goals`, G4_map [sealed] base SDs), which it shares with goals. Its own arm, `no_help_seeking`
(no hint, friend or teacher requests; gaming kept), moves G4_map by [sealed] base SDs, well short of the |z| >= 3 a
fingerprint needs. So the row has no fingerprint of its own. This is reported, not re-chosen.

**Records.** `out/discrimination-v2/result-v3.json` (`z`: `no_goals|G4_map` [sealed], `no_help_seeking|G4_map` [sealed]);
a file not in this repository `mech-help-seeking-gaming`; decision.

**Update on the V1 base (27 Nov 2026).** On the V1 base, `no_help_seeking` moves six held-out keys at |z| >= 3:
`H1_bottom_1101b` [sealed], `H1_top_1101b` [sealed], `M4_density` [sealed], `D1_interactivity` [sealed], `IAFM_delta` and
`IAFM_delta_positive` [sealed]. Every one is also moved by another arm (`M4_density` by `no_peers` exactly as much), so V1
still makes no claim that help-seeking alone moves a target; the statement above is the record of the base before.
Records: `out/discrimination-v2/result-v4.json` (`moved.no_help_seeking`, `held_out.<key>.moved_by`).

## 24. The V1 triage disclosures, by mechanism (V1-TRIAGE.md, 20 Nov 2026)

Each line below is a row of `a working note not in this repository` that the V1 triage marked DISCLOSE, with its row number.
Seven more DISCLOSE rows were already covered (rows 15, 17, 26, 114, 127 and 187 by sections 3-9; row 211 by row 201's
line). Where a later decision changed the facts, a note says so.

**Memory and forgetting**
- **Row 18.** A failed retrieval with the answer shown shortens the component's half-life (SP_FAIL .85) instead of
  acting at least as a study, so the effective half-life is about 20 days against about 6.5 months in the literature;
  the corrective patch (R18_FB) is staged in H1 and off. (Facts have their own fix, section 16; this line is about
  skill components.)
- **Row 20.** After a lapse an item keeps half its stability (FAIL_FRAC .5), against a post-lapse share of .1-.3 in
  FSRS, so lapses are milder than in that model.
- **Row 25.** The forgetting floor keeps a share of the peak level, whereas every source measures a share of the gain
  above prior knowledge.
- **Row 215.** Spacing at equal dose (B2) is not reached at any of 35 settings of G9 F1's mapping: a miss of the model's
  form, not of its tuning. (Row 267's 13 rivals did not move it either: z -1.36 to -1.50, section 21.)
- **Row 216.** The G9 fit stopped at its round budget with its objective still falling, so B1 remains short of its size
  (z -1.75). (Superseded for the release base by row 267: B1 now reads z -.64, section 21.)

**Known answers that cannot be read as scored**
- **Row 212.** B1_0d is reported only and decides nothing: the evaluator's retrieval arm gives feedback, unlike the
  no-feedback test its source used.
- **Row 213.** B6's expected sizes come from adult, same-session studies while B6 checks ages 8-11 at 7 days, so B6 is
  reported outside the known-answer score.
- **Row 214.** B8 is checked for sign only, because its source's on-age subgroup prints an interval that excludes its
  own point estimate.
- **Row 228.** The model cannot express "procedures mastered, choice not": blocked practice accuracy stays .25-.43
  against .99 in Taylor & Rohrer 2010.

**Cognitive load**
- **Row 245.** The release base barely shows split attention. See section 19, which replaces this row's line (g +.012
  against Ginns 2006's .78) with the reading against .46.

**Effort, value, goals and self-concept**
- **Row 13.** The simulator has no anxiety state, so it shows no effect of timed or high-stakes work.
- **Row 21.** The effort state carries over with a half-life of 10 school days, while the published carry-over halves
  within one session, so effort states persist longer than observed.
- **Row 22.** Value is one weekly AR(1) state, so it cannot carry day-scale and month-scale within-person variation at
  once (VS6 sits at its floor).
- **Row 23.** Goals barely move at any setting of GOAL_SCALE, so the simulator does not reach the goal-change targets
  G1 and G1R.
- **Row 24.** Self-concept's constant V8E2_A cannot move the far rows of the DC targets at any value from .15 to .40.
- **Row 129.** Week-scale effort dynamics are untested, because no corpus to hand records weekly effort at the target
  ages.

**Quitting**
- **Row 185.** The quit rule stops learners only after a failure, while the stopping-hazard study finds stopping after a
  correct answer rises with sitting length about as much, so advice carried by quitting rests on half the measured
  process. (Still true with QUIT_CURVE 2 on, section 15: the curve acts only on failed attempts.)

**Options, misconceptions and discussion**
- **Row 94.** The release base misses the option-share gap by attainment, in the configuration every V1 target is read on
  (with R5 and the review harness; N 1500, spent seeds 0-3): C4S_gap +.129 (SE .010) against a band of at least .15,
  because the bottom third's wrong answers are too systematic (C4S_bottom +.503 against [.15, .41]; the top third +.632 is
  in band). The cause is R5: with it the bottom third guesses on .303 of its wrong trap answers, without it .577, and
  without R5 the gap (+.309) and both thirds are in band (`diag/c4s_gap_diagnosis.py`, `diag/out/c4s-gap/`). The .094
  recorded earlier was read on the base of 20 Nov. Two fixes were tested as rivals (`diag/c4s_gap_fix.py`, Amendment 1,
  `diag/out/c4s-gap-fix/`). Misconception variety by attainment (MISVAR 1) was the more probable (p .86 [.79, .91]
  against the current model's .14) and closes the gap (+.212, SE .015; bottom +.196), but it pushes C4S_top out of its
  band (.632 -> .408 against [.45, .77]) and fails the EE1 check on 2 of 4 seeds, and it runs only under the review
  harness, which the fast tier does not run. So it was not adopted. (The registered pass rule left the C4S keys out
  of its pushed-out check and so read "ADOPTABLE: MV"; the stricter rule, that no other target leaves its band,
  decides.) More rapid guessing at low expectancy (RG_K 6, 8)
  does not reach the bottom third's guesses, which come from the low-effort floor, so it could not be scored.
  (The rival's target work is after V1.)
- **Row 96.** The release base misses the discussion asymmetry target (M1_asymmetry 2.18 against a band of at least 5).
  (The rival's target work is after V1.)

**Common cause and coupling**
- **Row 2.** Ablation arms with C_COUPLING = 0 also switch off anchor encoding, so V1's common-cause (coupling) evidence
  cannot be separated from anchoring.

**Measurement occasions**
- **Row 239.** OCC_retest_drop sits below its report-only band (+.008 against .03-.08) because the occasion SD is 0 in
  the release base. (Superseded: OCC_SD .32 joined the release base on 20 Nov, and OCC_retest_drop then reads
  +.057, inside [.03, .08] (row 239, `out/row239/`). The line stays only as the record; it is not a V1 disclosure unless
  the final calibration moves it out again.)

**Mechanism fingerprints (ablation arms)**
- **Row 223.** Eight ablation arms (no_forgetting, no_task_class and six others) have no held-out fingerprint, so V1
  makes no single-mechanism claim for them. (The fingerprints were rebuilt on the current arms on 21 Nov;
  re-check the eight against `out/discrimination-v2/result-v3.json` before the text is final. Help-seeking has none
  either, section 23.)
- **Row 225.** Some ablation arms switch off several paths at once (no_peers, path_sc, no_state, no_attribution,
  no_belonging), so their results speak to a mechanism, not to one path.

**Calibration, screening and settings**
- **Row 110.** KC_HALF and V8F_H were never varied in the emulator, and GAME_BASE's grid leaves out its base value, so
  the spread across worlds does not include them.
- **Row 111.** Four dimensional-comparison (self-concept) targets (DC2_far, DC2_gap, DC3_far_ratio, DC3_near_ratio) are left out of matching because
  their configuration is not established.
- **Row 112.** 112 module constants that act only behind a switch or a stack were not screened, so their influence on
  advice is unmeasured.
- **Row 182.** One joint-fit term (V8F_EY4_within_r) had too narrow a resampling SE at 16 seeds; its noise was scaled by
  sqrt(6.0), which changed no label.
- **Rows 201 and 211.** Constants made settable by the H1 and H3 patches (e.g. START_SCALE, START_H, KT_FAIL_CREDIT,
  REC_LEARN) were not screened.
- **Row 203.** Numeric literals in world.py beyond the listed constants (159, most of them random-stream seeds) were not
  screened.
- **Row 177.** Not every target with a published source is yet recorded in the claims register with a primary-source
  check and its location.

**Design advice**
- **Row 233.** The advice rule's material-difference margin (.05 SD) is a judgement, and two of run 4's four comparisons
  settle only because of it.
- **Row 234.** Advice was settled on one world (the release base, seed spread only); leans across rival worlds are
  reported beside the unweighted ensemble, not as weights.

**Scope and data**
- **Row 128.** The simulator has no learner groups, so it says nothing about subgroup or relative-age differences.
- **Row 160.** V1 uses no sealed or reserved data; ECLS-K half B is untouched.

**Rivals V1 could not test (umbrella U1).** Rival forms the audit wrote but V1 could not build, express or separate from
the base are untested, so V1's verdicts do not exclude them. This covers the parked rival rows 62, 64, 65, 71, 74, 75,
76, 77, 78, 79, 87, 97, 99, 116, 117, 118, 119, 120, 121, 122, 124, 126, 144, 145, 146, 147, 148, 150, 151, 153, 154,
155, 156, 192, 197, 198, 205 and 235 (V1-TRIAGE.md, park list). U1 is offered in place of listing each park; the park
list itself still waits on David's approval.

**Records.** `V1-TRIAGE.md` (the table and the park list); `a working note not in this repository` section 0, the rows named.

## 25. Option-elimination errors no longer weaken a misconception (row 250; 20 Nov 2026)

Added 23 Nov so that the article's disclosure numbers match this file's sections: the article printed this one as
Disclosure 14, which is section 14 here (familiarity).

**Statement.** Before the freeze, an error made by eliminating options on a multiple-choice item weakened the learner's
misconception as if the misconception had produced it, although the misconception plays no part in that error. V1
corrects this (`ELIM_NO_CORRECT` 1, adopted by David): only errors the misconception itself produces now weaken
it. No target's verdict changes. The rate of misconception errors among the most knowledgeable third rises by about
.025 (C4t_top .371 to .396, SE .003; C4m_top .413 to .438, SE .006), toward those targets' bands, and known answer B8
moves across its sign threshold (FAIL to PASS: sign +, g .016 to sign 0, g .009).

**Records.** `out/row250-elim-correct/result.json`, `tgt.json`, `ka.json` (C2, N 1500, spent seeds 0-3, paired; 44 of
414 `patterns.main` statistics beyond 3 SE); decisions.

## 26. The influential judgement constants, searched at their sources (row 26;--, 22-23 Nov 2026)

Added 23 Nov. Section 4 listed eleven constants as judgement with no published estimate. Row 26 searched each at its
source and read the ones it could on the simulator (report-only, spent seeds). Section 4's table stands as the screen
result; this section says what the sources gave. Reads of the advice are on 31 spent seeds by row 108's rule.

**Statement.**
- **Q_RUN (.5): sourced range .74-.81 per consecutive error** (Johansson, Savi, van der Maas & Hofman 2024, a preprint,
  pp. 8 and 10: beta .81 addition, .74 subtraction; grades 3-8; heavy users of one platform). Q_RUN .74 and .81, with the
  measured quitting curve on and off, change no recommendation on E1-E9; E7 moves between open and REFERENCE AHEAD and
  never loses its sign; E3 moves toward zero by .031-.040 at 3 SE. The source's between-learner SD of the slope (.36)
  cannot be represented: one scalar multiplies the error run in `quit_chance`, so a per-learner slope needs a world.py
  change.
- **NOTICE_K (8): bounded about 0.75-12.2 by Gick & Holyoak 1983** (adults; one analog against two compared, Tables
  6, 7A, 9A). The screen box (4-16) missed 0.75-4. Read at 0.75, 1.5 and 3: no recommendation changes (E7 settles
  REFERENCE AHEAD at 1.5; E3 moves +.030 and +.032 at 0.75 and 1.5). The screen box is not widened.
- **G_UNANCHORED (1/8): not moved on Simonsmeier et al. 2022's evidence** (r(pretest, normalized gain) -.059 [-.150,
  .034], p. 11, Table 2). The model's r(prior, normalized lesson gain), prior as the taught component's absolute level,
  reads +.153 to +.323 over G_UNANCHORED .067-1 (+.164 at 1/8), above the source's interval everywhere and rising with
  G_UNANCHORED, so row 26's inferred direction was wrong. With prior read as a share of the learner's own limit it reads
  -.080 to -.134, inside the interval from .067 to .25. The mapping is decided before any move; item
  prior-gain-correlation is opened (the learning rate the likely route, untested).
- **SKIP_PAV (.6): stays judgement.** r(performance-avoidance, share of assigned work skipped) reads +.563, +.597 and
  +.708 at SKIP_PAV .53, .6 and .94, above Schwinger et al. 2022's .272 [.231, .312] (Table 3) everywhere; +.485 to
  +.609 with performance-avoidance read at the goal scale's reliability (.74). Item skip-causes opened: skipping may
  have too few causes besides goals.
- **GAMMA_R (.5): bounded by Halford, Baker, McCredden & Bain 2005** (Table 1 p. 74, Exp. 2 p. 75; experienced adults,
  one task): about 1.41-2.02 logits per variable beyond three raw, 2.04-2.72 corrected for guessing. On the current
  base (row 26e) the model's accuracy cost per element of overload at .5 is .358 logits observed (.482 before
  guessing); 1.4 gives .952 (1.321), 2.0 gives 1.314 (1.839), 2.7 gives 1.697 (2.385). Halford's lower edge needs
  GAMMA_R about 2.2-2.3 (row 26c, the same scale). GAMMA_R 1.4, 2.0 and 2.7 change no advice label on E1-E9; E3 moves
  toward zero by +.024 to +.029 and, at 2.7, E1 by -.028, at 3 SE; E7 reads open, sign clear toward the worked arm at
  .5 and no material difference, or open with the sign not settled, at 1.4-2.7 (correcting E7 clause,
  which was read on the base before). Moving GAMMA_R is a separate calibration question.
- **PK0 (.10): bounded by mapping, kept.** Siegler & Stern 1998: the trial after first use .73 (mixed) and about .80
  (blocked) within the session (pp. 387-388); about 0 at the first trial of the next session a week later (Fig. 6,
  p. 388); Rickard 1997 p. 298 and Delaney et al. 1998 p. 3 agree that within-sitting use is high. .10 matches the
  next-session reading. On the current base 30.4% [I3 29.8%, 31.0%] of next chances after a discovery fall on the same
  day (row 26e; 30.3% on row 26c's base), where the source reads .73-.80, and the gap is short (median one school day,
  90th percentile about 2.8 school days, row 26c) against the source's week. A session-dependent pK needs a world.py
  change by the main session.
- **PROF_RATE (.05): no published estimate.** Delaney et al. 1998 exclude error trials and model time only (p. 3);
  Rickard 1997 reports errors by session, not by strategy (p. 298).
- **PROF0 (.6; not in section 4's list): the new-shortcut accuracy dip is unsupported by the sources read.** In
  Siegler & Stern 1998 the new shortcut was 100% correct from first use against 73-74% for the old method (Table 4,
  p. 383); Delaney et al. 1998 put the cost in time, not accuracy (p. 6). One study, so not settled in general; work queue
  row 407 (main session).
- **G_LESSON (.35) and the starting level (START_SCALE, START_H): bounded together, not checked.** Koedinger, Carvalho,
  Liu & McLaughlin 2023 (Results, Table 2): a median of 65% correct at the first practice opportunity after
  instruction (55% and [sealed] at the quartiles of initial knowledge). The check reads the held-out target IAFM_theta and is
  left to a reader allowed to read it. G_LESSON at half and double (row 109's ends) moves E3 by +.120 and -.180 without
  changing its recommendation.
- **E_INNER (3) and SC_MAX (1.6): structural choices.** Both are in units the model defines (elements an unmastered
  component poses; the ceiling of a cue that starts at 1), so no study could fix either alone.
- **MIS_K (4): no published estimate found** (row 26 searched; a public corpus with diagnostic misconception items could
  give it as a data test).

**Records.** `diag/README.md` "Row 26", "Row 26, part 2", "Row 26 (report-only reads)", "Row 26 part 3", "Row 26 part
4", "Row 26 part 5"; `diag/out/row26b/`, `row26c/`, `row26d/`, `row26e/` (`report.json`); `diag/SOURCE-CHECKS.md` "Row
26" and "Row 26, part 2"; `diag/out/row109/report.json` `B.E3.ends.G_LESSON_lo|hi.shift` (+.12022, -.17964). Row 26b
and the G_LESSON ends were read on bases before -; rows 26c and 26d before respectively; row
26e on the current release base.

## 27. E10 is held out of the advice (rows 109, 115, 403, 405;-, 21-22 Nov 2026)

**Statement.** E10 compares game-based mastery practice of facts (five sessions over days 0-14) with one session of
drill (15 rounds on day 0), at a test 30 days later. V1 reports it beside the advice, never as advice.
- On the current release base it reads g -.012, NO MATERIAL DIFFERENCE (row 26e; -.0136 [I3 -.0144, -.0128] on row 403
  Addendum 1's base). A spaced, mastery-gated arm no better than one massed session at a month runs against the spacing
  literature (Cepeda et al. 2006, Table 1; Cepeda et al. 2008, p. 1099), so E10 was held out and diagnosed
  (row 405).
- Row 405: **ENGINE ARTEFACT (same-day storage)**. Same-day repeats of a fact grow its memory by the rule for reviews on
  different days. The drill arm is credited 6.15 log units of stability a fact from same-day repeats, where FSRS-6's
  same-day rule credits 0; the recall clip (.95) then hides both arms' storage (96% and 94% of facts at the clip at day
  44). With a same-day rule in FSRS-6's form, E10 reads +5.46 [I3 +5.35, +5.56], mastery ahead, and the engine
  reproduces Cepeda et al. 2008's spacing ratio on its own design (gap 11 / gap 0 recall at RI 35: 1.672, inside the
  band [1.2, 2.5] set from the source; 1.055 on the base row 405 read, row 403 Addendum 1's, right sign, below
  the band). The run also qualifies
  under the exposure line ("E10 GAP REFLECTS EXPOSURE, NOT SPACING"): the drill gives 15 attempts a fact against the
  mastery arm's 8.63. The registered verdict was FLOOR FAIL: NOT READ (FL3b) because a tolerance sat below float32
  storage; Amendment 1 changes only that tolerance, and the registered verdict is reported beside.
- E10's history, read on earlier bases: row 109 read it as depending on G_STAB (game-based mastery ahead below about 5,
  drill ahead from 6), with its floor amended (Amendment 1, the sign-flip plant moved onto the base's own
  records; registered FLOOR FAIL: NOT READ (FL2a) beside); row 115 made the catalogue spacing schedule a design
  input. With the fact switches on (row 403) G_STAB and S0 no longer reach E10, and FACT_G_STAB (a fitted value
  with no source of its own) takes their place in row 31's ensemble: drill is ahead at FACT_G_STAB 7.5 and below.
  The schedule stays a design input: on row 403 Addendum 1's base the short and few-session schedules put drill ahead
  (g -.118, -.224) and the default, equal and many-session schedules show no material difference.
- G_STAB stays 3.0 until the refit, described as a compromise between two sourced values (FSRS v4-6 and DHP), not as a
  source; row 401's refit splits item-memory growth into an inter-day rate and a same-day rule in FSRS-6's form and E10
  is read again after it. The re-read is the main session's (row 401).

**Records.** `diag/README.md` "Row 109", "Row 115", "Row 403", "Row 405"; `diag/out/row403/a1/report.json`,
`diag/out/row405/report.json` (`q1.paths.SD.OAT`, `q2`, `q3.ka_c08`, `exposure_REL`, `registered_verdict`),
`diag/out/row26e/report.json` `E10_REL`; `diag/SOURCE-CHECKS.md` "Row 19", "Row 405".

**Update (25-27 Nov 2026): E10 returns to the advice.** With the same-day rule in the release base (`R401_SD` 3,
D0025), the re-read registered before it (row 405, Amendment 2 for one inert-control tolerance) reads E10 ARM AHEAD on
both bases: g +4.92 [I3 +4.82, +5.02] (SE .033) on the release base before the final calibration (digest
27c8636ceda0d0c5), +4.26 [+4.14, +4.37] (SE .039) with `R401_SDF` 2; 30-day recall drill .28 against mastery .67 (.14
against .63); KA-C08 1.36 and 1.60, inside [1.2, 2.5]. Game-based mastery is ahead of one-session drill at 30 days. g
near 5 reflects a very small learner SD on this outcome, so the direction, not the size, is the advice. The re-read
used the same spent seeds; the inter-day growth refit was not made (no school-age source; FSRS-6's parameters are from
adult flashcard reviews). Not yet read on the V1 base (the advice re-read, row 31). The statement above is the record
of the bases before. Records: `diag/out/row405-reread2/report.json` and its README.

## 28. How far the advice moves with settings left out of the ensemble (rows 109, 115, 403b; 21-22 Nov 2026)

**Statement.** Run 4's emulator dropped 12 inputs, and the evaluator has convenience defaults (the spacing slot width,
practice order, hints, the population's prior attainment, choose()'s two shares). G_STAB and S0 return to row 31's
ensemble (for E10 FACT_G_STAB replaces them, section 27); the other ten inputs and the defaults stay out for
advice, with their measured shifts disclosed. Each was moved one at a time to the ends of its screen box,
31 spent seeds each (row 403b). Largest shift plus 3 SE: **E6 .023, E7 .084, E9 .048** (row 109's 8-seed bounds were
.041, .157, .079; replaced by).
- E6: settled at no material difference at every end.
- E7: at no end does problem solving lose its lead (on that base E7 read open with problem solving's sign); 16 of 32
  ends settle REFERENCE AHEAD, 16 stay open with a negative sign.
- E9: settled at no material difference at every end but one; at prior attainment "advanced" it is open within +-.06
  (-.013 [I3 -.056, +.030]), reported as open, not as a change.
- No advice label changes ("ROW 403b ADVICE: NO ADVICE LABEL CHANGES"). The reads were on the base before -;
  E7 has since changed class (section 29). One end at a time: interactions are not read.

**Records.** `diag/README.md` "Row 109", "Row 115", "Row 403 (second part)"; `diag/out/row403b/report.json`
(`largest`: E6 PK0_hi .02298, E7 ANSWER_AI_P_lo .08362, E9 pop.prior_attainment_advanced .04751; `verdicts`).

## 29. E7 and what moves the worked-example comparisons (rows 26d, 26e;-, 22-23 Nov 2026)

**Statement.** E6 and E7 compare worked-then-faded examples with problem solving, for the class and for the top third by
prior attainment.
- E7 on the current base: **open; the sign favours worked-then-faded (g +.035 [I3 +.005, +.065]), size not
  settled.** Problem solving is not ahead at any GAMMA_R read (1.4-2.7: no material difference, or open with the sign
  not settled). It replaces "open, sign clear", whose sign was problem solving's (closing).
- E7 has changed class with each of the last three base changes: REFERENCE AHEAD after (-.100), no material
  difference after (+.014), open toward the worked arm after (+.035; that move, +.021, is not at 3 SE).
- moves E6 by +.058 [I3 +.049, +.066] and E7 by +.126 [+.097, +.155] toward the worked arm. Removing the gain
  halving on assisted attempts gives +.075 [+.066, +.084] and +.178 [+.150, +.206]; the redundancy load, measured with
  the halving already removed, gives -.017 [-.026, -.008] and -.052 [-.083, -.021], away from the worked arm. The split is
  sequential (one key, R188_RED, switches both), so the interaction is not read; separating them needs a world.py switch
  (work queue row 406, main session). reaches no other comparison. Without the removed halving, E7 reads
  REFERENCE AHEAD (row 26e N0).

**Records.** `diag/README.md` "Row 26 part 4", "Row 26 part 5"; `diag/out/row26e/report.json` (`A1_base_REL.E7`, `B`,
`E7_line`); `diag/out/row26c/report.json`, `row26d/report.json`.

## 30. Two spacing rivals refitted, and the similarity sign for interleaving (rows 242, 248; 20 Nov 2026)

**Statement.**
- Row 242 refitted two spacing rivals with the base's storage rates free, against the objective row 102 used (B1, B2 on
  its source design, B7, P13). The deficient-processing rival (v7f) fits worse than the refitted base (J 10.76 against
  4.83): it fixes the summer (P13 .473 -> .166) but a first or same-day retrieval stores nothing under it, so B1 and B7
  stay low, and it pushes V8E_r_value_pre out of its band. The failure-as-study rival (m1f) fits better (J 2.53) but at
  every point of its best region pushes V8E_r_effort_pre, V8E_r_value_pre and known answer B8 out (B8 by about 7 paired
  SE: productive failure reverses sign), and its constants are not identified by the fit. Both: TESTED, DISFAVOURED AT
  THEIR BEST FIT; weight near zero for V1. Amendment 1 (the floor decides on recovery and fit, resolution carried on
  the verdict) was accepted; the registered verdict ROW 242 FLOOR FAIL: NOT READ (FP_PM) is reported beside. Row 242's
  fourth point (no change to the storage rate for V1) was superseded by the registered refit of (section 21).
- Row 248 put the sign of Brunmair & Richter 2019's similarity moderator (Table 3, p. 1043) into the known-answer battery
  as SIM1, reported only and sign only: it enters no Z, size band or gating verdict. The release base reproduces the
  sign (slope +.481 g per unit similarity, SE .028); the spacing-only rival reads the wrong direction (-.079, SE .021);
  discrimination/none has no similarity variation. The source's moderator is a between-study meta-regression confounded
  with material type, and spacing-only's fall is small and setting-dependent.

**Records.** `diag/out/row242/report.json`, `diag/out/row248/report.json`; `diag/README.md` "Row 242", "Row 248".

## 31. Goal and gaming readouts against Baker 2008 and Muldner 2011 (row 204;-, 22 Nov 2026)

**Statement.**
- HARV_PAP is left as it is: corr(performance-approach, hint harvesting) reads .052 [.007, .096], inside the band
  [-.10, .15] set from Baker et al. 2008 (pp. 207-208), a band that cannot separate HARV_PAP .6 from 0; the registered
  model already sets HARV_PAP 0.
- Gaming stability: the split-half reliability of a learner's gaming-or-harvest rate at 120 attempts a half reads .934
  [.928, .940] against Muldner et al. 2011's .973 (band [.943, .987]; the authors' "self-correlation", an uncorrected
  split-half r with no Spearman-Brown step, as the world's reading is; 27 Nov 2026); it becomes a report-only target, not a calibration
  target, until the problem unit and the matched count are checked against Muldner's text.
- GAME_FRUST is not tested by Baker's .228 band (base .382, inside; .294 with GAME_FRUST 0, still inside: a gamed
  attempt counts as wrong in the frustration term's input, so most of the link runs from gaming to frustration); it is
  tested by the within-learner lagged reading written for the boredom-onset rival.

**Records.** `diag/out/row204/report.json`; `diag/README.md` "Row 204"; `diag/SOURCE-CHECKS.md` "Row 193".

## 32. The chunking response-time test is not read (row 28; 21-22 Nov 2026)

**Statement.** T-CHUNK-RT, a test of the chunking mechanism on response times in a public tutor corpus, was
pre-registered and its count passed (413 learners against 200). Its detection floor failed: under Amendment 1 (200
replicates a world) the registered percentile interval covered the known answer 179-188 times of 200 (nominal 95%),
and under Amendment 2 none of four interval methods passed every check (the two-stage interval reached at least 180 of
200 in every world but left 11 of 200 intervals wholly below 1 in one world, against at most 10). Registered verdict:
FAIL; T-CHUNK-RT is reported as INSTRUMENT CANNOT REACH NOMINAL COVERAGE AT THIS SIZE and is not read as a test. Its
ratio is to be read only after an RT-scale target exists and row 401 is in.

**Records.** `diag/README.md` "Row 28"; `diag/out/row28-35/chunk-halfA-floor.json`, `chunk-algebra0607-halfA-count.json`.

## 33. Work V1 leaves open, and whose it is (rows 400-407; 20-23 Nov 2026)

**Statement.** Each item below is open at V1 and is stated as open.
- **Row 400 (after the freeze):** sort every open rival into does not change advice, separable by some target, or
  changes advice but cannot be separated.
- **Row 401 (main session):** time within a day, built behind a default-off flag before V1; then the refit that
  splits same-day from inter-day growth and the re-read of E10. The within-session interleaving known answer
  (row 229, Kang & Pashler 2012, sized about .7, null about .10) and the T-CHUNK-RT read wait on it.
- **Row 402 (main session):** P13's summer before and after tests share one occasion draw once OCC_SD is on; fixed before
  OCC_SD ships in the default settings (from the audit of). figures restated: ST3_r1b at OCC_SD .32
  reads .740, margin .030 to its floor .71; "no target pushed out" covers the 32 banded targets of the readout.
- **Row 404 (main session):** world.py's defaults are still the earlier model; the release base is defined in
  `release_base.py`, and new study scripts must state their base.
- **Row 406 (main session):** separate switches for two parts (section 29).
- **Row 407 (main session):** a new shortcut that costs time, not accuracy (section 26).
- **The stopping rule is not open:** QUIT_CURVE 2 is part of the release base (section 15). Row 26's Q_RUN reads
  were made with it on and, beside, off (section 26).

**Records.** `a working note not in this repository` rows 400-407; decisions as named.

**Update (27 Nov 2026): the state of each item.** Row 400 is done (the single-rival sort, section 36). Row 401: the
clock within the day (D0012) and the same-day rule (D0025; D0029 adds `R401_SDF` 2) are in the base, and E10 was re-read
and returned (section 27); the inter-day growth refit was not made, the within-session interleaving known answer (row
229) is not built and T-CHUNK-RT is not read (section 32). Row 402 is fixed (D0022). Row 404 is done (D0026). Row 406's
switch is built, default unchanged (D0017). Row 407 is built and off (D0018), kept off by the final re-scores (section
37: no target separates it).

## 34. The summer break is tested only by the target it was tuned on (24 Nov 2026)

- **The disclosure.** The summer-break mechanism (a break of SUMMER_DAYS calendar days with no school input, over which
  components decay) is tested only by `P13_summer_loss`, the target its constants were tuned to. No independent target
  tests it, so it stays at C0 in `mechanisms.yaml`, with that reason as its blocker.
- **What was looked for.** The targets registry (`targets.yaml`, `targets-2.yaml`, `targets-3.yaml`) holds one summer
  row, P13 (tuned). The data atlas's summer sources do not give an untuned one: ECLS-K:2011's K-G1 and G1-G2 summers
  are the ones P13's band and the SU reviews already use (listed there as contamination); its later rounds have no fall
  wave, so no later summer; LAMP's Florida panels test in spring only; NWEA MAP needs a research partnership; the
  Florida PMRN and CKLA files may bracket a summer but their wave dates are unverified, and none is registered.
- **Two summer checks exist and are not targets.** `SU5_true_r` (the year's latent gain against that summer's latent
  change, counted band -.65 to -.20, Kuhfeld 2019; PREREGISTRATION.md) and `SU1_sd_change_ratio` (.20-.35) are read by
  patterns.py and by row 243's spread study, which dials summer sources to them, so they are on the way to being tuned
  as well. SU5 on true scores is negative by construction under the current form (the memory-trio review). Making either
  an independent test would be a registration decision, not taken here.

## 35. Chunks: the takeover grows without use, a disclosed code/design disagreement (24 Nov 2026)

- **The disclosure.** The design says a discovered chunk's takeover probability pK grows "logistically with use"; the
  release base grows it on every composite attempt on the edge after discovery, used or not (`CHUNK_1104` 0). At year
  end on the release base + R5 + H (N 1500, spent seeds 0-3) 99.0% of discovered learner-edges carry a pK above what
  their own uses of the route give (per seed .991, .989, .991, .989). V1 ships with this disagreement.
- **The fix was tested and not adopted** (`diag/chunk1104_test.py`, pre-registered; `diag/out/chunk1104/report.md`).
  `CHUNK_1104` 1 fixes it exactly (14,108 of 14,108 discovered learner-edges match the design's rule) and changes the
  chunk state as expected: mean pK at year end .893 -> .578, formed edges .107 -> .064, discovery unchanged (.119 ->
  .118). Of 36 banded tuned and diagnostic targets read, one in band now leaves its band: `P1_share` [sealed] -> [sealed]
  against [.85, 1.05] (d +.040, paired SE .046; per seed 1.070, 1.098, 1.004, .962 against 1.044, 1.052, 1.093, 1.108).
  The move is within one paired SE, but the registered rule counts every exit, so the switch is not adopted. No other
  target moves by 3 paired SE except `P5_item_repeat` (.0601 -> .0596, in band). None out of band is brought in.
- **Held-out rows were not read**, so P4 (which the audit predicts moves away from its band) is not known on this base.
- **Re-tested with 38 seeds on the new base, and still not adopted** (`diag/chunk1104_retest.py`, pre-registered
  before its run; `diag/out/chunk1104-retest/report.md`). On the release base with R5 in it (D0027) + H, N 1500, spent
  seeds 0-11 and 13-38, the floor passes and the fix is again exact (135,351 of 135,351 discovered learner-edges; 99.0%
  overgrown at BASE; mean pK [sealed] -> [sealed], formed [sealed] -> [sealed], discovery [sealed] -> [sealed]). `P1_share` reads [sealed] -> [sealed]
  against [.85, 1.05] (d +.030, paired SE .012, so the exit is 2.0 paired SE beyond the edge: no longer within noise).
  `KPbT_weak_n` also leaves its band, [sealed] -> [sealed] against [[sealed], [sealed]] (d [sealed], SE [sealed]; [sealed] paired SE beyond the
  edge, flagged near edge, counted as an exit as registered). `P2_achievement` is brought into band (.801 -> .799),
  which decides nothing. Of 36 banded tuned and diagnostic targets, 23 are in band at BASE. The switch stays off; V1
  ships with the disagreement.

## 36. Rivals that would resize the advice, each disfavoured by the targets that separate it (rows 400, 416, 417, 425, 426; 24-25 Nov 2026)

- **The disclosure.** Up to three open rivals change the size of a design comparison by at least .05 SD on the release base
  (R5 in it, D0027). None of them flips a recommendation: each comparison stays SETTLED FOR ADVICE: ARM AHEAD under the
  rival, as it is on the base. Each rival is separable: some target moves by more than its own noise under it
  (separating power, SP = |rival - base| / the target's sigma, over 1, with the move at least 3 paired SE). The targets
  that separate them move away from their sources under them, with two exceptions for v7f (below). So the targets
  disfavour each rival, and V1 keeps the base's form. If one of these rivals were the true form, the advice sizes
  would move as shown.

  | rival (switch) | comparison | D, registered rule (row 417) | D, all 31 seeds | targets that separate it: SP, direction |
  |---|---|---|---|---|
  | spacing/v7f-deficient-processing (`SPACE_RULE` v7f, `SP_G` .15, `SP_T` 10) | E2 | +.059 (SE .012) | +.052 (.006) | V8E_r_effort_pre 3.20 away; RE2 2.95 away; P13_summer_loss 2.28 **toward**; G1R_map 1.68 away; G1R_pav 1.14 away; H1_bottom 1.12 **toward**; H1_top 1.01 away |
  | response/common-rate (`RATE_COMMON` 1) | E1, E2 | +.090 (.020), +.095 (.015) | +.068 (.008), +.079 (.008) | RE2 2.36 away; V8E_r_effort_pre 1.99 away; V8E_ach_to_value 1.91 away; P13_summer_loss 1.56 away; RE1 1.08 away |
  | lesson/curriculum-ceiling (`CURRIC_LESSON` 1) | E1, E2 | +.146 (.023), +.149 (.014) | +.142 (.010), +.133 (.007) | V8E_ach_to_value 2.34 away |

  E1 is spaced retrieval against massed practice at 30 days (design a); E2 is the same with quitting off. D is the
  rival's g minus the base's on the same seeds and learners. The registered rule searches on seeds 0-7 and confirms on
  8-11 and 13-16; the 31-seed column (0-31 less 12) is read beside it. "Away" means the target's distance from its
  source, in its own sigmas, grows under the rival. v7f moves P13_summer_loss and H1_bottom toward their sources while
  moving five other targets away; on balance the targets still disfavour it, but not on every target. On all 31 seeds
  v7f also moves E1 (+.042, SE .008) and E3 (-.051, SE .009), which the registered 8-seed search does not flag.
  common-rate also moves E7: +.081 (SE .015) on 31 seeds at N 400, NOT SETTLED there, and +.078 (SE .0075) on the E7
  readout at N 1600 (row 426, `diag/ROW426-E7-VARIANCE.md`; that readout is adopted for advice tests from 25 Nov).
- **What changed from row 400.** Row 400 read the advice on the base before D0027, without R5, and found four such
  rivals. Row 415 (`diag/ROW415-C2-AGREEMENT.md`) found that R5 reaches the advice, and row 417 re-read every rival on
  the current base. spacing/m1f-failure-as-study (`M1F` 1, `EPS_F` .15), row 400's E1 +.056, no longer changes the
  advice by the registered rule (31 seeds: E1 +.040, SE .009; E2 +.036, SE .006). v7f's change moved from E1 to E2.
  common-rate now changes E1 as well as E2, and curriculum-ceiling's changes grew from about +.12 to about +.15.
- **What these numbers rest on.** Row 417's run (`diag/row417_e7_31.py`, pre-registered; `diag/ROW417-E7-31.md`,
  `diag/out/row417/report.json` and `report.md`), development evidence on spent seeds. The separating powers come from
  row 400's targets readout (C2: the release base with R5 and the measurement flags, N 1500, seeds 0-3); a target's
  sigma for these rows is its registered band read as plus or minus 2 sigma, a convention.
- **Row 425 (every comparison searched on 16 seeds and confirmed on 15; `diag/ROW425-SPLIT-HALF.md`).** common-rate and
  curriculum-ceiling still change E1 and E2. v7f's advice is NOT SETTLED at E2 and E3 under that rule (E2 +.052 on 31
  seeds, not confirmed at .05 on the 15-seed half; E3 -.051 on 31 seeds, short of .05 on the 16-seed search half,
  -.046, though its confirmation half reads -.056), and m1f's at E1 (+.040 on 31 seeds); both are disclosed with the
  sizes above as the likely range, not as settled changes. No label flips. **Order:** row 425's re-read ran once
  before its pre-registration was committed (a refused commit went unnoticed; the rule as run is the rule committed),
  and the 31-seed values were public before the rule was written, so its reclassifications are reported with that
  caveat. Row 426 then read E7 at N 1600 for the rivals left NOT SETTLED at E7 only (ae-interest, value/R1-slow-
  consolidation, and three unseparated ones): each reads NO CHANGE (D between -.004 and +.003), so none is disclosed
  here. A later code review found that the deranged control used in rows 417, 425 and 426 could not fail (its paired
  differences telescoped to zero). Re-read with derangements that can fail (row 429a, `diag/ROW429A-CONTROL-REREAD.md`),
  all three controls pass; the 31-seed candidate part of the rule cannot be tested by such a control on these seeds,
  so v7f's E3 and m1f's E1 NOT SETTLED readings, which rest on it, keep that caveat.
- **Not disclosed here.** coupling/no-intrinsic-growth changes E3 by -.065 (SE .013; confirmed -.081 on the other 15
  seeds, -.073 on all 31) and no target separates it: class (c) at row 425, with the label unchanged (REFERENCE AHEAD).
  Row 418 has designed the study that would separate it (a proposed study for outside researchers), not this
  disclosure.

## 37. The final rival re-scores kept every default (25 Nov 2026)

- **The disclosure.** Before the final calibration, every open rival with a built switch was re-scored on the settled
  base (`diag/final_rescores.py`, pre-registered; `diag/out/final-rescores/SUMMARY.md`). No default was rejected by the
  registered rule (posterior at most .05 against the admissible sourced alternatives). Kept: row 408's constants; PK0
  .10; the new-shortcut accuracy switch off (no target separates it); worked-example load KS32; sleep form C3-ND; the
  storage refit S16T2; E3's forgetting law ACTR.
- **Kept because the alternatives were inadmissible, not because they lost.** Row 408's constants and PK0 kept their
  defaults because every alternative failed the guard; with every cell admitted, PK .32 leads PK0's default. The
  all-cells scores are in the summary beside the verdicts.
- **Kept but inadequate.** Worked-example load is inadequate at P4_novice (z [sealed]) and the sleep form at TXS
  (z +3.42): the defaults stay because no sourced alternative does better, and the misses stand.
- **E3's forgetting law.** Its registered floor failed (NOT READ); it was kept under a later amendment, read without
  the four unresolved targets (p .999). Read that verdict as amended, not as registered.

## 38. The settled changes that joined the release base (D0029; 26 Nov 2026)

`decisions/D0029-final-calibration-settled-changes.md`. Nine settings entered the base together: the same-day failure
rule's form 2, row 408's constants (SKIP_PAV .53, Q_RUN .74, NOTICE_K 8 named), row 412's skip form with its base rate
recalibrated (SKIP_BASE -5.36, so the share of assigned work skipped stays at the level the model was calibrated at,
.035, since no source prints that share), and the short-lag effort state (EFF_HALF .44, a carry-over of .21 a school
day). Disclosed with them: the effort state rests on one soft target (a next-day carry-over of .23 in the model against
the source's about .21); the 8-week engagement episode is unsourced; and the skip form is still inadequate at three goal
targets. The skip change alters why learners skip more than how much: the skip share now correlates +.25 with
performance avoidance (goal-only form +.55).

## [sealed] P8_pre_post is read on the reliability-matched form (D0030; 26 Nov 2026)

The target's band (.85-.89) is the observed pre-post correlation of tests with reliability .95-.98 (NWEA MAP Growth
Technical Report 2024-2025, Tables 7.7 and 7.10); the harness's 40-item sitting reaches about .86-.89, so the observed
band is out of reach. V1 reads the target on the latent scale the source implies, [.867, .937]. Since the motivation
stack joined the base the observed reading fell from about .876 to .79. **The reason is partly reliability and partly
rank instability**: on the reliability-matched form the corrected correlation falls .942 to .901, and rank instability
carries about 40-45% of the drop. An earlier diagnosis (and the wording of D0030) put it all down to reliability; that
reading rested on a construct whose floor check failed, and an independent review corrected it
(`diag/ROW423D-START-RHO-DIAGNOSIS.md`, its corrections). The diagnosis's results are exploratory.

## 40. Held-out additions for the release fingerprints (D0031; 26 Nov 2026)

`decisions/D0031-heldout-additions.md`, decided before any run of the final base read them: a time-sampled gaming
statistic (`G2_heavy_ts`) read the way its source sampled students; `PS1_spin` held out and not read jointly with PS2;
and TK_trap's source raised to a full read. No setting, band or fast target changed.

## 41. What an independent review found before V1, and what was fixed (row 429; 26 Nov 2026)

Two independent reviews (one of the code merged on 25-26 Nov, one of the public claims) were run before V1.
- **A control that could not fail.** The deranged control of rows 417, 425 and 426 paired each seed with the next in
  its own set, so its mean difference was exactly zero. Re-read with derangements that can fail
  (`diag/ROW429A-CONTROL-REREAD.md`), all three pass; the 31-seed part of the rule cannot be tested this way on the same
  seeds, and readings resting on it alone say so (section 36).
- **The grading model** (rows 424 and 427, all off by default). Fixed: E3's graded step for narrow likelihoods (a dense
  grid where the quadrature collapsed), grader severity in E3's likelihood, the anchored mode's expected grade (from the
  wrong answers' mean to the right answers'), the scalar grader's reliability under clipping, and item calibration under
  each scheme's own likelihood (it had shifted difficulty by the categories' mean cut, 1.18 logits on a test world).
  Every default stays byte-identical to the model before these fixes.
- **The wiki-reference check** (printed precision, rounding, DOIs with parentheses, empty references and others) and
  the label script. Rows 424 and 427's floor reports were read before these fixes and are not re-run.

## 42. The final calibration kept the settled base (26 Nov 2026)

- **The outcome.** V1's release base is the settled base of D0029-D0031 (B1); no further setting was adopted and there
  is no D0032 (`diag/final_calibration.py` and its amendments; `diag/out/final-calibration/`). Stage C kept B1: the joint
  fit's point failed the guard at P1_share ([sealed] against [[sealed], [sealed]]), moved DV1_r_maths_verbal out of band and failed
  known-answer B2. A constrained refit (stage R) was registered after stage C had been read, so it is post hoc; its
  point (START_RHO 0, GAME_BASE -6.3, GOAL_SCALE .54, V8E2_PHI .44, V8E2_A .44, V8F_CA .23) also failed its
  confirmation, with DV1_r_maths_verbal at .3996 against [.15, .35]: KEEP B1.
- **What that leaves.** START_RHO stays 1, so the model's prior-knowledge/gain correlation stays above Simonsmeier et
  al.'s (2022) interval (+.19 in row 423, read on the base before D0029, against -.059 [-.150, .034]); that miss
  is disclosed, not fixed. On the final base it reads +.188 (SE .003, 20 seeds; stage C's direct reading of B1): .154
  above the interval's top, an implausibility of 5.26.
- **What an independent review of the calibration found** (26 Nov; it changes no verdict, since the outcome is KEEP):
  the refit's bar ("S beats 41.51") could not fail inside its box, because 27.65 of B1's 41.51 is the prior-knowledge
  target, which any point with START_RHO at or below .28 fixes; DV1_r_maths_verbal's scored centre (.367, from a band
  widened over its reliability range) lies outside its own live band, so the fit pushes it to the edge; two of the
  refit's three constraints rest on emulators with no skill (leave-one-out R2 .11 and -.08); and the guard tolerates a
  key outside its band (P1_share read [sealed] at the refit point and passed). These would matter for any later refit under
  the same rule, and are recorded for the next calibration.
- **The release fingerprints** (26-27 Nov; `discrimination_v2.py` Amendment 4; `out/discrimination-v2/result-v4.json`,
  `heldout-v4.md`), run once on B1: all 28 ablation arms, ablations on seeds 0-4 and the base on seeds 0-9 (spent).
  Every one of the 42 held-out keys with a floor passes it (a 4 SD shift detected, no false positive at 0). 28 of the
  46 held-out keys are moved by at least one mechanism (|z| >= 3), 14 by none and 4 are unspecified. Against the
  previous base, IL1_d1, P1_gain_1101b and P4_expert lost their mover and P4_novice gained one; G2_heavy_ts and
  PS1_spin are new held-out keys. The held-out read on B1: 25 of the 38 keys with a band in it (8 have no band).
  Out of band: AT1_d, D1_interactivity, IL1_d1, LA_diff, LC_rho, NWa_r, P10_spurt, P10_var_ratio, P4_novice,
  P7_level_ratio, PS1_spin, RF1_d and Z3_increase (by [sealed] SE, the nearest). G2_heavy_ts passes its held-out read
  (.111 against [.059, .210]); PS1_spin fails its own (.138 against [.005, .120]).
- **Four clauses graded blind after the read** (D0033, 27 Nov): G2_heavy_ts's size clause and P8_pre_post_dis's are
  hazy (report-only), IAFM_delta_positive's direction soft (a fit band) and IAFM_theta_below_mastery's contested. None
  of the four counts as an acceptance test, so G2_heavy_ts's pass above is a report-only reading, not a passed test.

## 43. The simulator equalises cohort means within a school year (27 Nov 2026)

- **What it does.** A lesson adds a gain to a learner's level theta that does not grow with theta
  (`G_LESSON x rate x prep x (1 - theta / L)`), and ability is the logarithm of theta, so a lesson lifts a low-starting
  cohort much further than a high-starting one. Cohorts that start apart converge on the content they are taught within
  about a school year: in a check of three simulated cohorts started 3 national SD below, at and above the default, the
  taught components ended much closer together after a school year, while the untaught ones kept the whole gap (the
  population profile's validation, a post-V1 prototype).
- **What it does not affect.** Ranks within a cohort persist, because learners' ceilings and learning rates differ;
  the within-cohort targets are unaffected.
- **What follows for V1.** The simulator does not support comparisons of the mean levels of cohorts, schools or groups,
  and no V1 target tests them. A lever acting on how fast learners learn (an instruction factor on lesson gains, or the
  level of the general factor b) is being tested after V1.

## 44. The shape of the practice curve on open step data (25 Nov 2026)

- **What was tested.** A pre-registered comparison of linear, log, saturating-exponential and flexible curves for answer
  correctness by practice opportunity, fitted within learner, on slepemapy (Czech and Slovak school geography; 262,502
  answers from 10,062 learners on 60 places), with a planted-form detection floor run first. Log beat linear by
  +0.00428 nats per answer [0.00376, 0.00481] against a floor of 0.00126, on 54 of 60 places, and sat 0.00007 from the
  flexible curve. The curve is concave: about a third of the rise over 16 opportunities comes at the first re-encounter.
  The floor cannot tell log from a saturating exponential, so that pair is unresolved.
- **The simulator's own curve.** Run through the same estimator, the simulator's rise over 16 opportunities on one
  component is about 0.5 logit against the data's 1.72, below what the estimator resolves, with the shipped
  `1.6 log(theta / .6)` map and with a linear map alike. Its mean level rises almost linearly, the shipped map is
  near-linear over that range, and there is no large first step (13% of the rise against 32%). A component's 20 items
  are not one fact asked again with feedback, so part of the gap is expected.
- **What follows for V1.** The result neither sources nor contradicts the ability map's constants. The simulator is
  unchanged; a fact-level comparison through the per-item memory engine, and whether the per-opportunity gain is too
  small, are after V1.

## 45. Summer loss against an untuned source: right direction, about a third of the size (25 Nov 2026)

- **What was tested.** A held-out check the calibration never saw: Paechter et al. (2015), 110 Austrian children of
  about 11 who took the same arithmetic test just before and just after a nine-week break and lost .728 SD of the
  pre-break score (Table 1, p. 1406). Over a 63-day break the simulator loses .256 SD (SE .0017) against a registered
  band of [.559, 1.009], widened for the test's reliability: FAIL, right sign, too small. At its own 84-day break it
  loses .291 SD; after 45 school days back it recovers in the source's direction.
- **How the check got a reading.** The registered sensitivity check failed narrowly twice (a forgetting-off world read
  slightly below zero). The second amendment, stated in advance for that case, put the two sittings on common random
  streams, after which the check passed. Both amendments were committed before their runs, and the first run's result
  was discarded unread.
- **What follows for V1.** The summer break stays at rung C0. The source differs in age, test, country and break
  length, and is one small study; whether the simulator under-forgets over long breaks is after V1. The same
  one-third ratio appears in the practice-curve comparison (section 44).

## 46. The gaming target is read in a different unit from its source (27 Nov 2026)

G2_share, the share of tutor attempts spent gaming the system, is tuned to the band .01 to .06 from Baker et al. (2004).
The article prints 3% of 563 twenty-second observation windows, and a window counts as gaming only when it holds several
rapid actions. The simulator reads a share of attempts. Because a gaming window holds more attempts than an ordinary one,
the attempt-level share is probably two to four times the window share, so V1's band is probably too low and V1's
learners probably game too rarely. GAME_BASE and GOAL_SCALE are fitted to this band, and G2_heavy and G2_partial follow
from it; other targets move little. V1 keeps the band as fitted. Release 1.0.1 derives an attempt-level band, states the
attempts-per-window assumption it rests on, refits the two constants and re-runs the target check.

## 47. Carry-over of past learning conditions: a switch, off in V1 (28 Nov 2026)

When a cohort's learning conditions change, the model's standing on the next grade's content follows the new conditions
within months: a past gap keeps about 6% of itself on the next grade's test, where a one-year teacher effect keeps about
half (Chetty, Friedman & Rockoff 2014b). Two properties cause it: lesson preparation is relative within a cohort, so a
cohort's shared history cannot carry through it, and new content starts near zero, where the ceiling barely binds
(section 43 describes the same equalising within a year). V1 holds a switch for a candidate mechanism, in which the
learning rate and working capacity follow partly a slowly updated record of past conditions (`CARRY_KAPPA`,
`CARRY_TAU`, with the level itself `COND_LEVEL`; D0036). It ships switched off, and off it changes no output. Turned on
at kappa .5 and a one-year time constant, it keeps .39 of a past gap on the next grade's test (95% interval .36-.42; a
pre-registered run of eight seeds and 250 learners, inside the .20-.60 band), and it changes nothing while conditions are
steady. Its two constants have no source of their own, a one-year test does not identify its time constant, and which
events count as a change of conditions (summer, interventions, class changes) is not decided: nothing in V1 changes the
level. Its held-out check (a temporary shock to home conditions, which observed data show does not recover) did not
discriminate: the shock recovers both with the switch off and with it on, so the switch is not recommended on and stays
off for the next release as well.

## 48. Missed school days: a switch, off in V1 (28 Nov 2026)

V1 can make learners miss school days (`ABSENT_DAYS`, off by default; D0037): an absent learner does no practice that
day and is given a missed lesson on return; off, it changes no output. Checked against studies that follow the same
students across years, a missed day cost the model about .0035 SD of a maths test (.0024-.0045), where those studies find
about .006 (.004-.010): the model's day costs less, at or below the edge of the sourced range, and its loss fades within
a year. That reading used a prototype which, on the first lesson day, left absent learners the component memory's record
of the lesson they missed; the switch as shipped corrects it, and with it a missed day costs about .003 SD (the interval
not yet recomputed).
Chronic absence across districts lines up with lower standing much more than the lost days explain; most
of that association is the circumstances behind absence, which this switch does not model, and every learner misses the
same number of days. The switch is not validated and is not yet recommended for adoption.

## 49. The leaderboard check reads a different group of low performers from its source (28 Nov 2026)

N2_bottom, a held-out check, asks that a class leaderboard not lower the weakest students' daily practice by more than
5% (band at least -.05), from Bursztyn and Jensen's (2015) leaderboard study. The source ranked "weakest" within each
student's own classroom, on the month before the leaderboard appeared; V1 reads the bottom quarter of the whole
cohort. In classes of mixed attainment the two groups nearly coincide. In classes sorted by attainment they differ,
and the check read under V1's definition is the one that blocked placing learners into classes by attainment for the
next release. V1 reports N2_bottom (and N2_top) under the cohort definition. Which definition the next release reads,
and the re-run of the placement screen on it, are open.

## Not done here, and the next action for each (PLAYBOOK 12.0)

| item | state | next action and holder |
|---|---|---|
| the EdNet licence route (158, 159) | SETTLED | the erratum record for learning-graph-budget-2026 and the two drafts' in-place corrections (outside this file; under the programme's private research folder) |
| `MEM_FAST`'s registry label (16) | OPEN | main session: `constants.yaml` `role` set to dataset-derived (registry edit) |
| OPT0 docstring wording (17) | OPEN | main session, when flight 2 releases the pins |
| per-constant advice shares (26, 114) | OPEN | multi-seed re-screen or ensemble priors (row 114) |
| the hazy-band refit (15) | OPEN | refit with soft bands (row 15) |
| attribution-gate targets (127) | OPEN | data-expert names candidates; main session writes the target records |
| second reader for the rival audit (43) | OPEN | a blind second coder on a sample of codes |
| the expertise-reversal mechanism (188) | DISCLOSED for V1 | a sourced reversal form (Kalyuga et al. 2001, 2003), tested on P4 and B6 together; clone first (world.py is pinned) |
| value and achievement at age 9-10 (33) | DISCLOSED for V1 | a decision on which Grade 4 source the band rests on, then a refit or a sourced reason the simulator reads high |
| the item boost's half-life (258a) | DISCLOSED for V1 | a lag-binned fast-trace re-fit on both corpora with its own detection floor, then a re-baseline |
| the organiser effect's growth with delay (258b) | PARKED for V1 | no V1 output calls the organiser branch, and Luiten's rise is about one SE; revisit with a lesson simulator statistic (C4) |
| occasion instability in rich tasks (258c) | DISCLOSED for V1 | an occasion-instability form sized on Shavelson et al. 1993, tested on P5 and 4a together |
| the sleep and interference rivals' scores (401) | DISCLOSED for V1 (section 20) | build the `R401_CS` switch into `world.py` (default off, byte-identical when off) so C3-ND enters the release base; a form that reproduces the testing-by-sleep interaction and Abel et al.'s 7-day result; read Backhaus et al. 2008 pp. 78-80 |
| SA1's reference size in the code (245) | OPEN | `diag/known_answers.py` SA1 block and the row 245/196 readouts moved from .78 to .46, with their own run |
| the eight arms with no fingerprint (223) | CHECK | re-read against the rebuilt fingerprints before the text is final |
| the summer break's independent test (C0) | DISCLOSED for V1 (section 34) | David: register an untuned summer target (a later-grade summer with dated fall and spring waves, or SU1 held out of row 243's dials), then a C1 specification |
| the chunk takeover's disagreement (CHUNK_1104) | DISCLOSED for V1 (section 35) | David: the 38-seed re-test puts P1_share [sealed] paired SE out ([sealed]); a corrected takeover needs P1_share's band reviewed or a compensating form, as a new registration |
| the three rivals that resize the advice (400, 416, 417) | DISCLOSED for V1 (section 36) | row 425 done (v7f and m1f NOT SETTLED, disclosed as a range); coupling/no-intrinsic-growth (class (c), E3 -.065) to a discriminating-design search; a designed experiment for the others only if the targets stop disfavouring one |
