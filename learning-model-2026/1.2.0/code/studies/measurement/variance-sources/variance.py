"""PRE-REGISTERED: how much of whether a learner answers correctly is the learner, the content, the
assessment conditions, and the environment?

A generalizability-theory question (Cronbach et al. 1972; Shavelson & Webb 1991) asked of platform
logs: split the variation in single answers into facets and group the facets into the four sources
the programme asks about. Written 2026-09-27; no statistic below has been computed.

MODEL. Logistic, with each facet a random effect (normal, its own variance) and a few fixed
covariates. Fitted as a penalised likelihood whose per-facet penalties are updated by empirical Bayes
(Laplace EM: sigma2 = mean(u^2 + posterior variance of u), the posterior variances being the diagonal
of the inverse Hessian, estimated with 24 Hutchinson probes; iterated to 2% relative change, at most
10 rounds; see CHANGES). Shares are on the latent logit scale:
sigma2_facet / (sum of facet sigma2 + variance of the fixed part + pi^2/3), the last term being the
answer-level residual of the logistic (Nakagawa & Schielzeth 2013). Covariances between facets are
ignored, so shares are approximate. Multi-skill items spread a skill effect 1/k over their k skills.

FACETS AND THE SOURCE EACH BELONGS TO (a facet a corpus does not record is reported ABSENT)
  LEARNER      learner (general ability); learner x skill (skill-specific knowledge);
               practice so far (fixed: log1p prior successes and failures, overall and on the
               item's skills -- e2e.py's U and K) [XES3G5M, ASSISTments; Eedi keeps only the latest
               answer, so not built there]
  CONTENT      item; skill (the corpus's own leaf skill tags)
  CONDITIONS   hour of day; weekday; answer's position in its session (sessions split at gaps > 30
               min; fixed, log1p) and log1p of the gap since the previous answer (fixed)
               [XES3G5M, ASSISTments]; item format, multiple choice vs fill-in (fixed) [XES3G5M];
               occasion = class x quiz, the sitting of one assessment by one class [Eedi]; tutor
               mode (tutor / test / other) [ASSISTments]
  ENVIRONMENT  class (Eedi GroupId, the teacher's class); class assignment (ASSISTments
               assignment_id: one teacher's assignment of one problem set; it merges class with the
               occasion and the problem set). XES3G5M records no class or setting: ABSENT.
  Learners sit in classes, so ENVIRONMENT is the between-class part of the learner and occasion
  effects: it includes how learners were sorted into classes, not only what the class did.

CORPORA AND SAMPLES (learner subsamples keep memory bounded; seeded by sha256 of the learner id)
  Eedi NeurIPS 2020 tasks 1-2 (data_path EEDI_ANSWERS, EEDI_ZIP): learners with hash % 10 == 0.
  XES3G5M (data_path XES_DIR attempts.tsv, questions.json): learners with hash % 4 == 0.
  ASSISTments 2012-13 (data_path ASSIST_DIR / assist_rich.csv): learners with hash % 6 == 0; rows with a skill.
  Hour and weekday in the corpus's local time (XES: UTC+8 from epoch ms; Eedi, ASSISTments: as
  recorded).

OUTPUTS PER CORPUS
  1. sigma2 and latent share of every facet and fixed group; shares summed by source; residual share.
  2. Held-out prediction: 20% of answers held out (row hash); AUC and log loss of the full model,
     of each source alone, and of the full model without each source (penalties fixed at the full
     model's).
  3. Replication: the full fit repeated on the two halves of learners (hash parity); source shares
     from each.
  VERDICT per corpus: the ranking of the four sources by latent share. STABLE if both halves give
  the same ranking of the recorded sources; UNSTABLE otherwise. Also reported: LEARNER / CONTENT,
  the ratio of learner-source to content-source variance.

SYNTHETIC FLOOR (before any real statistic): a crossed and nested world (learners in classes, items
  in skills, occasions = class x quiz, hour effects, a null weekday facet). Each source's summed
  sigma2 must be recovered within 25% (or 0.05) in 3 of 3 seeds (CHANGE 2); otherwise every corpus
  result is reported as UNCALIBRATED. Per facet (reported): within 25%, or 0.05 when the true value is
  below 0.2, and the null facet below 0.02.

LIMITS stated in advance: observational logs; facets are partly confounded (learners chose when to
  practise; teachers chose what to assign); the diagonal Laplace approximation can understate
  variances for binary data with few answers per level; the residual term is by construction large
  and contains moment-to-moment variation no facet here records (attention, mood, guessing).

DIRECTION: symmetric -- no edge enters.

CHANGES (before any real statistic)
  1. The first synthetic floor FAILED with posterior variances taken as 1/(h + 1/sigma2), the
     diagonal of the Hessian: skill (nested in item) came out 0.18-0.25 for a true 0.30, class
     (above learner) 0.14-0.15 for 0.20, learner x skill 0.41 for 0.30. That shortcut ignores the
     posterior correlation of nested facets. Replaced by the diagonal of the inverse Hessian
     (Hutchinson estimate), the textbook Laplace EM update.
  2. With that fix one seed recovered every facet except learner x skill (0.42 for a true 0.30,
     with learner 0.85 for 1.00): with about 1.6 answers per learner-skill cell the split between
     general and skill-specific ability is weakly identified, though their sum (1.27 vs 1.30) is
     right. The verdicts are about SOURCES, so the floor now passes on source sums (each within 25%
     or 0.05); per-facet recovery is still reported, and where it fails the split of a source into
     its facets is reported as uncalibrated. For run time on the real corpora: 8 probes, CG
     tolerance 1e-3 (150 iterations), at most 8 EB rounds, halves warm-started from the full fit
     (3 rounds), and smaller learner samples (Eedi hash % 10, XES3G5M % 4, ASSISTments % 6).
  3. (after the first real run) ASSISTments session times were computed as int64 // 1e9 on a
     timestamp pandas 3 stores in microseconds, so the session split and the gap were in units of
     1,000 s. Fixed with a unit-safe conversion and ASSISTments re-run; the first run's result is
     superseded (Eedi and XES3G5M were unaffected).

    python3 variance.py synthetic | eedi | xes | assist
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from shared.paths import data_path  # noqa: E402

OUT = HERE / "out"
SEED = 20260927 + 41
RESID = math.pi ** 2 / 3
PROBES = 8
CG_RTOL, CG_MAXITER, EB_ROUNDS = 1e-3, 150, 8
SOURCES = ["LEARNER", "CONTENT", "CONDITIONS", "ENVIRONMENT"]


def h(u, mod: int, salt: str = "") -> int:
    return int(hashlib.sha256((salt + str(u)).encode()).hexdigest()[:8], 16) % mod


# ---------------------------------------------------------------- the model

class Model:
    """facets: name -> (source, rows, cols, vals) one-hot-like; fixed: name -> (source, matrix)."""

    def __init__(self, n, facets: dict, fixed: dict):
        self.n = n
        self.names = list(facets)
        self.src = {k: facets[k][0] for k in facets}
        mats, self.slices, off = [], {}, 0
        for k in self.names:
            _, r, c, v = facets[k]
            m = int(c.max()) + 1 if len(c) else 0
            mats.append(sparse.csr_matrix((v, (r, c)), shape=(n, m)))
            self.slices[k] = slice(off, off + m)
            off += m
        self.X = sparse.hstack(mats).tocsr() if mats else sparse.csr_matrix((n, 0))
        self.XT = self.X.T.tocsr()
        self.fnames = list(fixed)
        self.fsrc = {k: fixed[k][0] for k in fixed}
        blocks = [fixed[k][1] for k in self.fnames]
        F = np.column_stack(blocks) if blocks else np.zeros((n, 0))
        self.fmu, self.fsd = F.mean(0), np.where(F.std(0) > 0, F.std(0), 1)
        self.F = np.column_stack([np.ones(n), (F - self.fmu) / self.fsd])
        self.fcols, j = {}, 1
        for k in self.fnames:
            w = fixed[k][1].shape[1]
            self.fcols[k] = slice(j, j + w)
            j += w
        self.p = self.F.shape[1]
        self.sig = {k: 0.5 for k in self.names}

    def lam_vec(self, sig):
        lam = np.zeros(self.X.shape[1])
        for k in self.names:
            lam[self.slices[k]] = 1 / max(sig[k], 1e-6)
        return lam

    def fit(self, y, mask, sig, w0=None, maxiter=300):
        lam = self.lam_vec(sig)
        Xm, Fm, ym = self.X[mask], self.F[mask], y[mask]
        XmT = Xm.T.tocsr()

        def f(w):
            b, u = w[:self.p], w[self.p:]
            eta = Fm @ b + Xm @ u
            loss = np.logaddexp(0, eta).sum() - ym @ eta + 0.5 * (lam * u * u).sum() + 0.5e-6 * (b * b).sum()
            r = 1 / (1 + np.exp(-eta)) - ym
            return loss, np.concatenate([Fm.T @ r + 1e-6 * b, XmT @ r + lam * u])

        w0 = np.zeros(self.p + self.X.shape[1]) if w0 is None else w0
        res = minimize(f, w0, jac=True, method="L-BFGS-B", options={"maxiter": maxiter})
        return res.x, (Xm, XmT, Fm)

    def eb(self, y, mask, rounds=EB_ROUNDS, verbose=True, init=None):
        sig = dict(init or self.sig)
        w = None
        for r in range(rounds):
            w, (Xm, XmT, Fm) = self.fit(y, mask, sig, w)
            eta = Fm @ w[:self.p] + Xm @ w[self.p:]
            pr = 1 / (1 + np.exp(-eta))
            pv = self.post_var_diag(Xm, XmT, Fm, pr * (1 - pr), self.lam_vec(sig), seed=r)
            new = {}
            for k in self.names:
                s = self.slices[k]
                u = w[self.p:][s]
                used = np.asarray(Xm[:, s].sum(0)).ravel() > 0
                new[k] = float(np.mean(u[used] ** 2 + pv[s][used])) if used.any() else 0.0
            ch = max(abs(new[k] - sig[k]) / max(sig[k], 1e-3) for k in self.names) if self.names else 0
            sig = new
            if verbose:
                print(f"   round {r}: " + ", ".join(f"{k} {v:.3f}" for k, v in sig.items()), flush=True)
            if ch < 0.02:
                break
        w, _ = self.fit(y, mask, sig, w)
        self.sig, self.w = sig, w
        return sig, w

    def post_var_diag(self, Xm, XmT, Fm, W, lam, seed=0, probes=None):
        """Diagonal of the inverse Hessian over the random effects, by Hutchinson probes and
        Jacobi-preconditioned conjugate gradients. The diagonal-only shortcut 1/(h + lambda)
        ignores the posterior correlation of nested facets and biased them (see CHANGES)."""
        from scipy.sparse.linalg import LinearOperator, cg
        p, m = self.p, Xm.shape[1]
        probes = probes or PROBES

        def hv(v):
            b, u = v[:p], v[p:]
            t = W * (Fm @ b + Xm @ u)
            return np.concatenate([Fm.T @ t + 1e-6 * b, XmT @ t + lam * u])

        diag = np.concatenate([np.einsum("ij,i,ij->j", Fm, W, Fm) + 1e-6, XmT @ W + lam])
        H = LinearOperator((p + m, p + m), matvec=hv)
        M = LinearOperator((p + m, p + m), matvec=lambda v: v / diag)
        rng = np.random.default_rng(SEED + 97 + seed)
        acc = np.zeros(m)
        for _ in range(probes):
            z = rng.choice([-1.0, 1.0], p + m)
            x, _ = cg(H, z, M=M, rtol=CG_RTOL, maxiter=CG_MAXITER)
            acc += (z * x)[p:]
        return np.maximum(acc / probes, 0)

    def fixed_var(self, w, mask):
        out = {}
        for k in self.fnames:
            s = self.fcols[k]
            out[k] = float(np.var(self.F[mask][:, s] @ w[s]))
        return out

    def shares(self, w, mask):
        fv = self.fixed_var(w, mask)
        tot = sum(self.sig.values()) + sum(fv.values()) + RESID
        comp = {k: {"source": self.src[k], "sigma2": self.sig[k], "share": self.sig[k] / tot} for k in self.names}
        comp.update({k: {"source": self.fsrc[k], "variance": fv[k], "share": fv[k] / tot} for k in self.fnames})
        by = {s: sum(c["share"] for c in comp.values() if c["source"] == s) for s in SOURCES}
        return comp, by, RESID / tot

    def predict(self, w, mask, drop=(), keep=None):
        b, u = w[:self.p].copy(), w[self.p:].copy()
        for k in self.names:
            if (keep is not None and self.src[k] not in keep) or self.src[k] in drop:
                u[self.slices[k]] = 0
        for k in self.fnames:
            if (keep is not None and self.fsrc[k] not in keep) or self.fsrc[k] in drop:
                b[self.fcols[k]] = 0
        return 1 / (1 + np.exp(-(self.F[mask] @ b + self.X[mask] @ u)))


def auc(p, y):
    from shared import stats
    r = stats.rank(p)
    n1 = y.sum()
    n0 = len(y) - n1
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def logloss(p, y):
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return float(-(y * np.log(p) + (1 - y) * np.log(1 - p)).mean())


def onehot(codes, weights=None):
    codes = np.asarray(codes)
    ok = codes >= 0
    r = np.nonzero(ok)[0]
    return r, codes[ok], (np.ones(len(r)) if weights is None else np.asarray(weights)[ok])


def multi(lists, index):
    """lists: per row a list of labels -> rows, cols, 1/k weights."""
    rows, cols, vals = [], [], []
    for i, ls in enumerate(lists):
        ls = [index[x] for x in ls if x in index]
        for c in ls:
            rows.append(i)
            cols.append(c)
            vals.append(1 / len(ls))
    return np.array(rows, int), np.array(cols, int), np.array(vals, float)


# ---------------------------------------------------------------- analysis driver

def run(name, n, y, facets, fixed, learner_ids, recorded):
    rng_mask = np.array([h(i, 5, "row") != 0 for i in range(n)])        # 80% fit, 20% held out
    print(f"{name}: {n:,} answers; facets {list(facets)}; fixed {list(fixed)}", flush=True)
    m = Model(n, facets, fixed)
    m.eb(y, rng_mask)
    comp, by, resid = m.shares(m.w, rng_mask)
    ho = ~rng_mask
    yh = y[ho]
    pred = {"full": m.predict(m.w, ho)}
    for s in recorded:
        pred[f"only {s}"] = m.predict(m.w, ho, keep={s})
        pred[f"without {s}"] = m.predict(m.w, ho, drop={s})
    pred["intercept only"] = np.full(ho.sum(), y[rng_mask].mean())
    held = {k: {"auc": auc(v, yh), "logloss": logloss(v, yh)} for k, v in pred.items()}
    halves = {}
    parity = np.array([h(u, 2, "half") for u in learner_ids])
    for hv in (0, 1):
        mk = rng_mask & (parity == hv)
        mh = Model(n, facets, fixed)
        mh.eb(y, mk, rounds=3, verbose=False, init=m.sig)
        halves[str(hv)] = mh.shares(mh.w, mk)[1]
    rank = lambda d: [s for s in sorted(recorded, key=lambda s: -d[s])]
    stable = rank(halves["0"]) == rank(halves["1"])
    res = {"answers": int(n), "learners": int(len(set(learner_ids))), "facets": comp, "by_source": by, "residual_share": resid,
           "recorded_sources": recorded, "absent_sources": [s for s in SOURCES if s not in recorded],
           "ranking": rank(by), "learner_to_content": by["LEARNER"] / by["CONTENT"] if by["CONTENT"] else None,
           "held_out": held, "halves": halves, "verdict": "STABLE" if stable else "UNSTABLE"}
    syn = json.loads((OUT / "synthetic.json").read_text()) if (OUT / "synthetic.json").exists() else {"passes": False}
    if not syn["passes"]:
        res["verdict"] += " (UNCALIBRATED)"
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}-result.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: res[k] for k in ("by_source", "residual_share", "ranking", "verdict", "learner_to_content")}, indent=1))
    print(json.dumps(held, indent=1))


# ---------------------------------------------------------------- synthetic floor

def synthetic() -> dict:
    true = {"learner": 1.0, "class": 0.2, "item": 0.8, "skill": 0.3, "learner_x_skill": 0.3, "occasion": 0.1, "hour": 0.05, "weekday": 0.0}
    out = {"true": true, "seeds": [], "passes": True}
    for s in range(3):
        rng = np.random.default_rng(SEED + s)
        L, C, I, K, Q, per = 4000, 160, 1000, 50, 20, 80
        cls = rng.integers(0, C, L)
        skill = rng.integers(0, K, I)
        eff = {k: rng.normal(0, math.sqrt(v), size) if v > 0 else np.zeros(size)
               for k, v, size in (("learner", true["learner"], L), ("class", true["class"], C), ("item", true["item"], I),
                                  ("skill", true["skill"], K), ("learner_x_skill", true["learner_x_skill"], L * K),
                                  ("occasion", true["occasion"], C * Q), ("hour", true["hour"], 24), ("weekday", true["weekday"], 7))}
        n = L * per
        lr = np.repeat(np.arange(L), per)
        it = rng.integers(0, I, n)
        qz = rng.integers(0, Q, n)
        hr = rng.integers(0, 24, n)
        wd = rng.integers(0, 7, n)
        occ = cls[lr] * Q + qz
        lxs = lr * K + skill[it]
        eta = (0.3 + eff["learner"][lr] + eff["class"][cls[lr]] + eff["item"][it] + eff["skill"][skill[it]]
               + eff["learner_x_skill"][lxs] + eff["occasion"][occ] + eff["hour"][hr] + eff["weekday"][wd])
        y = (rng.random(n) < 1 / (1 + np.exp(-eta))).astype(float)
        lxs_c = pd.factorize(lxs)[0]
        occ_c = pd.factorize(occ)[0]
        facets = {"learner": ("LEARNER", *onehot(lr)), "learner_x_skill": ("LEARNER", *onehot(lxs_c)),
                  "item": ("CONTENT", *onehot(it)), "skill": ("CONTENT", *onehot(skill[it])),
                  "occasion": ("CONDITIONS", *onehot(occ_c)), "hour": ("CONDITIONS", *onehot(hr)),
                  "weekday": ("CONDITIONS", *onehot(wd)), "class": ("ENVIRONMENT", *onehot(cls[lr]))}
        m = Model(n, facets, {})
        sig, _ = m.eb(y, np.ones(n, bool), verbose=False)
        ok = {}
        for k, v in true.items():
            if v == 0:
                ok[k] = sig[k] < 0.02
            elif v < 0.2:
                ok[k] = abs(sig[k] - v) <= 0.05
            else:
                ok[k] = abs(sig[k] - v) <= 0.25 * v
        src_true = {c: sum(true[k] for k in true if facets[k][0] == c) for c in SOURCES}
        src_est = {c: sum(sig[k] for k in true if facets[k][0] == c) for c in SOURCES}
        src_ok = {c: abs(src_est[c] - src_true[c]) <= max(0.25 * src_true[c], 0.05) for c in SOURCES}
        out["seeds"].append({"estimated": sig, "facet_ok": ok, "source_true": src_true, "source_est": src_est, "source_ok": src_ok})
        out["passes"] &= all(src_ok.values())
        out["facets_all_ok"] = out.get("facets_all_ok", True) and all(ok.values())
        print(f"seed {s}: " + ", ".join(f"{k} {sig[k]:.3f}{'' if ok[k] else ' X'}" for k in true)
              + " | sources " + ", ".join(f"{c} {src_est[c]:.2f}/{src_true[c]:.2f}{'' if src_ok[c] else ' X'}" for c in SOURCES), flush=True)
    OUT.mkdir(exist_ok=True)
    (OUT / "synthetic.json").write_text(json.dumps(out, indent=1) + "\n")
    print("FLOOR", "PASSES" if out["passes"] else "FAILS")
    return out


# ---------------------------------------------------------------- corpora

def practice(learner, skills_per_row, y):
    """U: log1p prior successes/failures overall; K: mean over the row's skills of the same. Rows in time order within learner."""
    n = len(y)
    U = np.zeros((n, 2))
    K = np.zeros((n, 2))
    last = None
    for i in range(n):
        if learner[i] != last:
            last, ts, tf, st = learner[i], 0, 0, {}
        U[i] = (math.log1p(ts), math.log1p(tf))
        ks = skills_per_row[i]
        if ks:
            K[i] = (sum(math.log1p(st.get(k, (0, 0))[0]) for k in ks) / len(ks),
                    sum(math.log1p(st.get(k, (0, 0))[1]) for k in ks) / len(ks))
        for k in ks:
            a, b = st.get(k, (0, 0))
            st[k] = (a + 1, b) if y[i] else (a, b + 1)
        ts, tf = (ts + 1, tf) if y[i] else (ts, tf + 1)
    return U, K


def sessions(learner, t_sec):
    n = len(t_sec)
    pos = np.zeros(n)
    gap = np.zeros(n)
    for i in range(1, n):
        if learner[i] == learner[i - 1]:
            g = t_sec[i] - t_sec[i - 1]
            gap[i] = max(g, 0)
            pos[i] = 0 if g > 1800 else pos[i - 1] + 1
    return np.log1p(pos), np.log1p(gap / 60)


def lxs_facet(learner_codes, skill_lists):
    keys, rows, vals = [], [], []
    for i, ks in enumerate(skill_lists):
        for k in ks:
            keys.append(f"{learner_codes[i]}|{k}")
            rows.append(i)
            vals.append(1 / len(ks))
    codes = pd.factorize(pd.Series(keys))[0]
    return np.array(rows, int), codes, np.array(vals, float)


def eedi():
    import ast
    import csv
    import io
    import zipfile
    z = zipfile.ZipFile(data_path("EEDI_ZIP"))
    level = {}
    with z.open("data/metadata/subject_metadata.csv") as f:
        for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
            level[int(r["SubjectId"])] = int(r["Level"])
    leaves = {}
    with z.open("data/metadata/question_metadata_task_1_2.csv") as f:
        for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")):
            leaves[int(r["QuestionId"])] = [t for t in ast.literal_eval(r["SubjectId"]) if level.get(t) == 3]
    a = pd.read_csv(data_path("EEDI_ANSWERS"), sep="\t", usecols=["UserId", "QuestionId", "IsCorrect", "DateAnswered", "GroupId", "QuizId"])
    a = a[[h(u, 10) == 0 for u in a.UserId.to_numpy()]].reset_index(drop=True)
    t = pd.to_datetime(a.DateAnswered)
    lc = pd.factorize(a.UserId)[0]
    sk = [leaves.get(q, []) for q in a.QuestionId.to_numpy()]
    skidx = {k: i for i, k in enumerate(sorted({k for s in sk for k in s}))}
    facets = {"learner": ("LEARNER", *onehot(lc)), "learner_x_skill": ("LEARNER", *lxs_facet(lc, sk)),
              "item": ("CONTENT", *onehot(pd.factorize(a.QuestionId)[0])), "skill": ("CONTENT", *multi(sk, skidx)),
              "occasion": ("CONDITIONS", *onehot(pd.factorize(a.GroupId.astype(str) + "|" + a.QuizId.astype(str))[0])),
              "hour": ("CONDITIONS", *onehot(t.dt.hour.to_numpy())), "weekday": ("CONDITIONS", *onehot(t.dt.weekday.to_numpy())),
              "class": ("ENVIRONMENT", *onehot(pd.factorize(a.GroupId)[0]))}
    run("eedi", len(a), a.IsCorrect.to_numpy().astype(float), facets, {}, a.UserId.to_numpy(),
        ["LEARNER", "CONTENT", "CONDITIONS", "ENVIRONMENT"])


def xes():
    a = pd.read_csv(data_path("XES_DIR") / "attempts.tsv", sep="\t", header=None, names=["uid", "q", "c", "res", "t"],
                    dtype={"uid": str, "q": str, "c": str})
    a = a[[h(u, 4) == 0 for u in a.uid.to_numpy()]]
    a = a.reset_index().sort_values(["uid", "t", "index"]).reset_index(drop=True)
    qs = json.loads((data_path("XES_DIR") / "XES3G5M/metadata/questions.json").read_text())
    y = a.res.to_numpy().astype(float)
    lc = pd.factorize(a.uid)[0]
    sk = [str(c).split("_") for c in a.c.to_numpy()]
    skidx = {k: i for i, k in enumerate(sorted({k for s in sk for k in s}))}
    U, K = practice(lc, sk, y)
    ts = a.t.to_numpy() / 1000
    pos, gap = sessions(lc, ts)
    local = pd.to_datetime(a.t, unit="ms") + pd.Timedelta(hours=8)
    mc = np.array([[1.0 if qs.get(q, {}).get("type") == "单选" else 0.0] for q in a.q.to_numpy()])
    facets = {"learner": ("LEARNER", *onehot(lc)), "learner_x_skill": ("LEARNER", *lxs_facet(lc, sk)),
              "item": ("CONTENT", *onehot(pd.factorize(a.q)[0])), "skill": ("CONTENT", *multi(sk, skidx)),
              "hour": ("CONDITIONS", *onehot(local.dt.hour.to_numpy())), "weekday": ("CONDITIONS", *onehot(local.dt.weekday.to_numpy()))}
    fixed = {"practice": ("LEARNER", np.column_stack([U, K])), "session": ("CONDITIONS", np.column_stack([pos, gap])),
             "format": ("CONDITIONS", mc)}
    run("xes", len(a), y, facets, fixed, a.uid.to_numpy(), ["LEARNER", "CONTENT", "CONDITIONS"])


def assist():
    a = pd.read_csv(data_path("ASSIST_DIR") / "assist_rich.csv", usecols=["user_id", "skill_id", "problem_id", "assignment_id", "start_time", "correct", "tutor_mode"])
    a = a[a.skill_id.notna() & a.correct.isin([0, 1])]
    a = a[[h(u, 6) == 0 for u in a.user_id.to_numpy()]]
    a["ts"] = pd.to_datetime(a.start_time, format="ISO8601")      # some rows carry fractional seconds
    a = a.sort_values(["user_id", "ts"], kind="stable").reset_index(drop=True)
    y = a.correct.to_numpy().astype(float)
    lc = pd.factorize(a.user_id)[0]
    sk = [[str(int(s))] for s in a.skill_id.to_numpy()]
    skidx = {k: i for i, k in enumerate(sorted({s[0] for s in sk}))}
    U, K = practice(lc, sk, y)
    secs = (a.ts - pd.Timestamp("1970-01-01")).dt.total_seconds()   # unit-safe: pandas 3 stores microseconds
    pos, gap = sessions(lc, secs.to_numpy())
    mode = a.tutor_mode.fillna("other").astype(str).where(a.tutor_mode.isin(["tutor", "test"]), "other")
    facets = {"learner": ("LEARNER", *onehot(lc)), "learner_x_skill": ("LEARNER", *lxs_facet(lc, sk)),
              "item": ("CONTENT", *onehot(pd.factorize(a.problem_id)[0])), "skill": ("CONTENT", *multi(sk, skidx)),
              "hour": ("CONDITIONS", *onehot(a.ts.dt.hour.to_numpy())), "weekday": ("CONDITIONS", *onehot(a.ts.dt.weekday.to_numpy())),
              "tutor_mode": ("CONDITIONS", *onehot(pd.factorize(mode)[0])),
              "class_assignment": ("ENVIRONMENT", *onehot(pd.factorize(a.assignment_id)[0]))}
    fixed = {"practice": ("LEARNER", np.column_stack([U, K])), "session": ("CONDITIONS", np.column_stack([pos, gap]))}
    run("assist", len(a), y, facets, fixed, a.user_id.to_numpy(), ["LEARNER", "CONTENT", "CONDITIONS", "ENVIRONMENT"])


if __name__ == "__main__":
    {"synthetic": synthetic, "eedi": eedi, "xes": xes, "assist": assist}[sys.argv[1]]()
