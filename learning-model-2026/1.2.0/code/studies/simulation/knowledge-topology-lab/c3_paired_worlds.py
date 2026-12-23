"""KTL observability map, calibration row C3: the paired-worlds tie, from exact laws (18 Dec 2026).

Reads no corpus and runs no simulation. studies/identifiability/paired-worlds/ (bdbf6a1347) found, on simulated
LearnerSim 948b067 worlds (n 1500, seeds 0 and 1, spent), that a learning curve on three repeated items ties a world
with half the durable practice gain (G_PRACTICE x .5) and a stronger item trace (MEM_DUR 2.0 against .3), while 17
delayed new items separate them. That is a screen reading on sampled runs. This script states the tie as an exact
property of LearnerSim's own closed-form attempt and update rules, reduced to one component.

THE CORE MODEL ("LS-core", every formula and constant from LearnerSim 948b067 model/world.py at the release base):
  response   eta = ability(theta) - d_i + MEM_FAST exp(-lag/MEM_FAST_DAYS) + m R(S_i, age)
             ability(theta) = 1.6 ln(theta/.6); R(S, t) = (1 + FSRS_F t/S)^-FSRS_C for S > 0, else 0
             p = known(theta/L) (1 - SLIP) + (1 - known) sigmoid(eta); known(f) = 1/(1 + exp(-12 (f - .75)))
  durable    theta += c G_PRACTICE sigmoid(1.5) B (1 - theta/L); B = (1 + RE_C (1-p))/(1 + RE_C/2) after a success,
             FAIL_LEARN after a failure (constructed response: a success is a recall)
  item trace update_stability: success S <- S0 if S = 0 else S (1 + G_STAB S^-S_EXP (exp(R_EFF (1-p)) - 1));
             failure S <- FAIL_FRAC S; lag and age are 0 within a session and 1 day across sessions
  World A: c 1, m .3 (MEM_DUR at the base). World B: c, m free.
  Left out (stated, not hidden): lessons between sessions (school_day), decay to +7 d (G9, spacing), effort,
  rate and response heterogeneity (rate 1, tau 0), R401 same-day rules, multiple choice, hints. The target is
  theta/L at the end of practice.
  Population: four learner types theta0/L in {.30, .40, .50, .60}, L 1.2, equal weights; the three practice items'
  difficulties are set so the population's first-attempt accuracies are .643, .416, .788 (paired-worlds base, seed 0,
  s1a1-s1a3); every item unseen at the start. Protocol as paired-worlds: four sessions, six attempts each cycling the
  three items; then 17 never-seen new items (difficulties: the practice mean + linspace(-1, 1, 17)), learning off.

PARTS
 1. SYMBOLIC (SymPy). (a) Outside the known state a repeated item's answer depends on (theta, m) only through eta, so
    the single-attempt tie set is the curve m' = m + 1.6 ln(theta/theta')/R: an exact one-parameter tie between
    durable level and item trace. (b) The known gate breaks it: at fixed eta, dp/dtheta = known'(f)(1 - SLIP - q)/L,
    nonzero. (c) On a never-seen item R = 0, so dp/dm = 0 and dp/dtheta > 0 wherever q < 1 - SLIP: the new-item
    channel reads theta alone, monotonically.
 2. EXACT-FINITE. For each world, every one of the 2^24 outcome paths of the 24 practice attempts, for each type, with
    its exact probability (no sampling): exact means and variances of the paired-worlds channels (rep_sessions 4
    statistics, rep_cells 24, new_delayed 1) and of the target. The screen's own rule (shared/feasibility.py
    channel_tie version 1, alpha .05, power .8, n 1500, with simulation noise 0 since the laws are exact) is applied.
    For c = .5 the tie set in m is located on a grid (0 to 4 by .1); the gradient pairs of paired-worlds are read too.

VERDICT RULE (written before the run). C3 reads NOT SEPARABLE AT n 1500 on the learning curve if some m ties c .5
against A under the screen's rule with a target gap >= .08 (the decision margin); and the named design separates if
new_delayed (with rep_sessions) does not tie at that m. If no m ties, C3 reads SEPARABLE AT n 1500 and the simulated
tie is reported as not reproduced by the core.

    python3 c3_paired_worlds.py      # writes out/c3_paired_worlds.json (about 10 minutes on four cores; CHECKPOINT=short)
"""
from __future__ import annotations

import json
import math
import os
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import sympy as sp
from scipy import stats as st
from scipy.optimize import brentq

# LearnerSim 948b067 model/world.py (release base)
SLIP, KN_K, KN_AT = 0.05, 12.0, 0.75
MEM_FAST, MEM_FAST_DAYS, MEM_DUR = 1.2, 1.2, 0.3
FSRS_C, FSRS_F = 0.5, 19 / 81
S0, G_STAB, S_EXP, R_EFF, FAIL_FRAC = 1.0, 3.0, 0.17, 0.8, 0.5
G_PRACTICE, RE_C, FAIL_LEARN = 0.0416837, 1.0, 0.5
EFFORT = 1 / (1 + math.exp(-1.5))
LEARNERSIM = "948b06757c99cd6fa3be7ceb9d2d3d7bbf878a5c"

TYPES = np.array([0.30, 0.40, 0.50, 0.60])
L = 1.2
FIRST = np.array([0.643333, 0.416, 0.788])  # paired-worlds out/paired-worlds.json, seed 0 base, s1a1-s1a3
S_, J_, N_NEW = 4, 6, 17
N, MARGIN, ALPHA, POWER = 1500, 0.08, 0.05, 0.8
PREFIX = 10  # outcome levels enumerated before batching


def known(f):
    return 1 / (1 + np.exp(-KN_K * (f - KN_AT)))


def resp(theta, eta):
    k = known(theta / L)
    return k * (1 - SLIP) + (1 - k) / (1 + np.exp(-eta))


def ability(theta):
    return 1.6 * np.log(np.maximum(theta, 1e-3) / 0.6)


def calibrate_difficulty():
    th = TYPES * L
    return np.array([brentq(lambda d: resp(th, ability(th) - d).mean() - t, -10, 10) for t in FIRST])


def schedule():
    """(item, session, lag_days or None if unseen-so-far is decided by state, age_days) per attempt."""
    out = []
    last = {}
    for s in range(S_):
        for j in range(J_):
            i = j % 3
            lag = None if i not in last else (0 if last[i] == s else s - last[i])
            out.append((i, s, j, lag))
            last[i] = s
    return out


def step(state, i, lag, c, m, d):
    th, S, w = state["th"], state["S"], state["w"]
    eta = ability(th) - d[i]
    if lag is not None:
        eta = eta + MEM_FAST * np.exp(-lag / MEM_FAST_DAYS)
        Si = S[:, i]
        R = np.where(Si > 0, (1 + FSRS_F * lag / np.maximum(Si, 1e-6)) ** -FSRS_C, 0.0)
        eta = eta + m * R
    p = resp(th, eta)
    Si = S[:, i]
    grow = 1 + G_STAB * np.maximum(Si, 1e-6) ** -S_EXP * (np.exp(R_EFF * (1 - p)) - 1)
    S_ok, S_no = S.copy(), S.copy()
    S_ok[:, i] = np.where(Si > 0, Si * grow, S0)
    S_no[:, i] = Si * FAIL_FRAC
    room = np.maximum(0.0, 1 - th / L)
    th_ok = th + c * G_PRACTICE * EFFORT * (1 + RE_C * (1 - p)) / (1 + RE_C / 2) * room
    th_no = th + c * G_PRACTICE * EFFORT * FAIL_LEARN * room
    return p, {"th": np.concatenate([th_ok, th_no]), "S": np.concatenate([S_ok, S_no]),
               "w": np.concatenate([w * p, w * (1 - p)])}


def enumerate_world(c, m, d, d_new):
    """Exact channel moments: cells E[y], sessions E[a], E[a^2], new E[b], E[b^2], target E[f]."""
    sch = schedule()
    n0 = len(TYPES)
    st0 = {"th": TYPES * L, "S": np.zeros((n0, 3)), "w": np.full(n0, 1 / n0),
           "cnt": np.zeros((n0, S_), np.int8)}
    acc = {"cell": np.zeros(S_ * J_), "a1": np.zeros(S_), "a2": np.zeros(S_), "b1": 0.0, "b2": 0.0, "f": 0.0,
           "f2": 0.0, "mass": 0.0}

    def advance(state, t):
        i, s, j, lag = sch[t]
        p, nxt = step(state, i, lag, c, m, d)
        acc["cell"][t] += float(np.sum(state["w"] * p))
        cnt_ok = state["cnt"].copy()
        cnt_ok[:, s] += 1
        nxt["cnt"] = np.concatenate([cnt_ok, state["cnt"]])
        return nxt

    pre = st0
    for t in range(PREFIX):
        pre = advance(pre, t)
    B = 64
    for b0 in range(0, len(pre["w"]), B):
        sl = slice(b0, b0 + B)
        state = {k: v[sl] for k, v in pre.items()}
        for t in range(PREFIX, S_ * J_):
            state = advance(state, t)
        w, th, cnt = state["w"], state["th"], state["cnt"].astype(float) / J_
        acc["a1"] += (w[:, None] * cnt).sum(0)
        acc["a2"] += (w[:, None] * cnt ** 2).sum(0)
        f = th / L
        acc["f"] += float(np.sum(w * f))
        acc["f2"] += float(np.sum(w * f * f))
        pn = resp(th[:, None], ability(th)[:, None] - d_new[None, :])  # never-seen items: no memory term
        mb = pn.mean(1)
        vb = (pn * (1 - pn)).sum(1) / N_NEW ** 2
        acc["b1"] += float(np.sum(w * mb))
        acc["b2"] += float(np.sum(w * (mb ** 2 + vb)))
        acc["mass"] += float(w.sum())
    assert abs(acc["mass"] - 1) < 1e-9, acc["mass"]
    chan = {"rep_sessions": {f"session{s + 1}": {"mean": acc["a1"][s], "var": acc["a2"][s] - acc["a1"][s] ** 2}
                             for s in range(S_)},
            "rep_cells": {f"s{t // J_ + 1}a{t % J_ + 1}": {"mean": acc["cell"][t],
                                                          "var": acc["cell"][t] * (1 - acc["cell"][t])}
                          for t in range(S_ * J_)},
            "new_delayed": {"accuracy": {"mean": acc["b1"], "var": acc["b2"] - acc["b1"] ** 2}}}
    return {"target": acc["f"], "target_var": acc["f2"] - acc["f"] ** 2, "channels": chan}


def lambda_crit(k):
    c = st.chi2.ppf(1 - ALPHA, k)
    return brentq(lambda lam: st.ncx2.sf(c, k, lam) - POWER, 1e-6, 500)


def channel_tie(sa, sb, n=N):
    """shared/feasibility.py channel_tie, version 1, with exact laws (simulation noise 0)."""
    zz = st.norm.ppf(1 - ALPHA / 2) + st.norm.ppf(POWER)
    lam, within = 0.0, True
    for k in sorted(sa):
        dlt = sa[k]["mean"] - sb[k]["mean"]
        se = math.sqrt(max(sa[k]["var"] + sb[k]["var"], 1e-12) / n)
        lam += (dlt / se) ** 2
        within &= abs(dlt) <= zz * se
    crit = lambda_crit(len(sa))
    return {"lambda": lam, "lambda_crit": crit, "ties": bool(within and lam <= crit)}


def merged(a, b, names):
    out = {}
    for nm in names:
        for k, v in a[nm].items():
            out[f"{nm}.{k}"] = v
    return out


def read_pair(A, Bw):
    r = {"target_gap": A["target"] - Bw["target"]}
    for proto, chans in {"P1": ["rep_sessions"], "P1c": ["rep_cells"], "new": ["new_delayed"],
                         "P2": ["rep_sessions", "new_delayed"]}.items():
        r[proto] = channel_tie(merged(A["channels"], None, chans), merged(Bw["channels"], None, chans))
    return r


def symbolic():
    th, th2, m, m2, R, d, Lr, s, q = sp.symbols("theta theta2 m m2 R d L s q", positive=True)
    eta = sp.Rational(8, 5) * sp.log(th / sp.Rational(3, 5)) + m * R - d
    eta2 = sp.Rational(8, 5) * sp.log(th2 / sp.Rational(3, 5)) + m2 * R - d
    m2_tie = sp.solve(sp.Eq(eta, eta2), m2)[0]
    tie_ok = sp.simplify(eta2.subs(m2, m2_tie) - eta) == 0
    f = sp.symbols("f")
    kn = 1 / (1 + sp.exp(-12 * (f - sp.Rational(3, 4))))
    E = sp.symbols("eta")
    p = kn * (1 - s) + (1 - kn) / (1 + sp.exp(-E))
    dp_dth_fixed_eta = sp.simplify(sp.diff(p.subs(f, th / Lr), th))
    expected = sp.diff(kn, f).subs(f, th / Lr) / Lr * (1 - s - 1 / (1 + sp.exp(-E)))
    gate_ok = sp.simplify(dp_dth_fixed_eta - expected) == 0
    # never-seen item: eta has no m term (R = 0)
    p_new = p.subs(E, eta.subs(R, 0)).subs(f, th / Lr)
    dm = sp.simplify(sp.diff(p_new, m))
    dth = sp.diff(p_new, th)
    # dth = known'(f)/L (1 - s - q) + (1 - known) q (1 - q) 1.6/theta: both terms >= 0 when q < 1 - s
    qn = 1 / (1 + sp.exp(-eta.subs(R, 0)))
    dth_form = (sp.diff(kn, f).subs(f, th / Lr) / Lr * (1 - s - qn)
                + (1 - kn.subs(f, th / Lr)) * qn * (1 - qn) * sp.Rational(8, 5) / th)
    mono_ok = sp.simplify(dth - dth_form) == 0
    return {"single_attempt_tie": {"m2": str(m2_tie), "identity_holds": bool(tie_ok)},
            "known_gate_breaks_tie": {"dp_dtheta_at_fixed_eta": str(sp.factor(expected)), "verified": bool(gate_ok)},
            "new_item_reads_theta_only": {"dp_dm": str(dm), "dp_dtheta_decomposition_verified": bool(mono_ok),
                                          "sign": "> 0 wherever q < 1 - SLIP (both terms nonnegative, second > 0)"}}


def main():
    out_dir = Path.cwd() / "out"
    out_dir.mkdir(exist_ok=True)
    d = calibrate_difficulty()
    d_new = d.mean() + np.linspace(-1, 1, N_NEW)
    res = {"learnersim": LEARNERSIM, "core": "LS-core (docstring)", "n": N, "margin": MARGIN,
           "difficulties": d.tolist(), "symbolic": symbolic()}
    print(json.dumps(res["symbolic"], indent=1))
    A = enumerate_world(1.0, MEM_DUR, d, d_new)
    res["A"] = {"target": A["target"], "sessions": [A["channels"]["rep_sessions"][f"session{s + 1}"]["mean"]
                                                   for s in range(S_)],
                "session_var": [A["channels"]["rep_sessions"][f"session{s + 1}"]["var"] for s in range(S_)],
                "new": A["channels"]["new_delayed"]["accuracy"]["mean"]}
    print("A", res["A"], flush=True)
    null = read_pair(A, A)
    res["null_pair"] = {k: v["ties"] if isinstance(v, dict) else v for k, v in null.items()}
    ms = [float(x) for x in np.round(np.arange(0, 4.0001, 0.1), 2)]
    pairs = [(0.5, 2.0), (0.5, 1.0), (0.5, 0.3), (0.6, 1.0), (0.6, 0.3), (0.7, 0.3), (0.0, 2.0)]
    jobs = [(0.5, m) for m in ms] + [cm for cm in pairs if cm[0] != 0.5]
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        worlds = dict(zip(jobs, pool.starmap(enumerate_world, [(c, m, d, d_new) for c, m in jobs])))
    grid = {}
    for m in ms:
        Bw = worlds[(0.5, m)]
        r = read_pair(A, Bw)
        grid[f"{m:.1f}"] = {"target_gap": r["target_gap"],
                            "sessions": [Bw["channels"]["rep_sessions"][f"session{s + 1}"]["mean"] for s in range(S_)],
                            **{p: {"lambda": r[p]["lambda"], "lambda_crit": r[p]["lambda_crit"], "ties": r[p]["ties"]}
                               for p in ("P1", "P1c", "new", "P2")}}
        print(f"c .5 m {m:.1f}: gap {r['target_gap']:.3f}  P1 {r['P1']['lambda']:7.2f}/{r['P1']['lambda_crit']:.1f} "
              f"{'tie' if r['P1']['ties'] else 'SEP'}  P1c {r['P1c']['lambda']:7.1f} "
              f"{'tie' if r['P1c']['ties'] else 'SEP'}  new {r['new']['lambda']:6.1f} "
              f"{'tie' if r['new']['ties'] else 'SEP'}  P2 {'tie' if r['P2']['ties'] else 'SEP'}", flush=True)
    res["c_half_grid"] = grid
    ties = [k for k, v in grid.items() if v["P1"]["ties"]]
    best = min(grid, key=lambda k: grid[k]["P1"]["lambda"])
    gradient = {}
    for c, m in pairs:
        Bw = worlds[(c, m)]
        r = read_pair(A, Bw)
        gradient[f"c{c} m{m}"] = {"target_gap": r["target_gap"],
                                   **{p: {"lambda": r[p]["lambda"], "ties": r[p]["ties"]} for p in ("P1", "P1c", "new", "P2")}}
        print(f"pair c {c} m {m}: gap {r['target_gap']:.3f} " + " ".join(
            f"{p} {r[p]['lambda']:.1f} {'tie' if r[p]['ties'] else 'SEP'}" for p in ("P1", "P1c", "new", "P2")), flush=True)
    res["paired_worlds_pairs"] = gradient
    tie_ok = [k for k in ties if grid[k]["target_gap"] >= MARGIN]
    sep_ok = [k for k in tie_ok if not grid[k]["P2"]["ties"]]
    res["verdict"] = {
        "tie_set_c_half": ties, "P1_min_lambda_at_m": best, "P1_min_lambda": grid[best]["P1"]["lambda"],
        "learning_curve": (f"NOT SEPARABLE AT n {N}" if tie_ok else f"SEPARABLE AT n {N}"),
        "delayed_new_items_separate_tied_pairs": bool(tie_ok) and len(sep_ok) == len(tie_ok),
        "label": "EXACT-FINITE (LS-core; exact enumeration of all 2^24 paths per type) + SYMBOLIC (part 1)",
    }
    print(json.dumps(res["verdict"]))
    (out_dir / "c3_paired_worlds.json").write_text(json.dumps(res, indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
