"""PRE-REGISTERED: does rapid guessing build up within a learner over weeks of low-success practice? (GD1, GD2)

Written 2026-12-02, before any response time was classified as rapid by this study and before any statistic of rapid
answers was computed. The registration is this docstring; CHANGES below are dated and only ever added. What had been
read of the corpus before writing it: the header, the first 25 rows, column summaries (timeTaken quantiles of first
answers: p1 4 s, p5 8 s, median 41 s), and the exposure counts under POSITIVITY (practice days, gaps, low-success days,
recoveries), none of which touches a rapid flag.

SOURCE OF THE QUESTION. studies/simulation/whole-model/search/MACHINERY-REVIEW-carry-prereq.md section 4 and round-2
plan item 1. On self-directed practice the simulator rapid-guesses with probability sigmoid(RG0 + RG_K (.4 - e)), e the
judged chance of success coloured by a self-concept that drifts down with failure, so long low-success practice raises
guessing cumulatively: .14 -> .39 after 40 days at 43-48% accuracy (lesson-acquisition PRQ), .20 -> .40 over half a year
at 6 attempts a day (spacing-adult-b2). The literature shows a within-test rise with position (Lindner, Luedtke & Nagy
2019) and gaming on the hardest content (Vanacore et al. 2024), but no measured within-learner rise over weeks. Three
candidate forms:
  G0 (release): cumulative drift; guessing grows with the failures a learner has accumulated, and stays up when
     success returns.
  G1: a short-lived frustration and fatigue state: guessing follows RECENT failure and position in the session, with a
     day-to-day persistence of about .21 (the effort day state, R0685-R0688), and no cumulative drift.
  G2: content-placed guessing: guessing on the items that are hardest, with no person-level drift.

DATA. ASSISTments Longitudinal / Data Mining Competition 2017 full release (`assist-longitudinal`, registered; md5
c85fb06232c879e57d79b0f641466e48 checked 2026-12-02), read from data_path("ASSIST_LONG"). 942,816 action rows, 1,709
learners, 4 middle schools, school years 2004-05 to 2006-07. Raw rows stay outside the repository; out/ holds aggregates
only. Columns read: studentId, MiddleSchoolId, action_num, problemId, problemType, startTime, endTime, timeTaken,
correct, original, hint, attemptCount, frWorkingInSchool, MCAS. A row is one action on one problem (attemptCount counts
actions within the problem; hint = 1 marks a hint request). action_num's order is undocumented (registry note); rows are
ordered by (startTime, action_num).

UNIT. First actions on main problems (original == 1, attemptCount == 1). ANSWERS are those with hint == 0; a hint-first
row is not an answer but counts toward position in the session. response time rt = round(timeTaken) in whole seconds
(the release has no finer clock). Scaffolding sub-questions (original == 0) are not used.

RAPID GUESS (primary: the normative threshold NT10, Wise & Ma 2012, as used by Kuhfeld & Soland 2020, which the review's
K42 row records: "response faster than 10% of the item's mean time (max 10 s)"). Per problemId with >= 20 answers whose
rt <= 600 s: T = min(0.10 x mean rt over those answers, 10 s). An answer is RAPID when rt < T. Answers on problems with
fewer than 20 such answers are unclassified and dropped (count reported). Sensitivities (reported, no verdict): NT10 on
the median; NT20 (20% of the mean, cap 10 s); fixed 3 s; fixed 5 s.
VALIDITY CHECK (reported beside the verdict): accuracy of rapid answers against the same problems' non-rapid accuracy,
by format (MC: radioquestion, interfaceradioquestion[1], checkboxquestion, popupmenuquestion, interfacepopupmenuquestion1;
TYPED: every other answer type). Registered reading: if rapid accuracy is within .15 of the same problems' non-rapid
accuracy, the flag marks fast responding, not guessing, and every verdict below carries "RAPID IS NOT GUESSING HERE".

TIME. Local day = floor((startTime - 5 h) / 86400) (US Eastern, DST ignored). Session: a new session starts at a gap of
more than 30 min since the end of the learner's previous action (any action, scaffolds included) or at a new day.
Stratum = school x school year (Aug-Jul). Calendar time per stratum: c = (day - stratum mean day) / 100, with c and c^2
EACH WITH ITS OWN COEFFICIENT PER STRATUM (CLAUDE.md: when the statistic is a slope, each stratum gets its own slope).

HISTORY COVARIATES (built from NON-RAPID answers only, because a rapid answer is itself a failure: using it would make
guessing predict guessing).
  stock10      failures on the learner's EARLIER days / 10          (G0: the accumulated failure)
  prior10      answers on earlier days / 10                          (exposure, time on platform)
  sess_fail    failure share of earlier answers in the same session; 0 when none, with sess_none = 1   (G1)
  prev_fail    failure share of the previous practice day if it was 1-3 calendar days before, else 0; prev_short = 1
               when such a day exists (G1's day carry; the median gap between practice days is 21 days, so carry at
               longer gaps, .21^gap, is nil under G1)
  logpos       log(1 + first actions earlier in the session)        (fatigue within a session; GD2)
  diff         problem difficulty: -logit of the problem's non-rapid accuracy shrunk to the overall with 10 pseudo
               answers, centred                                        (G2)
  mc           MC format;  home = 1 - frWorkingInSchool
ESTIMATOR. Logistic regression of RAPID on the covariates with a fixed effect per learner (so between-learner ability
differences cannot masquerade as drift) and the per-stratum calendar polynomials, by Newton's method with the learner
effects profiled out; learners with no rapid answer carry no within-learner information and drop out. Intervals: 95%
learner-cluster sandwich on the profile score (the unit of inference is the learner). The learner-cluster bootstrap
(B 400) is reported beside it and gives the interval for the ratio rho = beta_prev / beta_sess.

ESTIMANDS.
  b_stock  logits per 10 earlier-day failures, given earlier-day answers, recent failure, position and difficulty: the
           rate at which old failure accumulates into guessing (G0). Per low-success practice day = b_stock x (mean
           failures on a low day / 10), reported.
  b_sess   logits per unit of same-session recent failure (G1 state).
  rho      b_prev / b_sess: the day carry at gaps of 1-3 days (G1 predicts about .21 at 1 day).
  b_diff   logits per logit of problem difficulty (G2).
  GD1 (the review's form, reported, sign read): in a second model, the within-learner slope of the rapid logit on weeks
           since the learner's first practice day, for learners whose overall non-rapid accuracy is < .5 (LOW) minus
           those > .7 (HIGH); MID is its own slope. G0 predicts LOW - HIGH > 0.
  GD2 (sign check): in a third model, b_logpos > 0, and logpos x low-MCAS (MCAS below the median of learners with a
           score; learners without one are left out of this model) > 0 (Lindner 2019 p. 1, p. 7).

RATES FROM THE RELEASE (on the per-failure scale used above; one model attempt read as one first answer):
  r_hi = .104 logits per 10 failures: lesson-acquisition PRQ, .14 -> .39 (1.37 logits) over 40 days x 6 attempts at
         about .45 accuracy (about 132 failures).
  r_lo = .018: spacing-adult-b2, .20 -> .40 (.98 logits) over about 180 days x 6 attempts at about .5 (about 540).

CONTROLS.
  C1 (the day is the unit the drift treatment is assigned to): within each learner, the ORDER OF PRACTICE DAYS is
     deranged by a random cyclic shift (no day keeps its place); stock10, prior10 and prev_fail are rebuilt from the
     deranged order (prev_short stays the real one; each day keeps its own outcomes, calendar date and within-day
     covariates). 200 derangements; b_stock and b_prev are compared with the null's 2.5/97.5 percentiles, and the null's
     mean must sit within 1.5 null SDs of 0 (a null not centred at 0 is the tell of an artefact).
  C2 (learner level, for GD1): the LOW/MID/HIGH labels deranged among learners within the stratum (no learner keeps
     its own), 200 draws.
  Lead diagnostic (reported, no verdict): sess_lead = failure share of LATER answers in the same session. A common
     session state predicts lead about equal to lag; failure causing guessing predicts lag > lead.

POSITIVITY (before any outcome; registered requirements; if one fails its estimand is UNANSWERABLE):
  P1 learners with >= 3 low-success days (accuracy of all answers < .5 with >= 5 answers): >= 200.
  P2 learners with >= 2 low days followed later by a recovery day (accuracy >= .6, >= 5 answers): >= 100.
  P3 consecutive practice-day pairs 1-3 days apart: >= 300 (for rho).
  P4 rapid answers in the primary set: >= 300 (counted at the floor stage; else every verdict UNANSWERABLE).
  Exposure counts read before this was written: P1 820, P2 486, P3 618 (out/positivity.json recomputes them).

FLOOR (before any real coefficient is computed). Worlds use the REAL exposure structure (learners, days, sessions,
problems, formats, positions, correctness, calendar); only the rapid flag is simulated:
  logit P(rapid) = a_i + planted terms, a_i ~ N(mu, 1.0), mu set so the simulated share equals the real NT10 share (the
  one real number read at this stage, with P4's count and the share of learners with no rapid answer, for the report).
  Planted terms use the same history covariates as the estimator, built from the world's OWN non-rapid answers (a
  fixed point over up to 6 passes with the uniforms held), so the world obeys the definitions the estimator reads.
  G1's day carry is planted at every gap as .21^gap x the previous practice day's failure share. Worlds, 5 seeds each:
    NULL   nothing planted
    G0x1   b_stock = r_hi (.104);  G0x3 = .312;  G0lo = r_lo (.018)
    G1     sess_fail 1.0, previous-day failure share x 1.0 x .21^gap (all gaps), logpos .2
    G1h    as G1 at half size (.5)
    G2     diff .5
  PASS requires all of:
    F1 NULL: b_stock, b_sess, b_diff intervals each cover 0 in >= 4 of 5 seeds;
    F2 G0x3: b_stock interval above 0 in >= 4 of 5, and covers .312 in >= 4 of 5;
    F3 G1: b_sess above 0 in >= 4 of 5, and b_stock's interval above 0 in <= 1 of 5;
    F4 G2: b_diff above 0 in >= 4 of 5, and b_stock above 0 in <= 1 of 5;
    F5 G0x1: b_stock interval covers .104 in >= 4 of 5 (unbiased at the release's rate: needed for a rejection).
  Reported, not required: detection in G0x1, G0lo and G1h (the detection floor); b_sess in G0 worlds.
  If F1 fails, every verdict is UNCALIBRATED. If F2 fails, the G0 verdict is UNCALIBRATED. If F3 fails, the G1 verdict
  is UNCALIBRATED; F4 likewise for G2. If F5 fails, "REJECTED AT THE RELEASE'S RATE" cannot be said.

VERDICTS (strings decided here).
  G0: "G0 SUPPORTED" if b_stock's interval is above 0 and b_stock is above C1's 97.5th percentile;
      "G0 REJECTED AT THE RELEASE'S RATE" if not supported and the interval's upper end is below r_hi (with F5 passed);
      the clause "(spacing-adult rate .018 inside)" or "(... outside)" is appended from the same interval;
      otherwise "G0 UNDECIDED".
      DIRECTION: a supported G0 needs b_stock > 0; b_stock's interval below 0 reads "G0 REVERSED (guessing falls with
      accumulated failure)".
  G1: "G1 STATE PRESENT" if b_sess's interval is above 0; "G1 STATE ABSENT" if its upper end is below .5 (half the G1
      world's planted size); otherwise "G1 STATE UNDECIDED". Persistence: rho's bootstrap interval is reported; if its
      width is under 1.0 the clause "carry .21 inside/outside" is appended, else "carry not resolved".
  G2: "G2 CONTENT-PLACED" if b_diff's interval is above 0; "G2 REVERSED (rapid answers on easier items)" if below 0;
      otherwise "G2 ABSENT".
  Line: "GUESS DRIFT (assist17): <G0>; <G1>; <G2>".
  For the simulator (no change made here): G1 against G0 is read as G1 favoured if G0 is rejected at the release's rate
  and G1 is present; G0 favoured if G0 is supported; otherwise not separated.

LIMITS stated in advance. These learners practise about once every three weeks (median 7 days over 180), so "weeks of
low-success practice" here means low-success sessions spread over months, not daily practice; G1's day persistence can
be read only from the 1-3 day pairs. Whole-second times put NT10 thresholds on a coarse grid. A fast correct answer may
be fluency (the validity check). The detectors' columns (confidence(GAMING) etc.) are model outputs and are not used.
DIRECTION: the verdicts are signed (b > 0 is required for SUPPORTED/PRESENT/CONTENT-PLACED).

CHANGES (dated; only ever added)
  1. 2026-12-02, during the first floor run, before any real coefficient: the G2 world read `c.diff` (pandas'
     DataFrame.diff method, not the column) and stopped; fixed to c["diff"]. eta clipped to [-30, 30] inside the
     Newton loop (overflow warnings for learners with one rapid answer; no change to any estimate that converged).
     No design change.
  2. 2026-12-02, AFTER the registered main model, GD1 and GD2 had been read (out/real.json): an UNREGISTERED addendum
     (stage `addendum`, out/addendum.json), reported as such and carrying no verdict: (a) the main model on MC answers
     only, because typed rapid answers were right .31 of the time against .43 on the same problems (the registered
     validity gap is .16 overall, .19 MC, .12 typed); (b) the failure stock split by age (earlier days more than 28
     days before, and 1-28 days before), to see whether old failure carries as G0 says or only recent failure does.
  3. 2026-12-02, while the bootstrap ran: its resampling was rewritten to index arrays (the per-learner concat took
     about 20 s a draw); same seed and same draws, so the same bootstrap. No design change.
  4. 2026-12-02, after the real read: Wise (2017), uploaded by David, read (p. 55): the normative threshold is "10% of
     the mean response time given to the item (with a maximum threshold value of 10 seconds)", which is the registered
     NT10 rule; its common 3-5 s thresholds (p. 54) are the registered fixed-threshold sensitivities. No change.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from shared.paths import data_path  # noqa: E402

OUT = Path(__file__).resolve().parent / "out"
R_HI, R_LO = 0.104, 0.018
MC_TYPES = {"radioquestion", "interfaceradioquestion", "interfaceradioquestion1", "checkboxquestion",
            "popupmenuquestion", "interfacepopupmenuquestion1"}
MAIN_COVS = ["stock10", "prior10", "sess_fail", "sess_none", "prev_fail", "prev_short", "logpos", "diff", "mc", "home"]


# ---------------------------------------------------------------- data
def load() -> pd.DataFrame:
    cols = ["studentId", "MiddleSchoolId", "action_num", "problemId", "problemType", "startTime", "endTime",
            "timeTaken", "correct", "original", "hint", "attemptCount", "frWorkingInSchool", "MCAS"]
    d = pd.read_csv(data_path("ASSIST_LONG"), usecols=cols)
    d = d.sort_values(["studentId", "startTime", "action_num"], kind="mergesort").reset_index(drop=True)
    d["day"] = (d.startTime - 5 * 3600) // 86400
    prev_end = d.groupby("studentId").endTime.shift()
    prev_day = d.groupby("studentId").day.shift()
    new = prev_end.isna() | ((d.startTime - prev_end) > 1800) | (d.day != prev_day)
    d["session"] = new.groupby(d.studentId).cumsum()
    f = d[(d.original == 1) & (d.attemptCount == 1)].copy()
    f["pos"] = f.groupby(["studentId", "session"]).cumcount()
    f = f[f.hint == 0].copy()
    f["rt"] = f.timeTaken.round()
    dt = pd.to_datetime(f.startTime - 5 * 3600, unit="s")
    f["sy"] = np.where(dt.dt.month >= 8, dt.dt.year, dt.dt.year - 1)
    f["stratum"] = f.MiddleSchoolId.astype(str) + "_" + f.sy.astype(str)
    f["mc"] = f.problemType.isin(MC_TYPES).astype(float)
    f["home"] = 1.0 - f.frWorkingInSchool
    return f.reset_index(drop=True)


def thresholds(f: pd.DataFrame, rule: str) -> pd.Series:
    ok = f[f.rt <= 600]
    g = ok.groupby("problemId").rt
    n = g.size()
    if rule == "nt10":
        t = np.minimum(0.10 * g.mean(), 10.0)
    elif rule == "nt10med":
        t = np.minimum(0.10 * g.median(), 10.0)
    elif rule == "nt20":
        t = np.minimum(0.20 * g.mean(), 10.0)
    elif rule in ("fix3", "fix5"):
        t = pd.Series(float(rule[3]), index=n.index)
    else:
        raise ValueError(rule)
    return t[n >= 20]


def classify(f: pd.DataFrame, rule: str) -> pd.DataFrame:
    t = thresholds(f, rule)
    g = f[f.problemId.isin(t.index)].copy()
    g["rapid"] = (g.rt < g.problemId.map(t)).astype(float)
    return g.reset_index(drop=True)


# ---------------------------------------------------------------- covariates
def covariates(g: pd.DataFrame, nonrapid: np.ndarray, day_order: dict | None = None) -> pd.DataFrame:
    """History covariates from the answers flagged non-rapid. day_order maps (learner, day) to a deranged rank."""
    g = g.copy()
    nr = nonrapid.astype(float)
    fail = nr * (1.0 - g.correct.values)
    g["_nr"], g["_fail"] = nr, fail
    # problem difficulty from non-rapid answers
    tot_acc = g.loc[nr == 1, "correct"].mean()
    pg = g[nr == 1].groupby("problemId").correct.agg(["sum", "size"])
    p = (pg["sum"] + 10 * tot_acc) / (pg["size"] + 10)
    dif = -np.log(p / (1 - p))
    g["diff"] = g.problemId.map(dif).fillna(-np.log(tot_acc / (1 - tot_acc)))
    g["diff"] -= g["diff"].mean()
    # session recent failure (lag) and lead
    key = [g.studentId, g.session]
    cs_n = g.groupby(key)._nr.cumsum() - g._nr
    cs_f = g.groupby(key)._fail.cumsum() - g._fail
    tot_n = g.groupby(key)._nr.transform("sum")
    tot_f = g.groupby(key)._fail.transform("sum")
    g["sess_none"] = (cs_n == 0).astype(float)
    g["sess_fail"] = np.where(cs_n > 0, cs_f / cs_n.where(cs_n > 0, 1), 0.0)
    ld_n, ld_f = tot_n - cs_n - g._nr, tot_f - cs_f - g._fail
    g["lead_none"] = (ld_n == 0).astype(float)
    g["sess_lead"] = np.where(ld_n > 0, ld_f / ld_n.where(ld_n > 0, 1), 0.0)
    g["logpos"] = np.log1p(g.pos)
    # day-level history
    dd = g.groupby(["studentId", "day"]).agg(N=("_nr", "sum"), F=("_fail", "sum")).reset_index()
    dd = dd.sort_values(["studentId", "day"])
    # previous practice day: the latest earlier day with >= 1 non-rapid answer
    last = dd.day.where(dd.N > 0)
    dd["_last"] = last.groupby(dd.studentId).shift().groupby(dd.studentId).ffill()
    dd["prev_day"] = dd["_last"]
    gap = dd.day - dd.prev_day
    dd["prev_short"] = ((gap >= 1) & (gap <= 3)).astype(float)
    if day_order is None:
        dd["rank"] = dd.groupby("studentId").cumcount()
    else:
        dd["rank"] = [day_order[(s, dy)] for s, dy in zip(dd.studentId, dd.day)]
    o = dd.sort_values(["studentId", "rank"])
    o["stock10"] = (o.groupby("studentId").F.cumsum() - o.F) / 10.0
    o["prior10"] = (o.groupby("studentId").N.cumsum() - o.N) / 10.0
    # previous day's failure share under this ordering: the latest earlier-ranked day with N > 0
    share = (o.F / o.N).where(o.N > 0)
    o["_ps"] = share.groupby(o.studentId).shift().groupby(o.studentId).ffill()
    o["prev_fail"] = np.where(o.prev_short == 1, o._ps.fillna(0.0), 0.0)
    o["prev_carry"] = (o._ps * 0.21 ** (o.day - o._last)).fillna(0.0)   # used only to plant G1
    g = g.merge(o[["studentId", "day", "stock10", "prior10", "prev_fail", "prev_short", "prev_carry"]],
                on=["studentId", "day"], how="left")
    return g


def strat_poly(g: pd.DataFrame) -> tuple[np.ndarray, list[str]]:
    cols, names = [], []
    for s in sorted(g.stratum.unique()):
        m = (g.stratum == s).values
        c = np.zeros(len(g))
        c[m] = (g.day.values[m] - g.day.values[m].mean()) / 100.0
        cols += [c, c * c]
        names += [f"cal_{s}", f"cal2_{s}"]
    return np.column_stack(cols), names


# ---------------------------------------------------------------- estimator
def fe_logit(y: np.ndarray, X: np.ndarray, grp: np.ndarray, tol: float = 1e-9, max_iter: int = 100):
    """Logit with a fixed effect per group, effects profiled out. Rows must be sorted by grp.
    Drops groups with no event. Returns beta, cluster-robust covariance, n groups used."""
    _, start, counts = np.unique(grp, return_index=True, return_counts=True)
    ev = np.add.reduceat(y, start)
    keep_g = (ev > 0) & (ev < counts)
    keep = np.repeat(keep_g, counts)
    y, X, grp = y[keep], X[keep], grp[keep]
    # drop all-zero columns
    live = np.abs(X).sum(0) > 0
    Xl = X[:, live]
    _, start, counts = np.unique(grp, return_index=True, return_counts=True)
    gi = np.repeat(np.arange(len(start)), counts)
    p_ = Xl.shape[1]
    beta = np.zeros(p_)
    ybar = np.add.reduceat(y, start) / counts
    alpha = np.log(ybar / (1 - ybar))
    for it in range(max_iter):
        eta = np.clip(alpha[gi] + Xl @ beta, -30, 30)
        pr = 1 / (1 + np.exp(-eta))
        w = pr * (1 - pr)
        r = y - pr
        ga = np.add.reduceat(r, start)
        gb = Xl.T @ r
        Haa = np.add.reduceat(w, start)
        Hab = np.add.reduceat(w[:, None] * Xl, start, axis=0)
        Hbb = (Xl * w[:, None]).T @ Xl
        S = Hbb - Hab.T @ (Hab / Haa[:, None])
        rhs = gb - Hab.T @ (ga / Haa)
        db = np.linalg.solve(S, rhs)
        da = (ga - Hab @ db) / Haa
        step = 1.0
        mx = max(np.abs(da).max(), np.abs(db).max())
        if mx > 5:
            step = 5 / mx
        beta += step * db
        alpha += step * da
        if mx < 1e-8:
            break
    eta = np.clip(alpha[gi] + Xl @ beta, -30, 30)
    pr = 1 / (1 + np.exp(-eta))
    w = pr * (1 - pr)
    r = y - pr
    Haa = np.add.reduceat(w, start)
    Hab = np.add.reduceat(w[:, None] * Xl, start, axis=0)
    Hbb = (Xl * w[:, None]).T @ Xl
    S = Hbb - Hab.T @ (Hab / Haa[:, None])
    xt = Xl - (Hab / Haa[:, None])[gi]
    U = np.add.reduceat(r[:, None] * xt, start, axis=0)
    G = len(start)
    Si = np.linalg.inv(S)
    V = Si @ (U.T @ U) @ Si * G / (G - 1)
    bfull = np.full(X.shape[1], np.nan)
    bfull[live] = beta
    Vfull = np.full((X.shape[1], X.shape[1]), np.nan)
    Vfull[np.ix_(live, live)] = V
    return bfull, Vfull, G, int(y.sum())


def design(g: pd.DataFrame, covs: list[str]):
    P, pn = strat_poly(g)
    X = np.column_stack([g[c].values.astype(float) for c in covs] + [P])
    return X, covs + pn


def fit(g: pd.DataFrame, covs: list[str]) -> dict:
    g = g.sort_values("studentId", kind="mergesort")
    X, names = design(g, covs)
    b, V, G, ev = fe_logit(g.rapid.values.astype(float), X, g.studentId.values)
    res = {"learners_used": G, "rapid_used": ev}
    for i, c in enumerate(covs):
        se = float(np.sqrt(V[i, i])) if np.isfinite(V[i, i]) else float("nan")
        res[c] = {"b": float(b[i]), "se": se, "lo": float(b[i] - 1.96 * se), "hi": float(b[i] + 1.96 * se)}
    return res


# ---------------------------------------------------------------- stages
def stage_positivity(f: pd.DataFrame) -> dict:
    dd = f.groupby(["studentId", "day"]).correct.agg(["size", "mean"]).reset_index()
    dd["gap"] = dd.groupby("studentId").day.diff()
    dd["low"] = (dd["mean"] < .5) & (dd["size"] >= 5)
    lowc = dd.groupby("studentId").low.sum()

    def rec(gr):
        c = 0
        for l, a, n in zip(gr.low, gr["mean"], gr["size"]):
            if c >= 2 and a >= .6 and n >= 5:
                return True
            c += l
        return False

    r = dd.groupby("studentId")[["low", "mean", "size"]].apply(rec)
    days = dd.groupby("studentId").size()
    out = {
        "answers": int(len(f)), "learners": int(f.studentId.nunique()),
        "practice_days_per_learner": {"median": float(days.median()), "p25": float(days.quantile(.25)),
                                      "p75": float(days.quantile(.75))},
        "gap_days": {"median": float(dd.gap.median()), "p25": float(dd.gap.quantile(.25)),
                     "p75": float(dd.gap.quantile(.75))},
        "P1_learners_3plus_low_days": int((lowc >= 3).sum()),
        "P2_learners_2low_then_recovery": int(r.sum()),
        "P3_pairs_gap_1_3": int(((dd.gap >= 1) & (dd.gap <= 3)).sum()),
        "low_day_failures_mean": float((dd[dd.low]["size"] * (1 - dd[dd.low]["mean"])).mean()),
    }
    out["pass"] = {"P1": out["P1_learners_3plus_low_days"] >= 200, "P2": out["P2_learners_2low_then_recovery"] >= 100,
                   "P3": out["P3_pairs_gap_1_3"] >= 300}
    return out


def planted_eta(c: pd.DataFrame, world: str, a: np.ndarray) -> np.ndarray:
    eta = a[c.studentId.values].copy()
    if world.startswith("G0"):
        eta += {"G0x1": R_HI, "G0x3": 3 * R_HI, "G0lo": R_LO}[world] * c.stock10.values
    elif world in ("G1", "G1h"):
        k = 1.0 if world == "G1" else 0.5
        eta += k * c.sess_fail.values + k * c.prev_carry.values + 0.2 * k * c.logpos.values
    elif world == "G2":
        eta += 0.5 * c["diff"].values
    return eta


def simulate(g: pd.DataFrame, world: str, mu: float, rng, passes: int = 6) -> np.ndarray:
    """A self-consistent world: the planted history terms are built from the world's OWN non-rapid answers, by a
    fixed point over passes with the uniforms held (history only looks backwards, so it converges)."""
    a = rng.normal(mu, 1.0, int(g.studentId.max()) + 1)
    u = rng.random(len(g))
    flag = np.zeros(len(g))
    for _ in range(passes):
        c = covariates(g, 1 - flag)
        new = (u < 1 / (1 + np.exp(-planted_eta(c, world, a)))).astype(float)
        if np.array_equal(new, flag):
            break
        flag = new
    return flag


def stage_floor(g: pd.DataFrame, seeds: int = 5) -> dict:
    p_real = float(g.rapid.mean())
    per = g.groupby("studentId").rapid.sum()
    # mu so that the mean of sigmoid(a_i) with a_i ~ N(mu, 1) is p_real (by simulation)
    z = np.random.default_rng(0).normal(0, 1, 200000)
    lo, hi = -15.0, 5.0
    for _ in range(60):
        m = (lo + hi) / 2
        if (1 / (1 + np.exp(-(m + z)))).mean() < p_real:
            lo = m
        else:
            hi = m
    mu = (lo + hi) / 2
    worlds = ["NULL", "G0x1", "G0x3", "G0lo", "G1", "G1h", "G2"]
    res = {"real_rapid_share": p_real, "real_rapid_count": int(g.rapid.sum()),
           "real_learners_with_no_rapid": float((per == 0).mean()), "mu": mu, "worlds": {}}
    for w in worlds:
        runs = []
        for s in range(seeds):
            rng = np.random.default_rng(1000 * worlds.index(w) + s)
            sim = g.copy()
            sim["rapid"] = simulate(g, w, mu, rng)
            sim = covariates(sim, 1 - sim.rapid.values)
            r = fit(sim, MAIN_COVS)
            r["share"] = float(sim.rapid.mean())
            runs.append(r)
            print(w, s, {k: round(r[k]["b"], 3) for k in ("stock10", "sess_fail", "diff", "prev_fail")},
                  round(r["share"], 4), flush=True)
        res["worlds"][w] = runs

    def cnt(w, c, pred):
        return sum(pred(r[c]) for r in res["worlds"][w])

    above = lambda x: x["lo"] > 0
    cov0 = lambda x: x["lo"] <= 0 <= x["hi"]
    F = {
        "F1": all(cnt("NULL", c, cov0) >= 4 for c in ("stock10", "sess_fail", "diff")),
        "F2": cnt("G0x3", "stock10", above) >= 4 and cnt("G0x3", "stock10", lambda x: x["lo"] <= 3 * R_HI <= x["hi"]) >= 4,
        "F3": cnt("G1", "sess_fail", above) >= 4 and cnt("G1", "stock10", above) <= 1,
        "F4": cnt("G2", "diff", above) >= 4 and cnt("G2", "stock10", above) <= 1,
        "F5": cnt("G0x1", "stock10", lambda x: x["lo"] <= R_HI <= x["hi"]) >= 4,
    }
    res["criteria"] = F
    res["reported"] = {
        "G0x1_detected": cnt("G0x1", "stock10", above), "G0lo_detected": cnt("G0lo", "stock10", above),
        "G0x3_detected": cnt("G0x3", "stock10", above), "G1h_sess_detected": cnt("G1h", "sess_fail", above),
        "G0x3_sess_detected": cnt("G0x3", "sess_fail", above),
        "mean_b": {w: {c: float(np.mean([r[c]["b"] for r in res["worlds"][w]]))
                       for c in ("stock10", "sess_fail", "prev_fail", "diff", "logpos")} for w in worlds},
        "mean_halfwidth_stock10": float(np.mean([(r["stock10"]["hi"] - r["stock10"]["lo"]) / 2
                                                 for w in worlds for r in res["worlds"][w]])),
    }
    return res


def real_frame(f: pd.DataFrame, rule: str) -> pd.DataFrame:
    g = classify(f, rule)
    return covariates(g, 1 - g.rapid.values)


def gd1_frame(g: pd.DataFrame, labels: pd.Series | None = None) -> pd.DataFrame:
    g = g.copy()
    nr = g[g.rapid == 0]
    acc = nr.groupby("studentId").correct.mean()
    lab = pd.Series(np.where(acc < .5, "LOW", np.where(acc > .7, "HIGH", "MID")), index=acc.index)
    if labels is not None:
        lab = labels
    g["grp"] = g.studentId.map(lab).fillna("MID")
    first = g.groupby("studentId").day.transform("min")
    g["wk"] = (g.day - first) / 7.0
    g["wk_low"] = g.wk * (g.grp == "LOW")
    g["wk_mid"] = g.wk * (g.grp == "MID")
    return g, lab


def stage_real(f: pd.DataFrame) -> dict:
    g = real_frame(f, "nt10")
    out = {"rule": "nt10", "answers": int(len(g)), "rapid": int(g.rapid.sum()), "share": float(g.rapid.mean()),
           "unclassified": int(len(f) - len(g))}
    # validity
    nr_acc = g[g.rapid == 0].groupby("problemId").correct.mean()
    rp = g[g.rapid == 1].copy()
    rp["exp"] = rp.problemId.map(nr_acc)
    val = {}
    for name, m in (("MC", rp.mc == 1), ("TYPED", rp.mc == 0), ("ALL", rp.mc >= 0)):
        val[name] = {"n": int(m.sum()), "rapid_acc": float(rp[m].correct.mean()),
                     "same_problems_nonrapid_acc": float(rp[m].exp.mean())}
    out["validity"] = val
    out["main"] = fit(g, MAIN_COVS)
    out["lead_model"] = fit(g, MAIN_COVS + ["sess_lead", "lead_none"])
    g1, lab = gd1_frame(g)
    out["gd1"] = fit(g1, ["wk", "wk_low", "wk_mid", "logpos", "diff", "mc", "home"])
    out["gd1"]["groups"] = lab.value_counts().to_dict()
    # GD2
    mc = g.groupby("studentId").MCAS.first()
    mc = mc[mc > -999]
    med = mc.median()
    g2 = g[g.studentId.isin(mc.index)].copy()
    g2["lowmcas"] = (g2.studentId.map(mc) < med).astype(float)
    g2["pos_low"] = g2.logpos * g2.lowmcas
    out["gd2"] = fit(g2, MAIN_COVS + ["pos_low"])
    out["gd2"]["mcas_median"] = float(med)
    dd = g[g.rapid == 0].groupby(["studentId", "day"]).correct.agg(["size", "mean"])
    low = dd[(dd["mean"] < .5) & (dd["size"] >= 5)]
    out["failures_per_low_day"] = float((low["size"] * (1 - low["mean"])).mean())
    return out


def stage_controls(f: pd.DataFrame, n: int = 200) -> dict:
    g = classify(f, "nt10")
    days = g[["studentId", "day"]].drop_duplicates().sort_values(["studentId", "day"])
    rng = np.random.default_rng(7)
    bs, bp = [], []
    for k in range(n):
        order = {}
        for s, grp in days.groupby("studentId").day:
            dl = grp.tolist()
            m = len(dl)
            sh = rng.integers(1, m) if m > 1 else 0
            for i, dy in enumerate(dl):
                order[(s, dy)] = (i + sh) % m
        h = covariates(g, 1 - g.rapid.values, day_order=order)
        r = fit(h, MAIN_COVS)
        bs.append(r["stock10"]["b"])
        bp.append(r["prev_fail"]["b"])
        print("C1", k, round(bs[-1], 4), round(bp[-1], 4), flush=True)
    out = {"C1": {"n": n, "stock10": summ(bs), "prev_fail": summ(bp)}}
    # C2: GD1 labels deranged within stratum
    h = covariates(g, 1 - g.rapid.values)
    _, lab = gd1_frame(h)
    st = h.groupby("studentId").stratum.first()
    wl = []
    for k in range(n):
        new = lab.copy()
        for s, ids in st.groupby(st).groups.items():
            ids = [i for i in ids if i in lab.index]
            if len(ids) < 2:
                continue
            sh = rng.integers(1, len(ids))
            perm = np.roll(np.array(ids), sh)
            new.loc[ids] = lab.loc[perm].values
        g1, _ = gd1_frame(h, labels=new)
        r = fit(g1, ["wk", "wk_low", "wk_mid", "logpos", "diff", "mc", "home"])
        wl.append(r["wk_low"]["b"])
        print("C2", k, round(wl[-1], 4), flush=True)
    out["C2"] = {"n": n, "wk_low": summ(wl)}
    return out


def summ(x):
    x = np.asarray(x)
    return {"mean": float(x.mean()), "sd": float(x.std()), "p2.5": float(np.percentile(x, 2.5)),
            "p97.5": float(np.percentile(x, 97.5))}


def stage_bootstrap(f: pd.DataFrame, B: int = 400) -> dict:
    g = real_frame(f, "nt10")
    g = g.sort_values("studentId", kind="mergesort").reset_index(drop=True)
    ids, start, counts = np.unique(g.studentId.values, return_index=True, return_counts=True)
    pos = {s: i for i, s in enumerate(ids)}
    rng = np.random.default_rng(11)
    rows = []
    for b in range(B):
        pick = rng.choice(ids, len(ids), replace=True)
        k = np.array([pos[s] for s in pick])
        c = counts[k]
        idx = np.repeat(start[k] - np.concatenate([[0], np.cumsum(c)[:-1]]), c) + np.arange(c.sum())
        h = g.iloc[idx].copy()
        h["studentId"] = np.repeat(np.arange(len(k)), c)
        r = fit(h, MAIN_COVS)
        rows.append({c: r[c]["b"] for c in ("stock10", "sess_fail", "prev_fail", "diff", "logpos")})
        print("B", b, rows[-1], flush=True)
        if (b + 1) % 50 == 0:
            (OUT / "bootstrap.partial.json").write_text(json.dumps(rows))
    df = pd.DataFrame(rows)
    rho = df.prev_fail / df.sess_fail
    out = {c: {"lo": float(df[c].quantile(.025)), "hi": float(df[c].quantile(.975))} for c in df.columns}
    out["rho"] = {"median": float(rho.median()), "lo": float(rho.quantile(.025)), "hi": float(rho.quantile(.975)),
                  "draws_with_sess_le_0": int((df.sess_fail <= 0).sum())}
    out["B"] = B
    return out


def stage_sensitivity(f: pd.DataFrame) -> dict:
    out = {}
    for rule in ("nt10med", "nt20", "fix3", "fix5"):
        g = real_frame(f, rule)
        r = fit(g, MAIN_COVS)
        out[rule] = {"rapid": int(g.rapid.sum()), "share": float(g.rapid.mean()),
                     **{c: r[c] for c in ("stock10", "sess_fail", "prev_fail", "diff", "logpos")}}
        print(rule, out[rule]["rapid"], {c: round(r[c]["b"], 3) for c in ("stock10", "sess_fail", "diff")}, flush=True)
    return out


def stage_addendum(f: pd.DataFrame) -> dict:
    """UNREGISTERED (CHANGES 2): written after the registered main model had been read."""
    g = real_frame(f, "nt10")
    out = {"note": "unregistered; added after the main model was read (CHANGES 2)"}
    out["mc_only"] = fit(g[g.mc == 1], [c for c in MAIN_COVS if c != "mc"])
    # stock split by age: failures (and answers) on earlier days more than 28 days before, and 1-28 days before
    nr = 1 - g.rapid.values
    g["_nr"], g["_fail"] = nr, nr * (1 - g.correct.values)
    dd = g.groupby(["studentId", "day"]).agg(N=("_nr", "sum"), F=("_fail", "sum")).reset_index()
    rows = []
    for s, d in dd.groupby("studentId"):
        dy, N, F = d.day.values, d.N.values, d.F.values
        for i in range(len(dy)):
            old = dy < dy[i] - 28
            new = (dy < dy[i]) & ~old
            rows.append((s, dy[i], F[old].sum() / 10, N[old].sum() / 10, F[new].sum() / 10, N[new].sum() / 10))
    h = pd.DataFrame(rows, columns=["studentId", "day", "stock_old10", "prior_old10", "stock_new10", "prior_new10"])
    g = g.merge(h, on=["studentId", "day"], how="left")
    covs = ["stock_old10", "prior_old10", "stock_new10", "prior_new10"] + [c for c in MAIN_COVS
                                                                        if c not in ("stock10", "prior10")]
    out["stock_by_age"] = fit(g, covs)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["positivity", "floor", "real", "controls", "bootstrap", "sensitivity", "addendum"])
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    f = load()
    if a.stage == "positivity":
        res = stage_positivity(f)
    elif a.stage == "floor":
        res = stage_floor(classify(f, "nt10"))
    elif a.stage == "real":
        fl = json.loads((OUT / "floor.json").read_text())
        if not fl["criteria"]["F1"]:
            raise SystemExit("floor F1 failed: every verdict UNCALIBRATED; real coefficients not computed")
        res = stage_real(f)
    elif a.stage == "controls":
        res = stage_controls(f)
    elif a.stage == "bootstrap":
        res = stage_bootstrap(f)
    elif a.stage == "addendum":
        res = stage_addendum(f)
    else:
        res = stage_sensitivity(f)
    res["seconds"] = round(time.time() - t0, 1)
    (OUT / f"{a.stage}.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: v for k, v in res.items() if k != "worlds"}, indent=1, default=float)[:4000])


if __name__ == "__main__":
    main()
