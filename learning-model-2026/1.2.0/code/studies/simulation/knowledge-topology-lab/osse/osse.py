"""
KTL step 2 (handover section 6; plan section 12): an observing-system simulation experiment in LearnerSim. At an equal
per-learner budget, which observation design recovers which target the programme cares about, do the observability
map's predictions hold, and which design is cheapest per target? This docstring is the registration.

WORLDS (LearnerSim dev d8f9dce, `sim.py`; defaults untouched, every switch set on this study's branches only). Five
families, each a pair of worlds that differ on the target: world A, and a twin B whose one nuisance is fixed on the
spent seeds 0, 1 so that B matches A on the LOG channel (`calibrate`, out/calibration.json: among grid points within
TIE_BAND 3 of the grid's smallest LOG lambda, the smallest nuisance change; amended from "the smallest lambda" before
any other design was run, because that rule picked noise-level differences).
  DUR       durable level vs item trace (map row C3): B has G_PRACTICE x .5 and MEM_DUR .6 (A .3). Target: theta/L
            of c1 a week after practice, A .477 against B .373 on the spent seeds (margin .05).
  ROUTE     independent vs externally routed success (plan 12 E): in A, 30% of practice answers come by an unlogged
            external route (ANSWER_AI: right .95, no learning); B has no route and c1's starting theta x 1.5.
            Target: theta/L of c1 a week on, .431 against .568 (margin .05).
  XFER      spillover vs common cause (R5): A has direct transfer on (XFER 1); B has it off and starts with, per learner,
            the gain A's transfer gave each partner component by the end of practice (a common cause matched on every
            post-practice state). Target: c2's start-to-end gain (margin .02).
  PRE-DIR   prerequisite direction (C1, R1): PREREQ_GATE 2, A c2 before c3, B c3 before c2; no difficulty shift needed
            (LOG lambda .1 at none). Target: the direction (1 against 0; margin .5).
  PRE-GATE  gate form (R1): c3 has prerequisites c1 and c2; A conjunctive (P2, soft minimum), B compensatory (P1r,
            weighted share); no shift needed (LOG lambda -2.9). Target: the form (1 against 0; margin .5).
Two more worlds per family make the floor: P (A with every item the family touches, composites of its edge included,
+PLANT 1.5 logit harder) and N (A on another random stream: the same law). AS (A whose probes do not teach) gives the
static-reading secondary.

DESIGNS (`sim.py` docstring): LOG, DELAY, NOVEL, PAIRED, INTEG, PREPOST, and ORDER (PRE-* only), each 12 answers per
learner beyond the shared 24-answer practice log; probes teach (learn on), as LearnerSim's attempts do; the laws
compared are simulated with the probes acting, so every reading is the state-aware one (dx/ rows D1-D2).

INSTRUMENT. Screen version 2's discriminant (shared/feasibility.py channel_tie(version=2), on statistics whitened by
whiten_pair): per design, the per-learner statistics are the four practice-session accuracies plus the design's own
(osse.sim.channel); ORDER's two order groups are strata whose noncentralities add. lambda_adj(n) - 1.645 sd(n) -
lambda_crit (7.85) = MARGIN at n = 1500 learners per world (the programme's paired-worlds n). n* is the n at which
MARGIN reaches 0 (learners per world; every design costs the same 36 answers a learner, so n* is the cost). The
instrument is checked against channel_tie itself on every unstratified floor cell (FL-SCREEN).
INTERVALS. 90% bootstrap: seeds (world clusters) resampled on the reading's 12 seeds; learners within seed on the
floor's 2 spent seeds. 1000 draws.

REGISTERED VERDICTS.
  CELL (per design, read in every family): pass "RECOVERED: <design> SEPARATES <family> FROM ITS TWIN AT N 1500
       (n* <x> [<lo>, <hi>])" when MARGIN_LO, the 5th percentile of MARGIN, is >= 0 (strictly, > 0); fail "NOT
       RECOVERED: <design> TIES <family> WITH ITS TWIN AT N 1500" when the 95th percentile is < 0; else "UNSETTLED:
       <design> ON <family> AT N 1500 (MARGIN [<lo>, <hi>])". Sign: + (separation).
  MAP: pass "THE MAP PREDICTS THE OSSE: <k> OF <m> CALLED CELLS AS CALLED" when MAP_AGREE_SHARE >= .80; fail "THE MAP
       MISPREDICTS THE OSSE: <k> OF <m> CALLED CELLS AS CALLED; WRONG: <cells>". A called cell is one the formal
       screen (out/formal-screen-ktl-osse-20261218T112622Z.json, committed a1ad4114fc before any design result) calls
       SEP or TIE: 27 cells. SEP is right when RECOVERED, TIE when NOT RECOVERED; UNSETTLED is wrong for either.
  CHEAPEST (descriptive, per family): "CHEAPEST FOR <family>: <design> (n* <x> [<lo>, <hi>])", the RECOVERED design
       with the smallest n*; "CHEAPEST FOR <family>: <d1> OR <d2> (n* intervals overlap)" when the next one's interval
       overlaps; "NO DESIGN RECOVERS <family> AT N 1500" when none does, which files a data or research request.
SECONDARY (declared, no verdict): SA, the static-reading misfit: per family and design, MARGIN between A and AS (the
same world with probes that do not teach); separated means a reading that treats the probes as pure measurement is
detectably wrong about the law it reads. And each pair's target gap against its margin.

FLOOR (spent seeds 0, 1; registered before the reading seeds were drawn):
  FL-PLANT  every design separates the plant (A against P) in every family: 32 of 32 cells RECOVERED.
  FL-NULL   the null pair (A against N) is RECOVERED in at most 2 of 32 cells (the guard's 5% gives 1.6 expected).
  FL-SCREEN on every unstratified A-P and A-N cell (60), the instrument's tie call equals channel_tie(version=2)'s.
No rerun is precommitted: a floor that fails is investigated.
FLOOR AMENDMENT (before registration, spent seeds only): the first floor planted .20 logit and found every A-P cell
short of separation (margins -9 to 0). Investigated: an item's difficulty enters only the logistic part of
respond(logistic_resp(eta), known), so .20 logit moved practice accuracy by .007 (a design effect of the simulator, not
a code fault; the plant was applied, checked on the run files). A plant sweep on spent seed 0 (DUR, LOG and NOVEL: .5,
1.0, 1.5 logit gave accuracy shifts .006, .017, .032 and LOG margins -15, -3, +23) set PLANT 1.5, the smallest that
separates LOG there; the floor was rerun with it (only the P worlds rerun; A, B and N kept). The .20 floor's P runs
are kept in scratch, its result in this paragraph.

REPAIR R1 (18 Dec 2026, after the first reading; the repair rule, CLAUDE.md "a broken reading is repaired or
withdrawn by rule"; registered here before it is run on the reading seeds). The bootstrap resampled world A's and
world B's seeds (on the floor, learners within seed) INDEPENDENTLY, though A and B are branches of the same warm worlds
and the same learners. That breaks the pairing: each draw carries seed-to-seed (or learner-to-learner) variation that
cancels in the pooled point estimate, so the intervals were inflated upward (first reading, DUR LOG: margin 12.8,
interval [3.6, 72.0]; ROUTE PREPOST 118 [46, 295]) and true ties read UNSETTLED. A code error (an unpaired resample
of a paired design), not a property of the data. Repair: paired resampling, one draw of seed indices (or of learner
positions within each seed) indexing both worlds (`cell`). Its check, on spent seeds only: the floor recomputed with
it (out/floor-r1.json) must pass FL-PLANT, FL-NULL and FL-SCREEN as registered. The verdicts, thresholds and pass
rules are unchanged; the first reading is kept as superseded (out/reading-cells-superseded-r0.json,
out/reading-superseded-r0.json: MAP read "MISPREDICTS ... 10 OF 27", and is not the verdict). An infinite n* in a
draw is held at 1e12 so its quantiles are defined (the first reading's n* intervals were NaN where a draw had none).

FORMAL SCREEN. formal.py (Registration.formal_screen("run")): 27 map-based calls, a SymPy structural reduction (XFER's
five post-practice designs TIE-STRUCTURAL, everything else IDENTIFIED: the map's other ties are practical, not
structural) and Z3 (separation monotone in n; each of the three cell outcomes producible). Scored at the reading.

NOT LATENT. No verdict estimates a latent state: each reads the separability of two simulated laws, which is a property
of the protocol; the identifiability screen is the instrument here, not a check on it.

SEEDS. Reading 2617-2628 (12 warm worlds of 1,500 learners, each running A, B and AS), spares 2629-2630 for a failed
world's rerun only; reserved in studies/simulation/whole-model/holdout.yaml in the registering commit. Floor and
calibration on spent seeds 0, 1. No corpus is read. Local CPU, about 10 minutes; CHECKPOINT=short.

    LEARNERSIM_MODEL=<checkout at d8f9dce>/model LDA_SCRATCH_DIR=<scratch> python3 osse.py calibrate|floor|register|read|report
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "shared"))
import sim  # noqa: E402

OUT = HERE / "out"
import paths  # noqa: E402

SCRATCH = paths.scratch_root()
CACHE = SCRATCH / "osse-cache"
RUNS = SCRATCH / "osse-runs"          # per-run npz files (scratch; aggregates are committed under out/)

N_STUDY = 1500          # learners per world at which a cell is read (the programme's paired-worlds n)
ALPHA, POWER, GUARD_Z = 0.05, 0.80, 1.645
SPENT_SEEDS = (0, 1)    # calibration and floor (spent: readback-designs' and earlier floors)
READ_SEEDS = tuple(range(2617, 2629))   # reserved in holdout.yaml at registration
SPARE_SEEDS = (2629, 2630)
N_BOOT = 1000
PLANT = 1.50            # floor plant: logits added to every item difficulty the family touches (.20 gave .007 accuracy; see the docstring)
MARGIN = {"DUR": .05, "ROUTE": .05, "XFER": .02, "PRE-DIR": .5, "PRE-GATE": .5}

# -- worlds -------------------------------------------------------------------------------------------------------
A_WORLD = {
    "DUR": {},
    "ROUTE": {"ai_share": sim.AI_SHARE},
    "XFER": {"XFER": 1},
    "PRE-DIR": {"PREREQ_GATE": 2, "links": [("c2", "c3")]},
    "PRE-GATE": {"PREREQ_GATE": 2, "links": [("c1", "c3"), ("c2", "c3")]},
}
# the twins' nuisance values, fixed by `calibrate` on the spent seeds (out/calibration.json) before registration
TWIN = {
    "DUR": {"G_PRACTICE_X": 0.5, "MEM_DUR": None},
    "ROUTE": {"theta_x": None},
    "XFER": {"XFER": 0, "xfer_twin": True},
    "PRE-DIR": {"PREREQ_GATE": 2, "links": [("c3", "c2")], "delta_shift": None},
    "PRE-GATE": {"PREREQ_GATE": 1, "links": [("c1", "c3"), ("c2", "c3")], "delta_shift": None},
}
GRID = {
    "DUR": [{"MEM_DUR": m} for m in (0.3, 0.6, 0.9, 1.2, 1.5, 1.8, 2.1, 2.4, 3.0)],
    "ROUTE": [{"theta_x": f} for f in (1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8)],
    "PRE-DIR": [{"delta_shift": {"c2": a, "c3": b}} for a in (-.6, -.3, 0.0, .3, .6) for b in (-.6, -.3, 0.0, .3, .6)],
    "PRE-GATE": [{"delta_shift": {"c3": a}} for a in (-.6, -.45, -.3, -.15, 0.0, .15, .3, .45, .6)],
}


def calibrated() -> dict:
    p = OUT / "calibration.json"
    return json.loads(p.read_text())["chosen"] if p.exists() else {}


def world_setting(fam: str, world: str, chosen: dict | None = None) -> dict:
    """The setting of a family's world: A, B (the calibrated twin), P (A planted), N (A on another stream), AS (A with
    probes that do not teach: the static model's law)."""
    if world in ("A", "P", "N", "AS"):
        st = dict(A_WORLD[fam])
        if world == "P":
            st["plant"] = PLANT
        if world == "N":
            st["reseed"] = 7777
        if world == "AS":
            st["learn_probes"] = False
        return st
    if world == "B":
        st = dict(TWIN[fam])
        ch = (chosen if chosen is not None else calibrated()).get(fam, {})
        st.update(ch)
        assert all(v is not None for v in st.values()), f"{fam}: twin not calibrated"
        return st
    raise ValueError(world)


def xfer_add(W, w0, seed) -> np.ndarray:
    """XFER's twin: per learner, the spillover world A realised by the end of the practice phase (A's theta minus the
    same learners' theta with XFER off, same stream), on every component but the practised one."""
    th = {}
    for x in (1, 0):
        r = sim.Runner(W, w0, seed, "XFER", {"XFER": x})
        with sim.constants(W, **r.module_constants()):
            b = r.new_branch()
            r.practice(b)
            th[x] = b.theta.copy()
    d = np.maximum(th[1] - th[0], 0.0)
    d[:, sim.comps(W)["c1"]] = 0.0
    return d


def run_file(phase: str, seed: int, fam: str, world: str, tag: str = "") -> Path:
    return RUNS / phase / f"s{seed}-{fam}-{world}{tag}.npz"


def run_one(job):
    """(phase, seed, fam, world, setting or None, designs, tag) -> path; skips a file already on disk."""
    phase, seed, fam, world, setting, designs, tag = job
    p = run_file(phase, seed, fam, world, tag)
    if p.exists():
        return str(p)
    W, commit = sim.load()
    w0 = sim.warm(W, seed, CACHE)
    st = dict(setting if setting is not None else world_setting(fam, world))
    if st.pop("xfer_twin", False):
        st["theta_add"] = xfer_add(W, w0, seed)
    r = sim.Runner(W, w0, seed, fam, st).run(designs)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.stem + ".tmp.npz")
    np.savez_compressed(tmp, commit=commit, setting=json.dumps({k: v for k, v in st.items() if k != "theta_add"}),
                        **sim.flatten(r))
    tmp.replace(p)
    return str(p)


def load_runs(phase, seeds, fam, world, tag=""):
    out = []
    for s in seeds:
        z = np.load(run_file(phase, s, fam, world, tag), allow_pickle=False)
        out.append(sim.unflatten(z))
    return out


# -- the separation instrument (screen version 2's discriminant, with its n* and a seed-cluster bootstrap) -------------
def _whiten(XA, XB):
    import feasibility as F
    A_w, B_w, keep = F.whiten_pair(XA, XB)
    return A_w, B_w


def sep_terms(XA, XB):
    """Per-unit terms of screen v2 after whitening: l1 = sum d^2/(va+vb), nu1 = sum (va/na+vb/nb)/(va+vb), and
    sum nu1_i^2. lambda_adj(n) = n (l1 - nu1); its null sd = n sqrt(2 sum nu1_i^2)."""
    A, B = _whiten(XA, XB)
    if A.shape[1] == 0:
        return 0.0, 0.0, 0.0
    va, vb = A.var(0, ddof=1), B.var(0, ddof=1)
    d = A.mean(0) - B.mean(0)
    s = np.maximum(va + vb, 1e-12)
    l1 = d ** 2 / s
    nu1 = (va / len(A) + vb / len(B)) / s
    return float(l1.sum()), float(nu1.sum()), float((nu1 ** 2).sum())


def crit() -> float:
    import feasibility as F
    return F._lambda_crit(1, ALPHA, POWER)


def reading_at(terms_list, n: int) -> dict:
    """Combine strata (each {l1, nu1, nu2, share}) at n units per world: lambda_adj, sd, margin = lambda_adj - z sd -
    crit (separated iff > 0) and n* (the n at which margin reaches 0; inf if never)."""
    lam = sum(t["share"] * n * (t["l1"] - t["nu1"]) for t in terms_list)
    var = sum(2 * (t["share"] * n) ** 2 * t["nu2"] for t in terms_list)
    sd = math.sqrt(var)
    c = crit()
    per = sum(t["share"] * (t["l1"] - t["nu1"]) for t in terms_list) - GUARD_Z * math.sqrt(
        sum(2 * t["share"] ** 2 * t["nu2"] for t in terms_list))
    nstar = c / per if per > 0 else math.inf
    return {"lambda": lam, "sd": sd, "crit": c, "margin": lam - GUARD_Z * sd - c, "nstar": nstar}


def pooled(R: list, design: str):
    """A world's runs (one per seed) -> (units x statistics, strata or None, seed index per unit)."""
    X, g = zip(*[sim.channel(r, design) for r in R])
    sid = np.concatenate([np.full(len(x), i) for i, x in enumerate(X)])
    return np.concatenate(X), (None if g[0] is None else np.concatenate(g)), sid


def terms_of(XA, gA, XB, gB):
    if gA is None:
        l1, nu1, nu2 = sep_terms(XA, XB)
        return [{"l1": l1, "nu1": nu1, "nu2": nu2, "share": 1.0}]
    out = []
    for g in (0, 1):
        l1, nu1, nu2 = sep_terms(XA[gA == g], XB[gB == g])
        out.append({"l1": l1, "nu1": nu1, "nu2": nu2, "share": float((gA == g).mean())})
    return out


def design_terms(RA: list, RB: list, design: str):
    """Pooled per-learner statistics of a design in two worlds (lists of runs, one per seed) -> strata terms."""
    XA, gA, _ = pooled(RA, design)
    XB, gB, _ = pooled(RB, design)
    return terms_of(XA, gA, XB, gB)


def check_against_screen(RA, RB, design, n=N_STUDY):
    """The instrument agrees with shared/feasibility.py's channel_tie (version 2) on an unstratified design."""
    import feasibility as F
    XA, _, _ = pooled(RA, design)
    XB, _, _ = pooled(RB, design)
    A, B = _whiten(XA, XB)
    wa = F.world("A", 0, {"ch": {f"s{i}": A[:, i] for i in range(A.shape[1])}})
    wb = F.world("B", 1, {"ch": {f"s{i}": B[:, i] for i in range(B.shape[1])}})
    ct = F.channel_tie(wa["obs"]["ch"], wb["obs"]["ch"], n, version=2)
    ours = reading_at(design_terms(RA, RB, design), n)
    return {"screen_ties": bool(ct["ties"]), "ours_ties": bool(ours["margin"] <= 0),
            "screen_lambda": ct["lambda"], "ours_lambda": ours["lambda"]}


def cell(RA, RB, design, n=N_STUDY, boot=0, rng=None) -> dict:
    """A (design, pair) cell: the pooled reading and, with boot > 0, a 90% bootstrap of margin and n*: resampling
    seeds (world clusters) when there are at least 4, else learners within each seed (the floor's two spent seeds)."""
    XA, gA, sA = pooled(RA, design)
    XB, gB, sB = pooled(RB, design)
    out = reading_at(terms_of(XA, gA, XB, gB), n)
    out["unit"] = "seed" if len(RA) >= 4 else "learner"
    if boot:
        m, ns = [], []
        rowsA = [np.flatnonzero(sA == i) for i in range(len(RA))]
        rowsB = [np.flatnonzero(sB == i) for i in range(len(RB))]
        # PAIRED resampling (repair R1, see the docstring): A and B are branches of the same warm worlds and the same
        # learners, so one draw of seeds (or of learners within each seed) indexes both worlds.
        assert len(RA) == len(RB) and all(len(a) == len(b) for a, b in zip(rowsA, rowsB))
        for _ in range(boot):
            if out["unit"] == "seed":
                pick = rng.integers(0, len(RA), len(RA))
                ia = np.concatenate([rowsA[i] for i in pick])
                ib = np.concatenate([rowsB[i] for i in pick])
            else:
                pos = [rng.integers(0, len(r), len(r)) for r in rowsA]
                ia = np.concatenate([r[q] for r, q in zip(rowsA, pos)])
                ib = np.concatenate([r[q] for r, q in zip(rowsB, pos)])
            r = reading_at(terms_of(XA[ia], None if gA is None else gA[ia], XB[ib], None if gB is None else gB[ib]), n)
            m.append(r["margin"])
            ns.append(r["nstar"])
        out["margin_90"] = [float(np.quantile(m, .05)), float(np.quantile(m, .95))]
        ns = np.minimum(ns, 1e12)   # an infinite n* (no separation at any n) as a large finite value, so quantiles hold
        out["nstar_90"] = [float(np.quantile(ns, .05)), float(np.quantile(ns, .95))]
    return out


def call(c: dict) -> str:
    """RECOVERED: the 90% interval of the margin lies above 0; NOT RECOVERED: below 0; UNSETTLED: it straddles 0."""
    lo, hi = c["margin_90"]
    return "RECOVERED" if lo > 0 else ("NOT RECOVERED" if hi < 0 else "UNSETTLED")


def target_value(fam: str, runs: list, world: str) -> float:
    """The world's target, pooled over seeds: DUR, ROUTE theta/L of c1 a week on; XFER the spillover on c2 (A: its
    realised theta/L gain over the twin's own, B: 0); PRE-*: 1 for A's structure, 0 for B's."""
    if fam in ("DUR", "ROUTE"):
        return float(np.mean([r["targets"]["T_c1_week"].mean() for r in runs]))
    if fam == "XFER":
        return float("nan")   # set from the pair in pair_targets
    return 1.0 if world == "A" else 0.0


def pair_targets(fam, RA, RB):
    if fam == "XFER":
        a = float(np.mean([(r["targets"]["T_c2_end"] - r["targets"]["T_c2_start"]).mean() for r in RA]))
        b = float(np.mean([(r["targets"]["T_c2_end"] - r["targets"]["T_c2_start"]).mean() for r in RB]))
        return a, b   # A's start-to-end gain on c2 includes the spillover; B's twin starts raised and gains ~0
    return target_value(fam, RA, "A"), target_value(fam, RB, "B")


# -- commands -------------------------------------------------------------------------------------------------------
def pool(jobs, workers):
    t0 = time.time()
    with ProcessPoolExecutor(workers) as ex:
        for i, p in enumerate(ex.map(run_one, jobs)):
            if (i + 1) % 10 == 0 or i + 1 == len(jobs):
                print(f"  {i + 1}/{len(jobs)} runs, {time.time() - t0:.0f} s", flush=True)


TIE_BAND = 3.0   # LOG lambda within this of the grid's minimum counts as equally close (about the null sd of lambda)


def nuisance_distance(fam: str, g: dict) -> float:
    """How far a twin's nuisance moves from world A's setting (the parsimony tie-break)."""
    if fam == "DUR":
        return abs(g["MEM_DUR"] - 0.3)   # the release base's MEM_DUR
    if fam == "ROUTE":
        return abs(g["theta_x"] - 1.0)
    return sum(abs(v) for v in g["delta_shift"].values())


def cmd_calibrate(args):
    """The twins' nuisance values on the spent seeds: for each family, the grid point whose LOG channel is closest to
    world A's (smallest LOG margin). Writes out/calibration.json. XFER's twin is constructed, not calibrated."""
    jobs = []
    for s in SPENT_SEEDS:
        for fam, grid in GRID.items():
            jobs.append(("calib", s, fam, "A", world_setting(fam, "A"), ["LOG"], ""))
            for gi, g in enumerate(grid):
                st = dict(TWIN[fam])
                st.update(g)
                jobs.append(("calib", s, fam, "B", st, ["LOG"], f"-g{gi}"))
    pool(jobs, args.workers)
    res, chosen = {}, {}
    for fam, grid in GRID.items():
        RA = load_runs("calib", SPENT_SEEDS, fam, "A")
        rows = []
        for gi, g in enumerate(grid):
            RB = load_runs("calib", SPENT_SEEDS, fam, "B", f"-g{gi}")
            c = reading_at(design_terms(RA, RB, "LOG"), N_STUDY)
            rows.append({"grid": g, "lambda": c["lambda"], "margin": c["margin"], "nstar": c["nstar"],
                         "target_B": target_value(fam, RB, "B") if fam in ("DUR", "ROUTE") else None})
        lmin = min(r["lambda"] for r in rows)
        near = [i for i, r in enumerate(rows) if r["lambda"] <= lmin + TIE_BAND]
        best = min(near, key=lambda i: nuisance_distance(fam, grid[i]))
        res[fam] = {"rows": rows, "best": best, "target_A": target_value(fam, RA, "A") if fam in ("DUR", "ROUTE")
                    else None}
        chosen[fam] = grid[best]
        print(fam, "chosen", grid[best], "LOG lambda %.1f (crit %.2f)" % (rows[best]["lambda"], crit()))
    (OUT / "calibration.json").write_text(json.dumps({"seeds": list(SPENT_SEEDS), "n": N_STUDY, "rule":
        "among grid points whose LOG lambda (screen v2 discriminant, pooled spent seeds) is within TIE_BAND of the "
        "grid's minimum, the one with the smallest nuisance change from world A (nuisance_distance); amended before "
        "the floor from 'the smallest LOG lambda', which picked noise-level differences (PRE-DIR c3 -.3 at lambda -1.0 "
        "against .1 at no shift)", "tie_band": TIE_BAND, "families": res,
        "chosen": chosen, "pinned": sim.PINNED}, indent=1) + "\n")


def worlds_jobs(phase, seeds, worlds):
    jobs = []
    for s in seeds:
        for fam in sim.FAMILIES:
            for wd in worlds:
                jobs.append((phase, s, fam, wd, None, sim.designs_of(fam), ""))
    return jobs


def table(phase, seeds, pairs, boot, seed_rng):
    """{fam: {pair: {design: cell}}} for pairs like ("A", "B")."""
    rng = np.random.default_rng(seed_rng)
    out = {}
    for fam in sim.FAMILIES:
        out[fam] = {}
        R = {wd: load_runs(phase, seeds, fam, wd) for wd in {w for p in pairs for w in p}}
        for a, b in pairs:
            row = {}
            for d in sim.designs_of(fam):
                c = cell(R[a], R[b], d, boot=boot, rng=rng)
                c["call"] = call(c) if boot else None
                row[d] = c
            ta, tb = pair_targets(fam, R[a], R[b])
            out[fam][f"{a}-{b}"] = {"cells": row, "target": [ta, tb], "target_gap": abs(ta - tb),
                                    "margin_target": MARGIN[fam]}
    return out


def floor_agreement() -> dict:
    """FL-SCREEN's input: on every unstratified A-P and A-N floor cell, the instrument's tie call beside
    channel_tie(version=2)'s."""
    return {f"A-{w}": {fam: {d: check_against_screen(load_runs("floor", SPENT_SEEDS, fam, "A"),
                                                     load_runs("floor", SPENT_SEEDS, fam, w), d)
                             for d in sim.designs_of(fam) if d != "ORDER"} for fam in sim.FAMILIES} for w in ("P", "N")}


def cmd_floor(args):
    pool(worlds_jobs("floor", SPENT_SEEDS, ("A", "B", "P", "N")), args.workers)
    t = table("floor", SPENT_SEEDS, [("A", "P"), ("A", "N"), ("A", "B")], N_BOOT, 20261218)
    agree = floor_agreement()
    (OUT / (args.out or "floor.json")).write_text(json.dumps({"seeds": list(SPENT_SEEDS), "n": N_STUDY, "plant": PLANT,
                                                "table": t, "screen_agreement": agree}, indent=1) + "\n")
    for fam, pr in t.items():
        for p, v in pr.items():
            print(fam, p, "gap %.3f" % v["target_gap"], {d: (c["call"], round(c["margin"], 1)) for d, c in v["cells"].items()})


def _warm_seed(seed):
    W, _ = sim.load()
    sim.warm(W, seed, CACHE)
    return seed


def _read_fam(fam):
    """One family's reading table, its bootstrap on its own stream ([20261219, family index])."""
    done = RUNS / "read-tables-r1" / f"{fam}.json"   # each family's table on disk as it finishes; a relaunch skips it
    if done.exists():
        return fam, json.loads(done.read_text())
    rng = np.random.default_rng([20261219, sim.FAMILIES.index(fam)])
    R = {wd: load_runs("read", READ_SEEDS, fam, wd) for wd in ("A", "B", "AS")}
    out = {}
    for a, b in (("A", "B"), ("A", "AS")):
        row = {}
        for d in sim.designs_of(fam):
            c = cell(R[a], R[b], d, boot=N_BOOT, rng=rng)
            c["call"] = call(c)
            row[d] = c
        ta, tb = pair_targets(fam, R[a], R[b])
        out[f"{a}-{b}"] = {"cells": row, "target": [ta, tb], "target_gap": abs(ta - tb), "margin_target": MARGIN[fam]}
    done.parent.mkdir(parents=True, exist_ok=True)
    done.write_text(json.dumps(out))
    return fam, out


def cmd_read(args):
    """Runs in launches of a few seeds each (--seeds; each under 30 minutes, run files skipped when on disk), then
    --table: the families' tables in parallel."""
    if not args.table:
        seeds = [int(x) for x in args.seeds] if args.seeds else READ_SEEDS
        assert set(seeds) <= set(READ_SEEDS) | set(SPARE_SEEDS), seeds
        with ProcessPoolExecutor(args.workers) as ex:   # warm each seed once before its runs
            list(ex.map(_warm_seed, seeds))
        pool(worlds_jobs("read", seeds, ("A", "B", "AS")), args.workers)
        return
    with ProcessPoolExecutor(min(args.workers, len(sim.FAMILIES))) as ex:
        t = dict(ex.map(_read_fam, sim.FAMILIES))
    (OUT / (args.out or "reading-cells.json")).write_text(json.dumps({"seeds": list(READ_SEEDS), "n": N_STUDY, "table": t},
                                                       indent=1) + "\n")


FORMAL_FILE = "out/formal-screen-ktl-osse-20261218T112622Z.json"


def _fam_of(d):
    return [f for f in sim.FAMILIES if d in sim.designs_of(f)]


def fl_plant(t) -> bool:
    return all(c["call"] == "RECOVERED" for f in t.values() for c in f["A-P"]["cells"].values())


def fl_null(t) -> bool:
    return sum(c["call"] == "RECOVERED" for f in t.values() for c in f["A-N"]["cells"].values()) <= 2


def fl_screen(agree) -> bool:
    return all(v["screen_ties"] == v["ours_ties"] for p in agree.values() for f in p.values() for v in f.values())


def cmd_register(args):
    import copy
    import feasibility as F
    fl = json.loads((OUT / (args.out or "floor.json")).read_text())   # --out floor-r1.json: the repaired floor
    t = fl["table"]
    reg = F.Registration(__file__)
    reg.formal_screen("run", file=FORMAL_FILE)
    seeds = list(SPENT_SEEDS)
    for d in sim.DESIGNS:
        v = reg.verdict(f"CELL-{d}", pass_string=f"RECOVERED: {d} SEPARATES <family> FROM ITS TWIN AT N 1500 "
                        "(n* <x> [<lo>, <hi>])", fail_string=f"NOT RECOVERED: {d} TIES <family> WITH ITS TWIN AT N 1500",
                        conditions=[F.ge("MARGIN_LO", 0.0)])
        for fam in _fam_of(d):
            cp, cb = t[fam]["A-P"]["cells"][d], t[fam]["A-B"]["cells"][d]
            v.arm(f"{fam}-PLANT", {"MARGIN_LO": tuple(cp["margin_90"])},
                  F.plant(seeds, f"{fam}: world A against A with every touched item +{PLANT} logit", planted_pass_world=True))
            v.arm(f"{fam}-TWIN", {"MARGIN_LO": tuple(cb["margin_90"])},
                  F.plant(seeds, f"{fam}: world A against its calibrated twin (the reading's pair, spent seeds)"))
        fam0 = _fam_of(d)[0]
        v.floor_world("pass", f"{fam0}-PLANT", {"MARGIN_LO": t[fam0]["A-P"]["cells"][d]["margin_90"][0]},
                      F.plant(seeds, f"{fam0}: plant +{PLANT} logit", planted_pass_world=True))
        v.floor_world("null", f"{fam0}-NULL", {"MARGIN_LO": t[fam0]["A-N"]["cells"][d]["margin_90"][0]},
                      F.plant(seeds, f"{fam0}: world A on another random stream (the same law)"))
    v = reg.verdict("MAP", pass_string="THE MAP PREDICTS THE OSSE: <k> OF <m> CALLED CELLS AS CALLED",
                    fail_string="THE MAP MISPREDICTS THE OSSE: <k> OF <m> CALLED CELLS AS CALLED; WRONG: <cells>",
                    conditions=[F.ge("MAP_AGREE_SHARE", 0.80)])
    v.arm("READ", {"MAP_AGREE_SHARE": (0.0, 1.0)}, F.formula("share of 27 called cells settled as called, k / 27",
                                                             m=27))
    v.floor_world("pass", "ALL-AS-CALLED", {"MAP_AGREE_SHARE": 1.0}, F.formula("every called cell as called", k=27))
    v.floor_world("null", "NONE-AS-CALLED", {"MAP_AGREE_SHARE": 0.0}, F.formula("no called cell as called", k=0))
    bad_plant = copy.deepcopy(t)
    bad_plant["DUR"]["A-P"]["cells"]["NOVEL"]["call"] = "UNSETTLED"
    bad_null = copy.deepcopy(t)
    for d in ("LOG", "DELAY", "NOVEL"):
        bad_null["DUR"]["A-N"]["cells"][d]["call"] = "RECOVERED"
    bad_agree = copy.deepcopy(fl["screen_agreement"])
    bad_agree["A-N"]["DUR"]["LOG"]["ours_ties"] = not bad_agree["A-N"]["DUR"]["LOG"]["screen_ties"]
    reg.floor_check("FL-PLANT", fl_plant, {"as run": t, "one plant cell unsettled": bad_plant},
                    what="every design separates the plant in every family")
    reg.floor_check("FL-NULL", fl_null, {"as run": t, "three null cells recovered": bad_null},
                    what="the null pair is recovered in at most 2 of 32 cells")
    reg.floor_check("FL-SCREEN", fl_screen, {"as run": fl["screen_agreement"], "one call flipped": bad_agree},
                    what="the instrument's tie calls equal channel_tie(version=2)'s")
    reg.write()


def score(cells: dict) -> dict:
    """The MAP verdict from the reading's A-B calls and the formal screen's registered calls."""
    fs = json.loads((HERE / FORMAL_FILE).read_text())["calls"]
    right, wrong = [], []
    for fam, row in fs.items():
        for d, c in row.items():
            if c["call"] == "DEPENDS":
                continue
            got = cells[fam][d]["call"]
            ok = (c["call"] == "SEP" and got == "RECOVERED") or (c["call"] == "TIE" and got == "NOT RECOVERED")
            (right if ok else wrong).append(f"{fam}/{d} ({c['call']}: {got})")
    k, m = len(right), len(right) + len(wrong)
    share = k / m
    verdict = (f"THE MAP PREDICTS THE OSSE: {k} OF {m} CALLED CELLS AS CALLED" if share >= .80 else
               f"THE MAP MISPREDICTS THE OSSE: {k} OF {m} CALLED CELLS AS CALLED; WRONG: {'; '.join(wrong)}")
    return {"verdict": verdict, "MAP_AGREE_SHARE": share, "right": right, "wrong": wrong}


def cell_string(fam, d, c):
    if c["call"] == "RECOVERED":
        return (f"RECOVERED: {d} SEPARATES {fam} FROM ITS TWIN AT N 1500 (n* {c['nstar']:.0f} "
                f"[{c['nstar_90'][0]:.0f}, {c['nstar_90'][1]:.0f}])")
    if c["call"] == "NOT RECOVERED":
        return f"NOT RECOVERED: {d} TIES {fam} WITH ITS TWIN AT N 1500"
    return f"UNSETTLED: {d} ON {fam} AT N 1500 (MARGIN [{c['margin_90'][0]:.1f}, {c['margin_90'][1]:.1f}])"


def cheapest(fam, row):
    rec = sorted([(c["nstar"], d, c) for d, c in row.items() if c["call"] == "RECOVERED"], key=lambda x: x[0])
    if not rec:
        return f"NO DESIGN RECOVERS {fam} AT N 1500"
    n0, d0, c0 = rec[0]
    if len(rec) > 1 and rec[1][2]["nstar_90"][0] <= c0["nstar_90"][1]:
        return f"CHEAPEST FOR {fam}: {d0} OR {rec[1][1]} (n* intervals overlap: {n0:.0f} " \
               f"[{c0['nstar_90'][0]:.0f}, {c0['nstar_90'][1]:.0f}] and {rec[1][0]:.0f} " \
               f"[{rec[1][2]['nstar_90'][0]:.0f}, {rec[1][2]['nstar_90'][1]:.0f}])"
    return f"CHEAPEST FOR {fam}: {d0} (n* {n0:.0f} [{c0['nstar_90'][0]:.0f}, {c0['nstar_90'][1]:.0f}])"


def cmd_report(args):
    t = json.loads((OUT / "reading-cells.json").read_text())["table"]
    cells = {fam: t[fam]["A-B"]["cells"] for fam in t}
    sc = score(cells)
    rep = {"verdicts": {"MAP": sc["verdict"]}, "MAP_AGREE_SHARE": sc["MAP_AGREE_SHARE"], "right": sc["right"],
           "wrong": sc["wrong"], "cells": {}, "cheapest": {}, "static_misfit": {}, "targets": {}}
    for fam in t:
        rep["cells"][fam] = {d: {"verdict": cell_string(fam, d, c), "margin": c["margin"], "margin_90": c["margin_90"],
                                 "lambda": c["lambda"], "nstar": c["nstar"], "nstar_90": c["nstar_90"]}
                             for d, c in cells[fam].items()}
        rep["cheapest"][fam] = cheapest(fam, cells[fam])
        rep["static_misfit"][fam] = {d: {"call": c["call"], "margin": c["margin"], "margin_90": c["margin_90"]}
                                     for d, c in t[fam]["A-AS"]["cells"].items()}
        rep["targets"][fam] = {"A": t[fam]["A-B"]["target"][0], "B": t[fam]["A-B"]["target"][1],
                               "gap": t[fam]["A-B"]["target_gap"], "margin": t[fam]["A-B"]["margin_target"]}
    (OUT / "reading.json").write_text(json.dumps(rep, indent=1) + "\n")
    print(sc["verdict"])
    for fam in t:
        print(rep["cheapest"][fam])


def cmd_fixture(args):
    """Regression fixture (regress.py bundle `osse`): DUR's worlds A, B and P on spent seed 0, designs LOG, DELAY and
    NOVEL, run in process (no run files) and read without a bootstrap; out/fixture.json. About a minute."""
    W, commit = sim.load()
    w0 = sim.warm(W, 0, CACHE)
    designs = ("LOG", "DELAY", "NOVEL")
    R = {wd: [sim.Runner(W, w0, 0, "DUR", dict(world_setting("DUR", wd))).run(designs)] for wd in ("A", "B", "P")}
    out = {"learnersim": commit, "seed": 0, "family": "DUR", "n": N_STUDY, "pairs": {}}
    for a, b in (("A", "B"), ("A", "P")):
        out["pairs"][f"{a}-{b}"] = {d: {k: v for k, v in cell(R[a], R[b], d).items() if k in ("lambda", "margin", "nstar")}
                                    for d in designs}
        out["pairs"][f"{a}-{b}"]["target"] = list(pair_targets("DUR", R[a], R[b]))
    (OUT / "fixture.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["calibrate", "floor", "register", "read", "report", "fixture"])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seeds", nargs="*")
    ap.add_argument("--table", action="store_true")
    ap.add_argument("--out", default=None, help="the output file name under out/ (floor, read)")
    a = ap.parse_args()
    {"calibrate": cmd_calibrate, "floor": cmd_floor, "register": cmd_register, "read": cmd_read,
     "report": cmd_report, "fixture": cmd_fixture}[a.cmd](a)
