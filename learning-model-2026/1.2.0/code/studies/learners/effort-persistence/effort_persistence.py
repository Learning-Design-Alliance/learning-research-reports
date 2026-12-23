"""Does a learner's response timing on one day carry over to the next? Cut-down copy for learning-model-2026.

WHAT IT COMPUTES. One result that LearnerSim's record cites (F-effort-persistence): of the variation in a learner's
day-level response timing, the share still present the next day, against the share the simulator's own effort state gives
through the same estimator, and against a world where nothing carries over. It is read on all pairs of days one day apart
that share no assignment, then on the weekday pairs alone.

DATA. ASSISTments 2012-13 skill builders, used under the ASSISTments terms of use and read from the provider's zip, which
shared/paths.py locates. Only aggregates are written to out/. No answer text is read.

HOW. Timing is the log of the first response time on main problems, less the problem's mean, the learner's own level and
slope in each class and setting, and the date's mean. Each day's answers are split into two halves, and only products
across halves are used, so timing noise drops out. The exact bias of centring within a learner is subtracted. Intervals
resample teachers. The detection check plants the simulator's state, no carry-over, and a short-lived state on the real
rows; the real reading runs only if it passes. The verdict strings and thresholds are the full script's.

EDITED. The full script's design text, its three-week reading, its sensitivity readings, its lag curve and its conversion
to another scale are removed, and its weekday reading, a separate script, is folded in.

STEPS, in order: --structure, --floor-grid, --calibrate, --floor-bind, --real, --weekday-floor, --weekday-real.
"""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from shared.paths import data_path, scratch_root  # noqa: E402

OUT = HERE / "out"
MEMBER = "2012-2013-data-with-predictions-4-final.csv"
SCR = Path(scratch_root()) / "effort-persistence"
STRUCT = SCR / "structure.npz"
RTF = SCR / "rt.npz"

MIN_ROWS, MIN_CELLS, MIN_ITEM = 5, 4, 20
DAY0 = pd.Timestamp("2012-09-01 04:00:00")
DAY1 = pd.Timestamp("2013-09-01 04:00:00")
STATE_SD, STATE_HL, ENGAGE_SD, ENGAGE_HL, DAILY_SD = 0.45, 10, 0.30, 8, 0.45
DAYVAR = STATE_SD ** 2 + ENGAGE_SD ** 2  # .2925
GRID = [0.005, 0.01, 0.02, 0.04, 0.08]
BOOT = 400


def dump(name, obj):
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(obj, indent=1, default=float) + "\n")
    print(f"wrote out/{name}.json")


# ----------------------------------------------------------------------------------------------- reading
def stream(cols, dtypes, chunksize=400_000):
    z = zipfile.ZipFile(data_path("ASSIST_DIR") / "assist2012.zip")
    with z.open(MEMBER) as f:
        for i, ch in enumerate(pd.read_csv(f, usecols=cols, dtype=dtypes, chunksize=chunksize)):
            if (i + 1) % 5 == 0:
                print(f"   read {(i + 1) * chunksize:,} rows", flush=True)
            yield ch


def structure():
    """Pass 1: ids, start time, flags. No response time, end time, correctness or hint field is read."""
    cols = ["problem_log_id", "user_id", "problem_id", "assignment_id", "template_id", "student_class_id",
            "teacher_id", "start_time", "original", "first_action"]
    dt = {c: "float64" for c in cols}
    dt["start_time"] = "object"
    parts, n_all, n_main = [], 0, 0
    for ch in stream(cols, dt):
        n_all += len(ch)
        ch = ch[(ch.original == 1)]
        n_main += len(ch)
        ch = ch[ch.first_action == 0]
        st = pd.to_datetime(ch.start_time, format="ISO8601", errors="coerce")
        ok = st.notna() & (st >= DAY0) & (st < DAY1)
        ch, st = ch[ok], st[ok]
        sh = st - pd.Timedelta(hours=4)
        d = pd.DataFrame({c: ch[c].fillna(-1).to_numpy(np.int64) for c in cols if c not in ("start_time", "original", "first_action")})
        d["ts"] = ((st - pd.Timestamp("1970-01-01")).dt.total_seconds()).to_numpy(np.int64)
        d["day"] = ((sh - pd.Timestamp("1970-01-01")).dt.days).to_numpy(np.int32)
        d["hour"] = st.dt.hour.to_numpy(np.int8)
        d["dow"] = st.dt.dayofweek.to_numpy(np.int8)
        parts.append(d)
    a = pd.concat(parts, ignore_index=True).drop_duplicates("problem_log_id").reset_index(drop=True)
    SCR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(STRUCT, **{c: a[c].to_numpy() for c in a.columns})
    s = build(load_struct())
    pos = positivity(s)
    pos.update({"export_rows": n_all, "main_problem_rows_incl_skill_repeats": n_main,
                "attempt_first_main_logs_in_window": int(len(a))})
    dump("structure", pos)


def load_struct(mask=None):
    z = np.load(STRUCT)
    a = {k: z[k] for k in z.files}
    if mask is not None:
        a = {k: v[mask] for k, v in a.items()}
    return a


# ----------------------------------------------------------------------------------------------- structure
def build(a, min_rows=MIN_ROWS, use_class=True, keep_rows=None):
    """Cells, strata, halves and pairs from the row arrays. Returns a dict of index arrays."""
    n = len(a["user_id"])
    keep = np.ones(n, bool) if keep_rows is None else keep_rows.copy()
    school = (a["dow"] < 5) & (a["hour"] >= 7) & (a["hour"] < 15)
    setting = np.where(school, 0, 1).astype(np.int64)
    cls = a["student_class_id"] if use_class else np.zeros(n, np.int64)
    # cells
    sk = pd.DataFrame({"u": a["user_id"], "c": cls, "s": setting})
    stratum_key = pd.factorize(pd.MultiIndex.from_frame(sk))[0]
    ck = stratum_key.astype(np.int64) * 100000 + (a["day"] - a["day"].min())
    # drop thin cells, then strata with too few cells (one pass each, as registered)
    cid, cu = pd.factorize(np.where(keep, ck, -1))
    good_cell = (np.bincount(cid, minlength=len(cu)) >= min_rows) & (cu != -1)
    keep &= good_cell[cid]
    cells = np.unique(ck[keep])
    st_of_cell = cells // 100000
    st_n = pd.Series(st_of_cell).value_counts()
    good_st = st_n.index[st_n.to_numpy() >= MIN_CELLS].to_numpy()
    keep &= np.isin(stratum_key, good_st)
    # final re-index
    rows = np.flatnonzero(keep)
    ck_k = ck[rows]
    cid, cu = pd.factorize(ck_k, sort=True)  # sorted by stratum then day
    cell_stratum_raw = cu // 100000
    cell_day = (cu % 100000) + a["day"].min()
    sid, su = pd.factorize(cell_stratum_raw, sort=True)
    # halves: order rows within cell by ts
    order = np.lexsort((a["ts"][rows], cid))
    rank = np.empty(len(rows), np.int64)
    first = np.r_[0, np.flatnonzero(np.diff(cid[order])) + 1]
    pos = np.arange(len(rows)) - np.repeat(first, np.diff(np.r_[first, len(rows)]))
    rank[order] = pos
    half = (rank % 2).astype(np.int8)
    ncell = len(cu)
    first_row = np.unique(cid, return_index=True)[1]
    cell_user = a["user_id"][rows][first_row]
    cell_cls = a["student_class_id"][rows][first_row]
    cell_setting = setting[rows][first_row]
    # modal teacher per user
    tu = pd.DataFrame({"u": a["user_id"][rows], "t": a["teacher_id"][rows]})
    modal = tu.groupby("u").t.agg(lambda x: x.value_counts().index[0])
    cell_teacher = pd.Series(cell_user).map(modal).to_numpy()
    clu, _ = pd.factorize(cell_teacher)
    # stratum date stats
    T = np.bincount(sid).astype(float)
    tbar = np.bincount(sid, cell_day) / T
    dtc = cell_day - tbar[sid]
    Stt = np.bincount(sid, dtc ** 2)
    # pairs within stratum, sorted by day: offsets up to 30 positions
    pairs = {"i": [], "j": [], "gap": []}
    for off in range(1, 31):
        i = np.arange(ncell - off)
        j = i + off
        same = sid[i] == sid[j]
        g = cell_day[j] - cell_day[i]
        m = same & (g <= 30)
        pairs["i"].append(i[m]); pairs["j"].append(j[m]); pairs["gap"].append(g[m])
    P = {k: np.concatenate(v) for k, v in pairs.items()}
    # shared assignment flag (all pairs; cheap enough)
    ca = pd.DataFrame({"c": cid, "a": a["assignment_id"][rows]}).drop_duplicates().sort_values("c")
    enc = ca.c.to_numpy() * np.int64(10_000_000) + ca.a.to_numpy()
    encset = np.sort(enc)
    shared = np.zeros(len(P["i"]), bool)
    # explode cell i's assignments against cell j
    lens = np.bincount(ca.c.to_numpy(), minlength=ncell)
    flat_a = ca.a.to_numpy()
    starts = np.r_[0, np.cumsum(lens)[:-1]]
    rep = lens[P["i"]]
    pidx = np.repeat(np.arange(len(P["i"])), rep)
    within = np.arange(rep.sum()) - np.repeat(np.r_[0, np.cumsum(rep)[:-1]], rep)
    aa = flat_a[np.repeat(starts[P["i"]], rep) + within]
    q = P["j"][pidx] * np.int64(10_000_000) + aa
    hit = encset[np.clip(np.searchsorted(encset, q), 0, len(encset) - 1)] == q
    np.logical_or.at(shared, pidx[hit], True)
    P["shared"] = shared
    return {"rows": rows, "cid": cid, "half": half, "sid": sid, "ncell": ncell, "cell_day": cell_day,
            "cell_user": cell_user, "cell_cls": cell_cls, "cell_setting": cell_setting, "clu": clu,
            "T": T, "tbar": tbar, "dtc": dtc, "Stt": Stt, "pairs": P,
            "problem": a["problem_id"][rows], "template": a["template_id"][rows], "user": a["user_id"][rows],
            "day": a["day"][rows], "setting": setting[rows], "cls": a["student_class_id"][rows]}


def pair_sets(s):
    P = s["pairs"]
    g = P["gap"]
    return {"lag1": (g == 1) & ~P["shared"]}


def positivity(s):
    P, ps = s["pairs"], pair_sets(s)
    out = {"cells": int(s["ncell"]), "strata": int(len(s["T"])), "rows_in_cells": int(len(s["rows"])),
           "learners_in_cells": int(len(np.unique(s["cell_user"]))), "teacher_clusters": int(s["clu"].max() + 1),
           "cells_by_setting": {"school": int((s["cell_setting"] == 0).sum()), "home": int((s["cell_setting"] == 1).sum())},
           "median_cells_per_stratum": float(np.median(s["T"]))}
    for k, m in ps.items():
        u = s["cell_user"][P["i"][m]]
        out[k] = {"pairs": int(m.sum()), "learners": int(len(np.unique(u))),
                  "teacher_clusters": int(len(np.unique(s["clu"][P["i"][m]]))),
                  "answerable": bool(len(np.unique(u)) >= 1000 and len(np.unique(s["clu"][P["i"][m]])) >= 200)}
    out["lag1_shared_assignment_share"] = float(P["shared"][P["gap"] == 1].mean())
    return out


# ----------------------------------------------------------------------------------------------- the estimator
def residualise(y, s):
    """y on problem (>= 20 rows, else template >= 20, else dropped) and stratum jointly (alternating means,
    10 sweeps), then minus the date x setting mean."""
    pk, _ = pd.factorize(s["problem"])
    tk, _ = pd.factorize(s["template"])
    pc, tc = np.bincount(pk)[pk], np.bincount(tk)[tk]
    ok = (pc >= MIN_ITEM) | (tc >= MIN_ITEM)
    g = np.where(pc >= MIN_ITEM, pk, pk.max() + 1 + tk)
    g, _ = pd.factorize(np.where(ok, g, -1))
    srow = s["sid"][s["cid"]]
    r = np.where(ok, y, 0.0)
    w = ok.astype(float)
    for _ in range(10):
        for key in (g, srow):
            c = np.bincount(key, w)
            m = np.bincount(key, w * r) / np.maximum(c, 1)
            r = r - m[key] * w
    r = np.where(ok, r, np.nan)
    ds = s["day"].astype(np.int64) * 2 + s["setting"]
    k, _ = pd.factorize(ds)
    c = np.bincount(k[ok], minlength=k.max() + 1)
    m = np.bincount(k[ok], r[ok], minlength=k.max() + 1) / np.maximum(c, 1)
    return r - m[k], ok


def halves(r, s, ok=None):
    ok = np.ones(len(r), bool) if ok is None else ok
    n = s["ncell"]
    out = []
    for h in (0, 1):
        m = ok & (s["half"] == h)
        c = np.bincount(s["cid"][m], minlength=n)
        out.append(np.bincount(s["cid"][m], r[m], minlength=n) / np.maximum(c, 1))
        out.append(c)
    a, ca, b, cb = out
    good = (ca > 0) & (cb > 0)
    return a, b, good


def detrend(z, s, slope=True, good=None):
    sid = s["sid"]
    w = np.ones(len(z)) if good is None else good.astype(float)
    zz = np.where(w > 0, z, 0.0)
    T = np.bincount(sid, w)
    tb = np.bincount(sid, w * s["cell_day"]) / np.maximum(T, 1)
    dt_ = s["cell_day"] - tb[sid]
    zb = np.bincount(sid, w * zz) / np.maximum(T, 1)
    u = zz - zb[sid]
    if slope:
        S = np.bincount(sid, w * dt_ ** 2)
        beta = np.bincount(sid, w * dt_ * u) / np.where(S > 0, S, np.inf)
        u = u - beta[sid] * dt_
    return u * w


def bias(s, m, slope=True):
    """b_k: the rival's (iid day level) exact expectation of P_k under within-stratum centring (and slope)."""
    P, sid, T, dtc, Stt = s["pairs"], s["sid"], s["T"], s["dtc"], s["Stt"]
    i, j = P["i"][m], P["j"][m]
    off = -1 / T[sid[i]] - (dtc[i] * dtc[j] / Stt[sid[i]] if slope else 0)
    diag = 1 - 1 / T[sid] - (dtc ** 2 / Stt[sid] if slope else 0)
    return float(off.mean() / diag.mean())


def sums(ua, ub, s, m):
    """Per-cluster sums for C_0 and C_k (so the bootstrap is a reweighting)."""
    P, clu = s["pairs"], s["clu"]
    nc = clu.max() + 1
    S0 = np.bincount(clu, ua * ub, minlength=nc)
    N0 = np.bincount(clu, minlength=nc).astype(float)
    i, j = P["i"][m], P["j"][m]
    v = 0.5 * (ua[i] * ub[j] + ub[i] * ua[j])
    Sk = np.bincount(clu[i], v, minlength=nc)
    Nk = np.bincount(clu[i], minlength=nc).astype(float)
    return S0, N0, Sk, Nk


def ratio(S0, N0, Sk, Nk, w=None):
    if w is None:
        return (Sk.sum() / Nk.sum()) / (S0.sum() / N0.sum())
    return ((w @ Sk) / (w @ Nk)) / ((w @ S0) / (w @ N0))


def boot(S0, N0, Sk, Nk, nb=BOOT, seed=0):
    rng = np.random.default_rng(seed)
    W = rng.poisson(1.0, size=(nb, len(S0))).astype(float)
    return ((W @ Sk) / (W @ Nk)) / ((W @ S0) / (W @ N0))


def read_P(r, ok, s, sets=("lag1",), slope=True, nb=BOOT, seed=0):
    a, b, good = halves(r, s, ok)
    ua, ub = detrend(a, s, slope, good), detrend(b, s, slope, good)
    ps = pair_sets(s)
    res = {"C0_over_cells": float((ua * ub)[good].mean())}
    for k in sets:
        m = ps[k] if isinstance(k, str) else k
        name = k if isinstance(k, str) else "custom"
        m = m & good[s["pairs"]["i"]] & good[s["pairs"]["j"]]
        st = sums(ua, ub, s, m)
        p = ratio(*st)
        bk = bias(s, m, slope)
        bs = boot(*st, nb=nb, seed=seed) - bk if nb else None
        res[name] = {"P_raw": float(p), "b": bk, "P_c": float(p - bk), "pairs": int(m.sum()),
                     "ci": [float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))] if nb else None}
    return res


def q_hat(r, ok, s):
    a, b, good = halves(r, s, ok)
    ua, ub = detrend(a, s, True, good), detrend(b, s, True, good)
    C0 = (ua * ub)[good].mean()
    rr = np.where(ok, r, 0.0)
    srow = s["sid"][s["cid"]]
    cnt = np.bincount(srow, ok.astype(float))
    mu = np.bincount(srow, rr) / np.maximum(cnt, 1)
    Vw = (((rr - mu[srow]) ** 2)[ok]).mean()
    return float(C0 / Vw), float(C0), float(Vw)


# ----------------------------------------------------------------------------------------------- synthetic worlds
def ar_irregular(group, t, phi, sd, rng):
    """Stationary AR(1) on irregular integer times t within groups (rows sorted by group then t)."""
    n = len(t)
    x = np.empty(n)
    newg = np.r_[True, group[1:] != group[:-1]]
    pos = np.arange(n) - np.maximum.accumulate(np.where(newg, np.arange(n), 0))
    e = rng.normal(size=n)
    x[newg] = sd * e[newg]
    for p in range(1, pos.max() + 1):
        idx = np.flatnonzero(pos == p)
        d = (t[idx] - t[idx - 1]).astype(float)
        f = phi ** d
        x[idx] = f * x[idx - 1] + sd * np.sqrt(1 - f ** 2) * e[idx]
    return x


def simulate(s, world, q, seed):
    rng = np.random.default_rng(seed)
    lam = np.sqrt(q / DAYVAR)
    n = len(s["rows"])
    day = s["day"].astype(np.int64)
    # learner-date and learner-week tables
    ud = pd.DataFrame({"u": s["user"], "d": day}).drop_duplicates().sort_values(["u", "d"]).reset_index(drop=True)
    dow = (ud.d.to_numpy() + 3) % 7  # 1970-01-01 is a Thursday -> Monday 0
    week = (ud.d.to_numpy() + 3) // 7
    wd = 5 * week + np.minimum(dow, 4)
    uu = ud.u.to_numpy()
    if world == "MODEL":
        st = ar_irregular(uu, wd, 0.5 ** (1 / STATE_HL), STATE_SD, rng)
    else:
        st = rng.normal(scale=STATE_SD if world == "R1" else np.sqrt(DAYVAR), size=len(ud))
    if world in ("MODEL", "R1"):
        uw = pd.DataFrame({"u": uu, "w": week}).drop_duplicates().reset_index(drop=True)
        eng = ar_irregular(uw.u.to_numpy(), uw.w.to_numpy(), 0.5 ** (1 / ENGAGE_HL), ENGAGE_SD, rng)
        ek = pd.Series(eng, index=pd.MultiIndex.from_frame(uw))
        st = st + ek.reindex(pd.MultiIndex.from_arrays([uu, week])).to_numpy()
    dk = pd.Series(st, index=pd.MultiIndex.from_frame(ud))
    daycomp = dk.reindex(pd.MultiIndex.from_arrays([s["user"], day])).to_numpy()
    tau = daycomp + rng.normal(scale=DAILY_SD, size=n)
    sig_e = np.sqrt(max(1 - lam ** 2 * (DAYVAR * 1.1 + DAILY_SD ** 2), 1e-6))
    pk, pu = pd.factorize(s["problem"])
    prob = rng.normal(scale=0.5, size=len(pu))[pk]
    stratum_of_row = s["sid"][s["cid"]]
    ns = stratum_of_row.max() + 1
    lev = rng.normal(scale=0.5, size=ns)[stratum_of_row]
    slope = rng.normal(scale=0.3 / 180, size=ns)[stratum_of_row] * (day - day.min())
    common = 0.1 * np.sin(2 * np.pi * day / 180)
    ck, cu = pd.factorize(s["cls"] * 1_000_000 + day * 2 + s["setting"])
    shock = rng.normal(scale=np.sqrt(0.1 * q), size=len(cu))[ck]
    y = lam * tau + prob + lev + slope + common + shock + rng.normal(scale=sig_e, size=n)
    return y


def floor_world(s, world, q, seed, nb=200):
    y = simulate(s, world, q, seed)
    r, ok = residualise(y, s)
    res = read_P(r, ok, s, nb=nb, seed=seed)
    res["q_hat"] = q_hat(r, ok, s)[0]
    return res


def floor_grid():
    s = build(load_struct())
    out = {"grid": {}}
    for q in GRID:
        g = {}
        for world, seeds in (("MODEL", range(10)), ("ZERO", range(10)), ("R1", range(3))):
            g[world] = [floor_world(s, world, q, 1000 * GRID.index(q) + sd) for sd in seeds]
            print(q, world, [round(x["lag1"]["P_c"], 3) for x in g[world]], flush=True)
        out["grid"][str(q)] = summarise_floor(g)
    dump("floor_grid", out)


def summarise_floor(g, holdout=None):
    """g: {world: [results seed 0..]}; holdout: {world: [results]} for the read-apart test (else seeds reused)."""
    res = {"q_hat_zero": float(np.mean([x["q_hat"] for x in g["ZERO"]]))}
    for lag in ("lag1",):
        M = float(np.mean([x[lag]["P_c"] for x in g["MODEL"]]))
        z = [x[lag]["P_c"] for x in g["ZERO"]]
        cover = sum(x[lag]["ci"][0] <= 0 <= x[lag]["ci"][1] for x in g["ZERO"])
        H = holdout or g
        apart = sum(mo[lag]["ci"][0] > 0.5 * M and ze[lag]["ci"][1] < 0.5 * M for mo, ze in zip(H["MODEL"], H["ZERO"]))
        d = {"M": M, "zero_mean": float(np.mean(z)), "zero_sd": float(np.std(z)), "zero_cover": int(cover),
             "apart": int(apart), "of": len(H["MODEL"]),
             "model_ci_halfwidth": float(np.mean([(x[lag]["ci"][1] - x[lag]["ci"][0]) / 2 for x in H["MODEL"]])),
             "raw_bias_b": float(np.mean([x[lag]["b"] for x in g["ZERO"]])),
             "zero_raw_mean": float(np.mean([x[lag]["P_raw"] for x in g["ZERO"]]))}
        if "R1" in g:
            d["R1_mean"] = float(np.mean([x[lag]["P_c"] for x in g["R1"]]))
        d["PASS"] = bool(abs(d["zero_mean"]) <= 0.03 and cover >= 8 and apart >= 8 and M > 0)
        res[lag] = d
    return res


# ----------------------------------------------------------------------------------------------- reading RT
def read_rt():
    """Pass 2: problem_log_id, ms_first_response, start and end time, for the structure's rows."""
    a = load_struct()
    plid = a["problem_log_id"]
    cols = ["problem_log_id", "ms_first_response", "start_time", "end_time", "original", "first_action"]
    dt = {"problem_log_id": "float64", "ms_first_response": "float64", "start_time": "object", "end_time": "object",
          "original": "float64", "first_action": "float64"}
    parts = []
    for ch in stream(cols, dt):
        ch = ch[(ch.original == 1) & (ch.first_action == 0)]
        st = pd.to_datetime(ch.start_time, format="ISO8601", errors="coerce")
        en = pd.to_datetime(ch.end_time, format="ISO8601", errors="coerce")
        parts.append(pd.DataFrame({"plid": ch.problem_log_id.fillna(-1).to_numpy(np.int64),
                                   "ms": ch.ms_first_response.to_numpy(np.float64),
                                   "dur_ms": ((en - st).dt.total_seconds() * 1000).to_numpy(np.float64)}))
    d = pd.concat(parts, ignore_index=True).drop_duplicates("plid").set_index("plid")
    d = d.reindex(plid)
    np.savez_compressed(RTF, ms=d.ms.to_numpy(), dur_ms=d.dur_ms.to_numpy())


def cleaned():
    a = load_struct()
    z = np.load(RTF)
    ms, dur = z["ms"], z["dur_ms"]
    n = len(ms)
    c = {"rows": n}
    bad_missing = ~np.isfinite(ms) | (ms <= 0)
    bad_long = np.isfinite(ms) & (ms > 600_000)
    bad_after = np.isfinite(dur) & np.isfinite(ms) & (ms > dur + 2000)
    vc = pd.Series(ms[~bad_missing & ~bad_long]).value_counts()
    top = vc.head(10)
    sentinel_vals = top[top / (~bad_missing & ~bad_long).sum() > 0.005].index.to_numpy()
    bad_sent = np.isin(ms, sentinel_vals)
    keep = ~(bad_missing | bad_long | bad_after | bad_sent)
    c.update({"dropped_missing_or_nonpositive": int(bad_missing.sum()), "dropped_over_600s": int(bad_long.sum()),
              "dropped_after_log_end": int((bad_after & ~bad_missing & ~bad_long).sum()),
              "dropped_sentinel": int((bad_sent & ~bad_missing & ~bad_long & ~bad_after).sum()),
              "sentinel_values_ms": sentinel_vals.tolist(),
              "top10_ms_values": {str(k): int(v) for k, v in top.items()},
              "top10_share_of_rows": [float(v / (~bad_missing & ~bad_long).sum()) for v in top.to_numpy()],
              "kept": int(keep.sum())})
    return a, ms, keep, c


def real_setup(min_rows=MIN_ROWS, use_class=True):
    a, ms, keep, c = cleaned()
    s = build(a, min_rows=min_rows, use_class=use_class, keep_rows=keep)
    y = np.log(ms[s["rows"]])
    return s, y, c, ms


def calibrate():
    s, y, c, _ = real_setup()
    r, ok = residualise(y, s)
    qh, C0, Vw = q_hat(r, ok, s)
    # match q on the ZERO world's q_hat over the grid
    g = json.loads((OUT / "floor_grid.json").read_text())["grid"]
    qs = np.array([float(k) for k in g])
    qz = np.array([g[k]["q_hat_zero"] for k in g])
    o = np.argsort(qz)
    qm = float(np.exp(np.interp(np.log(max(qh, 1e-9)), np.log(np.maximum(qz[o], 1e-9)), np.log(qs[o]))))
    out = {"cleaning": c, "q_hat_real": qh, "C0": C0, "V_w": Vw, "q_matched": qm,
           "residualised_rows": int(ok.sum()), "positivity_cleaned": positivity(s)}
    dump("calibration", out)


def floor_bind():
    cal = json.loads((OUT / "calibration.json").read_text())
    q = cal["q_matched"]
    s, _, _, _ = real_setup()
    g = {"MODEL": [floor_world(s, "MODEL", q, 5000 + sd) for sd in range(10)],
         "ZERO": [floor_world(s, "ZERO", q, 6000 + sd) for sd in range(10)],
         "R1": [floor_world(s, "R1", q, 7000 + sd) for sd in range(3)]}
    h = {"MODEL": [floor_world(s, "MODEL", q, 5100 + sd) for sd in range(10)],
         "ZERO": [floor_world(s, "ZERO", q, 6100 + sd) for sd in range(10)]}
    res = summarise_floor(g, holdout=h)
    res.update({"q": q, "seeds": {"M_and_centring": "MODEL 5000-5009, ZERO 6000-6009, R1 7000-7002",
                                  "read_apart": "MODEL 5100-5109, ZERO 6100-6109"},
                "per_seed": {w: [{k: x[k] for k in ("lag1", "q_hat")} for x in v] for w, v in {**g, **{f"{k}_holdout": v for k, v in h.items()}}.items()},
                "PASS_any": bool(res["lag1"]["PASS"])})
    dump("floor", res)


# ----------------------------------------------------------------------------------------------- the real reading
def verdict(p, ci, M, lag):
    lo, hi = ci
    tag = {"lag1": ("NO DAY-TO-DAY PERSISTENCE BEYOND THE PERSON LEVEL", "DAY STATE PERSISTS AS MODELLED",
                    "DAY STATE PERSISTS, WEAKER THAN MODELLED")}[lag]
    if hi < 0.15 * M:
        return tag[0]
    if p >= 0.75 * M and lo >= 0.60 * M:
        return tag[1]
    if lo >= 0.15 * M and hi < 0.75 * M:
        return tag[2]
    return "INDETERMINATE"


def rapid_share(ms, s):
    """A rapid-answer rule on this study's cleaned rows (descriptive; coder: the rule)."""
    rt = ms[s["rows"]]
    def thr(key):
        df = pd.DataFrame({"k": key, "rt": rt})
        ag = df.groupby("k").rt.agg(["median", "size"])
        T = np.minimum(0.10 * ag["median"], 10_000.0).where(ag["size"] >= MIN_ITEM)
        return pd.Series(key).map(T).to_numpy()
    t = np.array(thr(s["problem"]), dtype=float)
    miss = np.isnan(t)
    t[miss] = thr(s["template"])[miss]
    ok = ~np.isnan(t)
    return (rt < t).astype(float), ok


def real():
    fl = json.loads((OUT / "floor.json").read_text())
    assert fl["PASS_any"], "the floor failed: the real reading is not run"
    s, y, c, ms = real_setup()
    r, ok = residualise(y, s)
    res = {"floor": {k: fl[k] for k in ("lag1", "q")}, "cleaning": c, "positivity": positivity(s)}
    main = read_P(r, ok, s, sets=("lag1",))
    res["primary"] = main
    verd = {}
    for lag in ("lag1",):
        if not fl[lag]["PASS"]:
            verd[lag] = "UNCALIBRATED (floor failed; not read)"
            continue
        M = fl[lag]["M"]
        verd[lag] = verdict(main[lag]["P_c"], main[lag]["ci"], M, lag)
    # sign checks
    a, b, good = halves(r, s, ok)
    x = (a + b) / 2
    rs, rok = rapid_share(ms, s)
    okr = ok & rok
    cnt = np.bincount(s["cid"][okr], minlength=s["ncell"])
    rsh = np.bincount(s["cid"][okr], rs[okr], minlength=s["ncell"]) / np.maximum(cnt, 1)
    g2 = good & (cnt > 0)
    ux, ur = detrend(x, s, True, g2), detrend(rsh, s, True, g2)
    r_xr = float(np.corrcoef(ux[g2], ur[g2])[0, 1])
    sign_ok = r_xr < 0
    if not sign_ok:
        verd = {k: v + " (INDEX SIGN CHECK FAILED)" for k, v in verd.items()}
    res["verdicts"] = verd
    res["sign_check"] = {"r_dayRT_rapidshare_within": r_xr, "negative_as_required": bool(sign_ok)}
    dump("result", res)
    print(json.dumps({"verdicts": verd, "lag1": main["lag1"], "sign": res["sign_check"]}, indent=1))


# ----------------------------------------------------------------------------------------------- the weekday reading
TAG = " (weekday pairs)"


def weekday_masks(s):
    P = s["pairs"]
    dow = (s["cell_day"] + 3) % 7  # day index counts from 1970-01-01 (a Thursday) after the 04:00 shift; Monday 0
    wk = (dow[P["i"]] < 5) & (dow[P["j"]] < 5)
    prim = pair_sets(s)["lag1"]
    return prim & wk, prim & ~wk


def weekday_world(s, w, q, seed, wd):
    y = simulate(s, w, q, seed)
    r, ok = residualise(y, s)
    return read_P(r, ok, s, sets=(wd,), nb=200, seed=seed)["custom"]


def weekday_floor():
    q = json.loads((OUT / "floor.json").read_text())["q"]
    s, _, _, _ = real_setup()
    wd, we = weekday_masks(s)
    g = {"MODEL": [weekday_world(s, "MODEL", q, 5000 + k, wd) for k in range(10)],
         "ZERO": [weekday_world(s, "ZERO", q, 6000 + k, wd) for k in range(10)],
         "R1": [weekday_world(s, "R1", q, 7000 + k, wd) for k in range(3)]}
    h = {"MODEL": [weekday_world(s, "MODEL", q, 5100 + k, wd) for k in range(10)],
         "ZERO": [weekday_world(s, "ZERO", q, 6100 + k, wd) for k in range(10)]}
    M = float(np.mean([x["P_c"] for x in g["MODEL"]]))
    z = [x["P_c"] for x in g["ZERO"]]
    cover = sum(x["ci"][0] <= 0 <= x["ci"][1] for x in g["ZERO"])
    apart = sum(mo["ci"][0] > 0.5 * M and ze["ci"][1] < 0.5 * M for mo, ze in zip(h["MODEL"], h["ZERO"]))
    res = {"q": q, "pairs_weekday": int(wd.sum()), "pairs_weekend_touching": int(we.sum()), "M_wd": M,
           "model_sd": float(np.std([x["P_c"] for x in g["MODEL"]])), "zero_mean": float(np.mean(z)),
           "zero_sd": float(np.std(z)), "zero_cover": int(cover), "apart": int(apart), "of": 10,
           "R1_mean": float(np.mean([x["P_c"] for x in g["R1"]])), "b": g["ZERO"][0]["b"],
           "per_seed": {k: v for k, v in {**g, **{f"{k}_holdout": v for k, v in h.items()}}.items()}}
    res["PASS"] = bool(abs(res["zero_mean"]) <= 0.03 and cover >= 8 and apart >= 8 and M > 0)
    dump("weekday_floor", res)
    print(json.dumps({k: res[k] for k in res if k != "per_seed"}, indent=1))


def weekday_real():
    fl = json.loads((OUT / "weekday_floor.json").read_text())
    if not fl["PASS"]:
        dump("weekday", {"verdict": "UNCALIBRATED (floor failed; not read)" + TAG, "floor": fl})
        return
    s, y, _, _ = real_setup()
    r, ok = residualise(y, s)
    wd, we = weekday_masks(s)
    x = read_P(r, ok, s, sets=(wd,))["custom"]
    xe = read_P(r, ok, s, sets=(we,), nb=200, seed=1)["custom"]
    v = verdict(x["P_c"], x["ci"], fl["M_wd"], "lag1")
    main = json.loads((OUT / "result.json").read_text())
    if not main["sign_check"]["negative_as_required"]:
        v += " (INDEX SIGN CHECK FAILED)"
    res = {"verdict": v + TAG, "weekday": x, "weekend_touching_descriptive": xe, "M_wd": fl["M_wd"],
           "thresholds": {"no_upper_below": 0.15 * fl["M_wd"], "weaker_lower_at_least": 0.15 * fl["M_wd"],
                          "weaker_upper_below": 0.75 * fl["M_wd"]},
           "all_primary_pairs_P_c": main["primary"]["lag1"]["P_c"],
           "sign_check_from_main": main["sign_check"]}
    dump("weekday", res)
    print(json.dumps({k: res[k] for k in ("verdict", "weekday", "weekend_touching_descriptive", "M_wd")}, indent=1))


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    {"--structure": structure, "--floor-grid": floor_grid, "--calibrate": lambda: (read_rt(), calibrate()),
     "--calibrate-only": calibrate, "--floor-bind": floor_bind, "--real": real,
     "--weekday-floor": weekday_floor, "--weekday-real": weekday_real}[step]()
