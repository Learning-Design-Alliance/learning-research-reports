"""
E3 DECAY KAPPA: the `next` item of e3-decay-rivals (on its card): "A decay rate per corpus or per domain (a
hierarchical kappa) with the gap term, against LAZY and READ on assist17 and bridge06".

EDITED COPY for learning-model-2026: figures of e3-decay-rivals that its card does not give were taken out of this text and
of two notes in register(). No other line of code differs.

WHAT WAS KNOWN BEFORE THIS FILE. e3-decay-rivals adopted no rival, because the corpora want opposite decays: a slower
decay (KAPPA: ACT-R's discount r replaced by r^kappa, kappa chosen per fold) wins on assist17 and loses on bridge06,
while the gap term (GAP) wins on bridge06 and harms assist17's long gaps against the lazy read. KAPPA was already chosen
per corpus (per fold, on a selection set); what it lacked was the gap term, and one rate served a whole corpus.
So: does the corpus's own decay rate WITH the gap term (KG) beat both references on both corpora, and does
a decay rate per domain shrunk toward the corpus rate (KH) do better than one rate per corpus?

DOMAIN FIELDS. bridge06 carries one: "Problem Hierarchy" ("Unit X, Section Y"); a domain is the unit, and a component
(KC combination) takes the modal unit of its answers (domains(): the rows rebuilt from the raw file by
flight1_bridge06.build_rows's filters, asserted row for row against the cached rows). assist17 carries none (its rows
hold one skill tag, problem type and scaffold flags, no unit or subject), so on assist17 every component is in one
domain and KH equals KG by construction (R2 below); its assist17 aggregates are KG's, written under KH's name.

CODE. E3 is LearnerSim's at 726e620 (e3-decay-rivals' commit; PR #505's branch, merged into dev as 21151ecb), so
e3-decay-rivals' LAZY, READ, KAPPA and GAP aggregates (its out/agg) are this study's references unchanged, read in
place. Every job here also recomputes GAP on its own calibration and the analysis checks that it equals e3-decay-rivals'
GAP aggregate (REPRO, a gate on the harness: a mismatch stops the reading). The harness (corpus(), folds, strata, the
bootstrap, ou_offset) is e3-decay-read's through decay_rivals.py. No LearnerSim change: the new laws are study-local.

ARMS (per corpus, per learner fold f = 0..4, calibrated on the other four folds, scored on fold f; engine "own",
first_encounter 3, ref_cr_only, item_pool ("eb", 1.0) as both earlier studies).
  LAZY, READ   references, e3-decay-rivals' aggregates (floor worlds new here: computed by this file's REF job).
  GAP          calibrate(decay_read=True, gap_term="step+dose@all", gap_dose_free=True, gap_refit_ftol=1e-10), ACT-R,
               read decaying first (e3-decay-rivals' GAP; recomputed for REPRO and as KG's calibration).
  KG           kappa per corpus with the gap term: GAP's calibration, read with r^kappa, kappa chosen per fold from
               (1, .5, .25, .1, 0) by mean log loss on e3-decay-rivals' SELECTION SET (a random half, seed 20261211 + f,
               of the learners of fold (f + 1) mod 5, inside the training folds), filtered under GAP's calibration with
               the gap read. Ties go to the larger kappa.
  KH           kappa per domain, shrunk toward the corpus value, with the gap term. From the same selection runs (each
               kappa applied to every component), per domain d: n_d answers and LL_d(kappa) summed log loss;
               khat_d = argmin LL_d (ties: larger kappa); kappa_d = w_d khat_d + (1 - w_d) kappa_C, w_d = n_d / (n_d +
               N0), N0 = 5,000 selection answers (a domain with 5,000 answers moves half way to its own rate); a
               component with no domain answers in the selection set takes kappa_C. Then read with r^kappa_d(k) per
               component k. Stated now: the per-domain choice reads runs in which every domain shares one kappa, so it
               ignores what the general factor carries between domains; the scored run uses the full vector.

STRATA, STATISTICS, BOOTSTRAP, POSITIVITY: e3-decay-read's exactly (G0 first answer on the component; G1 < 1 h; G2 1 h
- 1 d; G3 1 - 7 d; G4 >= 7 d; per-answer log loss; learner-cluster bootstrap, B 2000, seed 20261209, folds pooled; CITL;
ECE; out/positivity.json copied from e3-decay-rivals: same corpora, folds and strata). D(ref, X) = LL(ref) - LL(X),
nats per answer, positive when X is better. A stratum harms when D < -0.002 and its upper bound < 0.

REGISTERED VERDICTS (written before any real number).
  ADOPT-KG, ADOPT-KH: e3-decay-rivals' rule unchanged.
     pass "ADOPT <X>: it beats both the lazy and the flown read on held-out answers" when, on every answerable corpus
     and against each reference (LAZY and READ): D_all lower bound > 0, D_G4 lower bound > 0, no stratum harms.
     fail "<X> NOT ADOPTED: " + "BEATS THE FLOWN READ ON EVERY CORPUS BUT NOT THE LAZY ONE" | "BEATS THE LAZY READ ON
     EVERY CORPUS BUT NOT THE FLOWN ONE" | "LOSES TO THE FLOWN READ" (D_all(READ, X) upper < 0 on every corpus) | "NO
     DECISION: held-out answers do not separate it from the references".
     Why unchanged: the question is the one e3-decay-rivals asked (a read to replace both the library default and the
     flown setting), now with the decay rate free per corpus or domain. Loosening it to "beats READ only" would let a
     rival win by beating the weaker reference on each corpus, the failure the two-reference rule exists to stop. KH
     is judged on both corpora although only bridge06 has domains: on assist17 it is KG (one domain), which is what a
     library default would do on a corpus without a domain field.
     If both are adopted, KG is named (one parameter per corpus, against one per domain) unless HIER passes.
  HIER (secondary): pass "PER-DOMAIN DECAY RATES PREDICT BETTER THAN ONE RATE PER CORPUS" when on every answerable corpus
     WITH A DOMAIN FIELD (bridge06) D_all(KG, KH) lower bound > 0 and no stratum harms; fail "PER-DOMAIN DECAY RATES DO
     NOT PREDICT BETTER THAN ONE RATE PER CORPUS".
  Exploratory, no verdict: D(KAPPA, KG) per stratum (what adding the gap term to e3-decay-rivals' KAPPA
  changes on assist17); D(GAP, KG) per stratum; the kappas chosen per fold and per domain; the selection curves;
  CITL and ECE in G4.

DETECTION FLOOR (planted on assist17's structure, learner folds 0 and 1, e3-decay-rivals' outcome model: 2PL + learning
0.3 log(1 + opportunity), component b N(0, 1), item b SD .62, item log a SD .3, the corpus base rate, plus a
learner-component Ornstein-Uhlenbeck deviation u of SD sqrt 2 over the component's gaps, theta SD 0). assist17 has no
domain field, so the floor's domains are planted: domain = skill tag index mod 2 (two domains of about equal size); the
floor's KH reads them.
  FD2   NULL (e3-decay-rivals' null, seed 43, its LAZY and READ aggregates reused): u OU tau 1 day everywhere, no dip.
  FSH   slow decay and a transient dip: u OU tau 60 days everywhere, plus -0.6 logits on every answer given >= 1 day after
        the learner's previous answer on its component. Pass world of KG; the HIER null (one rate fits every domain).
        Seed 61.
  FDOM  domains differ in decay: tau 60 days on domain 0 and 1 day on domain 1, the same dip. Pass world of KH and
        HIER. Seed 62.
  Floor of X in (KG, KH): X's pass world meets ADOPT-X's clauses against both references, FD2 does not, and D_G4(READ,
  X) pass minus FD2 has lower bound > 0. HIER's floor: in FDOM D_all(KG, KH) lower bound > 0 with no harm, in FSH not,
  and D_all(KG, KH) FDOM minus FSH lower bound > 0. A failed floor makes its verdict "INSTRUMENT NOT SHOWN TO SEE <X>:
  NO VERDICT". Bootstraps of two worlds share learners (the same folds and seed), as in e3-decay-rivals.
  REPRO (gate): every recomputed GAP aggregate with an e3-decay-rivals counterpart (real folds, FD2) equals it (sums of
  log loss within 1e-9 per learner). A mismatch reads "HARNESS DIFFERS FROM E3-DECAY-RIVALS: NO VERDICT".

FORMAL SCREEN (`python3 decay_kappa.py screen`, before any floor or real run; Hypothesis on LearnerSim 726e620):
  R1 (expected pass) no time elapsed: KG (any kappa, any gap parameters) and KH (any per-component kappas, any gap
     parameters) equal LAZY bit for bit.
  R2 (expected pass) KH with every component at one kappa equals KG at that kappa bit for bit; KG at kappa 1 equals GAP.
  R3 (expected pass) one component, evidence at or above the prior mean, a gap: the forecast mean is non-increasing in
     that component's kappa.
  Verdict calls: real verdicts DEPENDS; floor worlds ILLUSTRATIVE.

DATA. Reads the two spent corpora through e3-decay-read's corpus() (row caches; raw files in scratch only); bridge06's
raw file again only in domains() for the unit column. Per-row predictions stay in $DECAY3_SCRATCH; out/agg holds
aggregates only (per stratum, per anonymous learner index), out/domains-bridge06.json counts only.

    python3 decay_kappa.py screen | register --screen-file <f>
    python3 decay_kappa.py domains                                   # bridge06 unit map (scratch) + out counts
    python3 decay_kappa.py job --corpus assist17 --kind FSH --fold 0 --job REF   # REF (LAZY, READ) | KAP (GAP, KG, KH)
    python3 decay_kappa.py analyse [--floor-only]

A job writes each arm's aggregate as soon as it is done, caches its calibration and its selection runs in scratch, and
skips what is written, so a relaunch resumes. One core per process. Longest unit: a bridge06 GAP calibration (about 30
min on a rented core, e3-decay-rivals' measured 1,742-1,816 s).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pickle
import sys
import time
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
AGG = OUT / "agg"
SCR = Path(os.environ.get("DECAY3_SCRATCH", "/tmp/e3-decay-kappa"))
sys.path.insert(0, str(ROOT / "studies/models/e3-decay-rivals"))
import decay_rivals as DV  # noqa: E402  (e3-decay-rivals: its laws, selection set, aggregates; e3-decay-read's harness)

DR = DV.DR
DAY, STRATA, LONG, HARM = DR.DAY, DR.STRATA, DR.LONG, DR.HARM
FOLDS, FLOOR_FOLDS, FLOOR_CORPUS, CORPORA = DR.FOLDS, DR.FLOOR_FOLDS, DR.FLOOR_CORPUS, DR.CORPORA
CAL, GAP_KW, KAPPAS, SEL_SEED = DR.CAL, DV.GAP_KW, DV.KAPPAS, DV.SEL_SEED
PRIOR_AGG = DV.AGG
N0 = 5000.0
DOMAIN_CORPORA = ("bridge06",)
WORLDS = {"FD2": None,                                     # e3-decay-rivals' world, by its own world()
          "FSH": {"tau": (60.0, 60.0), "sd": math.sqrt(2.0), "seed": 61, "dip": -0.6, "dip_days": 1.0},
          "FDOM": {"tau": (60.0, 1.0), "sd": math.sqrt(2.0), "seed": 62, "dip": -0.6, "dip_days": 1.0}}
NULL_WORLD = "FD2"
PASS_WORLD = {"KG": "FSH", "KH": "FDOM"}
HIER_PASS, HIER_NULL = "FDOM", "FSH"
RIVALS = ("KG", "KH")
REFS = ("LAZY", "READ")
JOBS = {"REF": ("LAZY", "READ"), "KAP": ("GAP", "KG", "KH")}
ARMS = REFS + ("GAP",) + RIVALS


def pass_adopt(x):
    return f"ADOPT {x}: it beats both the lazy and the flown read on held-out answers"


def fail_adopt(x):
    return f"{x} NOT ADOPTED"


PASS_HIER = "PER-DOMAIN DECAY RATES PREDICT BETTER THAN ONE RATE PER CORPUS"
FAIL_HIER = "PER-DOMAIN DECAY RATES DO NOT PREDICT BETTER THAN ONE RATE PER CORPUS"
NO_REPRO = "HARNESS DIFFERS FROM E3-DECAY-RIVALS: NO VERDICT"
no_floor = DV.no_floor
log = DR.log


# ---------------------------------------------------------------- the per-component law
def vec_law(FL, base, kv):
    """r^kappa_k per component k (columns of r_rows are components 0..K-1). kv all 1: the base law exactly."""
    kv = np.asarray(kv, float)

    class VecScaled(FL.Law):
        name = "vecscaled"

        def __init__(self):
            self.base, self.kv, self.K = base, kv, len(kv)
            self.stateful, self.hist_fields = base.stateful, base.hist_fields
            self.one = bool(np.all(kv == 1.0))

        def init(self, nl, K):
            assert K == self.K, (K, self.K)
            return self.base.init(nl, K)

        def r_rows(self, st, l, dt, t):
            r = self.base.r_rows(st, l, dt, t)
            return r if self.one else np.power(r, self.kv[None, :])

        def update(self, st, l, k, t, y):
            self.base.update(st, l, k, t, y)

        def snap(self, st, l, k):
            return self.base.snap(st, l, k)

        def claim(self, hist, pp, ok, TT):
            r = self.base.claim(hist, pp, ok, TT)
            return r if self.one else np.power(r, self.kv[np.asarray(hist["key"])[pp] % self.K])

        def describe(self):
            return {"law": "vecscaled", "kappa_by_component": self.kv.tolist(), "base": self.base.describe()}
    return VecScaled()


# ---------------------------------------------------------------- domains
def domains():
    """bridge06: unit per component. Rebuilds build_rows's main rows from the raw file with the Problem Hierarchy
    column, asserts the item ids equal the cached rows' row for row, then a component's domain is the modal unit of
    its answers. Writes $DECAY3_SCRATCH/domains-bridge06.npy and out/domains-bridge06.json (counts only)."""
    import io
    import subprocess
    import pandas as pd
    C, _ = DR.corpus("bridge06")
    FB = C.M
    path = FB.data_path("KDD_BRIDGE06")
    fields = ["Anon Student Id", "Problem Hierarchy", "Problem Name", "Step Name", "First Transaction Time",
              "Correct First Attempt", "KC(SubSkills)"]
    ix = [FB.HEADER.index(c) + 1 for c in fields]
    proc = subprocess.Popen(["cut", "-f", ",".join(map(str, ix)), str(path)], stdout=subprocess.PIPE)
    raw = pd.read_csv(io.TextIOWrapper(proc.stdout, encoding="utf-8"), sep="\t", dtype=str, quoting=3,
                      keep_default_na=False, na_values=[""])
    assert proc.wait() == 0
    cfa = pd.to_numeric(raw["Correct First Attempt"], errors="coerce")
    raw = raw[cfa.isin([0, 1]).values]
    raw = raw[raw["KC(SubSkills)"].notna()]
    ft = pd.to_datetime(raw["First Transaction Time"])
    df = pd.DataFrame({"user": raw["Anon Student Id"].values, "item": (raw["Problem Name"] + ":" + raw["Step Name"]).values,
                       "unit": raw["Problem Hierarchy"].str.split(",").str[0].str.strip().values,
                       "ts": ((ft - ft.min()).dt.total_seconds()).astype(np.int64).values,
                       "file_order": raw.index.values.astype(np.int64)})
    del raw
    df = df.drop_duplicates(["user", "item", "ts"])
    n_u = df.groupby("user")["user"].transform("size").values
    df = df[n_u >= FB.MIN_ROWS]
    df = df.sort_values(["user", "ts", "file_order"], kind="stable").reset_index(drop=True)
    iid = np.unique(df.item.values, return_inverse=True)[1].astype(np.int64)
    assert len(iid) == len(C.df) and np.array_equal(iid, C.df.item_id.values.astype(np.int64)), "rows differ"
    units = np.unique(df.unit.values, return_inverse=True)
    uix = units[1]
    K = int(C.comp.max()) + 1
    cnt = np.zeros((K, len(units[0])), np.int64)
    np.add.at(cnt, (C.comp.astype(np.int64), uix), 1)
    dom = cnt.argmax(1)
    share = cnt.max(1) / np.maximum(cnt.sum(1), 1)
    SCR.mkdir(parents=True, exist_ok=True)
    np.save(SCR / "domains-bridge06.npy", dom)
    rows_per = np.bincount(dom[C.comp], minlength=len(units[0]))
    out = {"corpus": "bridge06", "field": "Problem Hierarchy, unit (text before the first comma)",
           "units": int(len(units[0])), "components": K,
           "components_per_unit": np.bincount(dom, minlength=len(units[0])).tolist(),
           "rows_per_unit_by_component_domain": rows_per.tolist(),
           "component_modal_share": {"min": float(share.min()), "median": float(np.median(share)),
                                     "rows_weighted_mean": float((share[C.comp]).mean())}}
    OUT.mkdir(exist_ok=True)
    (OUT / "domains-bridge06.json").write_text(json.dumps(out, indent=1) + "\n")
    log("domains", json.dumps({k: out[k] for k in ("units", "components", "component_modal_share")}))
    return out


def domain_of(cname, kind, K):
    if kind != "real":
        return np.arange(K) % 2                             # floor: planted domains, skill index mod 2
    if cname == "bridge06":
        p = SCR / "domains-bridge06.npy"
        if not p.exists():
            domains()
        d = np.load(p)
        assert len(d) == K
        return d
    return np.zeros(K, np.int64)                            # assist17: no domain field, one domain


# ---------------------------------------------------------------- floor worlds
def world(C, name):
    if name == "FD2":
        return DV.world(C, name)
    if str(ROOT / "shared") not in sys.path:
        sys.path.insert(0, str(ROOT / "shared"))
    import shared.semisynth as SS
    w = WORLDS[name]
    d = C.df
    K = int(C.comp.max()) + 1
    tau_row = np.asarray(w["tau"], float)[domain_of(FLOOR_CORPUS, name, K)[C.comp]]
    tpl = SS.from_arrays("assist-longitudinal", d.user_id.values, d.item_id.values, C.comp, d.t.values)
    rng = np.random.default_rng(w["seed"])
    off = ou_offset_rows(C, tau_row, w["sd"], rng)
    off = off + w["dip"] * (np.nan_to_num(C.gap, nan=0.0) >= w["dip_days"])
    p, truth, params = SS.gen_irt(tpl, rng, model="2PL", theta_sd=0.0, comp_b_sd=1.0, item_b_sd=0.62,
                                  item_la_sd=0.3, learn=0.3, offset=off, target_rate=float(C.y.mean()))
    y = (rng.random(tpl.n) < p).astype(float)
    return y, {"source_type": SS.SOURCE_TYPE, "may_decide": SS.MAY_DECIDE, "params": params, "planted": w}


def ou_offset_rows(C, tau_row, sd, rng):
    """DR.ou_offset with the OU time constant per row (its component's domain)."""
    n = len(C.df)
    key = C.users.astype(np.int64) * (int(C.comp.max()) + 1) + C.comp
    o = np.lexsort((C.df.t.values, key))
    k, t, tau = key[o], C.df.t.values[o], tau_row[o]
    first = np.r_[True, k[1:] != k[:-1]]
    dt = np.r_[0.0, np.diff(t)] / DAY
    r = np.where(first, 0.0, np.exp(-np.maximum(dt, 0.0) / tau))
    e = rng.standard_normal(n) * sd
    sq = np.sqrt(1 - r * r)
    u = np.empty(n)
    prev = 0.0
    for j in range(n):
        prev = e[j] if first[j] else r[j] * prev + sq[j] * e[j]
        u[j] = prev
    out = np.empty(n)
    out[o] = u
    return out


# ---------------------------------------------------------------- selection rules
def choose_corpus(S):
    return min(KAPPAS, key=lambda k: (S["mean"][str(k)], -k))


def choose_domains(S, kc):
    """kappa per domain: khat_d shrunk toward kc with weight n_d / (n_d + N0)."""
    out = {}
    for d, row in S["dom"].items():
        n = row["n"]
        if n <= 0:
            out[d] = {"n": 0, "khat": None, "w": 0.0, "kappa": kc}
            continue
        kh = min(KAPPAS, key=lambda k: (row["ll"][str(k)], -k))
        w = n / (n + N0)
        out[d] = {"n": n, "khat": kh, "w": w, "kappa": w * kh + (1 - w) * kc}
    return out


# ---------------------------------------------------------------- one job
def write_agg(name, agg, meta):
    AGG.mkdir(parents=True, exist_ok=True)
    tmp = AGG / f".{name}.json.tmp"
    tmp.write_text(json.dumps({**agg, "meta": meta}, default=str))
    os.replace(tmp, AGG / f"{name}.json")
    log("written", name, json.dumps({k: meta.get(k) for k in ("cal_s", "run_s", "chosen")}, default=str))


def job(cname, kind, f, jk):
    names = {a: f"{cname}-{kind}-f{f}-{a}" for a in JOBS[jk]}
    if all((AGG / f"{n}.json").exists() for n in names.values()):
        return log("exists", names)
    ES, GS = DR.e3()
    FL, Scaled, _ = DV.laws()
    C, PD = DR.corpus(cname)
    memo = PD.install_memo()
    DR.stubs(ES)
    if kind == "real":
        y, wmeta = C.y, None
    else:
        assert cname == FLOOR_CORPUS and kind in WORLDS, (cname, kind)
        y, wmeta = world(C, kind)
    y = np.asarray(y, float)
    I, K, item_comp, item_mc = C.item
    te = np.isin(C.users, C.groups[f])
    rws = np.flatnonzero(te)

    def obs(mask):
        d = C.df
        return ES.Obs(d.user_id.values.astype(np.int64), d.item_id.values.astype(np.int64), C.comp.astype(np.int64),
                      y, d.t.values, d.mc.values.astype(bool), d.help.values.astype(np.int8)).subset(mask)
    at = ES.Att(obs(te))
    base = {"learnersim": DR.ls_commit(), "world": wmeta, "memo": memo, "job": jk}
    SCR.mkdir(parents=True, exist_ok=True)

    def score_arm(arm, m, law, extra=None, **kw):
        if (AGG / f"{names[arm]}.json").exists():
            return
        ES.set_forgetting(law)
        t1 = time.time()
        o = ES.run_filter(at, m, adf=True, engine="own", **kw)
        ES.set_forgetting(None)
        assert np.isfinite(o["P"]).all()
        meta = {**base, "arm": arm, "forgetting": law.describe() if hasattr(law, "describe") else law,
                "run_s": round(time.time() - t1), "beta": float(m.beta), "clipped_share": o["clipped"] / len(rws),
                **(extra or {})}
        write_agg(names[arm], DV.aggregate(C.users[rws], C.gap[rws], y[rws], o["P"]), meta)

    def calib(tag, law, **kw):
        fp = SCR / f"{cname}-{kind}-f{f}-cal-{tag}.pkl"
        if fp.exists():
            return pickle.loads(fp.read_bytes())
        ES.set_forgetting(law)
        t0 = time.time()
        m = ES.calibrate(obs(~te), item_comp, item_mc, K, log=lambda *a: None, **{**CAL, **kw})
        ES.set_forgetting(None)
        m.meta["cal_s"] = round(time.time() - t0)
        fp.write_bytes(pickle.dumps(m))
        return m

    if jk == "REF":
        m = calib("LAZY", "actr", decay_read=False)
        score_arm("LAZY", m, "actr", {"cal_s": m.meta["cal_s"]}, decay_read=False)
        m = calib("READ", "actr", decay_read=True)
        score_arm("READ", m, "actr", {"cal_s": m.meta["cal_s"]}, decay_read=True)
        return
    m = calib("GAP", "actr", decay_read=True, **GAP_KW)
    assert m.meta.get("gap") is not None
    cal = {"cal_s": m.meta["cal_s"], "gap_theta": np.asarray(m.meta["gap"]).tolist(),
           "g28": ES.gap_at(m.meta["gap"], 28.0)}
    score_arm("GAP", m, "actr", cal, decay_read=True)
    dom = domain_of(cname, kind, K)
    nxt = np.asarray(C.groups[(f + 1) % 5])
    rng = np.random.default_rng(SEL_SEED + f)
    sel_l = rng.choice(nxt, size=len(nxt) // 2, replace=False)
    sel = np.isin(C.users, sel_l)
    ats = ES.Att(obs(sel))
    ys, ds = y[sel], dom[C.comp[sel]]
    selp = SCR / f"{cname}-{kind}-f{f}-selection.json"
    S = json.loads(selp.read_text()) if selp.exists() else {"mean": {}, "dom": {}}
    for k in KAPPAS:
        if str(k) in S["mean"]:
            continue
        ES.set_forgetting(Scaled(FL.make("actr"), k))
        o = ES.run_filter(ats, m, adf=True, engine="own", decay_read=True)
        ES.set_forgetting(None)
        ll = DR.ll_rows(ys, o["P"])
        S["mean"][str(k)] = float(ll.mean())
        for d in np.unique(dom):
            row = S["dom"].setdefault(str(int(d)), {"n": int((ds == d).sum()), "ll": {}})
            row["ll"][str(k)] = float(ll[ds == d].sum())
        selp.write_text(json.dumps(S))
    kc = choose_corpus(S)
    score_arm("KG", m, Scaled(FL.make("actr"), kc), {**cal, "chosen": kc, "selection": S["mean"],
                                                     "selection_rows": int(sel.sum())}, decay_read=True)
    kd = choose_domains(S, kc)
    kv = np.array([kd[str(int(d))]["kappa"] if str(int(d)) in kd else kc for d in dom], float)
    score_arm("KH", m, vec_law(FL, FL.make("actr"), kv),
              {**cal, "chosen": kc, "domains": kd, "n_domains": int(len(np.unique(dom)))}, decay_read=True)


# ---------------------------------------------------------------- analysis
def agg_path(cname, kind, f, a):
    p = AGG / f"{cname}-{kind}-f{f}-{a}.json"
    if p.exists() or a not in ("LAZY", "READ", "KAPPA"):
        return p
    return PRIOR_AGG / f"{cname}-{kind}-f{f}-{a}.json"


def load(cname, kind, arms):
    folds = FLOOR_FOLDS if kind != "real" else FOLDS
    pooled = {s: {"n": [], "y": [], "ll": {}, "p": {}, "h": {}} for s, _, _ in STRATA}
    metas = {}
    for f in folds:
        z = {a: json.loads(agg_path(cname, kind, f, a).read_text()) for a in arms}
        assert len({v["L"] for v in z.values()}) == 1
        for a in arms:
            metas[f"f{f}-{a}"] = z[a]["meta"]
        ref = z[arms[0]]
        for s, _, _ in STRATA:
            for a in arms:
                assert z[a][s]["n"] == ref[s]["n"] and np.allclose(z[a][s]["y"], ref[s]["y"]), (a, s)
            q = pooled[s]
            q["n"].append(np.array(ref[s]["n"], float))
            q["y"].append(np.array(ref[s]["y"]))
            for a in arms:
                q["ll"].setdefault(a, []).append(np.array(z[a][s]["ll"]))
                q["p"].setdefault(a, []).append(np.array(z[a][s]["p"]))
                q["h"][a] = q["h"].get(a, 0) + np.array(z[a][s]["h"], float)
    out = {}
    for s, q in pooled.items():
        out[s] = {"n": np.concatenate(q["n"]), "y": np.concatenate(q["y"]),
                  "ll": {k: np.concatenate(v) for k, v in q["ll"].items()},
                  "p": {k: np.concatenate(v) for k, v in q["p"].items()}, "h": q["h"]}
    ss = [s for s, _, _ in STRATA]
    out["all"] = {"n": sum(out[s]["n"] for s in ss), "y": sum(out[s]["y"] for s in ss),
                  "ll": {k: sum(out[s]["ll"][k] for s in ss) for k in arms},
                  "p": {k: sum(out[s]["p"][k] for s in ss) for k in arms},
                  "h": {k: sum(out[s]["h"][k] for s in ss) for k in arms}}
    return out, metas


def score(A, arms):
    bt = DR.Boot(len(A["all"]["n"]))
    keys = [s for s, _, _ in STRATA] + ["all"]
    pairs = [(r, x) for x in RIVALS for r in REFS] + [("KG", "KH"), ("GAP", "KG"), ("READ", "GAP")]
    if "KAPPA" in arms:
        pairs.append(("KAPPA", "KG"))
    out = {"D": {}, "citl": {}, "ece": {}, "logloss": {}, "clauses": {}}
    bs = {}
    for r, x in pairs:
        dd = {}
        for s in keys:
            n = A[s]["n"]
            if n.sum() == 0:
                dd[s] = {"n": 0}
                continue
            res = bt.ratio(A[s]["ll"][r] - A[s]["ll"][x], n)
            bs[(r, x, s)] = res["_bs"]
            dd[s] = DR.strip(res)
        out["D"][f"{r}-{x}"] = dd
    for s in keys:
        n = A[s]["n"]
        if n.sum() == 0:
            continue
        out["logloss"][s] = {a: float(A[s]["ll"][a].sum() / n.sum()) for a in arms}
        out["citl"][s] = {a: DR.strip(bt.ratio(A[s]["p"][a] - A[s]["y"], n)) for a in arms}
        out["ece"][s] = {a: DR.ece_hist(A[s]["h"][a]) for a in arms}
    for key, dd in out["D"].items():
        harms = [s for s in dd if s != "all" and dd[s].get("n", 0) and dd[s]["est"] < -HARM and dd[s]["hi"] < 0]
        c = {"D_all_lo_gt_0": dd["all"]["lo"] > 0, "D_long_lo_gt_0": dd.get(LONG, {}).get("lo", -1) > 0,
             "no_harm": not harms, "harms": harms, "D_all_hi_lt_0": dd["all"]["hi"] < 0}
        c["met"] = bool(c["D_all_lo_gt_0"] and c["D_long_lo_gt_0"] and c["no_harm"])
        out["clauses"][key] = c
    return out, bs


def adopt_verdict(x, per):
    if not per:
        return "UNANSWERABLE"
    vs_l = all(v["clauses"][f"LAZY-{x}"]["met"] for v in per.values())
    vs_r = all(v["clauses"][f"READ-{x}"]["met"] for v in per.values())
    if vs_l and vs_r:
        return pass_adopt(x)
    if vs_r:
        why = DV.F_READ_ONLY
    elif vs_l:
        why = DV.F_LAZY_ONLY
    elif all(v["clauses"][f"READ-{x}"]["D_all_hi_lt_0"] for v in per.values()):
        why = DV.F_LOSES
    else:
        why = DV.F_NODEC
    return f"{fail_adopt(x)}: {why}"


def hier_met(s):
    c = s["clauses"]["KG-KH"]
    return bool(c["D_all_lo_gt_0"] and c["no_harm"])


def hier_verdict(per):
    dom = {c: v for c, v in per.items() if c in DOMAIN_CORPORA}
    if not dom:
        return "UNANSWERABLE: no answerable corpus carries a domain field"
    return PASS_HIER if all(hier_met(v) for v in dom.values()) else FAIL_HIER


def floor_rule(x, sP, sN, bP, bN):
    diff = bP[("READ", x, LONG)] - bN[("READ", x, LONG)]
    d = {"est": sP["D"][f"READ-{x}"][LONG]["est"] - sN["D"][f"READ-{x}"][LONG]["est"],
         "lo": float(np.percentile(diff, 2.5)), "hi": float(np.percentile(diff, 97.5))}
    p_met = sP["clauses"][f"LAZY-{x}"]["met"] and sP["clauses"][f"READ-{x}"]["met"]
    n_met = sN["clauses"][f"LAZY-{x}"]["met"] and sN["clauses"][f"READ-{x}"]["met"]
    return {"pass": bool(p_met and not n_met and d["lo"] > 0), "pass_world": PASS_WORLD[x], "pass_world_adopts": p_met,
            "null_adopts": n_met, "D_G4_READ_x_pass_minus_null": d}


def hier_floor(sP, sN, bP, bN):
    diff = bP[("KG", "KH", "all")] - bN[("KG", "KH", "all")]
    d = {"est": sP["D"]["KG-KH"]["all"]["est"] - sN["D"]["KG-KH"]["all"]["est"],
         "lo": float(np.percentile(diff, 2.5)), "hi": float(np.percentile(diff, 97.5))}
    p, n = hier_met(sP), hier_met(sN)
    return {"pass": bool(p and not n and d["lo"] > 0), "pass_world_met": p, "null_met": n,
            "D_all_KG_KH_pass_minus_null": d}


def repro_check():
    """Every recomputed GAP aggregate with an e3-decay-rivals counterpart equals it."""
    out = {}
    for p in sorted(AGG.glob("*-GAP.json")):
        q = PRIOR_AGG / p.name
        if not q.exists():
            continue
        a, b = json.loads(p.read_text()), json.loads(q.read_text())
        dif = max(float(np.max(np.abs(np.array(a[s]["ll"]) - np.array(b[s]["ll"])), initial=0.0))
                  for s, _, _ in STRATA)
        out[p.stem] = {"max_abs_ll_diff": dif, "same": dif <= 1e-9}
    return {"files": out, "pass": bool(out) and all(v["same"] for v in out.values())}


def analyse(floor_only=False):
    rep = {"registration": "decay_kappa.py docstring", "floor": {}, "real": {}, "verdict": {}}
    sc, bss = {}, {}
    for w in WORLDS:
        try:
            A, metas = load(FLOOR_CORPUS, w, ARMS)
        except FileNotFoundError as e:
            rep["floor"][w] = {"missing": str(e)}
            continue
        sc[w], bss[w] = score(A, ARMS)
        rep["floor"][w] = {**sc[w], "chosen": {k: v.get("chosen") for k, v in metas.items() if v.get("chosen") is not None},
                           "domains": {k: v.get("domains") for k, v in metas.items() if v.get("domains")}}
    fl = {x: (floor_rule(x, sc[PASS_WORLD[x]], sc[NULL_WORLD], bss[PASS_WORLD[x]], bss[NULL_WORLD])
              if PASS_WORLD[x] in sc and NULL_WORLD in sc else None) for x in RIVALS}
    fl["HIER"] = (hier_floor(sc[HIER_PASS], sc[HIER_NULL], bss[HIER_PASS], bss[HIER_NULL])
                  if HIER_PASS in sc and HIER_NULL in sc else None)
    rep["floor"]["rules"] = fl
    rep["repro"] = repro_check()
    if floor_only or any(v is None for v in fl.values()):
        rep["verdict"] = "FLOOR ONLY" if floor_only else "INCOMPLETE FLOOR"
        (OUT / "report.json").write_text(json.dumps(rep, indent=1, default=float) + "\n")
        return rep
    pos = json.loads((OUT / "positivity.json").read_text())
    per = {}
    for c in CORPORA:
        if not pos[c]["answerable"]:
            rep["real"][c] = {"verdict": f"UNANSWERABLE ON {c}: too few answers after long gaps"}
            continue
        try:
            A, metas = load(c, "real", ARMS + ("KAPPA",))
        except FileNotFoundError as e:
            rep["real"][c] = {"missing": str(e)}
            continue
        per[c], _ = score(A, ARMS + ("KAPPA",))
        rep["real"][c] = {**per[c], "chosen": {k: v.get("chosen") for k, v in metas.items()
                                               if v.get("chosen") is not None and k.endswith("-KG")},
                          "domains": {k: v.get("domains") for k, v in metas.items() if v.get("domains")},
                          "selection": {k: v.get("selection") for k, v in metas.items() if v.get("selection")},
                          "gap_g28": {k: v.get("g28") for k, v in metas.items() if v.get("g28") is not None},
                          "learnersim": sorted({v["learnersim"] for v in metas.values()})}
    if any("missing" in v for v in rep["real"].values()):
        rep["verdict"] = "INCOMPLETE"
    elif not rep["repro"]["pass"]:
        rep["verdict"] = {"ALL": NO_REPRO}
    else:
        v = {f"ADOPT-{x}": adopt_verdict(x, per) if fl[x]["pass"] else no_floor(x) for x in RIVALS}
        v["HIER"] = hier_verdict(per) if fl["HIER"]["pass"] else no_floor("PER-DOMAIN DECAY RATES")
        rep["verdict"] = v
    (OUT / "report.json").write_text(json.dumps(rep, indent=1, default=float) + "\n")
    log("verdict", json.dumps(rep["verdict"]), "floor", json.dumps({k: (v or {}).get("pass") for k, v in fl.items()}))
    return rep


# ---------------------------------------------------------------- the formal screen
def screen():
    sys.path.insert(0, str(ROOT / "shared"))
    import formal_screen as FSc
    from hypothesis import strategies as hst
    ES, GS = DR.e3()
    FL, Scaled, _ = DV.laws()
    scr = FSc.Screen("e3-decay-kappa", "Does E3's decay rate chosen per corpus, or per domain shrunk toward the corpus "
                     "rate, with the gap term, beat both E3's lazy and flown reads on held-out answers?",
                     "studies/models/e3-decay-kappa/decay_kappa.py")
    big = 40 * DAY

    def run(m, items, comps, ys, t, law, **kw):
        ES.set_forgetting(law)
        ob = ES.Obs(np.zeros(len(items), np.int64), np.asarray(items, np.int64), np.asarray(comps, np.int64),
                    np.asarray(ys, float), np.asarray(t, float), np.zeros(len(items), bool),
                    np.zeros(len(items), np.int8))
        o = ES.run_filter(ES.Att(ob), m, adf=True, **kw)
        ES.set_forgetting(None)
        return o

    def draw():
        return hst.tuples(hst.integers(1, 3), hst.integers(0, 10 ** 6),
                          hst.lists(hst.tuples(hst.integers(0, 5), hst.integers(0, 1)), min_size=1, max_size=8),
                          hst.floats(0.0, 1.0), hst.lists(hst.floats(0.0, 1.0), min_size=3, max_size=3),
                          hst.floats(0.0, 1.0))

    def build(x):
        K, seed, pre, kappa, kv, k2 = x
        rng = np.random.default_rng(seed)
        its = [(float(rng.uniform(.3, 2)), float(rng.normal(0, 1)), .02, .97) for _ in range(6)]
        m = DR.make_model(ES, GS, K, rng.normal(0, .5, K).tolist(), rng.uniform(0, 1.5, K).tolist(),
                          rng.uniform(.05, 1, K).tolist(), its)
        items = [p[0] for p in pre]
        return m, items, [i % K for i in items], [p[1] for p in pre], rng, np.asarray(kv[:K])

    def with_gap(m, rng):
        m.meta["gap"] = np.abs(rng.normal(0, .3, ES.GAP_NP))
        return m

    def r1(x):
        m, items, comps, ys, rng, kv = build(x)
        t = np.full(len(items), big)
        lazy = run(m, items, comps, ys, t, "actr", decay_read=False)["P"]
        with_gap(m, rng)
        outs = {"KG": run(m, items, comps, ys, t, Scaled(FL.make("actr"), x[3]), decay_read=True)["P"],
                "KH": run(m, items, comps, ys, t, vec_law(FL, FL.make("actr"), kv), decay_read=True)["P"]}
        bad = [k for k, v in outs.items() if not np.array_equal(v, lazy)]
        return (not bad), float(len(bad))

    def gapped(x):
        m, items, comps, ys, rng, kv = build(x)
        n = len(items)
        t = np.r_[np.full(n, big), big + float(rng.uniform(1, 60)) * DAY]
        return m, items + [items[-1]], comps + [comps[-1]], ys + [1], t, rng, kv

    def r2(x):
        m, items, comps, ys, t, rng, kv = gapped(x)
        with_gap(m, rng)
        K = m.K
        a = run(m, items, comps, ys, t, vec_law(FL, FL.make("actr"), np.full(K, x[3])), decay_read=True)["P"]
        b_ = run(m, items, comps, ys, t, Scaled(FL.make("actr"), x[3]), decay_read=True)["P"]
        c_ = run(m, items, comps, ys, t, Scaled(FL.make("actr"), 1.0), decay_read=True)["P"]
        d_ = run(m, items, comps, ys, t, "actr", decay_read=True)["P"]
        return bool(np.array_equal(a, b_) and np.array_equal(c_, d_)), float(np.abs(a - b_).max() + np.abs(c_ - d_).max())

    def r3(x):
        x1 = (1,) + tuple(x[1:])
        m, items, comps, ys, t, rng, kv = gapped(x1)
        mu0 = float(m.prior.mu[0])
        pre_o = run(m, items[:-1], comps[:-1], ys[:-1], t[:-1], "actr", decay_read=True)["hist"]
        e = float(pre_o["s"][-1] - mu0 * pre_o["q"][-1])
        if e < 0:
            return True
        k_lo, k_hi = sorted((x[3], x[5]))
        mlo = run(m, items, comps, ys, t, vec_law(FL, FL.make("actr"), [k_lo]), decay_read=True)["m"][-1]
        mhi = run(m, items, comps, ys, t, vec_law(FL, FL.make("actr"), [k_hi]), decay_read=True)["m"][-1]
        return bool(mhi <= mlo + 1e-12), float(mhi - mlo)

    res = {"R1 no time elapsed: KG and KH (with the gap term) equal LAZY bit for bit (expected pass)":
           FSc.property_search(r1, draw(), max_examples=200, label="CODE-VERIFIED"),
           "R2 KH at one kappa equals KG; KG at kappa 1 equals GAP, bit for bit (expected pass)":
           FSc.property_search(r2, draw(), max_examples=200, label="CODE-VERIFIED"),
           "R3 one component, e >= 0, a gap: the forecast mean is non-increasing in its kappa (expected pass)":
           FSc.property_search(r3, draw(), max_examples=300, label="CODE-VERIFIED")}
    for v in res.values():
        if "minimal_counterexample" in v:
            v["minimal_counterexample"] = repr(v["minimal_counterexample"])
    scr.tier("hypothesis", "run_filter on LearnerSim 726e620, one learner", res)
    for k, v in res.items():
        scr.flag(f"{k.split()[0]} as called", f"called pass; got {'pass' if v['pass'] else 'REFUTED'}", "CODE-VERIFIED",
                 call="right" if v["pass"] else "wrong")
    lean = FSc.lean_status(None, {})
    import feasibility as F
    for c in CORPORA:
        for x in RIVALS:
            scr.candidate(f"{x} over LAZY and READ on {c} (real)", {"arm": x}, FSc.call({}, [F.ge("minD_all_lo", 0.0)]),
                          {}, "ILLUSTRATIVE", note="the screen predicts no held-out number: DEPENDS")
    for x, w in PASS_WORLD.items():
        scr.candidate(f"{x} in floor world {w}", {"world": WORLDS[w]}, {"call": "FEASIBLE"}, {"minD_G4_lo": "> 0"},
                      "ILLUSTRATIVE", note="planted pass world")
        scr.candidate(f"{x} in floor world {NULL_WORLD}", {"world": "e3-decay-rivals FD2"},
                      {"call": "INFEASIBLE", "because": ["the whole state decays on the law's scale: READ is about right"]},
                      {}, "ILLUSTRATIVE", note="null world")
    scr.note("R1-R2 make KG and KH strict generalisations of LAZY (no time), GAP (kappa 1) and each other (one domain); "
             "R3 gives the direction of a component's kappa after a gap.")
    path = scr.write(OUT, lean=lean, results_read="none of this study's floor or real runs; e3-decay-rivals' published "
                     "report was read before this file")
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "label"} for k, v in res.items()}, indent=1, default=str))
    return path


# ---------------------------------------------------------------- the registration record
def register(screen_file):
    sys.path.insert(0, str(ROOT / "shared"))
    import feasibility as F
    reg = F.Registration(__file__)
    reg.formal_screen("run", file=screen_file)
    conds = [F.ge("minD_all_lo", 1e-12), F.ge("minD_G4_lo", 1e-12), F.ge("no_harm", 1.0)]
    for x in RIVALS:
        v = reg.verdict(f"ADOPT-{x}", pass_adopt(x), fail_adopt(x), conds)
        v.arm(x, {"minD_all_lo": (-0.01, 0.01), "minD_G4_lo": (-0.05, 0.05), "no_harm": (0.0, 1.0)},
              F.formula("D is a difference of mean log losses of two forecasts equal with no elapsed time (R1); "
                        "the ranges are of the size one rival of e3-decay-rivals reached on one corpus; "
                        "minD is the minimum over two corpora and two references", HARM=HARM))
        pw = WORLDS[PASS_WORLD[x]]
        v.floor_world("pass", PASS_WORLD[x], {"minD_all_lo": 0.001, "minD_G4_lo": 0.005, "no_harm": 1.0},
                      F.plant(seeds=[pw["seed"]], setting=f"{pw} (values it must give)"))
        v.floor_world("null", NULL_WORLD, {"minD_all_lo": -0.002, "minD_G4_lo": -0.01, "no_harm": 1.0},
                      F.plant(seeds=[43], setting="FD2: the whole state decays at tau 1 d, no dip"))
    vh = reg.verdict("HIER", PASS_HIER, FAIL_HIER, [F.ge("D_KG_KH_all_lo", 1e-12), F.ge("no_harm", 1.0)])
    vh.arm("KH", {"D_KG_KH_all_lo": (-0.005, 0.005), "no_harm": (0.0, 1.0)},
           F.formula("KH equals KG when every domain picks the corpus kappa (R2); a domain moves at most from kappa_C "
                     "to its own grid optimum, and e3-decay-rivals' corpus-level kappa curve is of this size"))
    vh.floor_world("pass", HIER_PASS, {"D_KG_KH_all_lo": 0.0005, "no_harm": 1.0},
                   F.plant(seeds=[62], setting="tau 60 d on domain 0, 1 d on domain 1"))
    vh.floor_world("null", HIER_NULL, {"D_KG_KH_all_lo": -0.0005, "no_harm": 1.0},
                   F.plant(seeds=[61], setting="tau 60 d on both domains"))
    pos = json.loads((OUT / "positivity.json").read_text())

    def pos_ok(p):
        return all(p[c]["answerable"] == (p[c][LONG]["rows"] >= DR.POS_ROWS and p[c][LONG]["learners"] >= DR.POS_LEARNERS)
                   for c in CORPORA) and any(p[c]["answerable"] for c in CORPORA)
    thin = json.loads(json.dumps(pos))
    for c in CORPORA:
        thin[c][LONG] = {"rows": 10, "learners": 3}
        thin[c]["answerable"] = True
    reg.floor_check("POSITIVITY", pos_ok, what="held-out answers after >= 7 days: >= 2000 rows, >= 100 learners",
                    mutations={"as measured (e3-decay-read's)": pos, "G4 thinned, still marked answerable": thin})

    def mk(dl, dr, dh=0.0):
        c = lambda d: {"met": d > 0, "D_all_hi_lt_0": d < 0, "D_all_lo_gt_0": d > 0, "no_harm": True}  # noqa: E731
        return {"clauses": {"LAZY-KG": c(dl), "READ-KG": c(dr), "LAZY-KH": c(dl), "READ-KH": c(dr), "KG-KH": c(dh)},
                "D": {"READ-KG": {LONG: {"est": dr}}, "KG-KH": {"all": {"est": dh}}}}

    def rule_ok(x):
        sP, sN, bP, bN = x
        return floor_rule("KG", sP, sN, bP, bN)["pass"]
    good = (mk(.01, .01), mk(.01, -.01), {("READ", "KG", LONG): np.full(50, .01)},
            {("READ", "KG", LONG): np.full(50, -.01)})
    bad = (mk(.01, .01), mk(.01, .01), {("READ", "KG", LONG): np.full(50, .01)},
           {("READ", "KG", LONG): np.full(50, .01)})
    reg.floor_check("FLOOR-RULE", rule_ok, what="pass world adopts vs both refs, null does not, contrast lo > 0",
                    mutations={"separated worlds": good, "null also adopts, equal D": bad})

    def hier_ok(x):
        sP, sN, bP, bN = x
        return hier_floor(sP, sN, bP, bN)["pass"]
    hgood = (mk(0, 0, .01), mk(0, 0, -.01), {("KG", "KH", "all"): np.full(50, .01)},
             {("KG", "KH", "all"): np.full(50, -.01)})
    hbad = (mk(0, 0, .01), mk(0, 0, .01), {("KG", "KH", "all"): np.full(50, .01)},
            {("KG", "KH", "all"): np.full(50, .01)})
    reg.floor_check("HIER-FLOOR", hier_ok, what="FDOM separates KH from KG, FSH does not, contrast lo > 0",
                    mutations={"domains separate": hgood, "one rate fits every domain too": hbad})

    def two_ref_ok(per):
        return adopt_verdict("KG", per).startswith("ADOPT ")
    reg.floor_check("TWO-REFERENCES", two_ref_ok, what="ADOPT needs both references on every corpus",
                    mutations={"both refs, both corpora": {"a": mk(.01, .01), "b": mk(.01, .01)},
                               "loses to LAZY on one corpus": {"a": mk(.01, .01), "b": mk(-.01, .01)}})

    def dir_ok(per):
        return hier_verdict(per) == PASS_HIER
    reg.floor_check("DIRECTION", dir_ok, what="HIER needs D(KG, KH) signed above 0 on the domain corpus",
                    mutations={"KH better": {"bridge06": mk(0, 0, .01)},
                               "KH worse (sign flipped)": {"bridge06": mk(0, 0, -.01)}})
    return reg.write(OUT / "feasibility.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("screen", "register", "domains", "job", "analyse"))
    ap.add_argument("--corpus")
    ap.add_argument("--kind", default="real")
    ap.add_argument("--fold", type=int)
    ap.add_argument("--job", choices=tuple(JOBS))
    ap.add_argument("--screen-file")
    ap.add_argument("--floor-only", action="store_true")
    a = ap.parse_args()
    if a.cmd == "screen":
        screen()
    elif a.cmd == "register":
        register(a.screen_file)
    elif a.cmd == "domains":
        domains()
    elif a.cmd == "job":
        job(a.corpus, a.kind, a.fold, a.job)
    else:
        analyse(a.floor_only)


if __name__ == "__main__":
    main()
