# Shared retention check: reference curve and bands (item `e3-gap-decomposition`)

Memory read: MEMORY.md

**Asked** (coordination handoff and response of 6 Dec 2026,
`studies/simulation/whole-model/out/audit/e3-simulator-coordination-{handoff,response}-2026-12-06.md`, section 2):
before either the simulator's memory repair or E3's forgetting work is adopted, both are read against one retention
curve from spent public data: correctness on re-encountering a component, by gap since the last encounter (1 h to
60 d), with the selection of who returns taken out. One script computes the reference and its bands once, and they
are committed before either side reads an arm.

**Registration:** the docstring of `retention_ref.py` (statistic, conditioning, bands, pass rule, separation rule,
floor, priors). Feasibility record `out/feasibility.json` (passes the gate).

**Disclosure.** Bridge to Algebra 2008-09 half A (`b89A`) is development only under R1173: its curve is reported in
its own row and is in no band. Half B is never opened. Every other corpus is spent and public.

## Floor (drawn outcomes on each corpus's real schedule; no real outcome read)

All four checks pass on all four public corpora (`out/floor-<corpus>.json`): a no-forgetting world reads flat, a
selection-only world reads flat after conditioning (its raw drop reached -.05 to -.13 at 30 d), a planted log-time
forgetting curve is recovered within max(.01, 2.58 se), and a correct model's curve passes its own band while a
no-forgetting curve fails it.

Two designs failed the floor in development, before any real outcome was read, and are recorded in the docstring:
- **Direct standardisation over pre-gap strata** left -.011 to -.015 of planted selection at 14-60 d on three corpora.
  A running ability estimate is too noisy to hold who returns late. A learner fixed effect replaced it.
- **Pointwise 95% intervals** failed a correct model on EDM Cup and bridge06: across six bins, a correct curve falls
  outside at least one about a quarter of the time. The bands are simultaneous (sup-t) instead.

## Reference and bands

Computed after the registration commit (a2a2ffed05) and before any model arm was read. Files: `out/ref-<corpus>.json`
(curves, pointwise and simultaneous intervals, raw drops), `out/bands.json` (the bands both sides read).

D(b) is the drop in correctness from the 1 h bin, within learner, with the pre-gap state, component difficulty and
experience held. Each band is simultaneous at 95% (sup-t, c 2.54 to 2.64). "sep" is the registered separation reading
at margin .02: S means SEPARATES AT MARGIN, C means CANNOT SEPARATE AT MARGIN.

**Per-corpus bands (E3 reads each law on each corpus).** Each cell is D [lo, hi] and the separation reading.

| bin | EDM Cup (27,865 learners) | ASSISTments 2012 (18,766) | bridge06 (1,105) | XES3G5M (18,066) |
|---|---|---|---|---|
| P(1h) | .621 | .637 | .770 | .792 |
| 1d | +.012 [+.007, +.016] S | +.014 [+.006, +.022] S | -.009 [-.018, +.000] S | -.010 [-.014, -.007] S |
| 3d | +.002 [-.003, +.007] S | +.003 [-.005, +.011] S | -.024 [-.036, -.013] C | -.018 [-.023, -.014] S |
| 7d | -.002 [-.008, +.003] S | -.012 [-.019, -.005] S | -.050 [-.059, -.042] S | -.059 [-.063, -.056] S |
| 14d | -.010 [-.017, -.002] S | -.019 [-.026, -.012] S | -.085 [-.098, -.072] C | -.054 [-.059, -.050] S |
| 30d | -.010 [-.020, -.000] C | -.018 [-.026, -.010] S | -.100 [-.122, -.079] C | -.066 [-.072, -.060] S |
| 60d | -.012 [-.028, +.004] C | -.024 [-.032, -.016] S | -.121 [-.182, -.061] C | -.066 [-.073, -.059] S |

Every per-corpus band's width is sampling noise only (share 1.00).

**Raw drops.** These have no conditioning; they show how much selection was removed. At 30 d the raw drop is -.040
on EDM Cup, +.060 on ASSISTments, -.089 on bridge06 and -.036 on XES3G5M. On ASSISTments, who returns late is
*stronger*, which is the opposite of the floor's plant. The raw curve rises with the gap, and conditioning turns it
into a drop. The size of that change (.078) is within the range the floor's plant produced and removed (.05 to .13 at 30 d).

**Pooled band (the simulator reads each arm here).** It spans the four public corpora.

| bin | lo | hi | width W | between-corpus spread | sampling share | separation |
|---|---|---|---|---|---|---|
| 1d | -.018 | +.022 | .040 | .024 | .39 | CANNOT SEPARATE AT MARGIN |
| 3d | -.036 | +.011 | .047 | .027 | .42 | CANNOT SEPARATE AT MARGIN |
| 7d | -.063 | +.003 | .066 | .057 | .14 | CANNOT SEPARATE AT MARGIN |
| 14d | -.098 | -.002 | .096 | .076 | .21 | CANNOT SEPARATE AT MARGIN |
| 30d | -.122 | -.000 | .122 | .090 | .26 | CANNOT SEPARATE AT MARGIN |
| 60d | -.182 | +.004 | .186 | .109 | .41 | CANNOT SEPARATE AT MARGIN |

**Separation, stated before reading.**
- The pooled band cannot separate two memory forms at the .02 margin in any bin. Two simulator arms can both pass
  while differing by up to W(b): .04 at 1 d, .12 at 30 d, .19 at 60 d.
- Most of that width is between-corpus spread: the sampling share is .14 to .42. The corpora disagree with each other
  more than each disagrees with itself.
- So on the pooled band, BASE and ADOPT are told apart only where their drops differ by more than W(b), or where one
  of them leaves the band.
- Per corpus, the bands separate at the margin in 18 of 24 corpus-bins (1 d to 60 d). The exceptions are bridge06 at
  3 d and 14 d to 60 d, and EDM Cup at 30 d and 60 d. pow50 against ACT-R is decidable at the margin everywhere else.

**Development row (R1173, in no band).** Bridge 2008-09 half A: P(1h) .745, 2,621 learners, D -.009 (1 d), -.030
(3 d), -.042 (7 d), -.065 (14 d), -.071 (30 d), -.054 (60 d). It falls inside the pooled band in every bin.

## Reading

- The corpora disagree about how much is forgotten, and the disagreement is larger than the sampling noise. Over
  30 d, the drop is about .01 to .02 on the two ASSISTments corpora and .07 to .10 on XES3G5M and bridge06.
- The 1 d bin is slightly *above* 1 h on both ASSISTments corpora (+.012, +.014). A spacing or consolidation benefit
  would look like this. A within-day recency cost at 1 h would too.
- None of this is a model result. No arm has been read.

## Amendment 1: the 1d-referenced pooled band (6 Dec 2026, for the simulator)

The simulator's stream has no re-encounter in the 1h bin, so it reads D1(b) = D(b) - D(1d) for 3d to 60d, with the 1d
reference taken inside each bootstrap resample (`retention_ref.py`, docstring AMENDMENT 1; `out/bands-1d.json`). The
floor on D1 passed every check on all four public corpora before any real D1 was read (`out/floor1d-*.json`).
E3's 1h-referenced bands and `bands.json` are unchanged.

| bin | pooled lo | pooled hi | width | between-corpus spread | sampling share |
|---|---|---|---|---|---|
| 3d | -.026 | -.003 | .023 | .007 | .69 |
| 7d | -.052 | -.009 | .044 | .035 | .20 |
| 14d | -.088 | -.015 | .074 | .055 | .26 |
| 30d | -.111 | -.012 | .099 | .069 | .30 |
| 60d | -.171 | -.009 | .163 | .089 | .46 |

- The pooled band separates two forms at the .02 margin in none of the five bins. Per corpus, 15 of 20 bins separate
  (EDM Cup 4 of 5, ASSISTments 2012 5 of 5, bridge06 1 of 5, XES3G5M 5 of 5).
- Sensitivity (reported only, in no band): refitting each corpus with the 1h rows dropped, as the simulator's stream is
  fitted, moves D1 by .004 or less on EDM Cup to 30d, ASSISTments and bridge06. On EDM Cup at 60d it moves -.007. On
  XES3G5M it moves +.005 to +.014 from 7d to 60d, which is outside that corpus's own band. Every sensitivity value is
  inside the pooled band, and a pooled band built from the sensitivity curves would differ by .008 at most at any edge.

## Deviations

- **Row caches.** The KDD and EDM Cup caches are the ones e3-forgetting-actr and flight 3 read.
- **ASSISTments.** The 2012-13 export was re-fetched from its official Drive link. Its MD5 matched the registry. The
  rows came straight from the zip: original problems, a skill tag, `correct` 0/1, no open response. That left 2,622,851
  of 6,123,270 rows. 3,196,113 rows had no skill tag.
- **Rows read more than once.** Repeats of the same item are re-encounters of its component, so item memory is inside
  the drop. E3's gap decomposition separates it later.
