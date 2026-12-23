"""
Judgement-parameter sensitivity screen (12 Nov 2026), phase 1 of the judgement-parameter review for the learning-model
specification release. Which of the JUDGEMENT constants that world.py reads at its defaults move the model's outputs
enough to need a published basis first? Exploration on spent development seeds; no counted statistic, no value
changed. Written and committed before any run of this script.

Inputs. out/audit/constant-provenance.json (444 records): every record with provenance_class JUDGEMENT. Only world.py
module constants that the registry's opcode trace marks as read in the `base` configuration are screened (150 of the
262 module constants). The rest are not screened, and phase 3 gives each its reason:
  - module constants not read at world.py's defaults (switch-gated or stack-only, 112): a change cannot move a base
    output, so the screen would read zero by construction; their influence belongs to the switch's own study;
  - FAMILY (a pairing dict): structural, no numeric range;
  - in-function literals and function defaults (10): not settable by OVERRIDE without editing world.py (forbidden);
  - evaluator defaults (18) and spec default categories (26): design or intake defaults, not model settings; the
    evaluator designs below already run them as given.

Range rule (fixed here, before any run). One constant at a time, two levels, every other constant at its default:
  - logit intercepts (GAME_BASE, SKIP_BASE, HARV_BASE, PROT_BASE, Q0, AB0, EF0, EX0, RG0, NOTICE_0): value -1 and +1
    logit (additive: their scale is the logit, and x0.5/x2 of a negative or zero intercept has no meaning);
  - probabilities, shares and fractions in (0, 1) (PROB below): odds x0.5 and x2 (logit -/+ ln 2), so the move stays
    inside (0, 1) and is the probability analogue of x0.5/x2;
  - SUMMER_DAYS: 56 and 98 calendar days (8 and 14 weeks, the span of school summer breaks);
  - zero-valued constants that switch a term off (G_TASK, SC_RESID_TAU): one level only, their last non-zero or a
    stated plausible value (G_TASK 0.10, its value before S1; SC_RESID_TAU 26 weeks);
  - small structural counts (HINT_REMOVES, MIS_PER_DOMAIN): value -1 and +1; N_TASK_CLASSES 6 and 24;
  - every other constant (rates, weights, slopes, half-lives, scales): x0.5 and x2 (integers rounded).
A level that raises inside world.py or patterns.py is recorded as "not screenable by override" with its error.

Model and outputs. world.py defaults at HEAD; OVERRIDE carries the constant (world.py, the rival files and flight 2's
pinned files are imported, never edited). Three output sets:
  T  held-out target statistics: patterns.py at N_LEARNERS 500 (the wind-tunnel size, out/WINDTUNNEL.md) with
     discrimination_v2's base harness override (HARNESS_1101, HARNESS_1101B, HARNESS_IAFM), every key whose
     targets.yaml role is held-out. Only the keys' names are taken from targets.yaml; no band, no held-out value and no
     pass/miss record is read or printed. z_T(k) = [x_c(k) - x_base(k)] / SD_T(k), SD_T the between-seed SD (ddof 1) of
     the N 500 base on seeds 0-9 (discrimination_v2's construction at the screen's size). A key that is not a finite
     scalar on every base seed, or has SD 0, is dropped; a key non-finite on one perturbed run is left out of that run.
  E  the five evaluator example designs' key comparisons (evaluator/, harness v1, N 400 as the designs set it), run
     in-process through evaluate.run_component / run_facts with the world module configured before build (the same
     constants-as-attributes install; checked bit-identical to evaluate.py's own base runs on seed 0 before any
     perturbation is read):
       E1 a  spaced_retrieval - massed_practice, delayed_30          E2 a  the same with quitting off (Q0 -50)
       E3 a  massed_restudy - massed_practice, delayed_30            E4 a  completion, massed_practice
       E5 a  completion, spaced_retrieval                            E6 b  worked_then_faded - problem_solving, immediate
       E7 b  the same, top prior-attainment third                    E8 c  leaderboard - no_leaderboard, curriculum attempts
       E9 c  leaderboard - no_leaderboard, immediate                 E10 d game_based_mastery - one_session_drill, delayed_30
       E11 e immediate   E12 e delayed_30   E13 e completion
     z_E(j) = [y_c(j) - y_base(j)] / SD_E(j), SD_E over the same base seeds 0-9. Completion is E4, E5 and E13.
  Scores per constant and level: T = RMS over held-out keys of z_T; E = max_j |z_E(j)|; C = max over completion of
  |z_E|. Signs are kept in the JSON (CLAUDE.md: direction, not just magnitude).

Seeds. Spent development seeds only (HANDOFF.md: 0-31 spent; 12 avoided, the es1_answers fault at small N). Base on
seeds 0-9; every perturbation on seed 0, paired with the base's seed 0 (common random numbers where the draw streams
stay aligned). Stage 2, only if compute allows after stage 1: the 40 highest-ranked constants get both levels again on
seed 1 (paired with base seed 1), and their scores become the mean over the two seeds. Never 92-177 or anything
HANDOFF.md or HANDOFF-2026-11-10-targets.md section 4 reserves (the job asserts the seed).

Detection limit (stated before the run; the measured one replaces it in the report).
  Null by construction: every unordered pair of base seeds (45 pairs) scored as if one were a perturbation. This is
  the unpaired null, the upper bound of the paired noise (pairing on one seed can only share draws). T95, E95 and C95
  are its 95th percentiles. Analytic version: with unpaired noise z ~ N(0, 2) per output, so one output reaches
  |z| >= 3 by chance with p .034, and a true shift is detected with 80% power (one seed) from 3 + .84 sqrt 2 = 4.2
  base SDs; the RMS over K held-out keys has null mean about sqrt 2 = 1.41.
  Paired placebo: G_PRACTICE x1.01 and Q0 + .01 (two jobs), whose true effects are about 1/100 of the screen's, give
  the noise the pairing actually leaves (how far the draw streams desynchronise after a small change).
  Influence I = max over levels of max(T / T95, E / E95). I > 1 means the constant moved some output beyond what two
  different seeds of the same model differ by; the rank orders constants by I. Below 1 reads "not detected at this
  seed count", not "inert".
  Scale note: SD_T is at N 500; the report states the median ratio SD_T(500) / SD_T(1500) from discrimination_v2's
  full-size base runs (same override), so a z here can be read in full-size base SDs.

Amendment 1 (12 Nov, 05:00, before any perturbation had run; only base seeds 0-1 were on disk). Timed on the base
runs: a patterns.py job takes 124-133 s and an evaluator job 50-80 s on this machine, so the full design (616 jobs)
would take about 8.5 hours on two cores. Changed, to fit about 6 hours:
  - E and C (evaluator) keep both levels for every constant;
  - T (patterns.py) runs at the "hi" level (x2, +1 logit, odds x2, the upper fixed value, or the one-sided value) for
    every constant, and at the "lo" level only for the 40 constants ranked highest on the stage-1 influence I (stage 2
    below now means this; the seed-1 replication becomes stage 3, run only if compute is left);
  - a constant's T score is the max over the levels it has; the report states which constants have T at one level only.
What this loses: a constant whose held-out effect appears only when it is lowered, and that moves no evaluator output
and no held-out key when raised, is under-ranked. Raising and lowering a constant usually move the same outputs in
opposite directions, so this is expected to be rare; the 40 stage-2 constants show how often lo moves T more than hi.

Amendment 2 (12 Nov, 05:55, after 18 of 149 constants had been read at the upper level; changes no rank): the RMS
over 44 keys dilutes a shift concentrated in one or two keys, and the first 18 constants showed T near the paired
placebo throughout. Reported beside T, deciding nothing: Tmax = max over held-out keys of |z_T|, with its own
unpaired-null 95th percentile Tmax95 from the same 45 base-seed pairs, and I2 = max(Tmax / Tmax95, E / E95). Added after
seeing results, so it is a secondary reading; the registered ranking stays on I.

Amendment 3 (12 Nov, 09:00, before any lower-level run existed; 136 of 151 upper-level settings done): the machine is
shared and jobs ran at about half the timed speed (a setting took about 2.3 minutes), so the lower-level evaluator
pass for every constant (Amendment 1) would take about 1.5 hours more and stage 2 about 1 hour. Changed: stage 1 is the
base, the placebos and the upper ("hi") level, evaluator and patterns.py, for every constant; stage 2 is the lower
("lo") level, evaluator and patterns.py, for the STAGE2_TOP = 30 constants ranked highest on the stage-1 I. A constant
outside the top 30 is screened at the upper level only, and its record says so. What this loses: a constant whose
effect shows only when lowered and that sits outside the top 30 when raised is under-ranked (as in Amendment 1, now for
the evaluator outputs too). Stage 3 (seed-1 replication) is not run.

Compute: nice -n 15, 2 workers, OMP threads 1, resume-safe; raw runs in out/judgement-screen/runs/ (gitignored); the
aggregate out/judgement-screen/screen.json is committed. Nothing under research/ is opened.

    python3 judgement_screen.py plan              # the constants, levels and job count (no runs)
    python3 judgement_screen.py run [--stage 2|3] # every job not yet on disk
    python3 judgement_screen.py job <kind> <tag> <seed>
    python3 judgement_screen.py check             # evaluator in-process path vs evaluate.py's own base runs, seed 0
    python3 judgement_screen.py report            # -> out/judgement-screen/screen.json
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import contextlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
from itertools import combinations  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "judgement-screen"
RUNS = OUT / "runs"
EVAL = HERE / "evaluator"
sys.path.insert(0, str(HERE))

BASE_OV = "patterns.HARNESS_1101=1,patterns.HARNESS_1101B=1,patterns.HARNESS_IAFM=1"
N_PAT, N_EVAL = 500, 400
BASE_SEEDS = list(range(10))
SPENT_DEV = set(range(0, 32)) - {12}
STAGE2_TOP = 30

LOGIT = {"GAME_BASE", "SKIP_BASE", "HARV_BASE", "PROT_BASE", "Q0", "AB0", "EF0", "EX0", "RG0", "NOTICE_0"}
PROB = {"FAIL_FRAC", "FLOOR_FRAC", "CHUNK_LEVEL", "AUTOMATED", "PK0", "PROF0", "ENC_FLOOR", "ENC_MID", "G_UNANCHORED",
        "HELP_PROP", "HINT_GEN", "ANSWER_AI_P", "PEER_SHARE", "MIS_PASS", "PARENT_HELP", "MIS_FLOOR", "FAM_REC",
        "FAIL_LEARN", "SLIP", "SP_FAIL", "HELP_DECAY", "CARELESS", "SPILL", "SC_LAMBDA"}
ONE_SIDED = {"G_TASK": 0.10, "SC_RESID_TAU": 26.0}
FIXED = {"SUMMER_DAYS": (56, 98), "HINT_REMOVES": (1, 3), "MIS_PER_DOMAIN": (2, 4), "N_TASK_CLASSES": (6, 24)}
SKIP = {"FAMILY"}
PLACEBO = {"placebo-G_PRACTICE": ("G_PRACTICE", 0.04 * 1.01), "placebo-Q0": ("Q0", -4.0 + 0.01)}

EVAL_KEYS = {  # id: (design, world, arm, reference arm or None, output, group)
    "E1": ("a-spaced-retrieval", "base", "spaced_retrieval", "massed_practice", "delayed_30", "subset"),
    "E2": ("a-spaced-retrieval", "no_quitting", "spaced_retrieval", "massed_practice", "delayed_30", "subset"),
    "E3": ("a-spaced-retrieval", "base", "massed_restudy", "massed_practice", "delayed_30", "subset"),
    "E4": ("a-spaced-retrieval", "base", "massed_practice", None, "completion", "subset"),
    "E5": ("a-spaced-retrieval", "base", "spaced_retrieval", None, "completion", "subset"),
    "E6": ("b-worked-examples-fading", "base", "worked_then_faded", "problem_solving", "immediate", "subset"),
    "E7": ("b-worked-examples-fading", "base", "worked_then_faded", "problem_solving", "immediate", "t3"),
    "E8": ("c-third-grade-leaderboard", "base", "leaderboard", "no_leaderboard", "curriculum_attempts", "subset"),
    "E9": ("c-third-grade-leaderboard", "base", "leaderboard", "no_leaderboard", "immediate", "subset"),
    "E10": ("d-catalogue-adult-italian", "base", "game_based_mastery", "one_session_drill", "delayed_30", "subset"),
    "E11": ("e-single-pack-retrieval", "base", "pack", None, "immediate", "subset"),
    "E12": ("e-single-pack-retrieval", "base", "pack", None, "delayed_30", "subset"),
    "E13": ("e-single-pack-retrieval", "base", "pack", None, "completion", "subset"),
}
COMPLETION = ("E4", "E5", "E13")
RUNS_NEEDED = sorted({(v[0], v[1]) for v in EVAL_KEYS.values()})  # (design, world) pairs one eval job runs


# ------------------------------------------------------------------------------------------------ the plan
def candidates() -> list:
    d = json.loads((HERE / "out" / "audit" / "constant-provenance.json").read_text())["records"]
    return [r for r in d if r["provenance_class"] == "JUDGEMENT" and r["kind"] == "world.py module constant"
            and "base" in r["configs"] and r["name"] not in SKIP]


def levels(name: str, value) -> list:
    """[(level label, value)] by the range rule in the docstring."""
    v = float(value) if not isinstance(value, str) else float(eval(value))  # G_UNANCHORED is '1 / 8' in the registry
    isint = isinstance(value, int) and not isinstance(value, bool)
    if name in ONE_SIDED:
        return [("alt", ONE_SIDED[name])]
    if name in FIXED:
        lo, hi = FIXED[name]
        return [("lo", lo), ("hi", hi)]
    if name in LOGIT:
        return [("lo", v - 1.0), ("hi", v + 1.0)]
    if name in PROB:
        assert 0 < v < 1, (name, v)
        lg = math.log(v / (1 - v))
        f = lambda x: 1 / (1 + math.exp(-x))
        return [("lo", f(lg - math.log(2))), ("hi", f(lg + math.log(2)))]
    out = [("lo", v * 0.5), ("hi", v * 2.0)]
    if isint:
        out = [(lab, int(round(x))) for lab, x in out]
    return out


def plan() -> dict:
    """tag -> (constant, value) for every perturbation, plus the placebos and base."""
    p = {}
    for r in candidates():
        for lab, val in levels(r["name"], r["value"]):
            p[f"{r['name']}@{lab}"] = (r["name"], val)
    p.update(PLACEBO)
    return p


def run_path(kind, tag, seed):
    return RUNS / kind / f"{tag}-seed{seed}.json"


def all_jobs(stage=1):
    """Stage 1: base; placebos; every setting's upper level (and one-sided alt), evaluator and patterns.py. Stage 2:
    the lower level, evaluator and patterns.py, for the STAGE2_TOP constants of the stage-1 ranking (Amendment 3)."""
    P = plan()
    jobs = [(k, "base", s) for s in BASE_SEEDS for k in ("pat", "eva")]
    order = sorted(P, key=lambda t: (t.startswith("placebo") is False, not t.endswith("@hi"), t))  # placebos, hi, lo
    jobs += [(k, t, 0) for t in order for k in ("eva", "pat") if not t.endswith("@lo")]
    if stage >= 2:
        res = json.loads((OUT / "screen.json").read_text())
        top = [c["name"] for c in res["ranking"][:STAGE2_TOP]]
        jobs += [(k, t, 0) for t in order if t.endswith("@lo") and P[t][0] in top for k in ("eva", "pat")]
    return jobs


# ------------------------------------------------------------------------------------------------ jobs
def _setting(tag):
    return None if tag == "base" else plan()[tag]


def job_pat(tag, seed):
    st = _setting(tag)
    ov = [f"N_LEARNERS={N_PAT}", BASE_OV] + ([f"{st[0]}={st[1]!r}"] if st else [])
    os.environ["OVERRIDE"] = ",".join(ov)
    os.environ["TAG"] = f"jscreen-{tag.replace('@', '-')}"
    import world as W
    if st:
        assert getattr(W, st[0]) == type(getattr(W, st[0]))(st[1]), f"{st[0]} did not take"
    import patterns as P
    sys.argv = ["patterns.py", "--seed", str(seed)]
    with open(os.devnull, "w") as dn, contextlib.redirect_stdout(dn):
        P.main()
    f = HERE / "out" / f"patterns-{P.VERSION}-seed{seed}.json"
    d = json.loads(f.read_text())
    f.unlink()
    return {"override": os.environ["OVERRIDE"], "stats": d["stats"]}


def _eval_install(W, settings: dict):
    """Set constants on the already-imported world module, as evaluate.install does (setattr, then assert)."""
    for k, v in settings.items():
        setattr(W, k, type(getattr(W, k))(v))
        assert getattr(W, k) == type(getattr(W, k))(v), f"{k} did not take"


def job_eva(tag, seed):
    """Every (design, world) pair EVAL_KEYS needs, in this process. evaluate.install asserts world is not yet imported,
    so it is replaced by an install that configures the one imported module: the constant, the world's own settings
    (no_quitting: Q0 -50), N and the hints switch; each pair restores every constant it set before the next."""
    sys.path.insert(0, str(EVAL))
    os.environ.pop("OVERRIDE", None)
    import compile as C
    import evaluate as E
    import workarounds as WA
    import world as W
    st = _setting(tag)
    levers = C.load_levers()
    defaults = {}

    def install(world_name, n, levers_, product_safe=False, seed_=None):
        ws = levers_["worlds"][world_name]
        assert not ws.get("coupling_switch") and not ws.get("switch") and not product_safe, world_name
        sets = dict(ws.get("set") or {})
        if st:
            sets = {st[0]: st[1], **sets}
        for k in sets:
            defaults.setdefault(k, getattr(W, k))
        _eval_install(W, sets)
        W.N_LEARNERS = int(n)
        WA.install_hints_switch(W)
        return W

    E.install = install
    out = {}
    for design, world_name in RUNS_NEEDED:
        plan_ = C.compile_design(C.load_spec(EVAL / "designs" / f"{design}.yaml"), levers)
        r = (E.run_facts if plan_["engine"] == "facts" else E.run_component)(plan_, world_name, seed, levers)
        out[f"{design}|{world_name}"] = _summarise(plan_, r)
        for k, v in defaults.items():
            setattr(W, k, v)
    return {"setting": st, "eval": out}


def _summarise(plan_, r) -> dict:
    """Group means per arm and output, as evaluate.aggregate_design computes them (completion and the other
    NOT_SIMULATED_WITHOUT_ATTEMPTS outputs over learners who practised)."""
    import evaluate as E
    res = {}
    for a, outs in r["arms"].items():
        practised = ~np.isnan(np.asarray(outs["practice_accuracy"], float)) if "practice_accuracy" in outs else True
        for o, vals in outs.items():
            for g, m in r["masks"].items():
                m = np.asarray(m, bool)
                if o in E.NOT_SIMULATED_WITHOUT_ATTEMPTS:
                    m = m & practised
                res[f"{a}|{o}|{g}"] = E._mean(vals, m)
    return res


def job(kind, tag, seed):
    seed = int(seed)
    assert seed in SPENT_DEV, seed
    t0 = time.time()
    try:
        rec = (job_pat if kind == "pat" else job_eva)(tag, seed)
        rec["ok"] = True
    except Exception as e:  # a level that raises is a finding ("not screenable by override"), not a crash
        rec = {"ok": False, "error": f"{type(e).__name__}: {e}", "trace": traceback.format_exc()[-2000:]}
    rec.update({"kind": kind, "tag": tag, "seed": seed, "seconds": round(time.time() - t0, 1)})
    p = run_path(kind, tag, seed)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec, default=float))
    tmp.replace(p)


def run(workers=2, stage=1):
    todo = [j for j in all_jobs(stage) if not run_path(*j).exists()]
    print(f"{len(todo)} jobs to run", flush=True)
    live = []
    (OUT / "logs").mkdir(parents=True, exist_ok=True)
    while todo or live:
        while todo and len(live) < workers:
            k, t, s = todo.pop(0)
            log = open(OUT / "logs" / f"{k}-{t}-seed{s}.log", "w")
            p = subprocess.Popen(["nice", "-n", "15", sys.executable, __file__, "job", k, t, str(s)], cwd=HERE,
                                 stdout=log, stderr=subprocess.STDOUT)
            live.append((p, k, t, s))
        time.sleep(2)
        for p, k, t, s in list(live):
            if p.poll() is not None:
                live.remove((p, k, t, s))
                print(f"done {k} {t} {s} rc={p.returncode}", flush=True)


def check():
    """The in-process evaluator path against evaluate.py's own base runs (runs/v1/<design>/base-seed0.json; for
    no_quitting, no_quitting-seed0.json): every arm output must match exactly."""
    rec = json.loads(run_path("eva", "base", 0).read_text())
    assert rec["ok"], rec.get("error")
    bad = 0
    for design, world_name in RUNS_NEEDED:
        ref = json.loads((EVAL / "runs" / "v1" / design / f"{world_name}-seed0.json").read_text())
        sys.path.insert(0, str(EVAL))
        mine = rec["eval"][f"{design}|{world_name}"]
        theirs = _summarise(None, ref)
        diff = [k for k in theirs if not (np.isclose(mine.get(k, np.nan), theirs[k], rtol=0, atol=1e-12)
                                          or (np.isnan(theirs[k]) and np.isnan(mine.get(k, np.nan))))]
        print(f"{design} {world_name}: {len(theirs) - len(diff)}/{len(theirs)} match" + (f"; differ: {diff[:4]}" if diff else ""))
        bad += len(diff)
    return bad == 0


# ------------------------------------------------------------------------------------------------ report
def _scalar(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _eval_vector(rec) -> dict:
    ev = rec["eval"]
    out = {}
    for j, (design, world_name, arm, ref, o, g) in EVAL_KEYS.items():
        s = ev[f"{design}|{world_name}"]
        x = s.get(f"{arm}|{o}|{g}", np.nan)
        out[j] = x - s.get(f"{ref}|{o}|{g}", np.nan) if ref else x
    return out


def report():
    import yaml
    sys.path.insert(0, str(EVAL))
    reg = yaml.safe_load((HERE / "targets.yaml").read_text())
    held = [e["key"] for e in reg["entries"] if e.get("role") == "held-out"]
    load = lambda k, t, s: json.loads(run_path(k, t, s).read_text())
    bp = {s: load("pat", "base", s) for s in BASE_SEEDS}
    be = {s: load("eva", "base", s) for s in BASE_SEEDS}
    assert all(r["ok"] for r in list(bp.values()) + list(be.values())), "a base run failed"
    keys = [k for k in held if all(_scalar(bp[s]["stats"].get(k)) for s in BASE_SEEDS)]
    sdT = {k: float(np.std([bp[s]["stats"][k] for s in BASE_SEEDS], ddof=1)) for k in keys}
    keys = [k for k in keys if sdT[k] > 0]
    dropped = sorted(set(held) - set(keys))
    bE = {s: _eval_vector(be[s]) for s in BASE_SEEDS}
    sdE = {j: float(np.std([bE[s][j] for s in BASE_SEEDS], ddof=1)) for j in EVAL_KEYS}

    def zT(stats, s):
        return {k: (stats[k] - bp[s]["stats"][k]) / sdT[k] for k in keys if _scalar(stats.get(k))}

    def zE(vec, s):
        return {j: (vec[j] - bE[s][j]) / sdE[j] for j in EVAL_KEYS if _scalar(vec[j]) and sdE[j] > 0}

    def scores(zt, ze):
        T = float(np.sqrt(np.mean(np.square(list(zt.values()))))) if zt else float("nan")
        E_ = float(max(abs(v) for v in ze.values())) if ze else float("nan")
        Cc = float(max(abs(ze[j]) for j in COMPLETION if j in ze)) if any(j in ze for j in COMPLETION) else float("nan")
        return T, E_, Cc

    def tmax(zt):
        return float(max(abs(v) for v in zt.values())) if zt else float("nan")

    # null: every unordered pair of base seeds, one read as the perturbation of the other
    nullT, nullE, nullC, nullTm = [], [], [], []
    for i, j in combinations(BASE_SEEDS, 2):
        zt_ = zT(bp[j]["stats"], i)
        T, E_, Cc = scores(zt_, zE(bE[j], i))
        nullT.append(T), nullE.append(E_), nullC.append(Cc), nullTm.append(tmax(zt_))
    T95, E95, C95, Tm95 = (float(np.quantile(x, 0.95)) for x in (nullT, nullE, nullC, nullTm))

    # full-size scale: the same override at N 1500 (discrimination_v2's base runs), SD ratio per key
    ratio = None
    dv = HERE / "out" / "discrimination-v2" / "runs"
    if all((dv / f"base-seed{s}.json").exists() for s in BASE_SEEDS):
        full = {s: json.loads((dv / f"base-seed{s}.json").read_text())["stats"] for s in BASE_SEEDS}
        rs = [sdT[k] / np.std([full[s][k] for s in BASE_SEEDS], ddof=1) for k in keys
              if all(_scalar(full[s].get(k)) for s in BASE_SEEDS) and np.std([full[s][k] for s in BASE_SEEDS]) > 0]
        ratio = {"median_sd500_over_sd1500": float(np.median(rs)), "keys": len(rs)}

    P = plan()
    per = {}
    failures = {}
    for tag, (name, val) in P.items():
        for s in (0, 1):
            if not run_path("eva", tag, s).exists():
                continue
            re_ = load("eva", tag, s)
            rp = load("pat", tag, s) if run_path("pat", tag, s).exists() else None  # Amendment 1: lo has T for top 40 only
            bad = [r.get("error") for r in (re_, rp) if r is not None and not r["ok"]]
            if bad:
                failures[f"{tag}-seed{s}"] = bad[0]
                continue
            zt, ze = (zT(rp["stats"], s) if rp else {}), zE(_eval_vector(re_), s)
            T, E_, Cc = scores(zt, ze)
            per.setdefault(tag, []).append({"seed": s, "T": T, "E": E_, "C": Cc, "Tmax": tmax(zt), "zT": zt, "zE": ze})
    cons = {}
    for tag, rows in per.items():
        name, val = P[tag]
        T = float(np.nanmean([r["T"] for r in rows])) if any(np.isfinite(r["T"]) for r in rows) else float("nan")
        E_ = float(np.mean([r["E"] for r in rows]))
        Cc = float(np.mean([r["C"] for r in rows]))
        Tm = float(np.nanmean([r["Tmax"] for r in rows])) if any(np.isfinite(r["Tmax"]) for r in rows) else float("nan")
        zt = {k: float(np.mean([r["zT"][k] for r in rows if k in r["zT"]])) for k in keys if any(k in r["zT"] for r in rows)}
        ze = {j: float(np.mean([r["zE"][j] for r in rows if j in r["zE"]])) for j in EVAL_KEYS if any(j in r["zE"] for r in rows)}
        lev = {"tag": tag, "value": val, "seeds": [r["seed"] for r in rows], "T": T, "E": E_, "C": Cc,
               "I": float(np.nanmax([T / T95, E_ / E95])), "Tmax": Tm, "I2": float(np.nanmax([Tm / Tm95, E_ / E95])),
               "has_T": bool(np.isfinite(T)), "zT": {k: round(v, 2) for k, v in zt.items()},
               "zE": {j: round(v, 2) for j, v in ze.items()},
               "top_T": sorted(zt, key=lambda k: -abs(zt[k]))[:5]}
        cons.setdefault(name, []).append(lev)
    plc = {}
    for tag in PLACEBO:
        name = PLACEBO[tag][0]
        rows = [lv for lv in cons.get(name, []) if lv["tag"] == tag]
        if rows:
            plc[tag] = rows[0]
            cons[name] = [lv for lv in cons[name] if lv["tag"] != tag]
    ranking = []
    for name, levs in cons.items():
        if not levs:
            continue
        best = max(levs, key=lambda lv: lv["I"])
        ranking.append({"name": name, "I": round(best["I"], 3), "T": round(float(np.nanmax([lv["T"] for lv in levs])), 3) if any(lv["has_T"] for lv in levs) else None,
                        "T_levels": [lv["tag"].split("@")[-1] for lv in levs if lv["has_T"]],
                        "E": round(max(lv["E"] for lv in levs), 3), "C": round(max(lv["C"] for lv in levs), 3),
                        "Tmax": round(float(np.nanmax([lv["Tmax"] for lv in levs])), 3) if any(lv["has_T"] for lv in levs) else None,
                        "I2": round(max(lv["I2"] for lv in levs), 3),
                        "detected": best["I"] > 1, "levels": levs})
    ranking.sort(key=lambda r: -r["I"])
    for i, r in enumerate(ranking):
        r["rank"] = i + 1
    screened = {r["name"] for r in candidates()}
    res = {"design": "judgement_screen.py docstring", "n_patterns": N_PAT, "n_evaluator": N_EVAL,
           "base_seeds": BASE_SEEDS, "held_out_keys_scored": keys, "held_out_keys_dropped": dropped,
           "eval_keys": {j: list(v) for j, v in EVAL_KEYS.items()},
           "null": {"pairs": len(nullT), "T95": T95, "E95": E95, "C95": C95, "Tmax95": Tm95,
                    "T_mean": float(np.mean(nullT)), "E_mean": float(np.mean(nullE))},
           "placebo": {t: {"T": v["T"], "E": v["E"], "C": v["C"], "I": v["I"], "Tmax": v["Tmax"], "I2": v["I2"]} for t, v in plc.items()},
           "full_size_scale": ratio, "failures": failures,
           "screened": len(screened), "scored": len(ranking), "detected": sum(r["detected"] for r in ranking),
           "ranking": ranking}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "screen.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps({k: res[k] for k in ("null", "placebo", "full_size_scale", "screened", "scored", "detected")}, indent=1))
    for r in ranking[:30]:
        print(f"{r['rank']:3d} {r['name']:16s} I {r['I']:6.2f}  T {r['T'] if r['T'] is not None else float('nan'):5.2f}  E {r['E']:6.2f}  C {r['C']:6.2f}  Tmax {r['Tmax'] if r['Tmax'] is not None else float('nan'):5.2f}  I2 {r['I2']:5.2f}")
    if failures:
        print("failures:", json.dumps(failures, indent=1)[:2000])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "plan"
    if cmd == "plan":
        P = plan()
        for t, (n, v) in P.items():
            print(f"{t:28s} {v!r}")
        print(f"{len(candidates())} constants, {len(P)} settings, {len(all_jobs())} stage-1 jobs")
    elif cmd == "run":
        run(int(os.environ.get("WORKERS", "2")), int(sys.argv[sys.argv.index("--stage") + 1]) if "--stage" in sys.argv else 1)
    elif cmd == "job":
        job(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "check":
        sys.exit(0 if check() else 1)
    elif cmd == "report":
        report()
