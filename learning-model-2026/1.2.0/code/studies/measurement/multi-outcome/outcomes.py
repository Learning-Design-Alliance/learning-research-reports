"""
How much of when learners stop goes with the problem in front of them, on ASSISTments 2012-13? LearnerSim's mechanism record
cites two shares: the problem template's share of session ends and of leaving an assignment.

THIS IS A CUT-DOWN COPY of one study's script. It computes the shares for those two outcomes and nothing else. The study's
other outcomes and measures, its other dataset, its checks and its registration were removed; the study itself is not
published.

DATA. ASSISTments 2012-13 with predictions, the provider's zip in the scratch folder; a sample of learners by a hash. The
columns of predicted affect are not read. The data may not be redistributed; only aggregates are written.
OUTCOMES. session_last: no later row by the learner within the session gap. assign_exit: the learner's last main problem on
the assignment, whether it was finished or not.
MODEL. The logistic random-effects model of variance-sources/variance.py, with the variances updated by MacKay's fixed point;
a share is a facet's variance over the total on the latent scale.

    python3 outcomes.py          # out/assist-session_last.json, out/assist-assign_exit.json
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent / "variance-sources"))
from shared.paths import scratch_root  # noqa: E402
from variance import Model, onehot, multi, lxs_facet, practice  # noqa: E402

OUT = HERE / "out"
MOD = 4
CSV = "2012-2013-data-with-predictions-4-final.csv"
OUTCOMES = ("session_last", "assign_exit")
EPOCH = pd.Timestamp("2012-01-01")
EB_ROUNDS, EB_TOL = 25, 0.02


def h(u, mod: int, salt: str = "") -> int:
    return int(hashlib.sha256((salt + str(u)).encode()).hexdigest()[:8], 16) % mod


def zpath() -> Path:
    return scratch_root() / "assist2012.zip"


def fixed_point(m, w, pv, Xm, sig):
    """MacKay's evidence fixed point: sigma2_k = sum(u^2) / gamma_k, gamma_k = n_k - sum(pv_k) / sigma2_k.

    Same fixed point as the EM update variance.py uses, sigma2_k = mean(u^2 + pv_k), but EM moves a
    weakly identified facet by a few per cent per round and had not converged after 8 rounds on the real
    data. pv is the posterior variance of each random effect. Takes the EM step when gamma_k
    is under 5% of the facet's levels (a facet shrunk almost entirely, where the ratio is noise), and
    moves half-way in log space."""
    new, gam = {}, {}
    for k in m.names:
        s = m.slices[k]
        u = w[m.p:][s]
        used = np.asarray(Xm[:, s].sum(0)).ravel() != 0
        if not used.any():
            new[k], gam[k] = 0.0, 0.0
            continue
        nk, ss, sp = used.sum(), float((u[used] ** 2).sum()), float(pv[s][used].sum())
        g = nk - sp / max(sig[k], 1e-8)
        gam[k] = max(g, 0.0)
        step = ss / g if g > 0.05 * nk else (ss + sp) / nk
        # half-step in log space: the undamped map oscillated on the nested teacher/school ridge
        new[k] = math.sqrt(max(sig[k], 1e-8) * max(step, 1e-8))
    return new, gam


def change(new, old):
    return max([abs(new[k] - old[k]) / max(old[k], 0.01) for k in new] or [0.0])   # facets under 0.01 barely move a share


class LogitModel(Model):
    """variance.py's Model (same penalised likelihood, Laplace posterior variances by Hutchinson probes)
    with the fixed-point variance update and a convergence record."""

    def eb(self, y, mask, rounds=EB_ROUNDS, verbose=True, init=None):
        sig = dict(init or self.sig)
        w, self.eb_change, self.eb_rounds = None, None, 0
        for r in range(rounds):
            w, (Xm, XmT, Fm) = self.fit(y, mask, sig, w)
            pr = 1 / (1 + np.exp(-(Fm @ w[:self.p] + Xm @ w[self.p:])))
            pv = self.post_var_diag(Xm, XmT, Fm, pr * (1 - pr), self.lam_vec(sig), seed=0)   # same probes every round: a deterministic fixed point
            new, _ = fixed_point(self, w, pv, Xm, sig)
            self.eb_change, self.eb_rounds = change(new, sig), r + 1
            sig = new
            if verbose:
                print(f"   round {r}: " + ", ".join(f"{k} {v:.3f}" for k, v in sig.items()), flush=True)
            if self.eb_change < EB_TOL:
                break
        w, _ = self.fit(y, mask, sig, w)
        self.sig, self.w = sig, w
        return sig, w


def shares(m, mask):
    fv = m.fixed_var(m.w, mask)
    resid = math.pi ** 2 / 3
    tot = sum(m.sig.values()) + sum(fv.values()) + resid
    comp = {k: {"source": m.src[k], "sigma2": m.sig[k], "share": m.sig[k] / tot} for k in m.names}
    comp.update({k: {"source": m.fsrc[k], "variance": fv[k], "share": fv[k] / tot} for k in m.fnames})
    return comp, resid / tot


COLS = ["problem_log_id", "skill_id", "problem_id", "user_id", "assignment_id", "start_time", "end_time",
        "problem_type", "original", "correct", "bottom_hint", "hint_count", "ms_first_response", "tutor_mode",
        "sequence_id", "student_class_id", "position", "type", "teacher_id", "school_id", "template_id"]


def load_assist() -> pd.DataFrame:
    sel, parts = {}, []
    with zipfile.ZipFile(zpath()) as z:
        for i, c in enumerate(pd.read_csv(z.open(CSV), usecols=COLS, chunksize=500_000)):
            u = c.user_id.to_numpy()
            for x in np.unique(u):
                if x not in sel:
                    sel[x] = h(x, MOD, "mo") == 0
            c = c[np.array([sel[x] for x in u])].copy()
            st = pd.to_datetime(c.start_time, format="ISO8601")
            en = pd.to_datetime(c.end_time, format="ISO8601", errors="coerce")
            c["t0"] = (st - EPOCH).dt.total_seconds()        # unit-safe: pandas 3 parses to microseconds
            c["t1"] = (en - EPOCH).dt.total_seconds()
            c["hour"] = st.dt.hour.astype(np.int8)
            c["weekday"] = st.dt.weekday.astype(np.int8)
            c = c.drop(columns=["start_time", "end_time"])
            parts.append(c)
            print(f"  chunk {i}: kept {len(c):,}", flush=True)
    a = pd.concat(parts, ignore_index=True)
    return a.sort_values(["user_id", "t0", "problem_log_id"], kind="stable").reset_index(drop=True)


def derive(a: pd.DataFrame) -> pd.DataFrame:
    """Sessions and attrition on all rows, tool use on main problems; returns the analysis rows."""
    u = a.user_id.to_numpy()
    t0 = a.t0.to_numpy()
    end = np.fmax(t0, a.t1.to_numpy())
    same_prev = np.r_[False, u[1:] == u[:-1]]
    idle = np.where(same_prev, t0 - np.r_[np.nan, end[:-1]], np.nan)
    brk = ~same_prev | (idle > 1800)
    sess = np.cumsum(brk)
    a["sess_pos"] = pd.Series(sess).groupby(sess).cumcount().to_numpy()
    a["idle_min"] = np.where(same_prev, np.maximum(np.nan_to_num(idle), 0), 0) / 60
    a["session_last"] = np.r_[brk[1:], True].astype(float)
    main = a[a.original == 1].copy()
    g = main.groupby("user_id", sort=False)
    main["prev_hint"] = g.hint_count.shift(1).fillna(0).gt(0).astype(float)
    main["prev_bottom"] = g.bottom_hint.shift(1).fillna(0).eq(1).astype(float)
    main["c01"] = (main.correct == 1).astype(float)
    ga = main.groupby(["user_id", "assignment_id"], sort=False)
    main["assign_exit"] = (ga.cumcount(ascending=False) == 0).astype(float)
    b = main[main.skill_id.notna() & (main.problem_type != "open_response")].reset_index(drop=True)
    return b


def dummies(series, ref):
    d = pd.get_dummies(series.astype(str)).astype(float)
    return d.drop(columns=[ref]).to_numpy() if ref in d else d.to_numpy()


def assist_design(b: pd.DataFrame):
    lc = pd.factorize(b.user_id)[0]
    sk = [[str(int(s))] for s in b.skill_id.to_numpy()]
    skidx = {k: i for i, k in enumerate(sorted({s[0] for s in sk}))}
    U, K = practice(lc, sk, b.c01.to_numpy())
    code = lambda col: pd.factorize(b[col].where(b[col] >= 0))[0]
    stype = b.type.where(b.type.isin(["MasterySection", "LinearSection", "RandomChildOrderSection"]), "other")
    facets = {"learner": ("LEARNER", *onehot(lc)), "learner_x_skill": ("LEARNER", *lxs_facet(lc, sk)),
              "problem": ("CONTENT", *onehot(code("problem_id"))), "template": ("CONTENT", *onehot(code("template_id"))),
              "skill": ("CONTENT", *multi(sk, skidx)), "problem_set": ("CONTENT", *onehot(code("sequence_id"))),
              "assignment": ("CONDITIONS", *onehot(code("assignment_id"))),
              "hour": ("CONDITIONS", *onehot(b.hour.to_numpy().astype(int))),
              "weekday": ("CONDITIONS", *onehot(b.weekday.to_numpy().astype(int))),
              "class": ("ENVIRONMENT", *onehot(code("student_class_id"))), "teacher": ("ENVIRONMENT", *onehot(code("teacher_id"))),
              "school": ("ENVIRONMENT", *onehot(code("school_id")))}
    fixed = {"practice": ("LEARNER", np.column_stack([U, K])),
             "format": ("CONTENT", dummies(b.problem_type, "algebra")),
             "tutor_mode": ("CONDITIONS", (b.tutor_mode == "test").to_numpy().astype(float)[:, None]),
             "section_type": ("CONDITIONS", dummies(stype, "LinearSection")),
             "session": ("CONDITIONS", np.column_stack([np.log1p(b.sess_pos.to_numpy()), np.log1p(b.idle_min.to_numpy())])),
             "list_position": ("CONDITIONS", np.log1p(b.position.clip(lower=0).to_numpy().astype(float))[:, None]),
             "tool": ("TOOL", b[["prev_hint", "prev_bottom"]].to_numpy())}
    return facets, fixed


def decompose(name, y, facets, fixed, rowkeys):
    """The fit on all rows but one in 5 (which the study kept for a held-out check) and its shares."""
    fitm = np.array([h(r, 5, "row") != 0 for r in rowkeys])
    m = LogitModel(len(y), facets, fixed)
    m.eb(y, fitm)
    comp, resid = shares(m, fitm)
    return {"outcome": name, "rows_fitted": int(fitm.sum()), "facets": comp, "residual_share": resid,
            "template_share": comp["template"]["share"], "eb": {"rounds": m.eb_rounds, "last_change": m.eb_change}}


def main():
    b = derive(load_assist())
    facets, fixed = assist_design(b)
    OUT.mkdir(exist_ok=True)
    for name in OUTCOMES:
        res = decompose(name, b[name].to_numpy(), facets, fixed, b.problem_log_id.to_numpy())
        (OUT / f"assist-{name}.json").write_text(json.dumps(res, indent=1) + "\n")
        print(name, "template share", round(res["template_share"], 3), flush=True)


if __name__ == "__main__":
    main()
