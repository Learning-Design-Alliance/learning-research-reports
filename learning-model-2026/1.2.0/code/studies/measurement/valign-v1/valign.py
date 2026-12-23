#!/usr/bin/env python3
"""V_align V1: how well each task type stands for a competency's task domain, as a multivariate generalizability
model with a task-type facet, estimated from same-occasion answer pairs; loadings a_t, the type's learner-specific
(method) variance, and the V_align a one-format mastery claim carries.

Ledger item task-competency-alignment (TRIAGED 5 Dec 2026; R1112, R1175, R1177 point 8). Spec:
docs/specs/UNCERTAINTY-CHAIN.md section 4.2; the claim is R1178's domain score on the competency's aligned task
domain, read for the typical day (R1182). Methods review first: studies/simulation/whole-model/search/
VALIGN-METHODS-REVIEW.md (candidate MG, multivariate G theory with a task-type facet and its one-factor (CT-C(M-1))
reading, adopted for V1; the rest tested first or deferred as named rivals, R1181). Registered 6 Dec 2026 before any
covariance below was computed on real rows. What had been read of the corpora before registration: EDM Cup's
problem_type counts on the graded first-practice rows, the share of (assignment log, skill) units holding two or more
types (173,464 of 669,242) and each type's mean first-attempt correctness; XES3G5M's count of questions by type (6,142
fill-in, 1,510 single choice); ASSISTments 2012-13's header. No covariance, loading or variance was read.

MODEL. For competency (KC) k, a unit c is one learner on one KC on one occasion (EDM Cup and ASSISTments 2012: one
assignment log; XES3G5M: one calendar day). Each task type t has a true logit component on the unit,
eta_ct = a_t theta_c + u_ct, theta_c ~ (0, 1) shared by every type, u_ct ~ (0, sigma2_t) the type's own (method)
part, independent across types. C, the T x T covariance of eta over units, is the multivariate G-study's universe
score matrix for the type facet (Brennan, 2001, ch. 9-10). The competency's domain score (R1178) is the composite
eta_D = sum_t w_t eta_t, w_t the type's share of the KC's answers in the corpus. Units are same-occasion, so C holds no
occasion variance (V_state's business), and pairs inside one multipart problem or one item are excluded, so it holds no
testlet variance (V_obs's business, Wainer & Kiely, 1987; Bradlow, Wainer & Wang, 1999).

ESTIMATOR (moments; no latent model is fitted; the scale is calibrated on the corpus's own design). Item easiness p_j
is its leave-one-out mean first-attempt correctness (items with 20 or more answers kept). Each answer's residual is
r = y - p_j. For two different answers in one unit (different items, not the same multipart problem), E[r r'] is, to
first order, the covariance of the two types' components times the two answers' Bernoulli slopes, with the noise
independent. The raw C_tt' is the pair-weighted mean of r r' over every such pair in units that hold two or more types
(the positivity set: the same population feeds every entry). It is put on the logit scale by dividing it elementwise
by K, K[t, s] = recovered / planted C_ts in a calibration world on the same corpus's real design (a = 1, sigma2 = 0,
testlets N(0, .6^2), seed 1; out/calib-<corpus>.json): K carries the slopes, the marginal-mean attenuation and the
logistic curvature, which differ by type with the items' easiness. The floor worlds (seed 0) check the corrected
estimator on plants it was not calibrated on. Loadings: with three or more types a one-factor fit to the off-diagonal
of C (least squares, weighted by pair counts); with two types, CT-C(M-1) (Eid et al., 2008) with the commonest type as
reference (its sigma2 set to 0). sigma2_t = C_tt - a_t^2.
  History (6 Dec 2026, synthetic only, before any real read): the first floor run used r / (p_j (1 - p_j)) with no K;
  on EDM Cup's design it read EXPR's C .89 and the others' .71-.78 for a planted 1, a method variance that was not
  there. K was added; the weighted residual then left ASSISTments 2012's FILL C_tt unstable (heavy tails from items near
  p .02), so the residual became the bounded y - p_j, with K carrying the whole scale.

WHAT A CLAIM CARRIES (the V1 budget line, on E3's state logit scale and on the probability scale at the cut .80,
slope p(1-p) = .16). For a claim whose evidence is all of type t (one format, the qualifier study's V3), with the
evidence pinning eta_t (the part that does not shrink with more answers of that type):
  beta_t     = (C w)_t / C_tt, the slope of the domain composite on the type's component. E3's tag is a point prior
               a = 1, which takes beta = 1; LAMBDA_t = a_t / (sum_s w_s a_s) is the loading against the domain's mean.
  VM_t       = w'Cw - (C w)_t^2 / C_tt, the domain variance the type cannot see: shrinks only with more task types.
  MEAN_t     = (beta_t - 1) z sqrt(C_tt) at z = 1.5 (a learner at the claim tail), a signed mean term.
  VALIGN_t   = VM_t + (Var_boot(beta_t) + tau2_beta) z^2 C_tt, tau2_beta the between-KC variance of beta_t (a new
               competency's loading is not the pooled one), from the covariance across KCs of beta_tk estimated on two
               halves of the learners (odd and even hash), KCs with 300 or more pairs in each needed cell of each half.
  SHARE_t    = VALIGN_t / (VALIGN_t + .17), .17 being E3's median posterior variance at 16-31 answers on assist17
               (studies/simulation/whole-model/traces/estimator_recovery.md, Part K.1; UNCERTAINTY-CHAIN.md section 7).
  B_t        = mean logit easiness of type t's items minus the domain's (a signed intercept, descriptive).
A claim on mixed-format evidence in the domain's proportions has VM = 0 at this order; VM_t is the one-format worst
case. The TYPICAL CLAIM is one-format evidence of the corpus's commonest type, at z = 1.5.

INTERVALS. 95% percentile intervals from B = 400 bootstrap resamples of LEARNERS (each learner's pair sums kept
together); item easiness is not re-estimated per resample.

CODERS. Task type is the platform's answer-format field (EDM Cup problem_type, ASSISTments problem_type, XES3G5M
questions.json type): set by the item's authoring tool, an objective property of how the answer is entered and scored,
no model involved. The KC tag is author-coded (EDM Cup: CCSS codes on the content; ASSISTments: skill tags; XES3G5M:
TAL's KC routes), with no second coder and no human reference here. No model codes anything in this study.

DATA (spent corpora only, studies/simulation/whole-model/holdout.yaml; raw rows stay in the scratchpad, out/ holds
aggregates only):
  edmcup     EDM Cup 2023 ($EDMCUP_DIR): mspec_practice.npz (graded first practice responses, no tutoring before
             the first response), problem_details.csv (problem_type, problem_skill_code, problem_multipart_id),
             assignment_details.csv (student_id). Ungraded Open Response and untyped rows dropped
             (studies/measurement/edmcup-uor-correctness/). Types: SR (Multiple Choice, Check All That Apply, Ordering),
             NUM (Number, Exact Fraction, Numeric Expression), EXPR (Algebraic Expression), TEXT (Exact Match, both).
  assist2012 ASSISTments 2012-13 ($ASSIST_DIR/assist2012.zip, streamed): original == 1 rows; problem_type; skill_id;
             assistment_id as the multipart unit; unit = (user, assignment, skill). Types: SR (choose_1, choose_n,
             rank), ALG (algebra), FILL (fill_in_1); open_response dropped.
  xes3g5m    XES3G5M ($XES_DIR): attempts.tsv and metadata/questions.json type; unit = (uid, concepts, UTC day).
             Types: FILL (填空), SC (单选). Two types: CT-C(M-1) with FILL as reference.
  Never read: KDD Cup Bridge to Algebra 2008-09, Algebra I 2008-09 (untouched or sealed) and every sealed part.

REGISTERED VERDICTS (thresholds and strings fixed before the real run; per corpus X):
  VA     "V_ALIGN SMALL ON X: ONE-FORMAT SHARE UNDER .10" when SHARE's upper bound <= .10 for the typical claim;
         "V_ALIGN MATERIAL ON X: ONE-FORMAT SHARE AT LEAST .10" when its lower bound >= .10;
         else "V_ALIGN UNRESOLVED ON X".
  LOAD-t "LOADING OF t CONSISTENT WITH THE TAG ON X" when beta_t's interval lies inside [.80, 1.25];
         "LOADING OF t DIFFERS FROM THE TAG ON X" when it lies wholly outside; else "LOADING OF t NOT RESOLVED ON X".
  "UNANSWERABLE (positivity) ON X" in place of every verdict when fewer than 1,000 units hold two or more types, or for
  a type in fewer than 300 such units. Prefix "INVALID: " on every verdict if the floor fails. Every verdict line ends
  "(type: platform answer format; KC tag author-coded, no human reference)".

DETECTION FLOOR (run on each corpus's own design before its real read; the registration record is EDM Cup's.
Synthetic answers on the corpus's real design: its units, learners, items, types, multipart problems and
answer counts, read without reading y beyond the item easiness used as the planted item logits). Per unit, eta ~
N(0, C_plant); per (unit, multipart problem) a testlet effect N(0, .6^2); y ~ Bernoulli(sigmoid(logit p_j + eta +
testlet)). Worlds, seed 0 each:
  (with fewer than four types, the first T entries of a and sigma2)
  ALIGNED  a = 1 for every type, sigma2 = 0 (the tag is right)          must return VA SMALL, no LOAD "DIFFERS" and
                                                                        every |VM_t| <= .05;
  METHOD   a = (.6, 1.0, 1.2, .8), sigma2 = .5 each                     must return VA MATERIAL;
  REC      a = (.8, 1.0, 1.1, .9), sigma2 = (.3, .1, .2, .4)            each recovered beta_t within .15 of the planted
                                                                        and each VM_t within .5 x and 1.5 x the planted.
  Checks (each with inputs on which it must return False): FL-ALIGNED, FL-METHOD, FL-REC, and FL-TESTLET (not
  applicable where the corpus has no multipart problems, XES3G5M: there the testlet is the item itself) (the ALIGNED
  world read with the multipart exclusion switched off must NOT pass FL-ALIGNED's recovery of VM, showing the exclusion
  is what keeps testlet variance out).

    python3 valign.py prep {edmcup|assist2012|xes3g5m}   slim arrays to $LDA_SCRATCH_DIR/valign/ (or the scratchpad)
    python3 valign.py floor {edmcup|assist2012|xes3g5m}  synthetic worlds on that corpus's design: out/floor-<corpus>.json
                                                         (edmcup also writes the registration, out/feasibility.json)
    python3 valign.py real {edmcup|assist2012|xes3g5m}   out/real-<corpus>.json
"""
from __future__ import annotations

import json
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "shared"))
OUT = HERE / "out"
B = 400
Z = 1.5
VPOST_REF = .17
SLOPE_P = .16
MIN_ITEM = 20
MIN_UNITS, MIN_TYPE_UNITS, MIN_KC_PAIRS = 1000, 300, 300
BAND = (.80, 1.25)
TAIL = " (type: platform answer format; KC tag author-coded, no human reference)"

TYPES = {
    "edmcup": {"Multiple Choice": "SR", "Check All That Apply": "SR", "Ordering": "SR", "Number": "NUM",
               "Exact Fraction": "NUM", "Numeric Expression": "NUM", "Algebraic Expression": "EXPR",
               "Exact Match (ignore case)": "TEXT", "Exact Match (case sensitive)": "TEXT"},
    "assist2012": {"choose_1": "SR", "choose_n": "SR", "rank": "SR", "algebra": "ALG", "fill_in_1": "FILL"},
    "xes3g5m": {"填空": "FILL", "单选": "SC"},
}


def scratch():
    from shared.paths import scratch_root
    d = Path(scratch_root()) / "valign"
    d.mkdir(parents=True, exist_ok=True)
    return d


def codes(a):
    u, inv = np.unique(np.asarray(a), return_inverse=True)
    return inv.astype(np.int64), u


# --------------------------------------------------------------------------------------------------------------- prep
def prep(corpus):
    import pandas as pd
    from shared.paths import data_path
    tmap = TYPES[corpus]
    if corpus == "edmcup":
        D = data_path("EDMCUP_DIR")
        z = np.load(D / "mspec_practice.npz")
        pdt = pd.read_csv(D / "problem_details.csv", usecols=["problem_id", "problem_multipart_id", "problem_type",
                                                               "problem_skill_code"]).set_index("problem_id")
        m = pdt.reindex(z["problem_ids"])
        ad = pd.read_csv(D / "assignment_details.csv", usecols=["assignment_log_id", "student_id"])
        stu = ad.set_index("assignment_log_id").student_id.reindex(z["log_ids"]).values
        pr = z["problem"]
        df = pd.DataFrame({"log": z["log"], "item": pr, "type": m.problem_type.values[pr],
                           "kc": m.problem_skill_code.values[pr], "testlet": m.problem_multipart_id.values[pr],
                           "learner": stu[z["log"]], "y": z["y"]})
        df["unit"] = df.log.astype(str) + "|" + df.kc.astype(str)
    elif corpus == "assist2012":
        import zipfile
        Dz = data_path("ASSIST_DIR") / "assist2012.zip"
        cols = ["user_id", "assignment_id", "assistment_id", "skill_id", "problem_id", "problem_type", "original",
                "correct"]
        parts = []
        with zipfile.ZipFile(Dz) as zf:
            name = zf.namelist()[0]
            with zf.open(name) as fh:
                for ch in pd.read_csv(fh, usecols=cols, chunksize=2_000_000, low_memory=False):
                    ch = ch[(ch.original == 1) & ch.correct.isin([0, 1]) & ch.skill_id.notna()]
                    parts.append(ch.drop(columns="original"))
        a = pd.concat(parts, ignore_index=True)
        df = pd.DataFrame({"item": a.problem_id, "type": a.problem_type, "kc": a.skill_id.astype(int).astype(str),
                           "testlet": a.assistment_id, "learner": a.user_id, "y": a.correct.astype(int)})
        df["unit"] = a.user_id.astype(str) + "|" + a.assignment_id.astype(str) + "|" + df.kc
    elif corpus == "xes3g5m":
        D = data_path("XES_DIR")
        q = json.load(open(D / "XES3G5M/metadata/questions.json", encoding="utf-8"))
        qt = {int(k): v.get("type") for k, v in q.items()}
        a = pd.read_csv(D / "attempts.tsv", sep="\t", header=None, names=["uid", "qid", "kc", "y", "ts"],
                        dtype={"kc": str})
        day = (a.ts // 86_400_000).astype(np.int64)
        df = pd.DataFrame({"item": a.qid, "type": a.qid.map(qt), "kc": a.kc, "testlet": a.qid, "learner": a.uid,
                           "y": a.y.astype(int)})
        df["unit"] = a.uid.astype(str) + "|" + a.kc + "|" + day.astype(str)
    else:
        raise SystemExit(corpus)
    n0 = len(df)
    df["t"] = df["type"].map(tmap)
    df = df[df.t.notna() & df.kc.notna() & df.learner.notna()].copy()
    tnames = sorted(set(tmap.values()))
    arr = {"unit": codes(df.unit)[0], "item": codes(df.item.astype(str))[0], "testlet": codes(df.testlet.astype(str))[0],
           "learner": codes(df.learner.astype(str))[0], "kc": codes(df.kc.astype(str))[0],
           "type": np.array([tnames.index(t) for t in df.t]), "y": df.y.values.astype(np.int8)}
    np.savez_compressed(scratch() / f"{corpus}.npz", tnames=np.array(tnames), **arr)
    print(json.dumps({"corpus": corpus, "rows_in": n0, "rows_kept": len(df), "types": tnames,
                      "type_counts": {t: int((df.t == t).sum()) for t in tnames}}, ensure_ascii=False))


def load(corpus):
    z = np.load(scratch() / f"{corpus}.npz")
    return {k: z[k] for k in z.files}


# ---------------------------------------------------------------------------------------------------------- estimator
def item_easiness(item, y):
    n = np.bincount(item)
    s = np.bincount(item, weights=y)
    keep = n[item] >= MIN_ITEM
    p = (s[item] - y) / np.maximum(n[item] - 1, 1)
    return np.clip(p, .02, .98), keep, s / np.maximum(n, 1), n


def pair_sums(d, exclude_testlet=True):
    """Per row-group (unit), the T x T matrices of pair products P and pair counts N, for units with >= 2 types.
    Returns per-unit arrays P[c, t, s], N[c, t, s] (upper and diagonal) plus unit -> learner and kc."""
    p, keep, _, _ = item_easiness(d["item"], d["y"])
    idx = np.flatnonzero(keep)
    unit, typ, tl, y = d["unit"][idx], d["type"][idx], d["testlet"][idx], d["y"][idx].astype(float)
    pp = p[idx]
    r = y - pp
    T = int(d["type"].max()) + 1
    uu, ui = np.unique(unit, return_inverse=True)
    ntype = np.zeros((len(uu), T))
    np.add.at(ntype, (ui, typ), 1)
    multi = (ntype > 0).sum(1) >= 2
    sel = multi[ui]
    ui, typ, tl, r = ui[sel], typ[sel], tl[sel], r[sel]
    cu, ci = np.unique(ui, return_inverse=True)
    C = len(cu)
    S = np.zeros((C, T)); Q = np.zeros((C, T)); n = np.zeros((C, T))
    np.add.at(S, (ci, typ), r); np.add.at(Q, (ci, typ), r * r); np.add.at(n, (ci, typ), 1)
    P = S[:, :, None] * S[:, None, :]
    N = n[:, :, None] * n[:, None, :]
    di = np.arange(T)
    P[:, di, di] -= Q; N[:, di, di] -= n
    if exclude_testlet:
        g = ci.astype(np.int64) * (int(tl.max()) + 1) + tl
        gu, gi = np.unique(g, return_inverse=True)
        Sg = np.zeros((len(gu), T)); Qg = np.zeros((len(gu), T)); ng = np.zeros((len(gu), T))
        np.add.at(Sg, (gi, typ), r); np.add.at(Qg, (gi, typ), r * r); np.add.at(ng, (gi, typ), 1)
        gc = (gu // (int(tl.max()) + 1)).astype(np.int64)
        Pg = Sg[:, :, None] * Sg[:, None, :]; Ng = ng[:, :, None] * ng[:, None, :]
        Pg[:, di, di] -= Qg; Ng[:, di, di] -= ng
        np.subtract.at(P, gc, Pg); np.subtract.at(N, gc, Ng)
    first = np.zeros(len(uu), dtype=np.int64)
    rowunit = unit[sel]
    # map compact unit -> learner / kc via the first row of each unit
    order = np.argsort(ci, kind="stable")
    firstrow = idx[sel][order][np.r_[0, np.flatnonzero(np.diff(ci[order])) + 1]]
    del first, rowunit
    return {"P": P, "N": N, "learner": d["learner"][firstrow], "kc": d["kc"][firstrow], "units": C,
            "type_units": (n > 0).sum(0)}


def fit(C, Nw, w, T):
    """Loadings a (one-factor on the off-diagonal, or CT-C(M-1) for T == 2) and the derived claim quantities."""
    if T == 2:
        ref = int(np.argmax(w))
        a = np.zeros(2); a[ref] = np.sqrt(max(C[ref, ref], 1e-9)); a[1 - ref] = C[0, 1] / a[ref]
    else:
        a = np.sqrt(np.clip(np.diag(C), 1e-6, None))
        for _ in range(500):
            a_old = a.copy()
            for t in range(T):
                m = np.arange(T) != t
                a[t] = (Nw[t, m] * C[t, m] * a[m]).sum() / max((Nw[t, m] * a[m] ** 2).sum(), 1e-12)
            if np.abs(a - a_old).max() < 1e-8:
                break
        if a.sum() < 0:
            a = -a
    sig2 = np.diag(C) - a ** 2
    Cw = C @ w
    vD = float(w @ Cw)
    beta = Cw / np.diag(C)
    vm = vD - Cw ** 2 / np.diag(C)
    lam = a / float(w @ a)
    return {"a": a, "sigma2": sig2, "lambda": lam, "beta": beta, "VM": vm, "VD": vD, "Ctt": np.diag(C).copy()}


def estimate(ps, w, T, boot=True, seed=0, kc_split=True, K=None):
    P, N = ps["P"], ps["N"]
    Kc = np.ones((T, T)) if K is None else np.asarray(K, float)
    lu, li = np.unique(ps["learner"], return_inverse=True)
    PL = np.zeros((len(lu), T, T)); NL = np.zeros((len(lu), T, T))
    np.add.at(PL, li, P); np.add.at(NL, li, N)
    sym = lambda M: np.triu(M) + np.triu(M, 1).swapaxes(-1, -2)  # noqa: E731
    Pt, Nt = sym(PL.sum(0)), sym(NL.sum(0))
    C = Pt / np.maximum(Nt, 1) / Kc
    point = fit(C, Nt, w, T)
    res = {"C": C, "pairs": Nt, "point": point}
    if boot:
        rng = np.random.default_rng(seed)
        draws = []
        for _ in range(B):
            cnt = np.bincount(rng.integers(0, len(lu), len(lu)), minlength=len(lu)).astype(float)
            Pb = sym(np.tensordot(cnt, PL, 1)); Nb = sym(np.tensordot(cnt, NL, 1))
            draws.append(fit(Pb / np.maximum(Nb, 1) / Kc, Nb, w, T))
        res["boot"] = {k: np.array([d[k] for d in draws]) for k in ("a", "sigma2", "lambda", "beta", "VM", "Ctt")}
    if kc_split:
        h = np.array([zlib.crc32(str(int(x)).encode()) % 2 for x in ps["learner"]])
        K = int(ps["kc"].max()) + 1
        betas = {0: np.full((K, T), np.nan), 1: np.full((K, T), np.nan)}
        for half in (0, 1):
            m = h == half
            PK = np.zeros((K, T, T)); NK = np.zeros((K, T, T))
            np.add.at(PK, ps["kc"][m], P[m]); np.add.at(NK, ps["kc"][m], N[m])
            PK, NK = sym(PK), sym(NK)
            for k in range(K):
                for t in range(T):
                    need = [t] + [s for s in range(T) if w[s] > 0]
                    if all(NK[k, t, s] >= MIN_KC_PAIRS for s in need) and NK[k, t, t] >= MIN_KC_PAIRS:
                        Ck = PK[k] / np.maximum(NK[k], 1) / Kc
                        if Ck[t, t] > .05:
                            cols = [s for s in range(T) if NK[k, t, s] >= MIN_KC_PAIRS]
                            ws = np.array([w[s] if s in cols else 0 for s in range(T)]); ws /= ws.sum()
                            betas[half][k, t] = (Ck[t] @ ws) / Ck[t, t]
        tau = []
        for t in range(T):
            b0, b1 = betas[0][:, t], betas[1][:, t]
            ok = np.isfinite(b0) & np.isfinite(b1) & (np.abs(b0) < 5) & (np.abs(b1) < 5)
            tau.append({"kcs": int(ok.sum()), "tau2": float(max(np.cov(b0[ok], b1[ok])[0, 1], 0.0)) if ok.sum() >= 5
                        else None})
        res["kc"] = tau
    return res


def claim_terms(res, w, T, tnames):
    pt = res["point"]
    out = {}
    for t in range(T):
        vb = float(np.var(res["boot"]["beta"][:, t])) if "boot" in res else 0.0
        tau2 = (res.get("kc") or [{}] * T)[t].get("tau2") or 0.0
        valign = float(pt["VM"][t] + (vb + tau2) * Z ** 2 * pt["Ctt"][t])
        mean = float((pt["beta"][t] - 1) * Z * np.sqrt(max(pt["Ctt"][t], 0)))
        o = {"VM": float(pt["VM"][t]), "VALIGN": valign, "MEAN": mean, "SHARE": valign / (valign + VPOST_REF),
             "VALIGN_p": valign * SLOPE_P ** 2, "MEAN_p": mean * SLOPE_P, "var_beta_boot": vb, "tau2_beta": tau2}
        if "boot" in res:
            bt = res["boot"]
            vv = bt["VM"][:, t] + (vb + tau2) * Z ** 2 * bt["Ctt"][:, t]
            sh = vv / (vv + VPOST_REF)
            o.update({"VALIGN_ci": pci(vv), "SHARE_ci": pci(sh), "VM_ci": pci(bt["VM"][:, t]),
                      "MEAN_ci": pci((bt["beta"][:, t] - 1) * Z * np.sqrt(np.clip(bt["Ctt"][:, t], 0, None)))})
        out[tnames[t]] = o
    return out


def pci(x):
    x = np.asarray(x, float)
    return [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]


def summarise(res, ps, w, tnames, intercepts=None):
    T = len(tnames)
    pt = res["point"]
    summ = {"units_multi": int(ps["units"]), "type_units": dict(zip(tnames, map(int, ps["type_units"]))),
            "weights": dict(zip(tnames, map(float, w))), "C": res["C"].tolist(), "pairs": res["pairs"].tolist(),
            "VD": pt["VD"], "per_type": {}}
    for t, nm in enumerate(tnames):
        e = {k: float(pt[k][t]) for k in ("a", "sigma2", "lambda", "beta", "VM", "Ctt")}
        if "boot" in res:
            e.update({k + "_ci": pci(res["boot"][k][:, t]) for k in ("a", "sigma2", "lambda", "beta", "VM")})
        e["consistency"] = float(pt["a"][t] ** 2 / pt["Ctt"][t]) if pt["Ctt"][t] > 0 else None
        if "kc" in res:
            e["kc_split"] = res["kc"][t]
        if intercepts:
            e["B"] = intercepts[nm]
        summ["per_type"][nm] = e
    summ["claim"] = claim_terms(res, w, T, tnames)
    return summ


def verdicts(summ, corpus, typical, floor_ok=True):
    pre = "" if floor_ok else "INVALID: "
    v = {}
    if summ["units_multi"] < MIN_UNITS:
        return {"VA": pre + f"UNANSWERABLE (positivity) ON {corpus}" + TAIL}
    c = summ["claim"][typical]
    lo, hi = c.get("SHARE_ci", [c["SHARE"]] * 2)
    if hi <= .10:
        s = f"V_ALIGN SMALL ON {corpus}: ONE-FORMAT SHARE UNDER .10"
    elif lo >= .10:
        s = f"V_ALIGN MATERIAL ON {corpus}: ONE-FORMAT SHARE AT LEAST .10"
    else:
        s = f"V_ALIGN UNRESOLVED ON {corpus}"
    v["VA"] = pre + s + TAIL
    for t, e in summ["per_type"].items():
        if summ["type_units"][t] < MIN_TYPE_UNITS:
            v["LOAD-" + t] = pre + f"UNANSWERABLE (positivity) ON {corpus} FOR {t}" + TAIL
            continue
        lo, hi = e.get("beta_ci", [e["beta"]] * 2)
        if BAND[0] <= lo and hi <= BAND[1]:
            s = f"LOADING OF {t} CONSISTENT WITH THE TAG ON {corpus}"
        elif hi < BAND[0] or lo > BAND[1]:
            s = f"LOADING OF {t} DIFFERS FROM THE TAG ON {corpus}"
        else:
            s = f"LOADING OF {t} NOT RESOLVED ON {corpus}"
        v["LOAD-" + t] = pre + s + TAIL
    return v


def weights(d, T):
    w = np.bincount(d["type"], minlength=T).astype(float)
    return w / w.sum()


def intercepts(d, tnames):
    _, keep, pbar, n = item_easiness(d["item"], d["y"])
    items = np.unique(d["item"][keep])
    ityp = np.zeros(int(d["item"].max()) + 1, dtype=int); ityp[d["item"]] = d["type"]
    lg = np.log(np.clip(pbar[items], .02, .98) / (1 - np.clip(pbar[items], .02, .98)))
    wt = n[items]
    dom = float(np.average(lg, weights=wt))
    out = {}
    for t, nm in enumerate(tnames):
        m = ityp[items] == t
        out[nm] = {"items": int(m.sum()), "B": float(np.average(lg[m], weights=wt[m]) - dom) if m.any() else None,
                   "item_sd": float(np.std(lg[m])) if m.any() else None}
    return out


# ---------------------------------------------------------------------------------------------------------- the floor
WORLDS = {"ALIGNED": {"a": [1, 1, 1, 1], "sigma2": [0, 0, 0, 0]},
          "METHOD": {"a": [.6, 1.0, 1.2, .8], "sigma2": [.5, .5, .5, .5]},
          "REC": {"a": [.8, 1.0, 1.1, .9], "sigma2": [.3, .1, .2, .4]}}


def planted_truth(world, w):
    T = len(w)
    a = np.array(WORLDS[world]["a"], float)[:T]; s2 = np.array(WORLDS[world]["sigma2"], float)[:T]
    C = np.outer(a, a) + np.diag(s2)
    Cw = C @ w
    return {"beta": Cw / np.diag(C), "VM": float(w @ Cw) - Cw ** 2 / np.diag(C), "C": C}


def synth(d, world, seed=0):
    rng = np.random.default_rng(seed)
    T = int(d["type"].max()) + 1
    truth = planted_truth(world, weights(d, T))
    _, keep, pbar, _ = item_easiness(d["item"], d["y"])
    base = np.log(np.clip(pbar, .03, .97) / (1 - np.clip(pbar, .03, .97)))[d["item"]]
    U = int(d["unit"].max()) + 1
    eta = rng.multivariate_normal(np.zeros(T), truth["C"], size=U)
    g = d["unit"].astype(np.int64) * (int(d["testlet"].max()) + 1) + d["testlet"]
    gu, gi = np.unique(g, return_inverse=True)
    tl = rng.normal(0, .6, len(gu))[gi]
    lin = base + eta[d["unit"], d["type"]] + tl
    y = (rng.random(len(lin)) < 1 / (1 + np.exp(-lin))).astype(np.int8)
    return {**d, "y": y}, truth


def calibrate(d, tnames, seed=1):
    """The estimator's first-order scale on this corpus's own design: K[t, s] = recovered / planted C_ts in the CAL
    world (a = 1, sigma2 = 0, testlets on, seed 1). Real and floor reads divide C by K; the floor worlds (seed 0) then
    check that the corrected estimator recovers other plants."""
    T = len(tnames)
    sd, truth = synth(d, "ALIGNED", seed=seed)
    ps = pair_sums(sd)
    res = estimate(ps, weights(sd, T), T, boot=False, kc_split=False)
    return (res["C"] / truth["C"]).tolist()


def run_world(d, tnames, world, K, exclude_testlet=True, boot=True):
    T = len(tnames)
    sd, truth = synth(d, world)
    w = weights(sd, T)
    ps = pair_sums(sd, exclude_testlet)
    res = estimate(ps, w, T, boot=boot, kc_split=False, K=K)
    summ = summarise(res, ps, w, tnames)
    typical = tnames[int(np.argmax(w))]
    return {"world": world, "planted": WORLDS[world], "truth": {"beta": truth["beta"].tolist(), "VM": truth["VM"].tolist()},
            "summary": summ, "typical": typical, "verdicts": verdicts(summ, "FLOOR", typical)}


def fl_aligned(W):
    v = W["verdicts"]
    return v["VA"].startswith("V_ALIGN SMALL") and not any("DIFFERS" in s for k, s in v.items() if k.startswith("LOAD"))


def fl_method(W):
    return W["verdicts"]["VA"].startswith("V_ALIGN MATERIAL")


def fl_rec(W):
    ok = True
    for t, nm in enumerate(W["summary"]["per_type"]):
        e = W["summary"]["per_type"][nm]
        ok &= abs(e["beta"] - W["truth"]["beta"][t]) <= .15
        vm = W["truth"]["VM"][t]
        ok &= .5 * vm <= e["VM"] <= 1.5 * vm
    return bool(ok)


def fl_testlet_vm(W, tol=.05):
    """VM recovered near the ALIGNED world's 0 (|VM| <= tol for every type). Read on the world WITH the exclusion it
    must pass; on the world read WITHOUT it, it must fail (FL-TESTLET)."""
    return all(abs(e["VM"]) <= tol for e in W["summary"]["per_type"].values())


def _mut(W, **kw):
    X = json.loads(json.dumps(W, default=float))
    for path, val in kw.items():
        cur = X
        keys = path.split("__")
        for k in keys[:-1]:
            cur = cur[k]
        cur[keys[-1]] = val
    return X


def floor(corpus="edmcup"):
    import feasibility as F
    OUT.mkdir(exist_ok=True)
    d = load(corpus)
    tnames = [str(x) for x in d.pop("tnames")]
    K = calibrate(d, tnames)
    (OUT / f"calib-{corpus}.json").write_text(json.dumps({"K": K, "types": tnames}, indent=1) + "\n")
    W = {n: run_world(d, tnames, n, K) for n in WORLDS}
    W_nox = run_world(d, tnames, "ALIGNED", K, exclude_testlet=False, boot=False)
    checks = {"FL-ALIGNED": fl_aligned(W["ALIGNED"]) and fl_testlet_vm(W["ALIGNED"]),
              "FL-METHOD": fl_method(W["METHOD"]), "FL-REC": fl_rec(W["REC"])}
    multipart = len(np.unique(d["testlet"])) < len(np.unique(d["item"]))
    if multipart:
        checks["FL-TESTLET"] = not fl_testlet_vm(W_nox)
    res = {"design": f"{corpus}'s real units, learners, items, types and multipart problems; planted y",
           "worlds": W, "aligned_without_testlet_exclusion": W_nox, "checks": checks, "ok": all(checks.values()),
           "not_applicable": [] if multipart else ["FL-TESTLET: no multipart problems (testlet = item)"]}
    (OUT / f"floor-{corpus}.json").write_text(json.dumps(res, indent=1, default=float, ensure_ascii=False) + "\n")
    print(corpus, checks)
    if corpus != "edmcup":
        return
    reg = F.Registration(__file__)
    note = "synthetic answers on EDM Cup's real design, seed 0 of this script; EDM Cup is spent (holdout.yaml)"
    shp = lambda n: W[n]["summary"]["claim"][W[n]["typical"]]["SHARE_ci"]  # noqa: E731
    vs = reg.verdict("VA-SMALL", "V_ALIGN SMALL ON X: ONE-FORMAT SHARE UNDER .10" + TAIL,
                     "V_ALIGN UNRESOLVED ON X" + TAIL, [F.le("SHARE_UB", .10)])
    vm_ = reg.verdict("VA-MATERIAL", "V_ALIGN MATERIAL ON X: ONE-FORMAT SHARE AT LEAST .10" + TAIL,
                      "V_ALIGN UNRESOLVED ON X" + TAIL, [F.ge("SHARE_LB", .10)])
    for n in WORLDS:
        lo, hi = shp(n)
        vs.arm(n, {"SHARE_UB": (hi, hi)}, F.plant(seeds=[0], setting=f"world {n} {WORLDS[n]}",
                                                   planted_pass_world=(n == "ALIGNED"), note=note))
        vm_.arm(n, {"SHARE_LB": (lo, lo)}, F.plant(seeds=[0], setting=f"world {n} {WORLDS[n]}",
                                                    planted_pass_world=(n == "METHOD"), note=note))
    vs.floor_world("pass", "ALIGNED", {"SHARE_UB": shp("ALIGNED")[1]}, F.plant(seeds=[0], setting="ALIGNED", note=note))
    vs.floor_world("null", "METHOD", {"SHARE_UB": shp("METHOD")[1]}, F.plant(seeds=[0], setting="METHOD", note=note))
    vm_.floor_world("pass", "METHOD", {"SHARE_LB": shp("METHOD")[0]}, F.plant(seeds=[0], setting="METHOD", note=note))
    vm_.floor_world("null", "ALIGNED", {"SHARE_LB": shp("ALIGNED")[0]}, F.plant(seeds=[0], setting="ALIGNED", note=note))
    t0 = tnames[0]
    reg.floor_check("FL-ALIGNED", lambda X: fl_aligned(X) and fl_testlet_vm(X), mutations={
        "VA unresolved": _mut(W["ALIGNED"], verdicts__VA="V_ALIGN UNRESOLVED ON FLOOR" + TAIL),
        "testlet variance left in": W_nox})
    reg.floor_check("FL-METHOD", fl_method, mutations={
        "VA small": _mut(W["METHOD"], verdicts__VA="V_ALIGN SMALL ON FLOOR: ONE-FORMAT SHARE UNDER .10" + TAIL)})
    reg.floor_check("FL-REC", fl_rec, mutations={
        "beta shifted .3": _mut(W["REC"], **{f"summary__per_type__{t0}__beta": W["REC"]["truth"]["beta"][0] + .3}),
        "VM doubled": _mut(W["REC"], **{f"summary__per_type__{t0}__VM": 2 * W["REC"]["truth"]["VM"][0] + .1})})
    reg.floor_check("FL-TESTLET", lambda X: not fl_testlet_vm(X), mutations={"the excluded read": W["ALIGNED"]})
    reg.write()
    brief = {n: {"truth": W[n]["truth"], "beta": {k: (e["beta"], e.get("beta_ci")) for k, e in
                                                   W[n]["summary"]["per_type"].items()},
                 "VM": {k: e["VM"] for k, e in W[n]["summary"]["per_type"].items()},
                 "share_typical": W[n]["summary"]["claim"][W[n]["typical"]]["SHARE_ci"], "verdicts": W[n]["verdicts"]}
             for n in W}
    brief["nox_VM"] = {k: e["VM"] for k, e in W_nox["summary"]["per_type"].items()}
    print(json.dumps({"checks": checks, **brief}, indent=1, default=float, ensure_ascii=False))


def real(corpus):
    fl = json.loads((OUT / f"floor-{corpus}.json").read_text())
    d = load(corpus)
    tnames = [str(x) for x in d.pop("tnames")]
    T = len(tnames)
    w = weights(d, T)
    K = calibrate(d, tnames)
    (OUT / f"calib-{corpus}.json").write_text(json.dumps({"K": K, "types": tnames}, indent=1) + "\n")
    ps = pair_sums(d)
    res = estimate(ps, w, T, K=K)
    summ = summarise(res, ps, w, tnames, intercepts(d, tnames))
    typical = tnames[int(np.argmax(w))]
    out = {"corpus": corpus, "what": "V_align V1: multivariate G-study with a task-type facet on same-occasion pairs",
           "coder": "type: platform answer-format field; KC: author tags; no human reference; no model coding",
           "learners": int(len(np.unique(ps["learner"]))), "typical": typical, "z": Z, "vpost_ref": VPOST_REF,
           "summary": summ, "verdicts": verdicts(summ, corpus, typical, fl["ok"]), "floor_ok": fl["ok"]}
    (OUT / f"real-{corpus}.json").write_text(json.dumps(out, indent=1, default=float, ensure_ascii=False) + "\n")
    print(json.dumps({k: out[k] for k in ("learners", "typical", "verdicts")}, indent=1, ensure_ascii=False))
    for t, e in summ["per_type"].items():
        c = summ["claim"][t]
        print(f"{t:5s} w {summ['weights'][t]:.3f} a {e['a']:.3f} {e.get('a_ci')} sig2 {e['sigma2']:.3f} "
              f"beta {e['beta']:.3f} {e.get('beta_ci')} VM {e['VM']:.3f} tau2 {c['tau2_beta']:.3f} "
              f"VALIGN {c['VALIGN']:.3f} {c.get('VALIGN_ci')} share {c['SHARE']:.3f} {c.get('SHARE_ci')}")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "prep":
        prep(sys.argv[2])
    elif cmd == "floor":
        floor(sys.argv[2] if len(sys.argv) > 2 else "edmcup")
    elif cmd == "real":
        real(sys.argv[2])
