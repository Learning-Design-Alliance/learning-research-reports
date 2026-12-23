"""
The shared retention check of E3 and the simulator: one reference curve and one band per gap bin, registered before
either side's memory fix is read against it (ledger item `e3-gap-decomposition`; agreed in
studies/simulation/whole-model/out/audit/e3-simulator-coordination-handoff-2026-12-06.md section 2 and
e3-simulator-coordination-response-2026-12-06.md section 2, 6 Dec 2026).

Registered 6 Dec 2026, before any model arm (simulator BASE, ADOPT, RIV-DL, RIV-CH; E3 pow50, ACT-R) has been read
against these bands. This script reads no model output. The floor (below) ran on drawn outcomes before any real
reference number was read.

WHY. The simulator's memory repair (LearnerSim two-trace-memory) and E3's forgetting work must not pull in opposite
directions. Both are read against one short-gap and long-gap retention curve from spent public data, computed once by
this script, with the selection of who returns after a gap (V_sel) taken out so it does not read as forgetting.

DATA. READS CORPORA (aggregates only are written; no learner row, item or skill name leaves the scratchpad):
  edmcup2023           EDM Cup 2023 (ASSISTments Data Terms of Use: non-commercial, no redistribution). The
                       state-estimator benchmark's admitted table (bench_edmprep / bench_edmcup, DESIGN 2.3: one row
                       per problem log, y = first response is correct_response, open-response logs excluded), read
                       from <scratchpad>/actr2/edmcup/edmcup-rows.npz (the table e3-forgetting-actr read).
  assist2012           ASSISTments 2012-13 export (WPI terms: research use, no redistribution), read from the zip
                       ($ASSIST_DIR/assist2012.zip, MD5 049675fdba1f887fa7917c051e0e6c46): original problems only
                       (`original` 1), a skill tag present, `correct` in {0, 1}, problem_type not open_response
                       (an open response is marked on submission: the edmcup-uor-correctness issue).
  kddcup2010-bridge06  KDD Cup 2010 Bridge to Algebra 2006-07 (DataShop terms: research use, no redistribution), the
                       flight-1 row cache (<scratchpad>/flight1/rows-main.npz, as e3-forgetting-actr read it; built by
                       persistence_readability._build_cache, the code flight3_read._cache repeats): one row per step
                       attempt, y = correct first attempt.
  xes3g5m              XES3G5M (MIT), $XES_DIR/attempts.tsv from data/ingest/xes3g5m/flatten.py.
  kddcup2010-bridge0809 HALF A ONLY ("b89A"), DEVELOPMENT ONLY UNDER R1173, DISCLOSED: the flight-3 read's half-A
                       row cache (studies/measurement/flight3-persistence-floor/flight3_read.py). Its curve is reported in
                       its own row and is in NO band. Half B is never opened: only the half-A cache is read.
All four public corpora are spent. Nothing sealed is read (no simulator run here; sealed.py does not apply).

THE STATISTIC. One re-encounter = a row whose learner has met the same component before. The component is the
corpus's knowledge-component tag of the row as the benchmark tables carry it: the KC combination (`combo`) on
EDM Cup and the KDD corpora, `skill_id` on ASSISTments, the question's concept string on XES3G5M. A row tagged with
several KCs is one re-encounter of that combination, not one of each KC (expanding it would count one answer
several times).
  gap g      time since the learner's previous row on the same component (ties broken by file order)
  bins       a partition of g on a log scale, each bin centred (geometrically) on its nominal gap, edges at the
             geometric means of neighbouring nominal gaps:
               1h  [12.2 min, 4.90 h)    1d  [4.90 h, 1.73 d)   3d  [1.73 d, 4.58 d)   7d  [4.58 d, 9.90 d)
               14d [9.90 d, 20.5 d)      30d [20.5 d, 42.4 d)   60d [42.4 d, 84.9 d)
             Gaps under 12.2 min (repeats inside one problem or burst) and over 84.9 d are not read.
  y          correctness of the re-encounter (EDM Cup y; ASSISTments correct; KDD correct first attempt; XES response).

CONDITIONING (so selection of who returns does not read as forgetting). The drop D(b) is the coefficient of bin b
(1h the reference) in a linear probability model of y over the binned re-encounters with
  - a LEARNER FIXED EFFECT: the gap effect is estimated within each learner, so which learners return late (their
    stable level) cannot read as forgetting;
  - the learner's PRE-GAP STATE on the component, as indicators: the outcome of the previous encounter (last 0/1);
    prior encounters of this component, banded {1}, {2-3}, {4-7}, {8-15}, {16-31}, {32+}; prior accuracy on this
    component, banded [0, 1/3), [1/3, 2/3), [2/3, 1), {1};
  - the component's DIFFICULTY: the first-encounter accuracy of the component over all learners in the input (shrunk
    toward the mean with 10 pseudo-rows), in deciles of its distribution over the binned rows (cut points from the
    input), so which components are revisited late cannot read as forgetting either;
  - the learner's EXPERIENCE: prior rows of any component, banded <16, 16-63, 64-255, 256-1023, 1024+.
The curve read is D(b); D(1h) = 0. P(1h), the mean outcome in the 1h bin, is reported beside it, and so is the raw
drop (bin mean minus 1h mean, no conditioning), so the selection removed is visible. A bin is readable when it has at
least 300 rows and 30 learners with rows in it and in another readable bin; bins are taken in order and the 1h bin must
be readable (else the corpus is UNREADABLE). The estimand is a within-learner gap effect on the probability scale,
weighted as least squares weights learners (by their within-learner variation in gaps); it assumes the gap is not
chosen on the next outcome beyond what the pre-gap state carries. First-designed statistic (directly standardised
over 2 x 5 x 4 x 5 pre-gap strata, then with component difficulty and finer ability) failed the floor's selection
check on three of four corpora (residual -.011 to -.015 at 14d-60d, from noise in a running ability estimate); that is
why the learner fixed effect replaced it, before any real outcome was read.

  A MODEL'S CURVE uses the same function: `curve(learner, comp, t, y, p=model_p, spec=ref["spec"])` builds the design
  from the observed outcomes y and regresses the model's probabilities p in place of y, on the same rows, bins and cut
  points (E3: its forecast on the rows `rows(<corpus>)` returns, joined by `row`). A simulated stream is passed as its
  own (learner, comp, t, y) with no spec: its own bins, cut points and fixed effects. Its drop is a within-learner
  contrast in its own population, which is why the drop and not the level is read.

UNCERTAINTY. Learner bootstrap: learners resampled with replacement (the unit that returns or not), 1,000 resamples,
seed 20261206. The band is SIMULTANEOUS over a corpus's readable bins (sup-t): D(b) +- c se(b), with se(b) the
bootstrap SD and c the 95th percentile over resamples of max_b |D*(b) - D(b)| / se(b) (pointwise 95% percentile
intervals are reported beside it). Pointwise intervals failed FL-READ on EDM Cup and bridge06 in development: a
correct model is outside at least one of six pointwise 95% intervals about a quarter of the time. Within-learner
demeaning does not change when a learner is repeated, so each
resample re-solves the least squares from per-learner cross-products (exact, not approximate).

THE BANDS.
  Per corpus (for E3, fitted per corpus): bin b's band is the simultaneous 95% band of that corpus's D(b). Its width
  is all sampling noise (share 1.00). It is conservative for a model scored on the same rows: learner sampling moves
  the model's curve with the data's, and the band holds that variation as well as the outcome noise.
  Pooled (for the simulator, which models no single corpus): over the four spent public corpora readable at bin b,
  band = [min_c lo_c(b), max_c hi_c(b)]. Its width W(b) splits into between-corpus spread (max_c D_c(b) -
  min_c D_c(b)) and sampling noise (the rest); `sampling_share` = 1 - spread / W is stated per bin (the simulator
  session's added condition). At least two corpora must reach a bin for a pooled band there. b89A is in no band.

PASS RULE (registered; NOT applied to any arm in this task). A model's curve passes a band when, at every readable bin
b >= 1d, lo(b) <= D_model(b) <= hi(b). excess(b) = max(lo(b) - D, D - hi(b), 0); max_excess = max over bins.
  "RETENTION PASS: <model> ON <band>"                  max_excess == 0
  "RETENTION FAIL: <model> ON <band> AT <bins>"         otherwise
The simulator reads each arm (BASE, ADOPT, RIV-DL, RIV-CH) on the pooled band; E3 reads each law (pow50, ACT-R) on
each corpus's band. A fix is adoptable only if its curve passes AND it moves no target flights 2 or 3 pinned (each side
reads that clause with its own flight scorer; this script does not). Neither side reads an arm against a band before
the simulator session has signed these bands in its response file.

SEPARATION (registered; declared before reading). A band of width W(b) can hold two curves that differ by up to W(b),
so a bin can tell two memory forms apart only when they differ by more than W(b). With the margin M = .02 (two points
of correctness, a fifth to a tenth of the 30-day drops expected):
  "SEPARATES AT MARGIN"            W(b) <= M: two forms differing by more than M cannot both pass bin b
  "CANNOT SEPARATE AT MARGIN"      W(b) > M: forms differing by up to W(b) can both pass; said before reading
At read time, for a pair of arms A, B (BASE / ADOPT on the pooled band; pow50 / ACT-R on each corpus band):
d(b) = |D_A(b) - D_B(b)|; where d(b) > M and both pass bin b, the bin reads "NOT SEPARATED: <A>/<B> AT <bin>" and the
pair's choice cannot rest on it. The model side reports its own seed noise (the SD of its curve over worlds or folds);
a d(b) under twice that SD is noise, not a difference.

FLOOR (run first, on drawn outcomes on each public corpus's own schedule: learners, components and times kept, every
outcome replaced; no real outcome is read). Row logit
  eta = theta_l - b_c + 0.3 log(1 + nprior) - delta log(1 + g_days) ,   theta_l ~ N(logit(.70), 1), b_c ~ N(0, .5)
  selection: theta_l -= 0.8 z(l's share of re-encounters with g > 3 d), b_c += 0.5 z(c's mean log gap) (weaker
             learners and harder components return late)
  F-FLAT       no selection, delta 0
  F-SEL        selection, delta 0
  F-FORGET     no selection, delta .25 (a log-time forgetting curve of known shape)
  F-SELFORGET  selection and delta .25
  Truth T(b) (F-FORGET, F-SELFORGET): mean over every binned re-encounter of sigma(eta) with g drawn from bin b's own
  gaps, minus the same at 1h.
Floor checks (each must pass on every public corpus before a real number is read; 200 resamples):
  FL-FLAT   F-FLAT: |D(b)| <= max(.01, 2.58 se(b)) at every readable bin
  FL-SEL    F-SEL: raw drop at the longest readable bin <= -.02 (the plant bites) AND |D(b)| <= max(.01, 2.58 se(b))
            at every readable bin (the conditioning removes it)
  FL-REC    F-FORGET: |D(b) - T(b)| <= max(.01, 2.58 se(b)) at every readable bin, and D falls from 1d to the longest
            readable bin, no step up by more than .005 (the planted shape is recovered)
  FL-READ   the pass rule, read as E3 will read it: the curve of F-SELFORGET's TRUE probabilities (a correct model,
            `curve(..., p=true p)`, design from the drawn outcomes) passes F-SELFORGET's own band, and the
            no-forgetting curve (D = 0) fails it.
Under selection AND forgetting the within-learner drop is not T: least squares weights the late-returning (weaker,
p nearer .5) learners differently from a row average, and their probability-scale drop is larger (EDM Cup, dev run:
30d -.150 against T -.135; without selection -.138 against -.137). That is a difference of estimand, not of model,
which is why a model is read through the same statistic on the same rows (FL-READ), never against T. F-SELFORGET's
distance from T is reported, not checked.
A corpus failing any check is NOT READ (FLOOR): its reference is reported and it is in no band.

PRIORS (written before the reference was read). Every floor check passes on every corpus .8. Pooled bands at 7d-30d
wider than M = .02 (CANNOT SEPARATE AT MARGIN) .8, because corpora differ in practice regime; per-corpus bands
narrower than M at 1d-14d .8 (wider on bridge06, the smallest corpus).

    LDA_SCRATCH_DIR=<scratchpad>/data python3 retention_ref.py prep <corpus>|all   # row caches (scratch)
    python3 retention_ref.py floor <corpus>|all     # out/floor-<corpus>.json; skips done unless --force
    python3 retention_ref.py ref <corpus>|all       # out/ref-<corpus>.json
    python3 retention_ref.py band                   # out/bands.json and the band table
    python3 retention_ref.py feas                   # out/feasibility.json
Each step writes its own file and a rerun skips what is on disk; no step runs near 30 minutes.

AMENDMENT 1 (6 Dec 2026, requested by the simulator session before any arm was read). A registered addition: nothing
above changes, bands.json and E3's per-corpus 1h-referenced bands and E3's reading are untouched. Asked for in
studies/simulation/whole-model/out/audit/e3-simulator-coordination-response-2026-12-06.md section 7: the simulator's
stream has no re-encounter in the 1h bin (one sitting a day, one block per component), so every arm would read
UNREADABLE against a 1h reference. Written before any 1d-referenced real number was read; the floor below ran first.
  STATISTIC  D1(b) = D(b) - D(1d) for b in 3d, 7d, 14d, 30d, 60d: `curve(..., ref="1d")`. The regression is the
             registered one (same conditioning, fixed effects, readable bins, cut points); the 1d coefficient is
             subtracted inside each learner-bootstrap resample, not from band edges, so se(b) and the sup-t band are
             those of the difference. Same B 1,000, seed 20261206, sup-t over the readable bins 3d..60d. The point
             estimate equals D(b) - D(1d) of ref-<corpus>.json exactly (asserted when the band is built).
  READABILITY (for a stream read with ref "1d") The 1d bin must be readable in place of 1h: at least 300 rows (it is
             then the first readable bin; the 30-learner rule applies to later bins as registered). A 1h bin is used
             in the regression when it is readable (as on all four corpora) and is skipped otherwise, without making
             the stream UNREADABLE. The simulator reads its arm as curve(learner, comp, t, y, ref="1d"), no spec.
  POOLED BAND (bands-1d.json) For b in 3d..60d, over the four public corpora that pass the 1d floor and reach b:
             [min_c lo_c(b), max_c hi_c(b)], sampling share stated, at least two corpora. b89A is in no band.
  PASS AND SEPARATION  As registered, with 1d the reference: a curve passes when lo(b) <= D1_model(b) <= hi(b) at
             every readable b >= 3d ("RETENTION PASS: <model> ON <band> (1d-referenced)" / "RETENTION FAIL: <model>
             ON <band> (1d-referenced) AT <bins>"); separation at the margin M = .02 as registered.
  SENSITIVITY (reported, in NO band) Per corpus, the same D1 with the 1h rows dropped from the regression
             (`curve(..., ref="1d", drop_1h=True)`), which is how the simulator's stream is fitted perforce. The 1h rows
             enter the conditioning coefficients (last outcome, prior counts, accuracy, difficulty, experience) and the
             fixed effects; dropping them shows how much they move D1. THE BAND is the variant keeping them, because the
             amendment asks for the registered corpus curves re-referenced, so the 1d-referenced band and E3's
             1h-referenced bands describe one fitted curve per corpus; the sensitivity says how far a fit without the
             1h rows would sit from it. If it sat outside a corpus's band, the simulator would be told before reading.
  FLOOR      The registered worlds and draws (seed 20261206, B 200) read on D1, truth T1(b) = T(b) - T(1d), with the
             same four checks (FL-FLAT, FL-SEL with the raw drop from 1d to the longest bin, FL-REC from 3d, FL-READ);
             both variants are run, the band variant gates. out/floor1d-<corpus>.json; mutation tests in
             out/feasibility.json (verdict RETENTION-1D, checks FL-*-1D).
    python3 retention_ref.py floor1d <corpus>|all   # out/floor1d-<corpus>.json
    python3 retention_ref.py ref1d <corpus>|all     # out/ref1d-<corpus>.json (band and no1h variants)
    python3 retention_ref.py band1d                 # out/bands-1d.json and the table
"""
from __future__ import annotations

import csv
import io
import json
import math
import os
import sys
import time
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = HERE / "out"
sys.path.insert(0, str(REPO / "shared"))

HOUR, DAY = 3600.0, 86400.0
NOMINAL = [("1h", 1 * HOUR), ("1d", 1 * DAY), ("3d", 3 * DAY), ("7d", 7 * DAY), ("14d", 14 * DAY), ("30d", 30 * DAY),
           ("60d", 60 * DAY)]
BINS = [b for b, _ in NOMINAL]
_v = [x for _, x in NOMINAL]
EDGES = np.array([_v[0] ** 2 / math.sqrt(_v[0] * _v[1])] + [math.sqrt(_v[i] * _v[i + 1]) for i in range(len(_v) - 1)]
                 + [_v[-1] ** 2 / math.sqrt(_v[-2] * _v[-1])])
NB = len(BINS)
NPRIOR_EDGES = np.array([2, 4, 8, 16, 32])      # bands {1}, {2-3}, {4-7}, {8-15}, {16-31}, {32+}
LEXP_EDGES = np.array([16, 64, 256, 1024])      # learner prior rows <16, 16-63, 64-255, 256-1023, 1024+
NCD = 10                                         # component-difficulty deciles
MIN_ROWS, MIN_LEARNERS = 300, 30
B_REF, B_FLOOR, SEED = 1000, 200, 20261206
MARGIN = 0.02
PUBLIC = ["edmcup2023", "assist2012", "kddcup2010-bridge06", "xes3g5m"]
DEV = ["b89A"]


# ------------------------------------------------------------------------------------------------ loaders
def scratch() -> Path:
    import paths
    return paths.scratch_root()


def cache_dir() -> Path:
    d = scratch() / "retention-ref"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _kdd(path: Path):
    z = np.load(path)
    return dict(learner=z["user_id"].astype(np.int64), comp=z["combo"].astype(np.int64),
                t=z["ts"].astype(np.float64), y=z["cfa"].astype(np.int8))


def load_raw(corpus: str) -> dict:
    s = scratch()
    if corpus == "edmcup2023":
        z = np.load(s.parent / "actr2/edmcup/edmcup-rows.npz")
        return dict(learner=z["learner"].astype(np.int64), comp=z["combo"].astype(np.int64),
                    t=z["t"].astype(np.float64), y=z["y"].astype(np.int8))
    if corpus == "kddcup2010-bridge06":
        return _kdd(s.parent / "flight1/rows-main.npz")
    if corpus == "b89A":
        return _kdd(s / "flight3-read/b89A/cache/rows-main.npz")
    if corpus == "xes3g5m":
        u, c, y, t = [], [], [], []
        with open(Path(os.environ.get("XES_DIR", s / "xes3g5m")) / "attempts.tsv") as f:
            for line in f:
                uid, _q, cs, res, ts = line.rstrip("\n").split("\t")
                u.append(uid); c.append(cs); y.append(res == "1"); t.append(float(ts) / 1000.0)
        return dict(learner=np.unique(np.array(u), return_inverse=True)[1].astype(np.int64),
                    comp=np.unique(np.array(c), return_inverse=True)[1].astype(np.int64),
                    t=np.array(t), y=np.array(y, dtype=np.int8))
    if corpus == "assist2012":
        csv.field_size_limit(10_000_000)
        u, c, y, t = [], [], [], []
        rep = {"rows": 0, "not_original": 0, "no_skill": 0, "open_response": 0, "correct_not_01": 0}
        with zipfile.ZipFile(Path(os.environ.get("ASSIST_DIR", s)) / "assist2012.zip") as zf:
            (name,) = zf.namelist()
            r = csv.reader(io.TextIOWrapper(zf.open(name), encoding="utf-8"))
            h = next(r)
            iu, isk, it, ic, io_, ipt = (h.index(k) for k in
                                         ("user_id", "skill_id", "start_time", "correct", "original", "problem_type"))
            for row in r:
                rep["rows"] += 1
                if row[io_] != "1":
                    rep["not_original"] += 1; continue
                if not row[isk]:
                    rep["no_skill"] += 1; continue
                if row[ipt] == "open_response":
                    rep["open_response"] += 1; continue
                if row[ic] not in ("0", "1"):
                    rep["correct_not_01"] += 1; continue
                u.append(row[iu]); c.append(row[isk]); y.append(row[ic] == "1"); t.append(row[it][:19])
        tt = np.array(t, dtype="datetime64[s]").astype(np.int64).astype(np.float64)
        return dict(learner=np.unique(np.array(u), return_inverse=True)[1].astype(np.int64),
                    comp=np.unique(np.array(c), return_inverse=True)[1].astype(np.int64),
                    t=tt, y=np.array(y, dtype=np.int8), filter=rep)
    raise SystemExit(f"unknown corpus {corpus}")


def rows(corpus: str) -> dict:
    """The corpus rows this check reads, in a fixed order with `row` (the index a model's predictions join on)."""
    p = cache_dir() / f"{corpus}.npz"
    if not p.exists():
        d = load_raw(corpus)
        filt = d.pop("filter", None)
        d["row"] = np.arange(len(d["y"]), dtype=np.int64)
        np.savez(p, **d)
        if filt:
            (cache_dir() / f"{corpus}-filter.json").write_text(json.dumps(filt))
    z = np.load(p)
    return {k: z[k] for k in z.files}


# ------------------------------------------------------------------------------------------------ the statistic
def prepare(learner, comp, t, y, row=None) -> dict:
    """Per re-encounter in a bin: learner, bin, the pre-gap state, the gap, and its position in the input."""
    n = len(y)
    row = np.arange(n) if row is None else row
    y = y.astype(np.float64)
    o2 = np.lexsort((row, t, comp, learner))                # (learner, component) time order
    l2, c2, t2, y2 = learner[o2], comp[o2], t[o2], y[o2]
    first2 = np.r_[True, (l2[1:] != l2[:-1]) | (c2[1:] != c2[:-1])]
    start2 = np.maximum.accumulate(np.where(first2, np.arange(n), 0))
    nprior = np.arange(n) - start2
    cs2 = np.cumsum(y2)
    prior_c = cs2 - y2 - np.where(start2 > 0, cs2[start2 - 1], 0.0)
    gap = np.where(first2, np.nan, t2 - np.r_[np.nan, t2[:-1]])
    last = np.where(first2, -1, np.r_[0, y2[:-1]])
    nc = int(comp.max()) + 1
    fc = np.bincount(c2[first2], minlength=nc).astype(np.float64)
    fy = np.bincount(c2[first2], weights=y2[first2], minlength=nc)
    cdiff = (fy + 10 * y2[first2].mean()) / (fc + 10)     # first-encounter accuracy of the component, shrunk
    o = np.lexsort((row, t, learner))                       # learner time order: prior rows of any component
    lo = learner[o]
    first = np.r_[True, lo[1:] != lo[:-1]]
    start = np.maximum.accumulate(np.where(first, np.arange(n), 0))
    lexp = np.empty(n, np.int64)
    lexp[o] = np.arange(n) - start
    b = np.searchsorted(EDGES, gap, side="right") - 1
    keep = (~first2) & np.isfinite(gap) & (b >= 0) & (b < NB)
    idx = o2[keep]
    npr = nprior[keep]
    cacc = prior_c[keep] / npr
    return dict(pos=idx, learner=l2[keep], bin=b[keep].astype(np.int64), gap=gap[keep], last=last[keep].astype(np.int64),
                npb=np.searchsorted(NPRIOR_EDGES, npr, side="right"),
                cab=np.where(cacc >= 1.0, 3, np.minimum((cacc * 3).astype(np.int64), 2)),
                cdiff=cdiff[c2[keep]], lexb=np.searchsorted(LEXP_EDGES, lexp[idx], side="right"))


def _design(pr, m, cuts, readable):
    """Indicator design on the rows m: readable bins (1h the reference), then the conditioning indicators."""
    cols = [pr["bin"][m] == b for b in np.flatnonzero(readable)[1:]]   # the first readable bin is the dropped one
    cols.append(pr["last"][m] == 1)
    cols += [pr["npb"][m] == k for k in range(1, len(NPRIOR_EDGES) + 1)]
    cols += [pr["cab"][m] == k for k in range(1, 4)]
    cq = np.searchsorted(np.array(cuts), pr["cdiff"][m], side="right")
    cols += [cq == k for k in range(1, NCD)]
    cols += [pr["lexb"][m] == k for k in range(1, len(LEXP_EDGES) + 1)]
    return np.stack(cols, 1).astype(np.float64)


def _solve(A, c, nb):
    """Least squares on the bin columns, dropping conditioning columns with no within-learner variation."""
    ok = np.diag(A) > 1e-9
    beta = np.full(len(c), np.nan)
    beta[ok] = np.linalg.lstsq(A[np.ix_(ok, ok)], c[ok], rcond=None)[0]
    return beta[:nb]


def curve(learner, comp, t, y, p=None, row=None, B=B_REF, seed=SEED, spec=None, ref="1h", drop_1h=False) -> dict:
    """The retention curve of an input; p (aligned to the input rows) is regressed in place of y when given.
    spec (from an earlier call on the same rows) fixes the readable bins and the component-difficulty cut points.
    ref "1d" (AMENDMENT 1): the drops are D1(b) = D(b) - D(1d), taken inside each resample; the 1h bin, when readable,
    stays in the regression (conditioning only). drop_1h: the 1h rows are left out altogether (the sensitivity curve)."""
    r0 = BINS.index(ref)
    assert r0 in (0, 1) and (not drop_1h or r0 == 1), (ref, drop_1h)
    pr = prepare(learner, comp, t, y, row)
    v_all = (y if p is None else p)[pr["pos"]].astype(np.float64)
    Lu, L_all = np.unique(pr["learner"], return_inverse=True)
    nL = len(Lu)
    if spec is None:
        readable = np.zeros(NB, bool)
        for b in range(NB):
            if b < r0 and drop_1h:
                continue
            mb = pr["bin"] == b
            if mb.sum() < MIN_ROWS:
                if b == r0:
                    break
                continue
            other = np.zeros(nL, bool)
            if readable.any():
                other[np.unique(L_all[np.isin(pr["bin"], np.flatnonzero(readable))])] = True
            inb = np.zeros(nL, bool); inb[np.unique(L_all[mb])] = True
            if not readable.any() or (inb & other).sum() >= MIN_LEARNERS:
                readable[b] = True
        if not readable[r0]:
            return {"readable": [False] * NB, "verdict": "UNREADABLE"}
        m = readable[pr["bin"]]
        cuts = np.quantile(pr["cdiff"][m], np.arange(1, NCD) / NCD).tolist()
    else:
        readable = np.array(spec["readable"], bool)
        cuts = spec["cuts"]
        m = readable[pr["bin"]]
    X = _design(pr, m, cuts, readable)
    L, v, bins = L_all[m], v_all[m], pr["bin"][m]
    cnt = np.bincount(L, minlength=nL).astype(np.float64)
    act = cnt > 0
    dm = lambda a: a - (np.bincount(L, weights=a, minlength=nL) / np.maximum(cnt, 1))[L]
    Xd = np.stack([dm(X[:, j]) for j in range(X.shape[1])], 1)
    vd = dm(v)
    k = X.shape[1]
    nb = int(readable.sum()) - 1
    XtX = np.zeros((nL, k, k))
    Xtv = np.zeros((nL, k))
    for i in range(k):
        Xtv[:, i] = np.bincount(L, weights=Xd[:, i] * vd, minlength=nL)
        for j in range(i, k):
            XtX[:, i, j] = XtX[:, j, i] = np.bincount(L, weights=Xd[:, i] * Xd[:, j], minlength=nL)
    D = _solve(XtX.sum(0), Xtv.sum(0), nb)
    # raw bin means, per learner (same resamples)
    rn = np.stack([np.bincount(L[bins == b], minlength=nL) for b in range(NB)], 1).astype(np.float64)
    rs = np.stack([np.bincount(L[bins == b], weights=v[bins == b], minlength=nL) for b in range(NB)], 1)
    raw = rs.sum(0) / np.maximum(rn.sum(0), 1)
    rng = np.random.default_rng(seed)
    XtX2 = XtX.reshape(nL, k * k)
    bD = np.empty((B, nb))
    bR = np.empty((B, NB))
    for r in range(B):
        w = rng.multinomial(nL, np.full(nL, 1.0 / nL)).astype(np.float64)
        bD[r] = _solve((w @ XtX2).reshape(k, k), w @ Xtv, nb)
        bR[r] = (w @ rs) / np.maximum(w @ rn, 1)
    rb = np.flatnonzero(readable)
    # re-reference to r0 inside every resample (an exact identity when r0 is the first readable bin: D - 0)
    posr = int(np.flatnonzero(rb == r0)[0])
    D = np.r_[0.0, D][posr + 1:] - np.r_[0.0, D][posr]
    bD = np.c_[np.zeros(B), bD][:, posr + 1:] - np.c_[np.zeros(B), bD][:, [posr]]
    nb = len(D)
    std, rawd = {BINS[r0]: {"P": float(raw[r0]), "D": 0.0, "D_lo": 0.0, "D_hi": 0.0, "D_se": 0.0}}, {}
    se = bD.std(0)
    crit = float(np.percentile(np.max(np.abs(bD - D) / np.where(se > 0, se, np.inf), 1), 95)) if nb else 0.0
    for j, b in enumerate(rb[posr + 1:]):
        q = np.percentile(bD[:, j], [2.5, 97.5])
        std[BINS[b]] = {"D": float(D[j]), "D_lo": float(D[j] - crit * se[j]), "D_hi": float(D[j] + crit * se[j]),
                        "D_se": float(se[j]), "D_lo_pointwise": float(q[0]), "D_hi_pointwise": float(q[1])}
    for b in rb[posr:]:
        rd = bR[:, b] - bR[:, r0]
        q = np.percentile(rd, [2.5, 97.5])
        rawd[BINS[b]] = {"P": float(raw[b]), "D": float(raw[b] - raw[r0]), "D_lo": float(q[0]), "D_hi": float(q[1])}
    learners_in = [int(((rn[:, b] > 0) & act).sum()) for b in range(NB)]
    return {"std": std, "raw": rawd, "rows": [int(x) for x in rn.sum(0)], "learners": learners_in,
            "n_learners": int(act.sum()), "readable": readable.tolist(), "n_columns": k, "sup_t_crit": crit,
            "spec": {"readable": readable.tolist(), "cuts": [float(x) for x in cuts]}, "B": B, "seed": seed,
            **({} if r0 == 0 else {"ref": ref, "drop_1h": drop_1h})}


# ------------------------------------------------------------------------------------------------ reading (registered)
def read(model_D: dict, band: dict) -> dict:
    """The registered pass rule: model_D {bin: drop}; band {bin: {lo, hi}}. Not run on any arm in this task."""
    ex, bad = {}, []
    for b, bd in band.items():
        if b == "1h" or b not in model_D:
            continue
        d = model_D[b]
        e = max(bd["lo"] - d, d - bd["hi"], 0.0)
        ex[b] = e
        if e > 0:
            bad.append(b)
    return {"excess": ex, "max_excess": max(ex.values()) if ex else float("nan"), "outside": bad}


def separation(D_a: dict, D_b: dict, band: dict, names=("A", "B")) -> list:
    """Registered: bins where two arms differ by more than MARGIN and both pass (cannot be told apart there)."""
    out = []
    for b, bd in band.items():
        if b == "1h" or b not in D_a or b not in D_b:
            continue
        inside = all(bd["lo"] <= x <= bd["hi"] for x in (D_a[b], D_b[b]))
        if abs(D_a[b] - D_b[b]) > MARGIN and inside:
            out.append(f"NOT SEPARATED: {names[0]}/{names[1]} AT {b}")
    return out


# ------------------------------------------------------------------------------------------------ floor
def _sig(x):
    return 1.0 / (1.0 + np.exp(-x))


def floor_worlds(d: dict, seed=SEED):
    """The four floor worlds' drawn outcomes on the corpus schedule, their truths, and F-SELFORGET's true p."""
    rng = np.random.default_rng(seed + 7)
    learner, comp, t = d["learner"], d["comp"], d["t"]
    n = len(t)
    pr = prepare(learner, comp, t, np.zeros(n, np.int8), d["row"])   # schedule only: no outcome is used
    o2 = np.lexsort((d["row"], t, comp, learner))
    l2, c2 = learner[o2], comp[o2]
    first2 = np.r_[True, (l2[1:] != l2[:-1]) | (c2[1:] != c2[:-1])]
    start2 = np.maximum.accumulate(np.where(first2, np.arange(n), 0))
    npr = np.empty(n); npr[o2] = np.arange(n) - start2
    gd = np.zeros(n); gd[o2] = np.where(first2, 0.0, np.r_[0.0, np.diff(t[o2])]) / DAY
    nL, nC = int(learner.max()) + 1, int(comp.max()) + 1
    theta = rng.normal(math.log(.7 / .3), 1.0, nL)
    bc = rng.normal(0, .5, nC)
    long_share = np.bincount(pr["learner"], weights=(pr["gap"] > 3 * DAY).astype(float), minlength=nL) / \
        np.maximum(np.bincount(pr["learner"], minlength=nL), 1)
    cm = np.bincount(comp[pr["pos"]], weights=np.log(pr["gap"]), minlength=nC) / \
        np.maximum(np.bincount(comp[pr["pos"]], minlength=nC), 1)
    z = lambda x: (x - x.mean()) / (x.std() + 1e-12)
    theta_s, bc_s = theta - 0.8 * z(long_share), bc + 0.5 * z(cm)
    base = lambda th, b_: th[learner] - b_[comp] + 0.3 * np.log1p(npr)
    eta_flat, eta_sel = base(theta, bc), base(theta_s, bc_s)
    delta = 0.25
    p = {"F-FLAT": _sig(eta_flat), "F-SEL": _sig(eta_sel), "F-FORGET": _sig(eta_flat - delta * np.log1p(gd)),
         "F-SELFORGET": _sig(eta_sel - delta * np.log1p(gd))}
    worlds = {w: (rng.random(n) < pw).astype(np.int8) for w, pw in p.items()}
    truth = {}
    for w, eta in (("F-FORGET", eta_flat), ("F-SELFORGET", eta_sel)):
        e = eta[pr["pos"]]
        T = np.full(NB, np.nan)
        for b in range(NB):
            gb = pr["gap"][pr["bin"] == b]
            if len(gb):
                T[b] = _sig(e - delta * np.log1p(rng.choice(gb, size=len(e)) / DAY)).mean()
        truth[w] = {BINS[b]: float(T[b] - T[0]) for b in range(NB) if np.isfinite(T[b])}
    return worlds, truth, p["F-SELFORGET"]


def run_floor(corpus: str, force=False) -> dict:
    p = OUT / f"floor-{corpus}.json"
    if p.exists() and not force:
        return json.loads(p.read_text())
    t0 = time.time()
    d = rows(corpus)
    worlds, truth, p_sf = floor_worlds(d)
    res = {"corpus": corpus, "B": B_FLOOR, "worlds": {}, "truth_D": truth}
    for w, yw in worlds.items():
        res["worlds"][w] = curve(d["learner"], d["comp"], d["t"], yw, row=d["row"], B=B_FLOOR)
    sf = res["worlds"]["F-SELFORGET"]
    res["truep"] = curve(d["learner"], d["comp"], d["t"], worlds["F-SELFORGET"], p=p_sf, row=d["row"], B=2,
                         spec=sf["spec"])
    res["selforget_minus_truth"] = {b: v["D"] - truth["F-SELFORGET"][b] for b, v in sf["std"].items()}
    res["checks"] = floor_checks(res)
    res["seconds"] = round(time.time() - t0)
    OUT.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(res, indent=1) + "\n")
    print(corpus, json.dumps(res["checks"]), res["seconds"], "s", flush=True)
    return res


def _flat(c) -> bool:
    return all(abs(v["D"]) <= max(.01, 2.58 * v["D_se"]) for v in c["std"].values())


def fl_flat(c) -> bool:
    return _flat(c)


def fl_sel(c) -> bool:
    longest = list(c["raw"])[-1]
    return c["raw"][longest]["D"] <= -.02 and _flat(c)


def fl_rec(c, truth) -> bool:
    bins = [b for b in c["std"] if b != c.get("ref", "1h")]
    ok = all(abs(c["std"][b]["D"] - truth[b]) <= max(.01, 2.58 * c["std"][b]["D_se"]) for b in bins)
    ds = [c["std"][b]["D"] for b in bins]
    return ok and ds[-1] < ds[0] and all(ds[i + 1] <= ds[i] + .005 for i in range(len(ds) - 1))


def corpus_band(c) -> dict:
    return {b: {"lo": v["D_lo"], "hi": v["D_hi"]} for b, v in c["std"].items()}


def fl_read(c, model) -> bool:
    """c: the F-SELFORGET reference curve; model: the curve of its true probabilities on the same rows."""
    band = corpus_band(c)
    passes = read({b: v["D"] for b, v in model["std"].items()}, band)["max_excess"] == 0
    null_fails = read({b: 0.0 for b in band}, band)["max_excess"] > 0
    return passes and null_fails


def floor_checks(res) -> dict:
    W = res["worlds"]
    return {"FL-FLAT": fl_flat(W["F-FLAT"]), "FL-SEL": fl_sel(W["F-SEL"]),
            "FL-REC": fl_rec(W["F-FORGET"], res["truth_D"]["F-FORGET"]),
            "FL-READ": fl_read(W["F-SELFORGET"], res["truep"])}


# ------------------------------------------------------------------------------------------------ AMENDMENT 1: 1d reference
VARIANTS = {"band": dict(ref="1d"), "no1h": dict(ref="1d", drop_1h=True)}


def _rebase(truth: dict, r="1d") -> dict:
    return {b: v - truth[r] for b, v in truth.items() if BINS.index(b) >= BINS.index(r)}


def run_floor1d(corpus: str, force=False) -> dict:
    """The registered floor (same worlds, same draws, seed) read on D1(b); the band variant gates, no1h is reported."""
    p = OUT / f"floor1d-{corpus}.json"
    if p.exists() and not force:
        return json.loads(p.read_text())
    t0 = time.time()
    d = rows(corpus)
    worlds, truth, p_sf = floor_worlds(d)
    truth1 = {w: _rebase(T) for w, T in truth.items()}
    res = {"corpus": corpus, "B": B_FLOOR, "truth_D": truth1, "variants": {}}
    for name, kw in VARIANTS.items():
        v = {"worlds": {w: curve(d["learner"], d["comp"], d["t"], yw, row=d["row"], B=B_FLOOR, **kw)
                        for w, yw in worlds.items()}}
        sf = v["worlds"]["F-SELFORGET"]
        v["truep"] = curve(d["learner"], d["comp"], d["t"], worlds["F-SELFORGET"], p=p_sf, row=d["row"], B=2,
                           spec=sf["spec"], **kw)
        v["selforget_minus_truth"] = {b: x["D"] - truth1["F-SELFORGET"][b] for b, x in sf["std"].items()}
        v["checks"] = floor_checks(dict(v, truth_D=truth1))
        res["variants"][name] = v
    res["checks"] = res["variants"]["band"]["checks"]
    res["seconds"] = round(time.time() - t0)
    p.write_text(json.dumps(res, indent=1) + "\n")
    print(corpus, "band", json.dumps(res["checks"]), "no1h", json.dumps(res["variants"]["no1h"]["checks"]),
          res["seconds"], "s", flush=True)
    return res


def run_ref1d(corpus: str, force=False) -> dict:
    p = OUT / f"ref1d-{corpus}.json"
    if p.exists() and not force:
        return json.loads(p.read_text())
    if corpus in PUBLIC and not (OUT / f"floor1d-{corpus}.json").exists():
        raise SystemExit(f"run floor1d on {corpus} first")
    t0 = time.time()
    d = rows(corpus)
    res = {"corpus": corpus, "development_only": corpus in DEV}
    for name, kw in VARIANTS.items():
        res[name] = curve(d["learner"], d["comp"], d["t"], d["y"], row=d["row"], **kw)
    res["seconds"] = round(time.time() - t0)
    p.write_text(json.dumps(res, indent=1) + "\n")
    return res


def run_band1d() -> dict:
    refs = {c: json.loads((OUT / f"ref1d-{c}.json").read_text()) for c in PUBLIC + DEV
            if (OUT / f"ref1d-{c}.json").exists()}
    floors = {c: json.loads((OUT / f"floor1d-{c}.json").read_text()) for c in PUBLIC}
    used = [c for c in PUBLIC if c in refs and all(floors[c]["checks"].values())]
    per_corpus, pooled = {}, {}
    for c, r in refs.items():
        bc, sc = r["band"], r["no1h"]
        # the point estimate is the registered curve re-referenced: D(b) - D(1d) from ref-<corpus>.json
        r1h = json.loads((OUT / f"ref-{c}.json").read_text())["std"]
        for b, v in bc["std"].items():
            assert abs(v["D"] - (r1h[b]["D"] - r1h["1d"]["D"])) < 1e-9, (c, b)
        per_corpus[c] = {"development_only": c in DEV, "in_pooled_band": c in used,
                         "floor": floors[c]["checks"] if c in floors else None,
                         "floor_no1h": floors[c]["variants"]["no1h"]["checks"] if c in floors else None,
                         "P_1d": bc["std"]["1d"]["P"], "n_learners": bc["n_learners"], "sup_t_crit": bc["sup_t_crit"],
                         "bins": {}, "sensitivity_no1h": {}}
        for b, v in bc["std"].items():
            if b == "1d":
                continue
            w = v["D_hi"] - v["D_lo"]
            per_corpus[c]["bins"][b] = {"D1": v["D"], "lo": v["D_lo"], "hi": v["D_hi"], "width": w,
                                        "raw_D1": bc["raw"][b]["D"], "rows": bc["rows"][BINS.index(b)],
                                        "learners": bc["learners"][BINS.index(b)],
                                        "separation": "SEPARATES AT MARGIN" if w <= MARGIN else
                                        "CANNOT SEPARATE AT MARGIN"}
        for b, v in sc["std"].items():
            if b == "1d":
                continue
            per_corpus[c]["sensitivity_no1h"][b] = {
                "D1": v["D"], "lo": v["D_lo"], "hi": v["D_hi"],
                "minus_band_D1": v["D"] - bc["std"][b]["D"] if b in bc["std"] else None,
                "inside_corpus_band": (bc["std"][b]["D_lo"] <= v["D"] <= bc["std"][b]["D_hi"]) if b in bc["std"] else None}
    for b in BINS[2:]:
        cs = [c for c in used if b in refs[c]["band"]["std"]]
        if len(cs) < 2:
            pooled[b] = {"corpora": cs, "lo": None, "note": "fewer than two corpora reach this bin: no pooled band"}
            continue
        lo = min(refs[c]["band"]["std"][b]["D_lo"] for c in cs)
        hi = max(refs[c]["band"]["std"][b]["D_hi"] for c in cs)
        pts = [refs[c]["band"]["std"][b]["D"] for c in cs]
        W, spread = hi - lo, max(pts) - min(pts)
        sens = [refs[c]["no1h"]["std"][b]["D"] for c in cs if b in refs[c]["no1h"]["std"]]
        pooled[b] = {"corpora": cs, "lo": lo, "hi": hi, "width": W, "between_corpus_spread": spread,
                     "sampling_share": 1 - spread / W if W > 0 else float("nan"),
                     "separation": "SEPARATES AT MARGIN" if W <= MARGIN else "CANNOT SEPARATE AT MARGIN",
                     "sensitivity_no1h_all_inside": all(lo <= x <= hi for x in sens)}
    out = {"amendment": 1, "statistic": "D1(b) = D(b) - D(1d), b in 3d..60d, the 1d reference taken inside each "
           "learner-bootstrap resample", "ref": "1d", "margin": MARGIN, "bins": BINS[2:], "B": B_REF, "seed": SEED,
           "edges_seconds": EDGES.tolist(), "pooled": pooled, "per_corpus": per_corpus, "pooled_corpora": used,
           "script": "retention_ref.py",
           "note": "The band is the 'band' variant (1h rows kept in the regression where readable, as in bands.json). "
                   "sensitivity_no1h (1h rows dropped) is reported only and is in no band. b89A is development only "
                   "under R1173 and in no band. bands.json (1h-referenced) is unchanged."}
    (OUT / "bands-1d.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


def print_bands1d(o: dict):
    print("pooled 1d-referenced band (simulator): bin | corpora | lo | hi | width | spread | sampling share | separation"
          " | no1h inside")
    for b, v in o["pooled"].items():
        if v.get("lo") is None:
            print(f"  {b} | {','.join(v['corpora'])} | -- {v['note']}")
            continue
        print(f"  {b} | {len(v['corpora'])} | {v['lo']:+.4f} | {v['hi']:+.4f} | {v['width']:.4f} | "
              f"{v['between_corpus_spread']:.4f} | {v['sampling_share']:.2f} | {v['separation']} | "
              f"{v['sensitivity_no1h_all_inside']}")
    for c, r in o["per_corpus"].items():
        print(f"{c}{' (DEVELOPMENT ONLY, R1173)' if r['development_only'] else ''}: P(1d) {r['P_1d']:.4f}, "
              f"floor {r['floor']}, floor no1h {r['floor_no1h']}")
        for b, v in r["bins"].items():
            s_ = r["sensitivity_no1h"].get(b)
            print(f"  {b}: D1 {v['D1']:+.4f} [{v['lo']:+.4f}, {v['hi']:+.4f}] w {v['width']:.4f} raw {v['raw_D1']:+.4f} "
                  f"rows {v['rows']} {v['separation']} | no1h {s_['D1']:+.4f} (diff {s_['minus_band_D1']:+.4f}, "
                  f"inside {s_['inside_corpus_band']})" if s_ else "")


# ------------------------------------------------------------------------------------------------ reference and bands
def run_ref(corpus: str, force=False) -> dict:
    p = OUT / f"ref-{corpus}.json"
    if p.exists() and not force:
        return json.loads(p.read_text())
    if corpus in PUBLIC and not (OUT / f"floor-{corpus}.json").exists():
        raise SystemExit(f"run the floor on {corpus} first")
    t0 = time.time()
    d = rows(corpus)
    res = curve(d["learner"], d["comp"], d["t"], d["y"], row=d["row"])
    res.update({"corpus": corpus, "rows_in": int(len(d["y"])), "learners_in": int(len(np.unique(d["learner"]))),
                "development_only": corpus in DEV, "seconds": round(time.time() - t0)})
    fp = cache_dir() / f"{corpus}-filter.json"
    if fp.exists():
        res["filter"] = json.loads(fp.read_text())
    p.write_text(json.dumps(res, indent=1) + "\n")
    return res


def run_band() -> dict:
    refs = {c: json.loads((OUT / f"ref-{c}.json").read_text()) for c in PUBLIC + DEV if (OUT / f"ref-{c}.json").exists()}
    floors = {c: json.loads((OUT / f"floor-{c}.json").read_text())["checks"] for c in PUBLIC}
    used = [c for c in PUBLIC if c in refs and all(floors[c].values())]
    per_corpus, pooled = {}, {}
    for c, r in refs.items():
        per_corpus[c] = {"development_only": c in DEV, "floor": floors.get(c), "in_pooled_band": c in used,
                         "P_1h": r["std"]["1h"]["P"], "n_learners": r["n_learners"], "rows_in": r["rows_in"],
                         "bins": {}}
        for b, v in r["std"].items():
            w = v["D_hi"] - v["D_lo"]
            per_corpus[c]["bins"][b] = {"D": v["D"], "lo": v["D_lo"], "hi": v["D_hi"], "width": w,
                                        "raw_D": r["raw"][b]["D"], "rows": r["rows"][BINS.index(b)],
                                        "learners": r["learners"][BINS.index(b)], "sampling_share": 1.0,
                                        "separation": None if b == "1h" else
                                        ("SEPARATES AT MARGIN" if w <= MARGIN else "CANNOT SEPARATE AT MARGIN")}
    for b in BINS[1:]:
        cs = [c for c in used if b in refs[c]["std"]]
        if len(cs) < 2:
            pooled[b] = {"corpora": cs, "lo": None, "note": "fewer than two corpora reach this bin: no pooled band"}
            continue
        lo = min(refs[c]["std"][b]["D_lo"] for c in cs)
        hi = max(refs[c]["std"][b]["D_hi"] for c in cs)
        pts = [refs[c]["std"][b]["D"] for c in cs]
        W = hi - lo
        spread = max(pts) - min(pts)
        pooled[b] = {"corpora": cs, "lo": lo, "hi": hi, "width": W, "between_corpus_spread": spread,
                     "sampling_share": 1 - spread / W if W > 0 else float("nan"),
                     "separation": "SEPARATES AT MARGIN" if W <= MARGIN else "CANNOT SEPARATE AT MARGIN"}
    out = {"margin": MARGIN, "bins": BINS, "edges_seconds": EDGES.tolist(), "pooled": pooled,
           "per_corpus": per_corpus, "pooled_corpora": used, "script": "retention_ref.py",
           "note": "b89A (Bridge 2008-09 half A) is development only under R1173 and in no band."}
    (OUT / "bands.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


def print_bands(o: dict):
    print("pooled band (simulator): bin | corpora | lo | hi | width | spread | sampling share | separation")
    for b, v in o["pooled"].items():
        if v.get("lo") is None:
            print(f"  {b} | {','.join(v['corpora'])} | -- {v['note']}")
            continue
        print(f"  {b} | {len(v['corpora'])} | {v['lo']:+.4f} | {v['hi']:+.4f} | {v['width']:.4f} | "
              f"{v['between_corpus_spread']:.4f} | {v['sampling_share']:.2f} | {v['separation']}")
    for c, r in o["per_corpus"].items():
        print(f"{c}{' (DEVELOPMENT ONLY, R1173)' if r['development_only'] else ''}: P(1h) {r['P_1h']:.4f}, "
              f"learners {r['n_learners']}, floor {r['floor']}")
        for b, v in r["bins"].items():
            print(f"  {b}: D {v['D']:+.4f} [{v['lo']:+.4f}, {v['hi']:+.4f}] w {v['width']:.4f} raw {v['raw_D']:+.4f} "
                  f"rows {v['rows']} learners {v['learners']} {v['separation'] or ''}")


# ------------------------------------------------------------------------------------------------ feasibility
def run_feas():
    import feasibility as F
    reg = F.Registration(__file__)
    floors = {c: json.loads((OUT / f"floor-{c}.json").read_text()) for c in PUBLIC}
    v = reg.verdict("RETENTION", pass_string="RETENTION PASS: <model> ON <band>",
                    fail_string="RETENTION FAIL: <model> ON <band> AT <bins>",
                    conditions=[F.le("max_excess", 0.0)])
    v.arm("REF-POINT", {"max_excess": (0.0, 0.0)},
          F.formula("a curve equal to the band's own point estimate D(b) lies inside [lo(b), hi(b)] at every bin, so "
                    "max_excess = 0 (a percentile interval of the learner bootstrap holds the point estimate)"))
    for c, fl in floors.items():
        band = corpus_band(fl["worlds"]["F-SELFORGET"])
        tr = read({b: x["D"] for b, x in fl["truep"]["std"].items()}, band)["max_excess"]
        nl = read({b: 0.0 for b in band}, band)["max_excess"]
        v.arm(f"CORRECT-MODEL-{c}", {"max_excess": (tr, tr)},
              F.plant(seeds=[SEED], setting=f"F-SELFORGET on {c}'s schedule (selection, delta .25): the curve of its "
                      "true probabilities (a correct model) read against its own drawn band", planted_pass_world=True,
                      note="drawn outcomes on a spent public corpus's schedule; no real outcome read"))
        v.floor_world("pass", f"F-SELFORGET-true-p-{c}", {"max_excess": tr},
                      F.plant(seeds=[SEED], setting=f"F-SELFORGET true probabilities on {c}", planted_pass_world=True))
        v.floor_world("null", f"NO-FORGETTING-on-F-SELFORGET-{c}", {"max_excess": nl},
                      F.plant(seeds=[SEED], setting=f"D = 0 at every bin against F-SELFORGET's band on {c}"))
    f0 = floors["kddcup2010-bridge06"]
    W0, T0, M0 = f0["worlds"], f0["truth_D"]["F-FORGET"], f0["truep"]

    def shift(c, dlt, band_too=False):
        c = json.loads(json.dumps(c))
        for b in c["std"]:
            if b != c.get("ref", "1h"):
                c["std"][b]["D"] += dlt
                if band_too:
                    c["std"][b]["D_lo"] += dlt; c["std"][b]["D_hi"] += dlt
        return c

    def raw_as_std(c):
        c = json.loads(json.dumps(c))
        c["std"] = {b: dict(v, D_se=c["std"][b]["D_se"]) for b, v in c["raw"].items()}
        return c

    reg.floor_check("FL-FLAT", fl_flat, mutations={"F-FLAT with every drop shifted by -.05": shift(W0["F-FLAT"], -.05),
                                                  "F-FORGET curve": W0["F-FORGET"]},
                    what="no-forgetting world reads flat (|D| <= max(.01, 2.58 se))")
    reg.floor_check("FL-SEL", fl_sel, mutations={"F-SEL with its raw curve in place of the conditioned one":
                                                 raw_as_std(W0["F-SEL"]),
                                                 "F-FLAT (no selection to bite)": W0["F-FLAT"]},
                    what="selection-only world: the raw drop bites, the conditioned one reads flat")
    reg.floor_check("FL-REC", lambda c: fl_rec(c, T0),
                    mutations={"F-FORGET curve shifted by +.03": shift(W0["F-FORGET"], .03),
                               "F-FLAT curve as the recovered one": W0["F-FLAT"]},
                    what="planted log-time forgetting recovered within max(.01, 2.58 se), and falling")
    reg.floor_check("FL-READ", lambda c: fl_read(c, M0),
                    mutations={"band of F-FLAT (the correct F-SELFORGET model then falls outside)": W0["F-FLAT"],
                               "band of F-SELFORGET shifted by -.05": shift(W0["F-SELFORGET"], -.05, True)},
                    what="the pass rule passes a correct model on its own band and fails the no-forgetting curve")
    # AMENDMENT 1: the 1d-referenced reading (the floor's band variant)
    fl1 = {c: json.loads((OUT / f"floor1d-{c}.json").read_text()) for c in PUBLIC}
    v1 = reg.verdict("RETENTION-1D", pass_string="RETENTION PASS: <model> ON <band> (1d-referenced)",
                     fail_string="RETENTION FAIL: <model> ON <band> (1d-referenced) AT <bins>",
                     conditions=[F.le("max_excess", 0.0)])
    v1.arm("REF-POINT-1D", {"max_excess": (0.0, 0.0)},
           F.formula("a curve equal to the band's own point estimate D1(b) lies inside [lo(b), hi(b)] at every bin, so "
                     "max_excess = 0"))
    for c, fl in fl1.items():
        vb = fl["variants"]["band"]
        band = corpus_band(vb["worlds"]["F-SELFORGET"])
        tr = read({b: x["D"] for b, x in vb["truep"]["std"].items()}, band)["max_excess"]
        nl = read({b: 0.0 for b in band}, band)["max_excess"]
        v1.arm(f"CORRECT-MODEL-1D-{c}", {"max_excess": (tr, tr)},
               F.plant(seeds=[SEED], setting=f"F-SELFORGET on {c}'s schedule, D1 (1d-referenced): the curve of its true "
                       "probabilities read against its own drawn band", planted_pass_world=True,
                       note="drawn outcomes on a spent public corpus's schedule; no real outcome read"))
        v1.floor_world("pass", f"F-SELFORGET-true-p-1d-{c}", {"max_excess": tr},
                       F.plant(seeds=[SEED], setting=f"F-SELFORGET true probabilities on {c}, D1", planted_pass_world=True))
        v1.floor_world("null", f"NO-FORGETTING-1d-on-F-SELFORGET-{c}", {"max_excess": nl},
                       F.plant(seeds=[SEED], setting=f"D1 = 0 at every bin against F-SELFORGET's D1 band on {c}"))
    g = fl1["kddcup2010-bridge06"]
    W1, T1, M1 = g["variants"]["band"]["worlds"], g["truth_D"]["F-FORGET"], g["variants"]["band"]["truep"]
    reg.floor_check("FL-FLAT-1D", fl_flat, mutations={"F-FLAT D1 with every drop shifted by -.05": shift(W1["F-FLAT"], -.05),
                                                     "F-FORGET D1 curve": W1["F-FORGET"]},
                    what="no-forgetting world reads flat on D1")
    reg.floor_check("FL-SEL-1D", fl_sel, mutations={"F-SEL D1 with its raw curve in place of the conditioned one":
                                                    raw_as_std(W1["F-SEL"]),
                                                    "F-FLAT D1 (no selection to bite)": W1["F-FLAT"]},
                    what="selection-only world on D1: the raw drop bites, the conditioned one reads flat")
    reg.floor_check("FL-REC-1D", lambda c: fl_rec(c, T1),
                    mutations={"F-FORGET D1 curve shifted by +.03": shift(W1["F-FORGET"], .03),
                               "F-FLAT D1 curve as the recovered one": W1["F-FLAT"]},
                    what="planted log-time forgetting recovered on D1 within max(.01, 2.58 se), and falling")
    reg.floor_check("FL-READ-1D", lambda c: fl_read(c, M1),
                    mutations={"D1 band of F-FLAT (the correct F-SELFORGET model then falls outside)": W1["F-FLAT"],
                               "D1 band of F-SELFORGET shifted by -.05": shift(W1["F-SELFORGET"], -.05, True)},
                    what="the pass rule on D1 passes a correct model on its own band and fails the no-forgetting curve")
    reg.write(OUT / "feasibility.json")


def main(argv):
    if not argv:
        print(__doc__); return
    force = "--force" in argv
    args = [a for a in argv if a != "--force"]
    cmd, which = args[0], (args[1] if len(args) > 1 else "all")
    targets = (PUBLIC + DEV if cmd in ("prep", "ref", "ref1d") else PUBLIC) if which == "all" else [which]
    if cmd == "prep":
        for c in targets:
            t0 = time.time(); d = rows(c); print(c, len(d["y"]), "rows", round(time.time() - t0), "s", flush=True)
    elif cmd == "floor":
        for c in targets:
            run_floor(c, force)
    elif cmd == "ref":
        for c in targets:
            r = run_ref(c, force); print(c, "done", r.get("seconds"), "s", flush=True)
    elif cmd == "band":
        print_bands(run_band())
    elif cmd == "floor1d":
        for c in targets:
            run_floor1d(c, force)
    elif cmd == "ref1d":
        for c in targets:
            r = run_ref1d(c, force); print(c, "done", r.get("seconds"), "s", flush=True)
    elif cmd == "band1d":
        print_bands1d(run_band1d())
    elif cmd == "feas":
        run_feas()
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":
    main(sys.argv[1:])
