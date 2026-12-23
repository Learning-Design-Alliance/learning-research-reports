"""PRE-REGISTERED: how much of whether a learner answers correctly is exposure -- how much, how
recently, how spaced, and to what (the same item, the same skill, a related skill, anything else)?

variance.py (../variance-sources/) measured "practice so far" as a share of single-answer variance using
e2e.py's U (log1p prior successes and failures, all questions) and K (the same on the item's skills).
Those counts mix four kinds of exposure and ignore time. This study separates them, adds time since
exposure (forgetting) and spacing, and asks where repeated exposure to the same item sits. Written
2026-09-27. Before writing it the analyst read only structural counts of the logs, no outcome
statistic: the share of attempts that repeat an item (XES3G5M 3.3%, ASSISTments 4.7%), the size of
sibling groups in the XES3G5M route hierarchy, and how many skills share an ASSISTments problem set.

Reads, through shared.paths.data_path: XES_DIR/attempts.tsv (uid, question, expert KC ids joined by
"_", correct, start epoch ms), XES_DIR/cid2route.json, XES_DIR/XES3G5M/metadata/questions.json (item
format only); ASSIST_DIR/assist_rich.csv (ASSISTments 2012-13). Raw data stays outside the repo;
out/ holds aggregates only.

EXPOSURE LADDER. For each attempt i (learner u, item q, skill set S(q)) every earlier attempt j of
the same learner (time order, ties by file order) falls in exactly one rung, the first that applies:
  item     the same item (q_j = q);
  skill    another item sharing at least one skill (S(q_j) & S(q) non-empty);
  related  an item with a skill related to one of S(q), sharing none:
             XES3G5M: siblings, KCs under the same parent (route minus its last element) in the
             expert route hierarchy (cid2route.json);
             ASSISTments: skills that co-occur with it in >= 3 distinct problem sets (sequence_id;
             content structure, read without outcomes);
  other    anything else.
Skills are the corpus's own tags: XES3G5M's expert leaf KCs (the only tags with a hierarchy);
ASSISTments' skill_id. Per rung r:
  DOSAGE   log1p(prior successes at r), log1p(prior failures at r), seen_r (any prior at r);
  RECENCY  rec_r = log1p(minutes since the latest exposure at r), 0 when none (seen_r carries that);
  SPACING  log1p(distinct days with an exposure at the item or skill rung) -- one column.
Days are local calendar days (XES3G5M UTC+8 from epoch ms; ASSISTments as recorded).
Baseline features, e2e.py's: off = shrunk logit of the item's TRAIN success rate ((c + 5g)/(n + 5));
U = log1p(prior successes, failures) overall; K = mean over the item's skills of log1p(prior
successes, failures) on the skill (same-item attempts included, as in e2e.py).

SAMPLES AND SPLIT. TRAIN / TEST learners by e2e.py's hash (sha256(uid)[:8] % 5 == 0 is TEST).
KT and curve models: XES3G5M learners with sha256(uid)[:8] % 2 == 0 (memory; about 2.7M attempts);
ASSISTments all learners with a skill-tagged, 0/1-scored attempt. Variance models: variance.py's
samples exactly (XES3G5M % 4 == 0, ASSISTments % 6 == 0; the XES one is a subset of the KT sample).

POSITIVITY. A rung is ESTIMABLE if >= 1% of TRAIN attempts have seen_r = 1 and >= 500 TRAIN learners
have such an attempt. A verdict that needs a non-estimable rung is UNANSWERABLE.

MODELS AND VERDICTS (each run on both corpora; XES3G5M primary, ASSISTments replication; a verdict
REPLICATES if both corpora give the same verdict string)

(a) KNOWLEDGE TRACING, held out. Logistic regressions (IRLS; off enters as a feature, as in e2e.py),
    fitted on TRAIN attempts, scored on TEST attempts:
      B0 off | B1 off+U | B2 off+U+K (the baseline) | L1 B2+DOSAGE | L2 L1+RECENCY | L3 L2+SPACING
      | LX off+DOSAGE+RECENCY+SPACING (ladder alone).
    AUC on TEST; differences by paired learner bootstrap (B = 200, e2e.py's AUC). "X beats Y": the
    95% interval of AUC(X) - AUC(Y) has its lower bound above +0.001 (e2e.py's BEATS).
    V1 LADDER ADDS if L3 beats B2, else LADDER ADDS NOTHING; its size is SMALL (< 0.005), MODERATE
       (0.005-0.02) or LARGE (>= 0.02) by the point difference.
    V2 RECENCY ADDS if L2 beats L1, else RECENCY ADDS NOTHING. SPACING PREDICTS if L3 beats L2,
       else SPACING ADDS NOTHING (predictive only; V4 is the spacing test).

    D (per-exposure dosage model, TRAIN, item offset fixed at coefficient 1, sandwich errors
    clustered by learner): off + U + for r in {item, skill, related}: log1p(prior attempts at r),
    seen_r, rec_r + seen_other, rec_other + SPACING. U counts every exposure, so beta_r is the value of
    one exposure at rung r over an unrelated one, per log unit of attempts: at equal counts n, one
    more exposure moves the logit by beta_r / (1 + n), so comparing beta_r compares rungs per
    exposure. Reported: beta_r for each rung, and the first-exposure contrast item vs skill
    (seen + log 2 * beta + rec at one day).
    V3 SAME-ITEM > SAME-SKILL if the 95% interval of beta_item - beta_skill is above +0.05; SAME-SKILL
       > SAME-ITEM if below -0.05; NO DIFFERENCE DETECTED otherwise (margin: CHANGE 1).
    V4 SPACING. D refitted on DELAYED attempts: >= 2 prior attempts at the item or skill rung and the
       latest of them >= 24 h before. SPACING HELPS if the 95% interval of the SPACING coefficient is
       above 0 (net of dosage and recency); SPACING HURTS if below; SPACING NOT DETECTED otherwise
       (Cepeda et al. 2006). Reported: the same on all attempts with >= 2 such priors, and with log1p
       minutes since the first item-or-skill exposure added (span control).

(b) VARIANCE DECOMPOSITION. variance.py's Model (random-effects logistic, Laplace EB, latent-scale
    shares, residual pi^2/3, 80% of rows fitted by row hash, the rest held out), its facets and
    conditions for that corpus, with practice (U, K) replaced by the outcome-free ladder (per rung
    log1p(prior attempts), seen_r, rec_r; plus SPACING: 13 columns; CHANGE 3) as one fixed group whose
    source is EXPOSURE. Secondary, reported: the PFA ladder (DOSAGE split by success and failure +
    RECENCY + SPACING, 17 columns), which also carries how the learner did, so part of it is ability:
      XES3G5M     LEARNER learner, learner x skill | CONTENT item, skill | CONDITIONS hour, weekday,
                  session position and gap (fixed), format (fixed) | EXPOSURE the ladder
      ASSISTments the same, plus tutor mode (CONDITIONS) and class assignment (ENVIRONMENT); no format
    Share of a source = its variance / (sum of facet variances + sum of fixed-group variances +
    pi^2/3). Reported: every source's share, EXPOSURE's share of the explainable part (1 - residual),
    and the sub-shares of dosage, RECENCY and SPACING (variance of each one's part of the exposure
    predictor; they need not sum to the total because they covary); held-out AUC of the full model
    and without EXPOSURE; the fit repeated on the two learner halves (variance.py's hash parity).
    V5 EXPOSURE share LARGE (>= 8% of single-answer variance), MODERATE (2-8%) or SMALL (< 2%);
       its rank among the recorded sources. STABLE if both halves give the same category and rank.

(c) LEARNING AND FORGETTING CURVES (TRAIN attempts).
    Learning: logistic with item offset, intercept and dummies for the number of prior attempts at
    the item or skill rung (1..19, 20+; 0 the reference): G(n), the item-adjusted logit gain after n
    exposures. Fitted by weighted least squares (weights 1/SE^2, sandwich SEs clustered by learner)
    to power G = A (1 - (n + 1)^-c) and exponential G = A (1 - exp(-c n)) (Heathcote et al. 2000;
    Newell & Rosenbloom 1981). Reported: both fits, weighted SSE, and n_half, exposures to half the
    asymptote. Also on single-skill attempts of learner-skill sequences reaching >= 10 attempts,
    n = 1..9 (fixed composition; Murray et al. 2013).
    Forgetting (skill): logistic with item offset, intercept, U, log1p(successes, failures) at the
    item and at the skill rung, SPACING, and dummies for the time since the latest item-or-skill
    exposure in bins with edges 1, 3, 10, 30 min, 2, 8, 24 h, 3, 7, 30 days (reference: never
    exposed). G(t), the gain over never exposed at lag t and equal dosage. Bins with < 200 TRAIN
    attempts are dropped. Fitted (weights 1/SE^2) to exponential with floor G = g + a exp(-t/tau)
    and power G = a (1 + t/h)^-d (Wixted & Ebbesen 1991; Pavlik & Anderson 2005's power decay).
    HALF-LIFE: the lag at which the fitted gain falls to half its value at the first bin's centre;
    "> 180 days" if it does not within 180 days; "no gain" if the first-bin gain is <= 0. Interval: 200
    parametric draws of G from its sandwich covariance, refitted. The better family has the lower
    weighted SSE.
    Forgetting (item): the same for time since the latest SAME-ITEM exposure among attempts with an
    item-rung prior (reference: no item-rung prior), controls as above plus seen_skill, rec_skill.
    V6 FORGETTING DETECTED if the 95% interval of G(first bin) - G(last kept bin) is above 0 (skill
       curve); FORGETTING NOT DETECTED otherwise. Half-lives are reported for both curves and families.

SYNTHETIC FLOOR (before any real statistic; `synthetic`). Learners (ability ~ N(0,1); abler learners
practise more sessions), 120 skills in 40 sibling triples, 8 items per skill, sessions 1 h to 10
days apart (log-uniform), each focused on a new or revisited skill with siblings and random skills
mixed in, items drawn with replacement (so items repeat); 16,000 learners per world, about 2.7M
attempts, the size of each corpus's KT sample (CHANGE 2); 2,000 for F5.
Planted logit = ability - item + b_item log1p(n_item) + b_skill log1p(n_skill) + b_rel
log1p(n_related) + b_gen log1p(n_all) + A seen F(lag since the last item-or-skill exposure) + b_sp
log1p(days). Worlds:
  W1 planted  b_item .5, b_skill .25, b_rel .1, b_gen .1, A .8, F = exp(-t / 24 h) (half-life
              16.6 h), b_sp .3; 5 seeds.
  W0 null     b_item = b_skill = .25, b_rel 0, b_gen .1, A .8, F = (1 + t / 1 h)^-.5 (half-life
              3 h), b_sp 0; 5 seeds.
  W00 empty   no exposure effect at all; 3 seeds.
The floor PASSES if all of:
  F1 V3 says SAME-ITEM > SAME-SKILL in >= 4/5 W1 seeds, and says either direction in <= 1/5 W0 seeds;
  F2 V4 says SPACING HELPS in >= 4/5 W1 seeds, and HELPS or HURTS in <= 1/5 W0 and <= 1/3 W00 seeds;
  F3 the planted half-life is recovered within a factor 1.5 by the planted family (exponential in
     W1, power in W0) in >= 4/5 seeds of each; V6 detects forgetting in every W1 and W0 seed and in
     <= 1/3 W00 seeds;
  F4 V1 LADDER ADDS in every W1 seed and in <= 1/3 W00 seeds;
  F5 the variance model's EXPOSURE share is within 25% (or 0.01) of the planted share (the variance
     of the planted exposure terms over the same denominator) in 2/2 W1 seeds, and below 0.005 in 2/2
     W00 seeds (2,000 learners each).
Reported, not pass-bearing: D's beta_item, beta_skill, beta_rel against the planted values; which
family fits better. If the floor fails, every real verdict carries "(UNCALIBRATED)". The ladder
builder is checked against a brute-force loop on 40 simulated learners (assertion).

LIMITS stated in advance. Observational logs: the platform chooses what to serve and when (XES3G5M
re-serves items; ASSISTments skill builders run until mastery), so exposure is not assigned at
random and dosage is partly a symptom of struggle; PFA-style success/failure counts absorb some of
that, not all. Learners choose when to come back, so spacing and lag are self-selected (a learner
who returns often may be more motivated); prior accuracy is the only ability control in (a) and (c),
and it is post-treatment. Lags under 30 minutes are within a sitting and carry warm-up and fatigue.
The related rung depends on the hierarchy or co-occurrence rule chosen. The log1p forms are a
convenience, not a theory; per-exposure comparisons hold at equal counts. The variance shares ignore
covariances between facets and the fixed part (as in variance.py).

DIRECTION: symmetric -- no edge enters; rungs are defined by shared tags and siblings, never by order.

CHANGES (after the first synthetic floor, before any real statistic; floor 1 FAILED F1, F2, F5 and
passed F3, F4)
  1. V3 margin. In the null world W0 (b_item = b_skill) the contrast came out +0.017 to +0.044 in all
     five seeds, and 2/5 declared SAME-ITEM > SAME-SKILL. The prior-accuracy content of U is
     post-treatment and attenuates the skill rung (0.15-0.17 for a planted 0.25) more than the item
     rung (0.19-0.21); replacing U by log1p(all attempts) plus prior-accuracy logit, or adding a
     quadratic in item-or-skill recency, left the bias unchanged. V3 now needs the interval beyond
     +-0.05. Rung magnitudes from D are attenuated and are read as lower bounds.
  2. Floor size. Spacing was found in 3/5 W1 seeds at 4,000 learners (estimates +0.14 to +0.28 for a
     planted +0.30; intervals about +-0.16). The real samples are about four times larger, so the KT,
     D, spacing and curve floor now runs at 16,000 learners (about 2.7M attempts), the size of each
     corpus's KT sample.
  3. Outcome-free EXPOSURE in the variance model. In W00 (no exposure effect) the PFA ladder took
     0.7% of variance in both seeds (threshold 0.5%): success and failure counts carry ability, which
     the shrunk learner effect leaves to them. EXPOSURE is now what the learner met, how much and
     when, not how they did (13 columns); the PFA version is reported beside it as secondary.
  Floor 2 (with 1-3) PASSES, all of F1-F5 (out/synthetic.json). W1: SAME-ITEM > SAME-SKILL 5/5
  (contrast +0.25 to +0.28 for a planted +0.25); SPACING HELPS 5/5 (+0.19 to +0.35 for +0.30);
  exponential half-life 20.0-24.2 h for a planted 16.6 h (biased up about 25%); LADDER ADDS 5/5;
  EXPOSURE share 0.180-0.181 for a planted 0.186-0.188. W0: no V3 or V4 call in 5/5; power
  half-life 3.4-4.1 h for 3 h. W00: nothing detected except SPACING HELPS in 1/3 (+0.066); EXPOSURE
  share 0.0000-0.0001. D's rung slopes are attenuated (item 0.41-0.44 for 0.5, skill 0.15-0.16 for
  0.25, related 0.04-0.05 for 0.1; related -0.03 for a planted 0 in W0).
  4. Memory only, no change to any model or verdict (after the first real XES3G5M run had printed
     its KT, D, spacing and curve results and was stopped at the variance stage, at 2.9 GB against a
     3 GB budget): the variance models now run in their own process on the variance sample alone
     (a learner subset, so its ladder rows are unchanged), and the main fit is freed before the
     half-sample refits. The rerun reproduces the stopped run's printed numbers exactly (seeded).

    python3 exposure.py synthetic | xes [kt | variance] | assist [kt | variance]
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")      # multithreaded BLAS on small per-learner matrices thrashes a shared machine
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.optimize import curve_fit  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "studies/measurement/variance-sources"))
sys.path.insert(0, str(ROOT / "studies/measurement/difficulty-sources"))
import variance as vs  # noqa: E402
import xes_sources as xs  # noqa: E402
from shared.paths import data_path  # noqa: E402

e2e = xs.e2e
OUT = HERE / "out"
SEED = 20260927 + 53
RUNGS = ["item", "skill", "related", "other"]
LAG_EDGES = [1, 3, 10, 30, 120, 480, 1440, 4320, 10080, 43200]      # minutes
MIN_BIN = 200
CAP_H = 180 * 24.0
CHUNK = 400_000


def hsh(u, mod: int) -> int:
    return int(hashlib.sha256(str(u).encode()).hexdigest()[:8], 16) % mod


# ---------------------------------------------------------------- the ladder

def ladder(lid, item, sk_ptr, sk_idx, rel_ptr, rel_idx, y, tmin, day):
    """Rows sorted by learner then time. Skills of row i: sk_idx[sk_ptr[i]:sk_ptr[i+1]]; related
    skills of skill k: rel_idx[rel_ptr[k]:rel_ptr[k+1]]. Returns float32/float64 arrays per row."""
    n = len(y)
    s = np.zeros((n, 4), np.float32)
    c = np.zeros((n, 4), np.float32)
    lag = np.full((n, 4), np.nan)
    days = np.zeros(n, np.float32)
    span = np.full(n, np.nan)
    K = np.zeros((n, 2), np.float32)
    starts = np.flatnonzero(np.r_[True, lid[1:] != lid[:-1]])
    ends = np.r_[starts[1:], n]
    for a, b in zip(starts, ends):
        m = b - a
        own = [sk_idx[sk_ptr[i]:sk_ptr[i + 1]] for i in range(a, b)]
        rel = [np.unique(np.concatenate([rel_idx[rel_ptr[k]:rel_ptr[k + 1]] for k in o])) if len(o) else np.zeros(0, int)
               for o in own]
        uni = np.unique(np.concatenate(own + rel))
        pos = {k: j for j, k in enumerate(uni)}
        A = np.zeros((m, len(uni)), np.float32)
        R = np.zeros((m, len(uni)), np.float32)
        for i in range(m):
            A[i, [pos[k] for k in own[i]]] = 1
            if len(rel[i]):
                R[i, [pos[k] for k in rel[i]]] = 1
        yy = y[a:b].astype(np.float32)
        t = tmin[a:b]
        low = np.tri(m, k=-1, dtype=bool)
        it = item[a:b]
        m_item = (it[:, None] == it[None, :]) & low
        m_skill = ((A @ A.T) > 0) & low & ~m_item
        m_rel = ((R @ A.T) > 0) & low & ~m_item & ~m_skill
        m_other = low & ~(m_item | m_skill | m_rel)
        for r, M in enumerate((m_item, m_skill, m_rel, m_other)):
            cnt = M.sum(1)
            c[a:b, r] = cnt
            s[a:b, r] = M.astype(np.float32) @ yy
            any_ = cnt > 0
            last = m - 1 - np.argmax(M[:, ::-1], axis=1)
            lag[a:b, r] = np.where(any_, t - t[last], np.nan)
        msk = m_item | m_skill
        d = day[a:b]
        du, dinv = np.unique(d, return_inverse=True)
        D = np.zeros((m, len(du)), np.float32)
        D[np.arange(m), dinv] = 1
        days[a:b] = ((msk.astype(np.float32) @ D) > 0).sum(1)
        first = np.argmax(msk, axis=1)
        span[a:b] = np.where(msk.any(1), t - t[first], np.nan)
        Ay = A * yy[:, None]
        Cs = np.cumsum(Ay, 0) - Ay
        Cf = np.cumsum(A - Ay, 0) - (A - Ay)
        k = np.maximum(A.sum(1), 1)
        K[a:b, 0] = (A * np.log1p(Cs)).sum(1) / k
        K[a:b, 1] = (A * np.log1p(Cf)).sum(1) / k
    return {"s": s, "n": c, "lag": np.maximum(lag, 0), "days": days, "span": np.maximum(span, 0), "K": K}


def ladder_brute(lid, item, skills, related, y, tmin, day, rows):
    """Loop version for the assertion. skills: list of sets per row; related: skill -> set."""
    out = []
    for i in rows:
        own = skills[i]
        relset = set().union(*(related.get(k, set()) for k in own)) - own if own else set()
        s, c, last = [0] * 4, [0] * 4, [None] * 4
        dset = set()
        j = i - 1
        while j >= 0 and lid[j] == lid[i]:
            if item[j] == item[i]:
                r = 0
            elif skills[j] & own:
                r = 1
            elif skills[j] & relset:
                r = 2
            else:
                r = 3
            c[r] += 1
            s[r] += y[j]
            if last[r] is None:
                last[r] = tmin[i] - tmin[j]
            if r <= 1:
                dset.add(day[j])
            j -= 1
        out.append((s, c, last, len(dset)))
    return out


def to_csr(lists):
    ptr = np.r_[0, np.cumsum([len(x) for x in lists])]
    idx = np.concatenate([np.asarray(sorted(x), int) for x in lists]) if len(lists) else np.zeros(0, int)
    return ptr, idx


def blocks(L):
    """Feature blocks from ladder output."""
    s, n = L["s"], L["n"]
    f = n - s
    seen = (n > 0).astype(np.float32)
    rec = np.where(n > 0, np.log1p(np.nan_to_num(L["lag"])), 0).astype(np.float32)
    dos = np.column_stack([np.column_stack([np.log1p(s[:, r]), np.log1p(f[:, r]), seen[:, r]]) for r in range(4)])
    U = np.column_stack([np.log1p(s.sum(1)), np.log1p(f.sum(1))]).astype(np.float32)
    spc = np.log1p(L["days"])[:, None].astype(np.float32)
    D = np.column_stack([U] + [np.column_stack([np.log1p(n[:, r]), seen[:, r], rec[:, r]]) for r in range(3)]
                        + [seen[:, 3:4], rec[:, 3:4], spc]).astype(np.float32)
    nsk = n[:, 0] + n[:, 1]
    lag_sk = np.fmin(L["lag"][:, 0], L["lag"][:, 1])
    return {"U": U, "K": L["K"], "DOS": dos.astype(np.float32), "REC": rec, "SPC": spc, "D": D, "nsk": nsk,
            "lag_sk": lag_sk, "lag_item": L["lag"][:, 0], "seen": seen, "rec": rec, "s": s, "f": f, "n": n,
            "span": L["span"]}


D_NAMES = ["Us", "Uf"] + [f"{k}_{r}" for r in RUNGS[:3] for k in ("dose", "seen", "rec")] + ["seen_other", "rec_other", "spacing"]


# ---------------------------------------------------------------- estimators

def logit_fit(X, y, off=None, grp=None, iters=30):
    """IRLS with an intercept, chunked over rows of a float32 X. off: fixed offset (coefficient 1).
    grp: learner codes for a sandwich covariance clustered by learner. Returns (beta, V or None)."""
    n, p = X.shape
    beta = np.zeros(p + 1)

    def chunks():
        for a in range(0, n, CHUNK):
            b = min(n, a + CHUNK)
            Xc = np.column_stack([np.ones(b - a), X[a:b].astype(np.float64)])
            e = Xc @ beta + (off[a:b] if off is not None else 0)
            yield a, b, Xc, 1 / (1 + np.exp(-np.clip(e, -30, 30)))

    for _ in range(iters):
        H = np.zeros((p + 1, p + 1))
        g = np.zeros(p + 1)
        for a, b, Xc, pr in chunks():
            H += (Xc * (pr * (1 - pr))[:, None]).T @ Xc
            g += Xc.T @ (y[a:b] - pr)
        step = np.linalg.solve(H + 1e-6 * np.eye(p + 1), g)
        beta += step
        if np.max(np.abs(step)) < 1e-7:
            break
    if grp is None:
        return beta, None
    H = np.zeros((p + 1, p + 1))
    S = np.zeros((int(grp.max()) + 1, p + 1))
    for a, b, Xc, pr in chunks():
        H += (Xc * (pr * (1 - pr))[:, None]).T @ Xc
        np.add.at(S, grp[a:b], Xc * (y[a:b] - pr)[:, None])
    Hi = np.linalg.inv(H + 1e-9 * np.eye(p + 1))
    return beta, Hi @ S.T @ S @ Hi


def lin(beta, X, off=None):
    out = np.empty(len(X))
    for a in range(0, len(X), CHUNK):
        b = min(len(X), a + CHUNK)
        out[a:b] = beta[0] + X[a:b].astype(np.float64) @ beta[1:] + (off[a:b] if off is not None else 0)
    return out


def coef(b, V, j):
    return xs.ci(b, V, j)


def contrast(b, V, i, j):
    d = b[i] - b[j]
    se = math.sqrt(max(V[i, i] + V[j, j] - 2 * V[i, j], 0))
    return {"coef": float(d), "lo": float(d - 1.96 * se), "hi": float(d + 1.96 * se)}


def lin_contrast(b, V, w):
    w = np.asarray(w, float)
    d = float(w @ b)
    se = math.sqrt(max(float(w @ V @ w), 0))
    return {"coef": d, "lo": d - 1.96 * se, "hi": d + 1.96 * se}


# ---------------------------------------------------------------- (a) knowledge tracing

SPECS = {"B0": ["off"], "B1": ["off", "U"], "B2": ["off", "U", "K"], "L1": ["off", "U", "K", "DOS"],
         "L2": ["off", "U", "K", "DOS", "REC"], "L3": ["off", "U", "K", "DOS", "REC", "SPC"],
         "LX": ["off", "DOS", "REC", "SPC"]}


def kt(F, y, off, learner, train):
    test = ~train
    lw_idx = np.unique(learner[test], return_inverse=True)[1]
    nl = int(lw_idx.max()) + 1
    Fb = dict(F, off=off[:, None].astype(np.float32))
    scores, betas = {}, {}
    for m, bl in SPECS.items():
        X = np.column_stack([Fb[k] for k in bl]).astype(np.float32)
        beta, _ = logit_fit(X[train], y[train])
        betas[m] = beta.tolist()
        scores[m] = e2e.AUC(lin(beta, X[test]), y[test], lw_idx)
        del X
    rng = np.random.default_rng(SEED)
    point = {m: a(np.ones(nl)) for m, a in scores.items()}
    draws = {m: [] for m in scores}
    for _ in range(e2e.BOOT):
        lw = np.bincount(rng.integers(0, nl, nl), minlength=nl).astype(float)
        for m, a in scores.items():
            draws[m].append(a(lw))
    draws = {m: np.array(v) for m, v in draws.items()}
    diffs = {f"{a}-{b}": e2e.diff(point, draws, a, b) for a, b in
             (("L3", "B2"), ("L1", "B2"), ("L2", "L1"), ("L3", "L2"), ("B2", "B1"), ("B1", "B0"), ("LX", "B2"))}
    g = diffs["L3-B2"]
    size = "SMALL" if g["diff"] < 0.005 else ("MODERATE" if g["diff"] < 0.02 else "LARGE")
    v1 = f"LADDER ADDS ({size})" if g["lo"] > e2e.BEATS else "LADDER ADDS NOTHING"
    v2 = "RECENCY ADDS" if diffs["L2-L1"]["lo"] > e2e.BEATS else "RECENCY ADDS NOTHING"
    v2s = "SPACING PREDICTS" if diffs["L3-L2"]["lo"] > e2e.BEATS else "SPACING ADDS NOTHING"
    return {"auc": point, "diffs": diffs, "V1": v1, "V2": v2, "V2_spacing": v2s, "betas": betas}


def dosage_model(F, y, off, grp, rows):
    X = F["D"][rows]
    b, V = logit_fit(X, y[rows], off[rows], grp[rows])
    b, V = b[1:], V[1:, 1:]
    J = {k: i for i, k in enumerate(D_NAMES)}
    out = {"attempts": int(rows.sum()), "coefficients": {k: coef(b, V, J[k]) for k in D_NAMES}}
    out["item_minus_skill"] = contrast(b, V, J["dose_item"], J["dose_skill"])
    w = np.zeros(len(b))
    for r, sgn in (("item", 1), ("skill", -1)):
        w[J[f"seen_{r}"]] += sgn
        w[J[f"dose_{r}"]] += sgn * math.log(2)
        w[J[f"rec_{r}"]] += sgn * math.log1p(1440)
    out["first_exposure_item_minus_skill_1day"] = lin_contrast(b, V, w)
    return out, b, V, J


V3_MARGIN = 0.05       # CHANGE 1: the first floor's null world showed a +0.017 to +0.044 bias


def verdict_v3(c):
    if c["lo"] > V3_MARGIN:
        return "SAME-ITEM > SAME-SKILL"
    return "SAME-SKILL > SAME-ITEM" if c["hi"] < -V3_MARGIN else "NO DIFFERENCE DETECTED"


def verdict_v4(c):
    return "SPACING HELPS" if c["lo"] > 0 else ("SPACING HURTS" if c["hi"] < 0 else "SPACING NOT DETECTED")


def spacing(F, y, off, grp, train):
    delayed = train & (F["nsk"] >= 2) & (np.nan_to_num(F["lag_sk"], nan=0) >= 1440)
    out, b, V, J = dosage_model(F, y, off, grp, delayed)
    res = {"delayed": {"attempts": out["attempts"], "spacing": out["coefficients"]["spacing"]}}
    res["V4"] = verdict_v4(res["delayed"]["spacing"])
    two = train & (F["nsk"] >= 2)
    o2, *_ = dosage_model(F, y, off, grp, two)
    res["all_two_prior"] = {"attempts": o2["attempts"], "spacing": o2["coefficients"]["spacing"]}
    Fs = dict(F, D=np.column_stack([F["D"], np.log1p(np.nan_to_num(F["span"]))]).astype(np.float32))
    names = D_NAMES + ["span"]
    X = Fs["D"][delayed]
    bb, VV = logit_fit(X, y[delayed], off[delayed], grp[delayed])
    res["delayed_span_control"] = {"spacing": coef(bb[1:], VV[1:, 1:], names.index("spacing")),
                                   "span": coef(bb[1:], VV[1:, 1:], names.index("span"))}
    return res


# ---------------------------------------------------------------- (c) curves

def binned(y, off, controls, codes, nb, grp):
    """Logit with offset, intercept, controls and dummies for codes 1..nb-1 (code 0 the reference;
    code -1 dropped). Returns coefficient vector and covariance of the dummies."""
    keep = codes >= 0
    D = np.zeros((keep.sum(), nb - 1), np.float32)
    cc = codes[keep]
    D[cc > 0, cc[cc > 0] - 1] = 1
    X = np.column_stack([controls[keep], D]).astype(np.float32) if controls is not None else D
    b, V = logit_fit(X, y[keep], off[keep], grp[keep])
    k = X.shape[1] - (nb - 1) + 1
    return b[k:], V[k:, k:], np.bincount(cc, minlength=nb)


def pow_learn(n, A, c):
    return A * (1 - (n + 1.0) ** (-c))


def exp_learn(n, A, c):
    return A * (1 - np.exp(-c * n))


def learning_curve(F, y, off, grp, train, single=None, total=None):
    nsk = F["nsk"].astype(int)
    if single is None:
        codes = np.where(train, np.minimum(nsk, 20), -1)
        nb = 21
    else:
        codes = np.where(train & single & (total >= 10) & (nsk <= 9), nsk, -1)
        nb = 10
    G, V, cnt = binned(y, off, None, codes, nb, grp)
    n = np.arange(1, nb, dtype=float)
    se = np.sqrt(np.diag(V))
    out = {"n": n.tolist(), "gain": G.tolist(), "se": se.tolist(), "attempts": cnt.tolist()}
    for name, fn, half in (("power", pow_learn, lambda p: 2 ** (1 / p[1]) - 1), ("exponential", exp_learn, lambda p: math.log(2) / p[1])):
        try:
            p, _ = curve_fit(fn, n, G, p0=[max(G.max(), 0.1), 0.5], sigma=se, bounds=([-10, 1e-4], [10, 20]), maxfev=20000)
            out[name] = {"A": float(p[0]), "c": float(p[1]), "wsse": float((((G - fn(n, *p)) / se) ** 2).sum()),
                         "n_half": float(half(p))}
        except (RuntimeError, ValueError) as e:
            out[name] = {"error": str(e)}
    ok = [k for k in ("power", "exponential") if "wsse" in out[k]]
    out["better"] = min(ok, key=lambda k: out[k]["wsse"]) if ok else None
    return out


def exp_f(t, g, a, lt):
    return g + a * np.exp(-t / np.exp(lt))


def pow_f(t, a, lh, d):
    return a * (1 + t / np.exp(lh)) ** (-d)


def half_life(fam, p, t0):
    if fam == "exponential":
        g, a, lt = p
        G0 = exp_f(t0, *p)
        if G0 <= 0:
            return "no gain"
        x = (G0 / 2 - g) / a if a != 0 else -1
        if not (0 < x < 1):
            return math.inf
        t = -math.exp(lt) * math.log(x)
    else:
        a, lh, d = p
        if pow_f(t0, *p) <= 0:
            return "no gain"
        if d <= 0:
            return math.inf
        h = math.exp(lh)
        t = h * ((1 + t0 / h) * 2 ** (1 / d) - 1)
    return t if t <= CAP_H else math.inf


def fit_decay(t, G, se):
    out = {}
    for fam, fn, p0, bnd in (("exponential", exp_f, [G[-1], G[0] - G[-1], math.log(24)], ([-10, -10, math.log(1e-3)], [10, 10, math.log(1e5)])),
                             ("power", pow_f, [max(G[0], 0.05), 0.0, 0.3], ([-10, math.log(1e-3), -2], [10, math.log(1e5), 5]))):
        try:
            p, _ = curve_fit(fn, t, G, p0=p0, sigma=se, bounds=bnd, maxfev=20000)
            out[fam] = {"params": [float(x) for x in p], "wsse": float((((G - fn(t, *p)) / se) ** 2).sum())}
        except (RuntimeError, ValueError) as e:
            out[fam] = {"error": str(e)}
    return out


def hl_str(v):
    if isinstance(v, str):
        return v
    return "> 180 days" if math.isinf(v) else round(float(v), 3)


def forgetting(F, y, off, grp, train, which="skill", draws=200):
    if which == "skill":
        lagv = F["lag_sk"]
        ctl = np.column_stack([F["U"], np.log1p(F["s"][:, :2]), np.log1p(F["f"][:, :2]), F["SPC"]])
    else:
        lagv = F["lag_item"]
        ctl = np.column_stack([F["U"], np.log1p(F["s"][:, :2]), np.log1p(F["f"][:, :2]), F["SPC"],
                               F["seen"][:, 1:2], F["rec"][:, 1:2]])
    seen = ~np.isnan(lagv)
    b = np.searchsorted(LAG_EDGES, np.nan_to_num(lagv), side="right") + 1       # 1..11
    codes = np.where(train, np.where(seen, b, 0), -1)
    nb = len(LAG_EDGES) + 2
    G, V, cnt = binned(y, off, ctl, codes, nb, grp)
    lagc = np.array([np.exp(np.mean(np.log(np.maximum(lagv[codes == k], 0.05)))) if cnt[k] else np.nan for k in range(1, nb)])
    keep = cnt[1:] >= MIN_BIN
    t = lagc[keep] / 60
    Gk, Vk = G[keep], V[np.ix_(keep, keep)]
    se = np.sqrt(np.diag(Vk))
    out = {"lag_hours": t.tolist(), "gain": Gk.tolist(), "se": se.tolist(), "attempts": cnt[1:][keep].tolist(),
           "dropped_bins": int((~keep).sum())}
    ki = np.flatnonzero(keep)
    w = np.zeros(len(G))
    w[ki[0]], w[ki[-1]] = 1, -1
    out["first_minus_last"] = lin_contrast(G, V, w)
    out["V6"] = "FORGETTING DETECTED" if out["first_minus_last"]["lo"] > 0 else "FORGETTING NOT DETECTED"
    fits = fit_decay(t, Gk, se)
    t0 = float(t[0])
    rng = np.random.default_rng(SEED + (0 if which == "skill" else 1))
    Ld = np.linalg.cholesky(Vk + 1e-12 * np.eye(len(Gk)))
    sims = [Gk + Ld @ rng.standard_normal(len(Gk)) for _ in range(draws)]
    for fam, fn in (("exponential", exp_f), ("power", pow_f)):
        if "params" not in fits[fam]:
            continue
        hl = half_life(fam, fits[fam]["params"], t0)
        fits[fam]["half_life_hours"] = hl_str(hl)
        vals = []
        for gs in sims:
            f = fit_decay(t, gs, se)[fam]
            if "params" in f:
                v = half_life(fam, f["params"], t0)
                vals.append(-math.inf if isinstance(v, str) else v)
        if vals:
            lo, hi = np.percentile(vals, [2.5, 97.5], method="nearest")
            fits[fam]["half_life_interval_hours"] = [hl_str(x) if not (isinstance(x, float) and x == -math.inf) else "no gain" for x in (lo, hi)]
    out["fits"] = fits
    ok = [k for k in fits if "wsse" in fits[k]]
    out["better"] = min(ok, key=lambda k: fits[k]["wsse"]) if ok else None
    return out


# ---------------------------------------------------------------- (b) variance decomposition

def variance_model(name, y, facets, fixed, learner_ids, recorded, rounds=vs.EB_ROUNDS, halves=True, verbose=True, subs=None):
    subs = subs or SUB_FREE
    n = len(y)
    mask = np.array([vs.h(i, 5, "row") != 0 for i in range(n)])
    m = vs.Model(n, facets, fixed)
    m.eb(y, mask, rounds=rounds, verbose=verbose)

    def shares(mod, mk):
        comp, _, resid = mod.shares(mod.w, mk)
        by = {s: sum(c["share"] for c in comp.values() if c["source"] == s) for s in recorded}
        tot = sum(mod.sig.values()) + sum(mod.fixed_var(mod.w, mk).values()) + vs.RESID
        s = mod.fcols["exposure"]
        Fm = mod.F[mk][:, s]
        be = mod.w[s]
        sub = {}
        for lab, cols in subs.items():
            cols = list(cols)
            sub[lab] = float(np.var(Fm[:, cols] @ be[cols]) / tot)
        return comp, by, resid, sub

    comp, by, resid, sub = shares(m, mask)
    ho = ~mask
    yh = y[ho]
    held = {"full": vs.auc(m.predict(m.w, ho), yh), "without EXPOSURE": vs.auc(m.predict(m.w, ho, drop={"EXPOSURE"}), yh),
            "only EXPOSURE": vs.auc(m.predict(m.w, ho, keep={"EXPOSURE"}), yh)}
    rank = lambda d: sorted(recorded, key=lambda s: -d[s])
    cat = lambda v: "LARGE" if v >= 0.08 else ("MODERATE" if v >= 0.02 else "SMALL")
    res = {"answers": int(n), "facets": comp, "by_source": by, "residual_share": resid,
           "exposure_share_of_explainable": by["EXPOSURE"] / (1 - resid), "exposure_subshares": sub,
           "ranking": rank(by), "held_out_auc": held, "V5": cat(by["EXPOSURE"]),
           "exposure_rank": rank(by).index("EXPOSURE") + 1, "sigma": dict(m.sig),
           "denominator": sum(m.sig.values()) + sum(m.fixed_var(m.w, mask).values()) + vs.RESID}
    init = dict(m.sig)
    del m
    if halves:
        par = np.array([vs.h(u, 2, "half") for u in learner_ids])
        hv = {}
        for p in (0, 1):
            mk = mask & (par == p)
            mh = vs.Model(n, facets, fixed)
            mh.eb(y, mk, rounds=3, verbose=False, init=init)
            _, b2, r2, s2 = shares(mh, mk)
            del mh
            hv[str(p)] = {"by_source": b2, "residual_share": r2, "exposure_subshares": s2,
                          "category": cat(b2["EXPOSURE"]), "exposure_rank": rank(b2).index("EXPOSURE") + 1}
        res["halves"] = hv
        res["V5_stability"] = "STABLE" if len({(v["category"], v["exposure_rank"]) for v in hv.values()} | {(res["V5"], res["exposure_rank"])}) == 1 else "UNSTABLE"
    return res


SUB_FREE = {"dosage": range(0, 8), "recency": range(8, 12), "spacing": range(12, 13)}
SUB_PFA = {"dosage": range(0, 12), "recency": range(12, 16), "spacing": range(16, 17)}


def exposure_matrix(F, pfa=False):
    """Outcome-free by default (CHANGE 3): per rung log1p(attempts), seen; recency; spacing."""
    if pfa:
        return np.column_stack([F["DOS"], F["REC"], F["SPC"]]).astype(np.float64)
    n = F["n"]
    dos = np.column_stack([np.column_stack([np.log1p(n[:, r]), n[:, r] > 0]) for r in range(4)])
    return np.column_stack([dos, F["REC"], F["SPC"]]).astype(np.float64)


# ---------------------------------------------------------------- positivity

def positivity(F, learner, train):
    out = {}
    for r, k in enumerate(RUNGS):
        sr = F["seen"][:, r] > 0
        frac = float(sr[train].mean())
        nl = int(len(np.unique(learner[train & sr])))
        out[k] = {"share_seen": frac, "learners": nl, "estimable": frac >= 0.01 and nl >= 500}
    return out


# ---------------------------------------------------------------- synthetic floor

W = {"W1": dict(bi=.5, bs=.25, br=.1, bg=.1, A=.8, fam="exponential", tau=24.0, bsp=.3, true_hl=24 * math.log(2)),
     "W0": dict(bi=.25, bs=.25, br=0., bg=.1, A=.8, fam="power", h=1.0, d=.5, bsp=0., true_hl=3.0),
     "W00": dict(bi=0., bs=0., br=0., bg=0., A=0., fam="exponential", tau=24.0, bsp=0., true_hl=None)}


def sim(world: str, seed: int, L=16000):
    cfg = W[world]
    rng = np.random.default_rng(seed)
    P, C, I = 40, 3, 8
    Ks = P * C
    b_item = rng.normal(0, 0.8, Ks * I)
    related = {k: {(k // C) * C + j for j in range(C)} - {k} for k in range(Ks)}
    theta = rng.normal(0, 1, L)
    lid, item, skill, tm, dy = [], [], [], [], []
    for u in range(L):
        n_sess = 6 + rng.poisson(6 * math.exp(0.3 * theta[u]))
        t, focus, seen = rng.uniform(0, 1440), int(rng.integers(Ks)), []
        for _ in range(n_sess):
            t += 60 * math.exp(rng.uniform(0, math.log(240)))      # 1 h to 10 days, log-uniform
            day = int(t // 1440)
            if seen and rng.random() < 0.4:
                focus = seen[int(rng.integers(len(seen)))]
            else:
                focus = (focus + 1) % Ks if rng.random() < 0.7 else int(rng.integers(Ks))
                seen.append(focus)
            for _ in range(int(rng.integers(8, 21))):
                r = rng.random()
                sk = focus if r < 0.7 else ((focus // C) * C + int(rng.integers(C)) if r < 0.85 else int(rng.integers(Ks)))
                lid.append(u)
                item.append(sk * I + int(rng.integers(I)))
                skill.append(sk)
                tm.append(t)
                dy.append(day)
                t += rng.exponential(1.5) + 0.2
    lid, item, skill, tm, dy = map(np.array, (lid, item, skill, tm, dy))
    sk_ptr, sk_idx = np.arange(len(skill) + 1), skill.copy()
    rel_ptr, rel_idx = to_csr([related[k] for k in range(Ks)])
    L0 = ladder(lid, item, sk_ptr, sk_idx, rel_ptr, rel_idx, np.zeros(len(lid)), tm, dy)
    n = L0["n"]
    lag_sk = np.fmin(L0["lag"][:, 0], L0["lag"][:, 1])
    th = lag_sk / 60
    if cfg["fam"] == "exponential":
        Fm = np.exp(-np.nan_to_num(th) / cfg["tau"])
    else:
        Fm = (1 + np.nan_to_num(th) / cfg["h"]) ** (-cfg["d"])
    expo = (cfg["bi"] * np.log1p(n[:, 0]) + cfg["bs"] * np.log1p(n[:, 1]) + cfg["br"] * np.log1p(n[:, 2])
            + cfg["bg"] * np.log1p(n.sum(1)) + cfg["A"] * (~np.isnan(lag_sk)) * Fm + cfg["bsp"] * np.log1p(L0["days"]))
    eta = theta[lid] - b_item[item] + expo
    y = (rng.random(len(eta)) < 1 / (1 + np.exp(-eta))).astype(float)
    Lf = ladder(lid, item, sk_ptr, sk_idx, rel_ptr, rel_idx, y, tm, dy)
    return dict(lid=lid, item=item, skill=skill, tm=tm, day=dy, y=y, L=Lf, expo=expo, theta=theta, related=related,
                sk_ptr=sk_ptr, sk_idx=sk_idx, rel_ptr=rel_ptr, rel_idx=rel_idx)


def check_builder(S):
    """Assert the vectorised ladder equals the brute-force loop on 40 learners."""
    rows = np.flatnonzero(S["lid"] < 40)
    skills = [{int(k)} for k in S["skill"]]
    br = ladder_brute(S["lid"], S["item"], skills, S["related"], S["y"], S["tm"], S["day"], rows)
    L = S["L"]
    for i, (s, c, last, nd) in zip(rows, br):
        assert np.allclose(L["n"][i], c) and np.allclose(L["s"][i], s), (i, L["n"][i], c)
        for r in range(4):
            assert (last[r] is None and np.isnan(L["lag"][i, r])) or abs(L["lag"][i, r] - (last[r] or 0)) < 1e-6
        assert L["days"][i] == nd
    return len(rows)


def analyse_world(S, variance=False):
    y, lid = S["y"], S["lid"]
    train = np.array([xs.is_train(str(u)) for u in range(lid.max() + 1)])[lid]
    F = blocks(S["L"])
    off, _, _ = e2e.difficulty(S["item"], y, train)
    off = off.astype(np.float64)
    grp = lid
    res = {"kt": kt(F, y, off, lid, train)}
    d, b, V, J = dosage_model(F, y, off, grp, train)
    res["D"] = {"item_minus_skill": d["item_minus_skill"], "V3": verdict_v3(d["item_minus_skill"]),
                "beta": {r: d["coefficients"][f"dose_{r}"]["coef"] for r in RUNGS[:3]}}
    res["spacing"] = spacing(F, y, off, grp, train)
    res["forget"] = forgetting(F, y, off, grp, train, "skill", draws=0)
    if variance:
        facets = {"learner": ("LEARNER", *vs.onehot(lid)), "item": ("CONTENT", *vs.onehot(S["item"])),
                  "skill": ("CONTENT", *vs.onehot(S["skill"])),
                  "learner_x_skill": ("LEARNER", *vs.onehot(pd.factorize(lid * 1000 + S["skill"])[0]))}
        fixed = {"exposure": ("EXPOSURE", exposure_matrix(F))}
        vr = variance_model("syn", y, facets, fixed, lid, ["LEARNER", "CONTENT", "EXPOSURE"], halves=False, verbose=False)
        mask = np.array([vs.h(i, 5, "row") != 0 for i in range(len(y))])
        true_tot = np.var(S["theta"]) + 0.64 + np.var(S["expo"][mask]) + vs.RESID
        res["variance"] = {"exposure_share": vr["by_source"]["EXPOSURE"], "planted_share": float(np.var(S["expo"][mask]) / true_tot),
                           "sigma": vr["sigma"], "denominator": vr["denominator"]}
    return res


def synthetic() -> dict:
    out = {"worlds": {k: {kk: vv for kk, vv in v.items()} for k, v in W.items()}, "runs": []}
    checked = False
    for world, seeds in (("W1", 5), ("W0", 5), ("W00", 3)):
        for s in range(seeds):
            S = sim(world, SEED + 1000 * s + len(world))
            if not checked:
                out["builder_rows_checked"] = check_builder(S)
                checked = True
            r = analyse_world(S, variance=False)
            fg = r["forget"]
            fam = W[world]["fam"]
            hl = fg["fits"].get(fam, {}).get("half_life_hours")
            row = {"world": world, "seed": s, "attempts": int(len(S["y"])), "V1": r["kt"]["V1"], "L3-B2": r["kt"]["diffs"]["L3-B2"],
                   "V3": r["D"]["V3"], "item_minus_skill": r["D"]["item_minus_skill"], "beta": r["D"]["beta"],
                   "V4": r["spacing"]["V4"], "spacing": r["spacing"]["delayed"]["spacing"], "V6": fg["V6"],
                   "half_life_planted_family": hl, "better": fg["better"],
                   "half_life_ok": bool(W[world]["true_hl"] is not None and isinstance(hl, float)
                                        and W[world]["true_hl"] / 1.5 <= hl <= W[world]["true_hl"] * 1.5)}
            out["runs"].append(row)
            print(f"{world} seed {s}: n={row['attempts']:,} {row['V1']} {row['L3-B2']['diff']:+.4f} | {row['V3']} "
                  f"{row['item_minus_skill']['coef']:+.3f} beta {', '.join(f'{k} {v:.3f}' for k, v in row['beta'].items())} | "
                  f"{row['V4']} {row['spacing']['coef']:+.3f} | {row['V6']} hl {hl} ({fam}) better {row['better']}", flush=True)
    var_runs = []
    for world in ("W1", "W00"):
        for s in range(2):
            S = sim(world, SEED + 7000 + 1000 * s + len(world), L=2000)
            r = analyse_world(S, variance=True)["variance"]
            if world == "W1":
                r["ok"] = bool(abs(r["exposure_share"] - r["planted_share"]) <= max(0.25 * r["planted_share"], 0.01))
            else:
                r["ok"] = bool(r["exposure_share"] < 0.005)
            r["world"] = world
            var_runs.append(r)
            print(f"variance {world} seed {s}: exposure share {r['exposure_share']:.4f} planted {r['planted_share']:.4f} ok {r['ok']}", flush=True)
    out["variance_runs"] = var_runs
    R = lambda w: [r for r in out["runs"] if r["world"] == w]
    F1 = sum(r["V3"] == "SAME-ITEM > SAME-SKILL" for r in R("W1")) >= 4 and sum(r["V3"] != "NO DIFFERENCE DETECTED" for r in R("W0")) <= 1
    F2 = (sum(r["V4"] == "SPACING HELPS" for r in R("W1")) >= 4 and sum(r["V4"] != "SPACING NOT DETECTED" for r in R("W0")) <= 1
          and sum(r["V4"] != "SPACING NOT DETECTED" for r in R("W00")) <= 1)
    F3 = (sum(r["half_life_ok"] for r in R("W1")) >= 4 and sum(r["half_life_ok"] for r in R("W0")) >= 4
          and all(r["V6"] == "FORGETTING DETECTED" for r in R("W1") + R("W0")) and sum(r["V6"] == "FORGETTING DETECTED" for r in R("W00")) <= 1)
    F4 = all(r["V1"].startswith("LADDER ADDS (") for r in R("W1")) and sum(r["V1"].startswith("LADDER ADDS (") for r in R("W00")) <= 1
    F5 = all(r["ok"] for r in var_runs)
    out["floor"] = {"F1": F1, "F2": F2, "F3": F3, "F4": F4, "F5": F5, "passes": all((F1, F2, F3, F4, F5))}
    print("FLOOR", "PASSES" if out["floor"]["passes"] else "FAILS", out["floor"], flush=True)
    OUT.mkdir(exist_ok=True)
    (OUT / "synthetic.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    return out


# ---------------------------------------------------------------- corpora

def calibrated() -> bool:
    p = OUT / "synthetic.json"
    return p.exists() and json.loads(p.read_text())["floor"]["passes"]


def rows_csr(code, sets):
    """Per-row CSR of skill ids from a per-row code into a list of skill sets (one per code)."""
    cptr, cidx = to_csr(sets)
    lens = np.diff(cptr)[code]
    ptr = np.r_[0, np.cumsum(lens)]
    idx = cidx[np.repeat(cptr[code] - ptr[:-1], lens) + np.arange(ptr[-1])]
    return ptr, idx


def analyse(name, part, lid_raw, item_raw, sk_code, sk_sets, related, y, tmin, day, var_extra):
    """Arrays over the rows of one sample, sorted by learner then time; row i's skills are
    sk_sets[sk_code[i]]. part "kt": the KT, D, spacing and curve models on the KT sample. part
    "variance": the variance models on the variance sample, a learner subset, so its ladder is the
    same as the KT sample's on those rows; run in its own process to keep memory low.
    var_extra() -> (facets, fixed, recorded)."""
    lid = pd.factorize(lid_raw)[0]
    item = pd.factorize(item_raw)[0]
    sk_ptr, sk_idx = rows_csr(sk_code, sk_sets)
    nsk = int(sk_idx.max()) + 1
    rel_ptr, rel_idx = to_csr([related.get(k, set()) for k in range(nsk)])
    print(f"{name} {part}: {len(y):,} attempts, {lid.max() + 1:,} learners; building the ladder", flush=True)
    L = ladder(lid, item, sk_ptr, sk_idx, rel_ptr, rel_idx, y, tmin, day)
    chk = np.flatnonzero(lid < 30)
    br = ladder_brute(lid, item, [sk_sets[k] for k in sk_code], related, y, tmin, day, chk)
    for i, (s_, c_, _, nd) in zip(chk, br):
        assert np.allclose(L["n"][i], c_) and np.allclose(L["s"][i], s_) and L["days"][i] == nd, i
    F = blocks(L)
    del L
    path = OUT / f"{name}-result.json"
    if part == "variance":
        res = json.loads(path.read_text())
        facets, fixed, recorded = var_extra()
        fixed["exposure"] = ("EXPOSURE", exposure_matrix(F))
        print(f"variance model: {len(y):,} answers", flush=True)
        vr = variance_model(name, y, facets, fixed, lid_raw, recorded)
        res["variance"] = vr
        fixed["exposure"] = ("EXPOSURE", exposure_matrix(F, pfa=True))
        del F
        vp = variance_model(name, y, facets, fixed, lid_raw, recorded, halves=False, subs=SUB_PFA)
        res["variance_pfa"] = {k: vp[k] for k in ("by_source", "residual_share", "exposure_share_of_explainable",
                                                  "exposure_subshares", "held_out_auc", "V5", "exposure_rank")}
        res["verdicts"]["V5"] = f"{vr['V5']} (rank {vr['exposure_rank']}, {vr['V5_stability']})"
        if not res["calibrated"]:
            res["verdicts"]["V5"] += " (UNCALIBRATED)"
        path.write_text(json.dumps(res, indent=1, default=float) + "\n")
        print(json.dumps(res["verdicts"], indent=1))
        print(json.dumps({k: vr[k] for k in ("by_source", "residual_share", "exposure_share_of_explainable", "exposure_subshares", "held_out_auc")}, indent=1))
        return
    yy = y
    first = np.r_[True, lid[1:] != lid[:-1]]
    train = np.array([xs.is_train(str(u)) for u in lid_raw[first]])[np.cumsum(first) - 1]
    off, _, _ = e2e.difficulty(item, yy, train)
    off = off.astype(np.float64)
    res = {"attempts": int(len(y)), "learners": int(lid.max() + 1), "train_attempts": int(train.sum()),
           "positivity": positivity(F, lid, train)}
    print(json.dumps(res["positivity"]), flush=True)
    est = {k: v["estimable"] for k, v in res["positivity"].items()}
    res["kt"] = kt(F, yy, off, lid, train)
    print("KT", json.dumps({k: res["kt"][k] for k in ("auc", "V1", "V2", "V2_spacing")}), flush=True)
    d, b, V, J = dosage_model(F, yy, off, lid, train)
    d["V3"] = verdict_v3(d["item_minus_skill"]) if est["item"] and est["skill"] else "UNANSWERABLE"
    res["D"] = d
    print("D", d["V3"], json.dumps(d["item_minus_skill"]), flush=True)
    res["spacing"] = spacing(F, yy, off, lid, train)
    if not est["skill"]:
        res["spacing"]["V4"] = "UNANSWERABLE"
    print("SPACING", res["spacing"]["V4"], json.dumps(res["spacing"]["delayed"]), flush=True)
    res["learning_curve"] = learning_curve(F, yy, off, lid, train)
    single = np.array([len(x) == 1 for x in sk_sets])[sk_code]
    key = pd.Series(lid.astype(np.int64) * 100000 + np.array([min(x) for x in sk_sets])[sk_code])
    total = key.map(key.value_counts()).to_numpy()
    res["learning_curve_fixed_composition"] = learning_curve(F, yy, off, lid, train, single, total)
    res["forgetting_skill"] = forgetting(F, yy, off, lid, train, "skill")
    res["forgetting_item"] = forgetting(F, yy, off, lid, train, "item") if est["item"] else "UNANSWERABLE"
    print("FORGET", res["forgetting_skill"]["V6"], json.dumps(res["forgetting_skill"]["fits"]), flush=True)
    res["calibrated"] = calibrated()
    verdicts = {"V1": res["kt"]["V1"], "V2": res["kt"]["V2"], "V2_spacing": res["kt"]["V2_spacing"], "V3": d["V3"],
                "V4": res["spacing"]["V4"], "V5": "PENDING", "V6": res["forgetting_skill"]["V6"]}
    if not res["calibrated"]:
        verdicts = {k: v + " (UNCALIBRATED)" for k, v in verdicts.items()}
    res["verdicts"] = verdicts
    OUT.mkdir(exist_ok=True)
    path.write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps(verdicts, indent=1))


def xes(part="kt"):
    X = data_path("XES_DIR")
    a = pd.read_csv(X / "attempts.tsv", sep="\t", header=None, names=["uid", "q", "c", "res", "t"], dtype={"uid": str, "q": str, "c": str})
    mod = 2 if part == "kt" else 4                  # the variance sample is variance.py's (hash % 4)
    a = a[a.uid.map({u: hsh(u, mod) == 0 for u in a.uid.unique()}).to_numpy(bool)]
    a = a.reset_index().sort_values(["uid", "t", "index"]).reset_index(drop=True)
    r = json.loads((X / "cid2route.json").read_text())
    route = {k: (v.split("----") if isinstance(v, str) else list(v)) for k, v in r.items()}
    kc_ix = {k: i for i, k in enumerate(sorted(route, key=int))}
    parent = {}
    for k, v in route.items():
        parent.setdefault(tuple(v[:-1]), set()).add(kc_ix[k])
    related = {kc_ix[k]: parent[tuple(v[:-1])] - {kc_ix[k]} for k, v in route.items()}
    sk_code, cs = pd.factorize(a.c.astype(str))
    sk_sets = [{kc_ix[x] for x in c.split("_")} for c in cs]
    y = a.res.to_numpy().astype(float)
    t = a.t.to_numpy()
    uid, q = a.uid.to_numpy(), a.q.to_numpy()
    del a
    tmin = t / 60000.0
    day = ((t // 1000 + 8 * 3600) // 86400).astype(np.int64)

    def extra():
        qs = json.loads((X / "XES3G5M/metadata/questions.json").read_text())
        lc = pd.factorize(uid)[0]
        sk = [sorted(sk_sets[k]) for k in sk_code]
        skidx = {k: i for i, k in enumerate(sorted({k for s in sk for k in s}))}
        pos, gap = vs.sessions(lc, t / 1000)
        local = pd.to_datetime(pd.Series(t), unit="ms") + pd.Timedelta(hours=8)
        mc = np.array([[1.0 if qs.get(x, {}).get("type") == "单选" else 0.0] for x in q])
        facets = {"learner": ("LEARNER", *vs.onehot(lc)), "learner_x_skill": ("LEARNER", *vs.lxs_facet(lc, sk)),
                  "item": ("CONTENT", *vs.onehot(pd.factorize(q)[0])), "skill": ("CONTENT", *vs.multi(sk, skidx)),
                  "hour": ("CONDITIONS", *vs.onehot(local.dt.hour.to_numpy())), "weekday": ("CONDITIONS", *vs.onehot(local.dt.weekday.to_numpy()))}
        fixed = {"session": ("CONDITIONS", np.column_stack([pos, gap])), "format": ("CONDITIONS", mc)}
        return facets, fixed, ["LEARNER", "CONTENT", "CONDITIONS", "EXPOSURE"]

    analyse("xes", part, uid, q, sk_code, sk_sets, related, y, tmin, day, extra)


def assist(part="kt"):
    a = pd.read_csv(data_path("ASSIST_DIR") / "assist_rich.csv",
                    usecols=["user_id", "skill_id", "problem_id", "assignment_id", "sequence_id", "start_time", "correct", "tutor_mode"])
    a = a[a.skill_id.notna() & a.correct.isin([0, 1])]
    a["ts"] = pd.to_datetime(a.start_time, format="ISO8601")
    a = a.drop(columns="start_time").sort_values(["user_id", "ts"], kind="stable").reset_index(drop=True)
    a["k"] = pd.factorize(a.skill_id.astype(int))[0]
    nk = int(a.k.max()) + 1
    # related skills from all rows' problem-set structure, before any learner sample
    seq_sk = a[["sequence_id", "problem_id", "k"]].drop_duplicates(["sequence_id", "problem_id"]).drop_duplicates(["sequence_id", "k"])
    pairs = seq_sk.merge(seq_sk, on="sequence_id")
    pairs = pairs[pairs.k_x != pairs.k_y].groupby(["k_x", "k_y"]).size()
    related = {}
    for (kx, ky), cnt in pairs.items():
        if cnt >= 3:
            related.setdefault(int(kx), set()).add(int(ky))
    del seq_sk, pairs
    if part == "variance":                          # variance.py's sample (hash % 6)
        a = a[a.user_id.map({u: vs.h(u, 6) == 0 for u in a.user_id.unique()}).to_numpy(bool)].reset_index(drop=True)
    sk_code = a.k.to_numpy()
    sk_sets = [{k} for k in range(nk)]
    y = a.correct.to_numpy().astype(float)
    # pandas 3 parses to datetime64[us]: astype("int64") // 10**9 would give kiloseconds
    tsec = a.ts.to_numpy().astype("datetime64[s]").astype(np.int64).astype(float)
    tmin = tsec / 60
    day = a.ts.to_numpy().astype("datetime64[D]").astype(np.int64)

    def extra():
        lc = pd.factorize(a.user_id)[0]
        sk = [[str(int(s))] for s in a.skill_id.to_numpy()]
        skidx = {k: i for i, k in enumerate(sorted({s[0] for s in sk}))}
        pos, gap = vs.sessions(lc, tsec)
        mode = a.tutor_mode.fillna("other").astype(str).where(a.tutor_mode.isin(["tutor", "test"]), "other")
        facets = {"learner": ("LEARNER", *vs.onehot(lc)), "learner_x_skill": ("LEARNER", *vs.lxs_facet(lc, sk)),
                  "item": ("CONTENT", *vs.onehot(pd.factorize(a.problem_id)[0])), "skill": ("CONTENT", *vs.multi(sk, skidx)),
                  "hour": ("CONDITIONS", *vs.onehot(a.ts.dt.hour.to_numpy())), "weekday": ("CONDITIONS", *vs.onehot(a.ts.dt.weekday.to_numpy())),
                  "tutor_mode": ("CONDITIONS", *vs.onehot(pd.factorize(mode)[0])),
                  "class_assignment": ("ENVIRONMENT", *vs.onehot(pd.factorize(a.assignment_id)[0]))}
        fixed = {"session": ("CONDITIONS", np.column_stack([pos, gap]))}
        return facets, fixed, ["LEARNER", "CONTENT", "CONDITIONS", "ENVIRONMENT", "EXPOSURE"]

    analyse("assist", part, a.user_id.to_numpy(), a.problem_id.to_numpy(), sk_code, sk_sets, related, y, tmin, day, extra)


def corpus(name: str) -> None:
    """KT part here, then the variance part in a fresh process (memory)."""
    import subprocess
    parts = sys.argv[2:] or ["kt", "variance"]
    if parts == ["kt", "variance"]:
        {"xes": xes, "assist": assist}[name]("kt")
        subprocess.run([sys.executable, __file__, name, "variance"], check=True)
    else:
        {"xes": xes, "assist": assist}[name](parts[0])


if __name__ == "__main__":
    if sys.argv[1] == "synthetic":
        synthetic()
    else:
        corpus(sys.argv[1])
