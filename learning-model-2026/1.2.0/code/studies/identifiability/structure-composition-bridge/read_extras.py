"""(h8d) corpus arm: the reported extras of the reading, committed with the floor and BEFORE the corpus outcome is
streamed (coordinator triage, 18 Dec; KTL-BACKLOG-STRATEGY-2026-12-18 row (h8d)). None of them is a verdict; the
registered verdicts are sc_bridge.py's.

(1) DECISION RELEVANCE (triage (b)). E3 issues a claim about a combination from its components, the conjunctive
    (AND-gate) prediction. On every probe (first attempt at an unseen skill set), arm AND is P0 = sigmoid(x_m), x_m the
    amendment-1 composed prediction from the learner model's component states at that attempt; arm STRUCTURE is
    P1 = sigmoid(x_m + S2A), the same with the reading's structure term (the first-attempt deficit). Reported: the share
    and count of probes whose predicted-correct claim (P >= .5) differs, whose readiness claim (P >= .8: ready for
    the combination) differs, and whose |dP| > .05; and the same
    per learner (learners with at least one flipped readiness claim).
(2) LEARNERS BELOW m. The parent's floor passed at m = 4 unseen combinations per learner and the map's cell is separable
    only there (R1b/R1c). Learners with fewer than 4 probes are individually UNANSWERABLE (reported as a count, not a
    null). The primary statistics recomputed on the learners with at least 4 probes are reported beside the registered
    population reading as a sensitivity; the registered reading decides.
Reads `kddcup2010-bridge0809` half A only through the arrays bridge_stream.py wrote (scratchpad)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sc_bridge as B  # noqa: E402

M = 4


def composed(lay, der, y):
    """x_m on probes exactly as statistics_amended computes it; returns (xm, y on probes, learner on probes)."""
    learner, ks, size, mem = lay
    keep = der["keep"]
    L, KS, kind = learner[keep], ks[keep], der["kind"][keep]
    fs, fp = B._afm_feats(L, KS, size, mem, kind, der["K"])
    y = np.asarray(y, float)
    uL, li = np.unique(L, return_inverse=True)
    sg = kind == 0
    a, b, g = B.fit_afm(li[sg], mem[KS[sg], 0], fs[sg], y[sg], len(uL), der["K"])
    idx = np.flatnonzero(kind == 1)
    lq = np.zeros(len(idx))
    for j in range(mem.shape[1]):
        m = mem[KS[idx], j]
        eta = a[li[idx]] + b[np.maximum(m, 0)] + g * fp[idx, j]
        lq += np.where(m >= 0, -np.log1p(np.exp(-eta)), 0.0)
    q = np.clip(np.exp(lq), 1e-9, 1 - 1e-9)
    return np.log(q / (1 - q)), y[kind == 1], L[kind == 1]


def decision_relevance(xm, lp, c):
    p0 = 1 / (1 + np.exp(-xm))
    p1 = 1 / (1 + np.exp(-(xm + c)))
    f5, f8 = (p0 >= .5) != (p1 >= .5), (p0 >= .8) != (p1 >= .8)
    lu = np.unique(lp)
    return {"probes": int(len(xm)), "S2A_used": float(c),
            "claim_P>=.5_differs": {"count": int(f5.sum()), "share": float(f5.mean())},
            "readiness_P>=.8_differs": {"count": int(f8.sum()), "share": float(f8.mean())},
            "abs_dP>.05": {"count": int((np.abs(p1 - p0) > .05).sum()), "share": float(np.mean(np.abs(p1 - p0) > .05))},
            "mean_abs_dP": float(np.mean(np.abs(p1 - p0))),
            "learners": int(len(lu)), "learners_with_a_flipped_readiness_claim": int(len(np.unique(lp[f8])))}


def run(y_full):
    lay = B.load_layout()
    der = B.derive(*lay)
    learner = lay[0]
    yk = y_full[der["keep"]]
    main = B.statistics_amended(lay, der, yk)
    xm, yp, lp = composed(lay, der, yk)
    out = {"decision_relevance": decision_relevance(xm, lp, main["S2A"])}
    probes = np.bincount(learner[der["kind"] == 1], minlength=learner.max() + 1)
    ge = np.flatnonzero(probes >= M)
    analysis = np.unique(learner[der["keep"]])
    out["below_m"] = {"m": M, "analysis_learners": int(len(analysis)), "learners_ge_m": int(len(ge)),
                      "learners_below_m_UNANSWERABLE": int(len(analysis) - len(ge))}
    der2 = dict(der, keep=der["keep"] & np.isin(learner, ge))
    s2 = B.statistics_amended(lay, der2, y_full[der2["keep"]])
    out["sensitivity_ge_m"] = {k: s2[k] for k in ("S1A", "S1A_LO", "S1A_HI", "S2A", "S2A_LO", "S2A_HI", "LR3A",
                                                  "n_hatA", "JUMP_A", "CONT_A", "verdict_A", "n_probes_A")}
    return out


if __name__ == "__main__":
    y = np.load(B.STORE / "y.npy").astype(np.int64)
    print(json.dumps(run(y), indent=1, default=float))
