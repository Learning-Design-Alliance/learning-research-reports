"""PRE-REGISTERED: how much of the session guessing state carries into the next session, by gap, and is the slow
(weeks-long) part an engagement episode or the cumulative stock G0? (the guessing round's data side; GC1, GC2)

Written 2026-12-02, before any statistic of this study was computed. The registration is this docstring; CHANGES below
are dated and only ever added.

WHAT WAS SEEN BEFORE THIS FILE WAS WRITTEN (disclosed). The first pass, studies/learners/guess-drift/ (its README, its
MEMORY.md, guess_drift.py and every out/ file): on assist17, NT10 rapid share .0178 (2,700 of 151,485 first answers;
667 learners with one or more); b_stock .136 [.020, .252] per 10 earlier-day failures (G0 SUPPORTED, fragile); b_sess
1.32 [1.01, 1.64] (G1 state present); day carry at 1-3 days rho .26 [-.75, 1.43] (not resolved; 618 pairs); b_diff .51
[.45, .57]; b_logpos .47; lead diagnostic .57 [.31, .82] against lag 1.25; and its unregistered addendum, failures 1-28
days before .313 [.108, .517] per 10 against more than 28 days before .088 [-.033, .210]. Exposure only (no rapid flag)
read for this design: session pairs by calendar-day gap to the learner's previous session (sessions split at 30 min, as
the first pass): same day 297, 1-3 days 618, 4-13 1,017, 14-35 7,224, 36-56 1,669, 57+ 839; 13,372 sessions, median 7
per learner, median 9 answers a session; 273 learner-days with two sessions. The simulator's engagement episode
(LearnerSim v1.0.0 world.py: ENGAGE_SD .3, ENGAGE_HALF_LIFE 8 weeks, entering effort and the learning rate) and its
rapid-guess line (sigmoid(RG0 + RG_K (.4 - e)), e coloured by self-concept). Nothing else of the corpus.

QUESTIONS (from the round brief, 2 Dec 2026, after the first pass).
  GC1 (carry). The first pass found a within-session guessing state (guessing follows failure earlier in the session) and
      could not say how much of it is present in the learner's next session. Estimate that share, rho, as a function of
      the calendar-day gap to the previous session, with intervals that resample learners.
  GC2 (slow component). Something lasts weeks (failure three weeks back predicts guessing). Is it an ENGAGEMENT EPISODE
      (a slow state, about an 8-week half-life in the simulator, that both lowers accuracy and raises guessing: a common
      cause) or the CUMULATIVE STOCK G0 (failure builds up guessing and the build-up does not decay)? The separating
      contrast: a common cause makes failure in the weeks AFTER a session predict its guessing as well as failure in the
      weeks before (lead = lag); a stock does not (lead about 0), and makes old failure (more than six weeks back) count.

DATA. ASSISTments Longitudinal 2004-07 (`assist-longitudinal`, registry; md5 c85fb06232c879e57d79b0f641466e48), read
through data_path("ASSIST_LONG"); raw rows stay in the session scratchpad, out/ holds aggregates only. The loader, the
rapid rule and the estimator are the first pass's, imported unchanged from studies/learners/guess-drift/guess_drift.py:
first actions on main problems that are answers; RAPID by NT10 (faster than 10% of the problem's mean time, at most 10 s,
problems with >= 20 answers, Wise 2017 p. 55); sessions split at more than 30 min or a new local day; strata school x
school year with their own calendar slope and curvature; a fixed effect per learner (learners with no rapid answer carry
no within-learner information); history built only from NON-RAPID answers.

SESSION QUANTITIES (non-rapid answers only, as the first pass's history). For each session s of a learner: N_s non-rapid
answers, F_s non-rapid failures, S_s = F_s / N_s (undefined when N_s = 0), R_s = rapid share of its answers. prev(s) is the
learner's immediately preceding session, next(s) the immediately following one; dgap = calendar-day difference (0 = a
later session the same day). A neighbour with N = 0 counts as absent.
  Gap bins k: B0 same day (dgap 0), B1 1-6 days, B2 7-20, B3 21-41, B4 42 or more.
  Answer-level covariates: prevS_k = S_prev x 1[dgap_prev in Bk], pind_k = 1[prev present, in Bk] (absent is the
  reference); nextS_k, nind_k the same for next(s); prevR_k = R_prev x 1[Bk].
  Day level (the first pass's): stock10 = non-rapid failures on the learner's earlier days / 10, prior10 = non-rapid
  answers on earlier days / 10. old10 = non-rapid failures on days at least 42 days before / 10, oldN10 the answers.
  Within session (the first pass's): sess_fail, sess_none, logpos, diff, mc, home.

MODELS (fixed-effect logit of RAPID; strata calendar polynomials; the first pass's fe_logit).
  C (carry, GC1): sess_fail, sess_none, logpos, diff, mc, home, stock10, prior10, prevS_0..4, pind_0..4.
     rho_k = b(prevS_k) / b(sess_fail): the share of a session's failure-driven guessing tendency still present in the
     next session at gap k. rho_long = (n2 b(prevS_2) + n3 b(prevS_3)) / (n2 + n3) / b(sess_fail), n_k the answer rows in
     bin k (the weeks scale, 7-41 days, where 75% of pairs lie). rho_short = rho_1.
  S (slow, GC2): sess_fail, sess_none, logpos, diff, mc, home, old10, oldN10, and the previous and next session's failure
     share pooled into three gap groups each: SH (B0-B1, under 7 days), LG (B2-B3, 7-41 days), FAR (B4), with their
     presence indicators. L = b(prevS_LG) (lag, weeks), D = b(nextS_LG) (lead, weeks), A = L - D, O = b(old10) (old
     stock, per 10 failures more than six weeks back).
  P (guess persistence, report only): model C with prevR_k in place of prevS_k. psi_k = b(prevR_k). With a learner fixed
     effect and about 7 sessions a learner, a lagged outcome is biased downward (the floor's worlds show by how much); it
     is a target read through the same estimator on simulated logs, never read as a carry by itself.

INTERVALS. Real data: learner-cluster bootstrap, B 300 (learners resampled with replacement, covariates as computed on
the full sample, design rows indexed), percentile 2.5 / 97.5, for every statistic; the sandwich (learner-cluster)
interval beside each coefficient. Floor worlds: the delta method on the sandwich covariance (ratios included).

POSITIVITY (before any outcome; registered requirements; a failed one makes its estimand UNANSWERABLE):
  PC1 session pairs (previous session with N >= 1) in each bin B0..B4 >= 250 (else that bin's rho_k is UNANSWERABLE);
  PC2 answers with a next session in LG >= 20,000 and with old10 > 0 >= 20,000 (else GC2 is UNANSWERABLE).

FLOOR (before any real statistic). Worlds keep the real exposure structure (learners, days, sessions, problems, formats,
positions, calendar, strata) and simulate CORRECTNESS and the RAPID flag. Correctness: P(correct) = sigmoid(t_i - d_j -
c E_i(day)), t_i the logit of learner i's real accuracy over all its answers (shrunk with 10 pseudo answers to the
overall), d_j the problem's centred difficulty from all real answers (so the floor reads no real rapid flag; only the
real NT10 share sets mu). Rapid: logit = a_i + .51 diff + 1.32 (sess_fail +
carry(gap) S_prev) + .47 logpos + s stock10 + a E_i(day), a_i ~ N(mu, 1), mu set (by bisection on pass one) so the share
equals the real NT10 share; the history terms built from the world's OWN non-rapid answers (fixed point, up to 6 passes,
uniforms held). E_i is an Ornstein-Uhlenbeck episode on calendar days, stationary SD 1, half-life 56 days (the
simulator's 8 weeks), constant within a day. carry(gap) uses the continuous gap in days between sessions. The constants
.51, 1.32, .47 are the first pass's estimates (b_diff, b_sess, b_logpos).
  World     carry(gap)          s (stock)   a (episode on rapid)   c (episode on accuracy)
  C0        0                   0           0                      0
  BASE      .21^gap             0           0                      0          (G1 as registered in the first pass)
  CHALF     .5 at every gap     0           0                      0
  STOCK     .21^gap             .136        0                      0          (G0 at the first pass's size)
  EPI       .21^gap             0           .8                     .4         (an episode, no stock)
  BOTH      .21^gap             .136        .8                     .4
  EPIlo     .21^gap             0           .4                     .2         (report only: detection)
  8 seeds each. Criteria (count of seeds):
  FC1 C0: every rho_k (k = 1..4) and rho_long interval covers 0 in >= 6 of 8.
  FC2 CHALF: rho_long interval covers .5 in >= 6 of 8 and is above 0 in >= 6 of 8.
  FC3 BASE: rho_long interval covers 0 in >= 6 of 8 (the fast .21-a-day carry leaves nothing at weeks).
  FS1 BASE: D and O intervals cover 0 in >= 6 of 8.
  FS2 STOCK: O above 0 in >= 5 of 8 and D above 0 in <= 1 of 8.
  FS3 EPI: D above 0 in >= 5 of 8 and O above 0 in <= 2 of 8.
  FS4 BOTH: D above 0 and O above 0 together in >= 4 of 8.
  Consequences: FC1 or FC2 failed -> the GC1 verdict reads "CARRY UNCALIBRATED"; FC3 failed -> "NO SLOW CARRY" cannot be
  said. FS1 failed -> the GC2 verdict reads "SLOW UNCALIBRATED". FS2 failed -> O is uncalibrated: "STOCK" and "BOTH"
  cannot be said and the clause "(O UNCALIBRATED)" is appended. FS3 failed -> likewise for D: "EPISODE" and "BOTH" cannot
  be said, clause "(D UNCALIBRATED)". FS4 failed -> "BOTH" cannot be said. Reported, not required: every world's mean of
  every statistic (rho_k, rho_long, L, D, A, O, psi_k, b_sess), detection rates, EPIlo.

CONTROLS (real data).
  K1 (the session is the unit the carry treatment is assigned to): within each learner with m >= 4 usable sessions, the
     sequence of session failure shares S (and R) is cyclically shifted by h drawn from 2..m-2 (so no session receives its
     own or a true neighbour's value as prev or next); learners with m < 4 keep their presence indicators with prevS /
     nextS / prevR set to 0. Gap bins stay the real ones. 100 draws; rho_long, L, D are compared with the null's
     2.5 / 97.5 percentiles, and the null's mean must sit within 1.5 null SDs of 0 (else the control reports a SHIFTED
     NULL and the verdict carries "(K1 null shifted)").
  K2 (the day is the unit the stock is assigned to): the first pass's C1, day order cyclically deranged within learner
     (shift 1..m-1); old10 / oldN10 rebuilt as failures on days ranked earlier in the deranged order whose real date is
     at least 42 days away. 100 draws; O compared with the null's percentiles (same centring rule).

VERDICTS (strings decided here; signed).
  GC1: "CARRY (assist17): short rho_1 = x [lo, hi] (.21 inside|outside); weeks rho_long = x [lo, hi]: <W>", W being
       "SLOW CARRY PRESENT" if rho_long's bootstrap interval is above 0 and rho_long's real value is above K1's 97.5th
       percentile; "NO SLOW CARRY" if its upper end is below .25 (needs FC3); "CARRY REVERSED" if the interval is below 0;
       otherwise "SLOW CARRY UNRESOLVED". rho_1's clause from its bootstrap interval; "rho_1 UNANSWERABLE" if PC1 fails
       for B1. Every rho_k is reported with its interval whatever the verdict.
  GC2: from D and O's bootstrap intervals:
       "SLOW = ENGAGEMENT EPISODE (lead D > 0; old stock O not above 0)" if D's interval is above 0 (and above K1's 97.5th
         percentile) and O's is not above 0;
       "SLOW = CUMULATIVE STOCK G0 (O > 0; lead D not above 0)" if O's interval is above 0 (and above K2's 97.5th
         percentile) and D's is not above 0;
       "SLOW = BOTH (D > 0 and O > 0)" if both hold;
       "SLOW NOT SEPARATED" if neither; "... REVERSED" appended for any of D or O whose interval is below 0.
  Line: "GUESS CARRY (assist17): <GC1>; <GC2>".
  For the simulator (no change made here): a G1 form needs a slow component beside its .21-a-day state if GC1 reads SLOW
  CARRY PRESENT; that component is the engagement episode if GC2 reads EPISODE or BOTH, and G0's stock if STOCK or BOTH.

RELIABILITY AND CEILING (reported beside each statistic, for the target proposal). (a) Split-half: 40 random splits of
the learners into halves, every statistic computed on each half; reported: the SD of (half A - half B) / 2 (an
independent estimate of the full-sample SE) and the share of splits whose halves agree in sign. (b) The measurement
definition: every statistic recomputed under NT20, NT10 on the median and fixed 5 s (point and delta interval); the range
over the four rules is the definition's share of uncertainty. (c) The rapid flag's validity from the first pass (rapid
answers right .275 against .435 on the same problems). The proposed band for a simulator target is the union of the
bootstrap interval and the range over rules.

LIMITS stated in advance. A positive lead can also come from guessing that costs later learning (failure follows
guessing); with 1.8% of answers rapid it is judged small and the floor does not plant it. A common slow state that
moves guessing but not accuracy leaves D and O at 0 and shows only in psi (report only). Whole-second times; sparse
practice (about 7 sessions a learner, median gap 21 days), so same-day and 1-6-day carry rest on a few hundred pairs.

CHANGES (dated; only ever added)
  1. 2026-12-02, while the floor ran, before any real statistic: two stages added, no design change. `exposure` writes
     the exposure histograms the simulator-side comparison draws its practice schedule from (sessions per learner,
     calendar-day gaps between sessions, answers per session; no rapid flag read). `targets` assembles the target
     table for the proposal (TARGETS.md) from the registered outputs: value, bootstrap interval, split-half SE and sign
     agreement, the range over the four rapid rules, and the proposed band (the union of the interval and the range).
  2. 2026-12-02, AFTER the registered real statistics had been read (out/real.json; bootstrap still running): an
     UNREGISTERED addendum (stage `addendum`, out/addendum.json), reported as such and carrying no verdict. Why: the
     report-only guess persistence psi sat far above every floor world without an episode (real psi_2 -.37, psi_3 -.67
     against about -2.3 and -2.9 in C0, BASE, CHALF and STOCK, the fixed-effect bias) and near the EPI world (-.18,
     -.95), while D, the episode's accuracy signature, sat at 0. That reads as a slow state of guessing that does not
     move accuracy, which the registered worlds did not contain. Worlds added (8 seeds each, the registered machinery):
     EPIr, EPIr4, EPIr12 (an episode on the rapid logit only, a .8, .4, 1.2, c 0) and TREND (no episode; a per-learner
     linear drift of the rapid logit, slope ~ N(0, 1) per 100 days since the learner's first day, unrelated to failure:
     a G0-like rise with no failure in it). Reported: every statistic's world mean, SD and the real value beside it.
  3. 2026-12-02, after every registered output was written: a finiteness guard in stats.ratio. A covariate that is all
     zero on a sample (home, on the simulator's logs in studies/simulation/guess-forms/) is dropped by fe_logit with a
     NaN coefficient, and w @ b then made every rho_k NaN although its weight was 0 (guess-forms FL4-INVESTIGATION.md).
     The guard zeroes only NaN entries whose weight is 0. It changes no committed number: no out/ file holds a NaN, so
     no fit behind them had a dropped column, and on NaN-free arrays the guard passes the arrays through unchanged.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = HERE / "out"
sys.path.insert(0, str(REPO / "studies" / "learners" / "guess-drift"))
import guess_drift as GD  # noqa: E402  (the first pass's loader, rapid rule and estimator, unchanged)

BINS = ["B0", "B1", "B2", "B3", "B4"]
GROUPS = {"SH": (0, 1), "LG": (2, 3), "FAR": (4,)}
OLD_DAYS = 42
BASE = ["sess_fail", "sess_none", "logpos", "diff", "mc", "home"]
MODEL_C = BASE + ["stock10", "prior10"] + [f"prevS_{k}" for k in range(5)] + [f"pind_{k}" for k in range(5)]
MODEL_P = BASE + ["stock10", "prior10"] + [f"prevR_{k}" for k in range(5)] + [f"pind_{k}" for k in range(5)]
MODEL_S = BASE + ["old10", "oldN10"] + [f"{s}_{g}" for s in ("prevS", "pind", "nextS", "nind") for g in GROUPS]
PLANT = {"diff": .51, "sess": 1.32, "logpos": .47}
WORLDS = {  # carry, stock, a, c
    "C0": ("zero", 0.0, 0.0, 0.0), "BASE": ("p21", 0.0, 0.0, 0.0), "CHALF": ("half", 0.0, 0.0, 0.0),
    "STOCK": ("p21", 0.136, 0.0, 0.0), "EPI": ("p21", 0.0, 0.8, 0.4), "BOTH": ("p21", 0.136, 0.8, 0.4),
    "EPIlo": ("p21", 0.0, 0.4, 0.2)}
ADD_WORLDS = {  # unregistered addendum (CHANGES 2): carry, stock, a, c, trend SD per 100 days
    "EPIr": ("p21", 0.0, 0.8, 0.0, 0.0), "EPIr4": ("p21", 0.0, 0.4, 0.0, 0.0), "EPIr12": ("p21", 0.0, 1.2, 0.0, 0.0),
    "TREND": ("p21", 0.0, 0.0, 0.0, 1.0)}
HALF_LIFE = 56.0


def gbin(dgap: np.ndarray) -> np.ndarray:
    return np.select([dgap == 0, dgap <= 6, dgap <= 20, dgap <= 41], [0, 1, 2, 3], 4)


# ================================================================================================ structure
class Frame:
    """The exposure structure of a log, fixed across worlds: rows sorted by learner then time, with session and day ids.
    Needs columns studentId, session, day, startTime, endTime, problemId, correct, rapid, pos, mc, home, stratum."""

    def __init__(self, g: pd.DataFrame):
        g = g.sort_values(["studentId", "startTime"], kind="mergesort").reset_index(drop=True)
        self.g = g
        self.n = len(g)
        self.lid = pd.factorize(g.studentId)[0]
        sk = g.studentId.astype(str) + "|" + g.session.astype(str)
        self.sid = pd.factorize(sk)[0]  # contiguous, in time order within learner
        dk = g.studentId.astype(str) + "|" + g.day.astype(str)
        self.did = pd.factorize(dk)[0]
        self.pid = pd.factorize(g.problemId)[0]
        ns = self.sid.max() + 1
        self.s_lid = np.zeros(ns, int)
        self.s_lid[self.sid] = self.lid
        self.s_day = np.zeros(ns, int)
        self.s_day[self.sid] = g.day.values
        self.s_t0 = pd.Series(g.startTime.values).groupby(self.sid).min().values.astype(float)
        self.s_t1 = pd.Series(g.endTime.values).groupby(self.sid).max().values.astype(float)
        first = np.r_[True, self.s_lid[1:] != self.s_lid[:-1]]
        last = np.r_[self.s_lid[1:] != self.s_lid[:-1], True]
        self.s_prev = np.where(first, -1, np.arange(ns) - 1)
        self.s_next = np.where(last, -1, np.arange(ns) + 1)
        self.s_gap = np.where(first, np.nan, (self.s_t0 - np.r_[np.nan, self.s_t1[:-1]]) / 86400.0)
        nd = self.did.max() + 1
        self.d_lid = np.zeros(nd, int)
        self.d_lid[self.did] = self.lid
        self.d_day = np.zeros(nd, int)
        self.d_day[self.did] = g.day.values
        self.sess_start = np.r_[0, np.flatnonzero(self.sid[1:] != self.sid[:-1]) + 1]
        self.logpos = np.log1p(g.pos.values.astype(float))
        self.mc = g.mc.values.astype(float)
        self.home = g.home.values.astype(float)
        self.P, self.pnames = GD.strat_poly(g)
        self.correct = g.correct.values.astype(float)
        self.rapid = g.rapid.values.astype(float)


def _old_sums(F: Frame, N_d, F_d, rank=None):
    """Per day: non-rapid answers and failures on the learner's days at least OLD_DAYS earlier (rank: a deranged order,
    then days ranked earlier and at least OLD_DAYS apart in date)."""
    oldN = np.zeros(len(N_d))
    oldF = np.zeros(len(N_d))
    starts = np.r_[0, np.flatnonzero(F.d_lid[1:] != F.d_lid[:-1]) + 1, len(N_d)]
    for a, b in zip(starts[:-1], starts[1:]):
        dy = F.d_day[a:b]
        if rank is None:
            cn, cf = np.r_[0, np.cumsum(N_d[a:b])], np.r_[0, np.cumsum(F_d[a:b])]
            j = np.searchsorted(dy, dy - OLD_DAYS + 1, side="left")  # days with date <= day - 42
            oldN[a:b], oldF[a:b] = cn[j], cf[j]
        else:
            r = rank[a:b]
            far = np.abs(dy[:, None] - dy[None, :]) >= OLD_DAYS
            m = far & (r[None, :] < r[:, None])
            oldN[a:b], oldF[a:b] = m @ N_d[a:b], m @ F_d[a:b]
    return oldN, oldF


def covariates(F: Frame, rapid, correct, s_src=None, day_rank=None) -> dict:
    """All covariates from a rapid flag and correctness on the frame. s_src: per session, the session whose S and R it
    reports as its own to prev/next lookups (K1's derangement; None = itself). day_rank: K2's deranged day order."""
    nr = 1.0 - rapid
    fl = nr * (1.0 - correct)
    c = {"logpos": F.logpos, "mc": F.mc, "home": F.home}
    # difficulty from non-rapid answers (the first pass's rule)
    tot = (nr * correct).sum() / nr.sum()
    ps, pn = np.bincount(F.pid, nr * correct), np.bincount(F.pid, nr)
    p = (ps + 10 * tot) / (pn + 10)
    dif = -np.log(p / (1 - p))
    d = dif[F.pid]
    c["diff"] = d - d.mean()
    # within session, earlier answers
    cn, cf = np.cumsum(nr) - nr, np.cumsum(fl) - fl
    off = np.repeat(F.sess_start, np.diff(np.r_[F.sess_start, F.n]))
    cn0, cf0 = cn - cn[off], cf - cf[off]
    c["sess_none"] = (cn0 == 0).astype(float)
    c["sess_fail"] = np.where(cn0 > 0, cf0 / np.where(cn0 > 0, cn0, 1), 0.0)
    # sessions
    ns = len(F.s_lid)
    N_s, F_s = np.bincount(F.sid, nr, ns), np.bincount(F.sid, fl, ns)
    R_s = np.bincount(F.sid, rapid, ns) / np.bincount(F.sid, None, ns)
    S_s = np.where(N_s > 0, F_s / np.where(N_s > 0, N_s, 1), np.nan)
    src = np.arange(ns) if s_src is None else s_src
    Sv, Rv = S_s[src], R_s[src]
    for side, nb in (("prev", F.s_prev), ("next", F.s_next)):
        ok = (nb >= 0) & (N_s[np.maximum(nb, 0)] > 0)
        dg = np.where(nb >= 0, np.abs(F.s_day[np.maximum(nb, 0)] - F.s_day), 0)
        kb = gbin(dg)
        val = np.where(ok, Sv[np.maximum(nb, 0)], 0.0)
        valr = np.where(ok, Rv[np.maximum(nb, 0)], 0.0)
        if s_src is not None:  # K1: learners too short to derange keep presence, values 0
            val = np.where(np.isnan(val), 0.0, val)
        tag = "p" if side == "prev" else "n"
        for k in range(5):
            m = ok & (kb == k)
            if side == "prev":
                c[f"prevS_{k}"] = (val * m)[F.sid]
                c[f"prevR_{k}"] = (valr * m)[F.sid]
                c[f"pind_{k}"] = m.astype(float)[F.sid]
        for gname, ks in GROUPS.items():
            m = ok & np.isin(kb, ks)
            c[f"{side}S_{gname}"] = (val * m)[F.sid]
            c[f"{tag}ind_{gname}"] = m.astype(float)[F.sid]
        if side == "prev":
            c["_pbin"] = np.where(ok, kb, -1)[F.sid]
    # days
    nd = len(F.d_lid)
    N_d, F_d = np.bincount(F.did, nr, nd), np.bincount(F.did, fl, nd)
    starts = np.r_[0, np.flatnonzero(F.d_lid[1:] != F.d_lid[:-1]) + 1]
    cN, cF = np.cumsum(N_d) - N_d, np.cumsum(F_d) - F_d
    offd = np.repeat(starts, np.diff(np.r_[starts, nd]))
    c["stock10"] = ((cF - cF[offd]) / 10.0)[F.did]
    c["prior10"] = ((cN - cN[offd]) / 10.0)[F.did]
    oN, oF = _old_sums(F, N_d, F_d, day_rank)
    c["old10"], c["oldN10"] = (oF / 10.0)[F.did], (oN / 10.0)[F.did]
    return c


def fit(F: Frame, c: dict, y, covs, rows=None, grp=None) -> dict:
    X = np.column_stack([c[k] for k in covs] + [F.P])
    if rows is not None:
        X, y = X[rows], y[rows]
    g = F.lid if grp is None else grp
    b, V, G, ev = GD.fe_logit(np.asarray(y, float), X, g)
    p = len(covs)
    return {"b": b[:p], "V": V[:p, :p], "names": list(covs), "learners_used": G, "rapid_used": ev}


def _ix(r, name):
    return r["names"].index(name)


def stats(F: Frame, c: dict, rC, rS, rP=None, rows=None) -> dict:
    """The registered statistics with delta-method intervals."""
    out = {}
    pb = c["_pbin"] if rows is None else c["_pbin"][rows]
    n2, n3 = int((pb == 2).sum()), int((pb == 3).sum())
    bC, VC = rC["b"], rC["V"]
    js = _ix(rC, "sess_fail")
    bs = bC[js]

    def ratio(w):  # w: weights over coefficients (numerator), divided by b_sess
        # A column fe_logit dropped (all zero on the sample) carries NaN; where its weight is 0 it is set to 0, so it
        # cannot turn the ratio NaN (CHANGES 3). Arrays with no NaN pass unchanged, so results there are identical.
        bq = np.where((w == 0) & np.isnan(bC), 0.0, bC)
        num = w @ bq
        r = num / bs
        grad = w / bs
        grad = grad.copy()
        grad[js] -= num / bs ** 2
        dead = (grad == 0) & np.isnan(np.diag(VC))
        Vq = np.where(dead[:, None] | dead[None, :], 0.0, VC) if dead.any() else VC
        v = grad @ Vq @ grad
        se = float(np.sqrt(v)) if np.isfinite(v) and v >= 0 else float("nan")
        return {"b": float(r), "se": se, "lo": float(r - 1.96 * se), "hi": float(r + 1.96 * se)}

    for k in range(5):
        w = np.zeros(len(bC))
        w[_ix(rC, f"prevS_{k}")] = 1
        out[f"rho_{k}"] = ratio(w)
    w = np.zeros(len(bC))
    if n2 + n3:
        w[_ix(rC, "prevS_2")] = n2 / (n2 + n3)
        w[_ix(rC, "prevS_3")] = n3 / (n2 + n3)
    out["rho_long"] = ratio(w)
    for name in ("sess_fail", "stock10", "diff", "logpos"):
        j = _ix(rC, name)
        se = float(np.sqrt(VC[j, j]))
        out["b_" + name] = {"b": float(bC[j]), "se": se, "lo": float(bC[j] - 1.96 * se), "hi": float(bC[j] + 1.96 * se)}
    bS, VS = rS["b"], rS["V"]
    for lab, name in (("L", "prevS_LG"), ("D", "nextS_LG"), ("O", "old10"), ("L_SH", "prevS_SH"), ("D_SH", "nextS_SH")):
        j = _ix(rS, name)
        se = float(np.sqrt(VS[j, j]))
        out[lab] = {"b": float(bS[j]), "se": se, "lo": float(bS[j] - 1.96 * se), "hi": float(bS[j] + 1.96 * se)}
    jl, jd = _ix(rS, "prevS_LG"), _ix(rS, "nextS_LG")
    a = bS[jl] - bS[jd]
    se = float(np.sqrt(VS[jl, jl] + VS[jd, jd] - 2 * VS[jl, jd]))
    out["A"] = {"b": float(a), "se": se, "lo": float(a - 1.96 * se), "hi": float(a + 1.96 * se)}
    if rP is not None:
        for k in range(5):
            j = _ix(rP, f"prevR_{k}")
            se = float(np.sqrt(rP["V"][j, j]))
            out[f"psi_{k}"] = {"b": float(rP["b"][j]), "se": se, "lo": float(rP["b"][j] - 1.96 * se),
                               "hi": float(rP["b"][j] + 1.96 * se)}
    out["rows_B2"], out["rows_B3"] = n2, n3
    out["learners_used"], out["rapid_used"] = rC["learners_used"], rC["rapid_used"]
    return out


def all_stats(F, c, y, rows=None, grp=None, with_p=True):
    rC = fit(F, c, y, MODEL_C, rows, grp)
    rS = fit(F, c, y, MODEL_S, rows, grp)
    rP = fit(F, c, y, MODEL_P, rows, grp) if with_p else None
    return stats(F, c, rC, rS, rP, rows)


# ================================================================================================ data
def real_frame(rule="nt10") -> Frame:
    f = GD.load()
    g = GD.classify(f, rule)
    return Frame(g)


def stage_positivity(F: Frame) -> dict:
    nr = np.ones(F.n)  # exposure only: every answer counted (no rapid flag read)
    ns = len(F.s_lid)
    N_s = np.bincount(F.sid, nr, ns)
    nb = F.s_prev
    ok = (nb >= 0) & (N_s[np.maximum(nb, 0)] > 0)
    dg = np.where(nb >= 0, F.s_day - F.s_day[np.maximum(nb, 0)], 0)
    kb = gbin(dg)
    pairs = {BINS[k]: int((ok & (kb == k)).sum()) for k in range(5)}
    nx = F.s_next
    okn = (nx >= 0)
    dgn = np.where(nx >= 0, F.s_day[np.maximum(nx, 0)] - F.s_day, 0)
    lg = okn & np.isin(gbin(dgn), (2, 3))
    c = covariates(F, np.zeros(F.n), F.correct)
    out = {"sessions": ns, "pairs_by_bin_prev": pairs, "answers_next_LG": int(lg[F.sid].sum()),
           "answers_old_stock": int((c["oldN10"] > 0).sum())}
    out["pass"] = {"PC1": {b: v >= 250 for b, v in pairs.items()},
                   "PC2": out["answers_next_LG"] >= 20000 and out["answers_old_stock"] >= 20000}
    return out


# ================================================================================================ floor
def world(F: Frame, name: str, seed: int, p_real: float, passes: int = 6):
    if name in WORLDS:
        carry, s_coef, a_ep, c_ep = WORLDS[name]
        trend = 0.0
        rng = np.random.default_rng([seed, list(WORLDS).index(name), 4242])
    else:
        carry, s_coef, a_ep, c_ep, trend = ADD_WORLDS[name]
        rng = np.random.default_rng([seed, 100 + list(ADD_WORLDS).index(name), 4242])
    nL = F.lid.max() + 1
    # learner and problem parameters from all real answers (the real rapid flag is not read here)
    nr = np.ones(F.n)
    tot = (nr * F.correct).sum() / nr.sum()
    la, ln = np.bincount(F.lid, nr * F.correct, nL), np.bincount(F.lid, nr, nL)
    pl = (la + 10 * tot) / (ln + 10)
    t = np.log(pl / (1 - pl))
    ps, pn = np.bincount(F.pid, nr * F.correct), np.bincount(F.pid, nr)
    pp = (ps + 10 * tot) / (pn + 10)
    dj = -np.log(pp / (1 - pp))
    dj = dj - np.average(dj[F.pid])
    # episode per learner-day (OU on calendar days)
    phi = 0.5 ** (1 / HALF_LIFE)
    E_d = np.zeros(len(F.d_lid))
    z = rng.standard_normal(len(E_d))
    for i in range(len(E_d)):
        if i == 0 or F.d_lid[i] != F.d_lid[i - 1]:
            E_d[i] = z[i]
        else:
            r = phi ** (F.d_day[i] - F.d_day[i - 1])
            E_d[i] = r * E_d[i - 1] + np.sqrt(1 - r * r) * z[i]
    E = E_d[F.did]
    first = pd.Series(F.d_day).groupby(F.d_lid).transform("min").values
    T = (rng.standard_normal(nL)[F.lid] * trend * (F.d_day - first)[F.did] / 100.0) if trend else np.zeros(F.n)
    correct = (rng.random(F.n) < 1 / (1 + np.exp(-(t[F.lid] - dj[F.pid] - c_ep * E)))).astype(float)
    a_i = rng.standard_normal(nL)
    u = rng.random(F.n)
    gap = F.s_gap[F.sid]
    if carry == "zero":
        cw = np.zeros(F.n)
    elif carry == "half":
        cw = np.full(F.n, 0.5)
    else:
        cw = 0.21 ** np.nan_to_num(gap, nan=1e9)

    def eta_of(flag):
        c = covariates(F, flag, correct)
        ns = len(F.s_lid)
        nrr = 1 - flag
        N_s = np.bincount(F.sid, nrr, ns)
        S_s = np.where(N_s > 0, np.bincount(F.sid, nrr * (1 - correct), ns) / np.where(N_s > 0, N_s, 1), 0.0)
        pv = np.where(F.s_prev >= 0, S_s[np.maximum(F.s_prev, 0)], 0.0)[F.sid]
        return (PLANT["diff"] * c["diff"] + PLANT["sess"] * (c["sess_fail"] + cw * pv) + PLANT["logpos"] * F.logpos
                + s_coef * c["stock10"] + a_ep * E + T)

    e0 = eta_of(np.zeros(F.n))
    lo, hi = -15.0, 5.0
    for _ in range(50):
        m = (lo + hi) / 2
        if (1 / (1 + np.exp(-(m + a_i[F.lid] + e0)))).mean() < p_real:
            lo = m
        else:
            hi = m
    mu = (lo + hi) / 2
    flag = np.zeros(F.n)
    for _ in range(passes):
        new = (u < 1 / (1 + np.exp(-(mu + a_i[F.lid] + eta_of(flag))))).astype(float)
        if np.array_equal(new, flag):
            break
        flag = new
    return flag, correct


def stage_floor(F: Frame, seeds: int = 8) -> dict:
    p_real = float(F.rapid.mean())
    res = {"real_rapid_share": p_real, "worlds": {}}
    for w in WORLDS:
        runs = []
        for s in range(seeds):
            t0 = time.time()
            flag, corr = world(F, w, s, p_real)
            c = covariates(F, flag, corr)
            st = all_stats(F, c, flag)
            st["share"] = float(flag.mean())
            runs.append(st)
            print(w, s, round(time.time() - t0, 1), {k: round(st[k]["b"], 3) for k in
                                                     ("rho_1", "rho_long", "L", "D", "O", "psi_3", "b_sess_fail")},
                  round(st["share"], 4), flush=True)
        res["worlds"][w] = runs
        (OUT / "floor.partial.json").write_text(json.dumps(res, default=float))

    def cnt(w, k, pred):
        return sum(bool(pred(r[k])) for r in res["worlds"][w])

    above = lambda x: x["lo"] > 0
    cov = lambda v: (lambda x: x["lo"] <= v <= x["hi"])
    crit = {
        "FC1": all(cnt("C0", k, cov(0)) >= 6 for k in ["rho_1", "rho_2", "rho_3", "rho_4", "rho_long"]),
        "FC2": cnt("CHALF", "rho_long", cov(.5)) >= 6 and cnt("CHALF", "rho_long", above) >= 6,
        "FC3": cnt("BASE", "rho_long", cov(0)) >= 6,
        "FS1": cnt("BASE", "D", cov(0)) >= 6 and cnt("BASE", "O", cov(0)) >= 6,
        "FS2": cnt("STOCK", "O", above) >= 5 and cnt("STOCK", "D", above) <= 1,
        "FS3": cnt("EPI", "D", above) >= 5 and cnt("EPI", "O", above) <= 2,
        "FS4": sum(r["D"]["lo"] > 0 and r["O"]["lo"] > 0 for r in res["worlds"]["BOTH"]) >= 4,
    }
    res["criteria"] = crit
    keys = [f"rho_{k}" for k in range(5)] + ["rho_long", "L", "D", "A", "O", "L_SH", "D_SH", "b_sess_fail",
                                             "b_stock10"] + [f"psi_{k}" for k in range(5)]
    res["mean_b"] = {w: {k: float(np.mean([r[k]["b"] for r in res["worlds"][w]])) for k in keys} for w in WORLDS}
    res["above0"] = {w: {k: cnt(w, k, above) for k in keys} for w in WORLDS}
    res["covers0"] = {w: {k: cnt(w, k, cov(0)) for k in keys} for w in WORLDS}
    res["share"] = {w: float(np.mean([r["share"] for r in res["worlds"][w]])) for w in WORLDS}
    return res


# ================================================================================================ real
def stage_real(F: Frame) -> dict:
    fl = json.loads((OUT / "floor.json").read_text())
    c = covariates(F, F.rapid, F.correct)
    st = all_stats(F, c, F.rapid)
    return {"rule": "nt10", "answers": F.n, "rapid": int(F.rapid.sum()), "share": float(F.rapid.mean()),
            "stats": st, "floor_criteria": fl["criteria"]}


def _boot_rows(F: Frame, rng):
    nL = F.lid.max() + 1
    starts = np.r_[0, np.flatnonzero(F.lid[1:] != F.lid[:-1]) + 1]
    counts = np.diff(np.r_[starts, F.n])
    pick = rng.integers(0, nL, nL)
    cc = counts[pick]
    rows = np.repeat(starts[pick] - np.r_[0, np.cumsum(cc)[:-1]], cc) + np.arange(cc.sum())
    grp = np.repeat(np.arange(nL), cc)
    return rows, grp


KEYS = [f"rho_{k}" for k in range(5)] + ["rho_long", "L", "D", "A", "O", "L_SH", "D_SH", "b_sess_fail", "b_stock10",
                                         "b_diff", "b_logpos"] + [f"psi_{k}" for k in range(5)]


def stage_bootstrap(F: Frame, B: int = 300) -> dict:
    c = covariates(F, F.rapid, F.correct)
    rng = np.random.default_rng(23)
    part = OUT / "bootstrap.partial.json"
    rows_out = json.loads(part.read_text()) if part.exists() else []
    for b in range(B):
        rows, grp = _boot_rows(F, rng)  # draws made for every b so a resumed run uses the same resamples
        if b < len(rows_out):
            continue
        st = all_stats(F, c, F.rapid, rows, grp)
        rows_out.append({k: st[k]["b"] for k in KEYS})
        print("B", b, {k: round(rows_out[-1][k], 3) for k in ("rho_1", "rho_long", "D", "O")}, flush=True)
        if (b + 1) % 10 == 0:
            part.write_text(json.dumps(rows_out))
    df = pd.DataFrame(rows_out)
    return {"B": B, **{k: {"lo": float(df[k].quantile(.025)), "hi": float(df[k].quantile(.975)),
                           "median": float(df[k].median()), "sd": float(df[k].std())} for k in KEYS}}


def _derange_sessions(F: Frame, rng):
    ns = len(F.s_lid)
    src = np.arange(ns)
    starts = np.r_[0, np.flatnonzero(F.s_lid[1:] != F.s_lid[:-1]) + 1, ns]
    short = np.zeros(ns, bool)
    for a, b in zip(starts[:-1], starts[1:]):
        m = b - a
        if m >= 4:
            h = rng.integers(2, m - 1)
            src[a:b] = a + (np.arange(m) + h) % m
        else:
            short[a:b] = True
    return src, short


def stage_controls(F: Frame, n: int = 100) -> dict:
    rng = np.random.default_rng(31)
    k1 = {"rho_long": [], "L": [], "D": []}
    for i in range(n):
        src, short = _derange_sessions(F, rng)
        c = covariates(F, F.rapid, F.correct, s_src=src)
        sh = short[F.sid]
        for k in [f"prevS_{j}" for j in range(5)] + [f"prevR_{j}" for j in range(5)] + \
                 [f"{s}_{g}" for s in ("prevS", "nextS") for g in GROUPS]:
            c[k] = np.where(sh, 0.0, c[k])
        st = all_stats(F, c, F.rapid, with_p=False)
        for k in k1:
            k1[k].append(st[k]["b"])
        print("K1", i, {k: round(v[-1], 3) for k, v in k1.items()}, flush=True)
    k2 = []
    days_start = np.r_[0, np.flatnonzero(F.d_lid[1:] != F.d_lid[:-1]) + 1, len(F.d_lid)]
    for i in range(n):
        rank = np.zeros(len(F.d_lid), int)
        for a, b in zip(days_start[:-1], days_start[1:]):
            m = b - a
            h = rng.integers(1, m) if m > 1 else 0
            rank[a:b] = (np.arange(m) + h) % m
        c = covariates(F, F.rapid, F.correct, day_rank=rank)
        rS = fit(F, c, F.rapid, MODEL_S)
        k2.append(float(rS["b"][_ix(rS, "old10")]))
        print("K2", i, round(k2[-1], 3), flush=True)
    return {"K1": {k: GD.summ(v) for k, v in k1.items()}, "K2": {"O": GD.summ(k2)}, "n": n}


def stage_reliability(F: Frame, splits: int = 40) -> dict:
    c = covariates(F, F.rapid, F.correct)
    rng = np.random.default_rng(37)
    nL = F.lid.max() + 1
    diffs = {k: [] for k in KEYS}
    agree = {k: [] for k in KEYS}
    for i in range(splits):
        half = rng.permutation(nL) < nL // 2
        st = []
        for side in (True, False):
            rows = np.flatnonzero(half[F.lid] == side)
            st.append(all_stats(F, c, F.rapid, rows, F.lid[rows]))
        for k in KEYS:
            a, b = st[0][k]["b"], st[1][k]["b"]
            diffs[k].append((a - b) / 2)
            agree[k].append(np.sign(a) == np.sign(b))
        print("split", i, flush=True)
    out = {"splits": splits, **{k: {"split_half_se": float(np.std(diffs[k])), "sign_agree": float(np.mean(agree[k]))}
                                for k in KEYS}}
    sens = {}
    for rule in ("nt20", "nt10med", "fix5"):
        Fr = real_frame(rule)
        cr = covariates(Fr, Fr.rapid, Fr.correct)
        st = all_stats(Fr, cr, Fr.rapid)
        sens[rule] = {"rapid": int(Fr.rapid.sum()), "share": float(Fr.rapid.mean()),
                      **{k: {kk: st[k][kk] for kk in ("b", "lo", "hi")} for k in KEYS}}
        print(rule, {k: round(st[k]["b"], 3) for k in ("rho_long", "D", "O")}, flush=True)
    out["rules"] = sens
    return out


def stage_addendum(F: Frame, seeds: int = 8) -> dict:
    """UNREGISTERED (CHANGES 2): written after the registered real statistics had been read."""
    p_real = float(F.rapid.mean())
    keys = [f"rho_{k}" for k in range(5)] + ["rho_long", "L", "D", "O", "b_sess_fail", "b_stock10"] + \
        [f"psi_{k}" for k in range(5)]
    res = {"note": "unregistered; added after the registered real statistics were read (CHANGES 2)", "worlds": {}}
    for w in ADD_WORLDS:
        runs = []
        for s in range(seeds):
            flag, corr = world(F, w, s, p_real)
            st = all_stats(F, covariates(F, flag, corr), flag)
            runs.append({k: st[k]["b"] for k in keys})
            print(w, s, {k: round(runs[-1][k], 2) for k in ("psi_2", "psi_3", "D", "b_stock10")}, flush=True)
        res["worlds"][w] = {k: {"mean": float(np.mean([r[k] for r in runs])), "sd": float(np.std([r[k] for r in runs]))}
                            for k in keys}
    fl = json.loads((OUT / "floor.json").read_text())
    for w in WORLDS:
        res["worlds"][w] = {k: {"mean": float(np.mean([r[k]["b"] for r in fl["worlds"][w]])),
                                "sd": float(np.std([r[k]["b"] for r in fl["worlds"][w]]))} for k in keys}
    real = json.loads((OUT / "real.json").read_text())["stats"]
    res["real"] = {k: real[k]["b"] for k in keys}
    return res


# ================================================================================================ exposure, targets
def stage_exposure(F: Frame) -> dict:
    ns = len(F.s_lid)
    per = np.bincount(F.s_lid)
    nb = F.s_prev
    dg = (F.s_day - F.s_day[np.maximum(nb, 0)])[nb >= 0]
    n_s = np.bincount(F.sid, None, ns).astype(int)
    return {"learners": int(len(per)), "sessions": ns,
            "sessions_per_learner": np.bincount(per).tolist(),
            "gap_days": np.bincount(np.minimum(dg, 400)).tolist(),
            "answers_per_session": np.bincount(np.minimum(n_s, 60)).tolist()}


SCORED = ["rho_1", "rho_long", "L", "D", "O", "b_stock10"]
REPORTED = ["b_sess_fail", "rho_0", "rho_2", "rho_3", "rho_4", "A", "L_SH", "D_SH", "b_diff", "b_logpos", "psi_1",
            "psi_2", "psi_3"]


def stage_targets() -> dict:
    real = json.loads((OUT / "real.json").read_text())["stats"]
    bt = json.loads((OUT / "bootstrap.json").read_text())
    rl = json.loads((OUT / "reliability.json").read_text())
    rows = {}
    for k in SCORED + REPORTED:
        vals = [real[k]["b"]] + [rl["rules"][r][k]["b"] for r in rl["rules"]]
        lo, hi = bt[k]["lo"], bt[k]["hi"]
        rows[k] = {"value": real[k]["b"], "boot_lo": lo, "boot_hi": hi, "sandwich_lo": real[k]["lo"],
                   "sandwich_hi": real[k]["hi"], "boot_sd": bt[k]["sd"], "split_half_se": rl[k]["split_half_se"],
                   "sign_agree": rl[k]["sign_agree"], "rules": {"nt10": real[k]["b"],
                                                                **{r: rl["rules"][r][k]["b"] for r in rl["rules"]}},
                   "band": [min(lo, min(vals)), max(hi, max(vals))], "scored": k in SCORED}
    return {"source": "assist17 (assist-longitudinal), NT10; studies/learners/guess-carry", "targets": rows}


# ================================================================================================ verdict
def stage_verdict() -> dict:
    pos = json.loads((OUT / "positivity.json").read_text())
    fl = json.loads((OUT / "floor.json").read_text())["criteria"]
    real = json.loads((OUT / "real.json").read_text())["stats"]
    bt = json.loads((OUT / "bootstrap.json").read_text())
    ct = json.loads((OUT / "controls.json").read_text())
    f2 = lambda x: f"{x:.2f}".replace("0.", ".", 1) if abs(x) < 1 else f"{x:.2f}"
    iv = lambda k: f"{f2(real[k]['b'])} [{f2(bt[k]['lo'])}, {f2(bt[k]['hi'])}]"
    shifted = [k for k, v in {**ct["K1"], **ct["K2"]}.items() if abs(v["mean"]) > 1.5 * v["sd"]]
    # GC1
    if not (fl["FC1"] and fl["FC2"]):
        gc1 = "CARRY UNCALIBRATED"
    else:
        if not pos["pass"]["PC1"]["B1"]:
            short = "short rho_1 UNANSWERABLE"
        else:
            ins = "inside" if bt["rho_1"]["lo"] <= .21 <= bt["rho_1"]["hi"] else "outside"
            short = f"short rho_1 = {iv('rho_1')} (.21 {ins})"
        lo, hi = bt["rho_long"]["lo"], bt["rho_long"]["hi"]
        if lo > 0 and real["rho_long"]["b"] > ct["K1"]["rho_long"]["p97.5"]:
            wv = "SLOW CARRY PRESENT"
        elif hi < 0:
            wv = "CARRY REVERSED"
        elif hi < .25 and fl["FC3"]:
            wv = "NO SLOW CARRY"
        else:
            wv = "SLOW CARRY UNRESOLVED"
        gc1 = f"CARRY (assist17): {short}; weeks rho_long = {iv('rho_long')}: {wv}"
    # GC2
    if not (pos["pass"]["PC2"]):
        gc2 = "SLOW UNANSWERABLE"
    elif not fl["FS1"]:
        gc2 = "SLOW UNCALIBRATED"
    else:
        d_up = bt["D"]["lo"] > 0 and real["D"]["b"] > ct["K1"]["D"]["p97.5"]
        o_up = bt["O"]["lo"] > 0 and real["O"]["b"] > ct["K2"]["O"]["p97.5"]
        clauses = []
        if not fl["FS2"]:
            clauses.append("(O UNCALIBRATED)")
        if not fl["FS3"]:
            clauses.append("(D UNCALIBRATED)")
        d_ok, o_ok = d_up and fl["FS3"], o_up and fl["FS2"]
        if d_ok and o_ok and fl["FS4"]:
            gc2 = "SLOW = BOTH (D > 0 and O > 0)"
        elif d_ok and not o_up:
            gc2 = "SLOW = ENGAGEMENT EPISODE (lead D > 0; old stock O not above 0)"
        elif o_ok and not d_up:
            gc2 = "SLOW = CUMULATIVE STOCK G0 (O > 0; lead D not above 0)"
        else:
            gc2 = "SLOW NOT SEPARATED"
        for k in ("D", "O"):
            if bt[k]["hi"] < 0:
                clauses.append(f"{k} REVERSED")
        gc2 = " ".join([gc2] + clauses) + f" [D {iv('D')}, O {iv('O')}, L {iv('L')}]"
    line = f"GUESS CARRY (assist17): {gc1}; {gc2}"
    if shifted:
        line += f" (K1/K2 null shifted: {', '.join(shifted)})"
    return {"line": line, "GC1": gc1, "GC2": gc2, "null_shifted": shifted}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["positivity", "floor", "real", "bootstrap", "controls", "reliability", "verdict",
                                           "exposure", "targets", "addendum"])
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    if a.stage == "verdict":
        res = stage_verdict()
    elif a.stage == "targets":
        res = stage_targets()
    elif a.stage == "exposure":
        res = stage_exposure(real_frame("nt10"))
    else:
        F = real_frame("nt10")
        if a.stage == "positivity":
            res = stage_positivity(F)
        elif a.stage == "floor":
            res = stage_floor(F)
        else:
            fl = json.loads((OUT / "floor.json").read_text())
            if not fl["criteria"]["FC1"] and not fl["criteria"]["FS1"]:
                raise SystemExit("floor FC1 and FS1 failed: every verdict UNCALIBRATED; real statistics not computed")
            res = {"real": stage_real, "bootstrap": stage_bootstrap, "controls": stage_controls,
                   "reliability": stage_reliability, "addendum": stage_addendum}[a.stage](F)
    res["seconds"] = round(time.time() - t0, 1)
    (OUT / f"{a.stage}.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: v for k, v in res.items() if k != "worlds"}, indent=1, default=float)[:3000])


if __name__ == "__main__":
    main()
