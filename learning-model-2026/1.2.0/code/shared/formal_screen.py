"""
Formal pre-registration screen (7 Dec 2026): the Lean consolidation pilot made reusable, with the pilot's own fixes.

WHAT IT IS. A screen a mechanism search may run BEFORE it registers, when its candidates are closed-form updates of a
small state (a cell of a few numbers updated by each event). It does three things, cheapest first, and commits its
calls with a timestamp before any result of the search is read, so they can be scored afterwards:
  1. MEASURES the base readouts at every setting the search varies (a short simulation per setting and spent seed,
     minutes, one record per (setting, seed) so a relaunch skips what is on disk). The pilot's three wrong verdict calls
     all came from holding fixed an input the study then varied (G9_M1_S1, the dose, the readout arm).
  2. RUNS INVARIANT CHECKS that every candidate must pass, as property tests on random event sequences, against the
     abstract model AND the simulator's own code (the bridge): conservation (no strength created by bookkeeping: a fall
     followed by a retrieval never restores more than was there; CHAIN's double count), kept share non-increasing in
     the gap (SLEEP as first built; one call, day by day, and after a practised course), bounded (theta in [theta0,
     limit], G >= 0), never-lowers (on the same events, theta under the rule is not below the base's at the same
     setting, on average) and step-size independence (a gap in one decay call, as a delayed check takes it, leaves the
     same theta as day by day, as a course takes it; the base's own difference is the allowance). A candidate that
     fails one on the code is FLAGGED: its readouts are not evidence for the rule, whatever they show. Populations
     start as a started world does (a simulator's state before the first event of a design), not as a fresh object.
  3. CALLS each candidate FEASIBLE, INFEASIBLE or DEPENDS (naming the condition it straddles) against the search's own
     pass conditions, from the abstract model fed the measured base readouts, with an error bar equal to the abstract
     model's own misfit to the measured base (a prediction is only as good as the model's reproduction of what was
     measured). Per-arm gating is modelled by running each arm's event protocol through the cells, never by one
     uniform share (the pilot's RETR/B8 miss).

PYTHON FIRST (maintainer, 7 Dec 2026). The pilot's value came from exact algebra, bridge tests against the simulator's
code and property tests; its 16 Lean lemmas caught nothing the tests missed, and its errors (changed inputs,
illustrative simplifications, code mismatches) were ones no proof catches. So the default tiers are Python:
  grid + bridge   the invariant checks below on fixed grids, on the abstract model and the code, tied by correspondence;
  Hypothesis      property_search(): a search for a counterexample to each invariant in the simulator's own code,
                  shrunk to a minimal case;
  SymPy           exact closed forms, sign conditions and derived thresholds (in place of hand-derived formulas);
  Z3              solver_prove(): a universal claim over a stated parameter box. PROVED or REFUTED (a witness, checked
                  numerically) or UNDECIDED; UNDECIDED is never a pass.
Lean is optional: for a long argument chain where a slip is plausible, or a universal claim Z3 cannot settle.

LABELS. Every call and check carries one:
  CODE-VERIFIED   bridge and property tests (grid or Hypothesis) passed (or failed) on the simulator's own functions;
  SYMBOLIC        an exact SymPy derivation (states what it leaves out, e.g. the component decay);
  SOLVER-PROVED   Z3 proved the claim over the stated box, or refuted it with a witness the code's arithmetic confirms;
  LEAN-PROVED     a lemma built by `lake build` with warnings as errors (optional; the screen runs without the toolchain
                  and records which claims rest on an earlier build);
  ILLUSTRATIVE    rests on the abstraction (a protocol stub, a calibration, a linear map from theta to P(correct)).
A verdict call is ILLUSTRATIVE unless every number it rests on is CODE-VERIFIED. Its numeric windows are never a
search grid (the pilot's windows mostly missed; consolidation-formal README).

THE ADOPT / DROP RULE (consolidation-formal README, 7 Dec 2026). The score log (SCORES, one line per screened search)
decides it: adopt the screen for every mechanism search if, on the next two searches screened with measured base
readouts (`inputs_matched: true`, `posthoc: false`), its windows hold; drop it if a verdict-level call fails when its
inputs matched the study's. `python3 shared/formal_screen.py --scores` prints where that stands. Post-hoc re-runs are
logged and never counted.

THE LEAN RULE (7 Dec 2026), beside it. Each score line records per tier what it caught (`tiers`: {tier: {"run": bool,
"caught": [...]}}). Drop Lean if, over the next three counted searches, Lean catches nothing the Python tiers missed (a
search where Lean was not run contributes no Lean catch). `lean_rule()` evaluates it.

    import formal_screen as FS
    base = FS.BaseReadouts(cache_dir, runner, settings={"S7": {...}, ...}, seeds=[0, 1, 2])
    base.run(budget_s=1800)              # missing (setting, seed) records only; each its own file
    inv = FS.invariants(factory, rules)  # property tests on one backend (abstract or code)
    c = FS.call(predicted, conditions, err)   # FEASIBLE / INFEASIBLE / DEPENDS
    scr = FS.Screen("search-id", question, search_ref, posthoc=False)
    scr.candidate(...); scr.flag(...); scr.write(out_dir)   # formal-screen-<id>-<UTC>.json, never overwritten
    FS.log_score({...})                  # after the search is read

    python3 shared/formal_screen.py --self-test   # each check fails on a planted rule that breaks it; tiers separate
    needs: pip install -r studies/simulation/formal-screen/requirements.txt  (sympy, hypothesis, z3-solver)
    python3 shared/formal_screen.py --scores      # the score log and the adopt / drop rule
    python3 shared/formal_screen.py --lean <dir>  # lake build if the toolchain is present; records not-run otherwise

Doc: docs/specs/FORMAL-SCREEN.md. First uses: studies/simulation/formal-screen/.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCORES = ROOT / "studies" / "simulation" / "formal-screen" / "out" / "formal-screen-scores.ndjson"
LABELS = ("CODE-VERIFIED", "SYMBOLIC", "SOLVER-PROVED", "LEAN-PROVED", "ILLUSTRATIVE")
TIERS = ("grid", "hypothesis", "sympy", "z3", "lean")  # what the score log records per tier
PYTHON_TIERS = TIERS[:4]
LEAN_RULE_FROM = "2026-12-07"  # the Lean rule counts searches scored from this date
CALLS = ("FEASIBLE", "INFEASIBLE", "DEPENDS")
sys.path.insert(0, str(ROOT / "shared"))
import feasibility as F  # noqa: E402  (ge / le / band conditions and their pass regions: one copy)
sys.path.remove(str(ROOT / "shared"))
ge, le, band = F.ge, F.le, F.band


def stable_int(text: str) -> int:
    """A process-independent integer from a label (Python's hash() is salted per process)."""
    return int(hashlib.sha256(str(text).encode()).hexdigest()[:8], 16)


def now_utc() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def sha256_obj(x) -> str:
    return hashlib.sha256(json.dumps(x, sort_keys=True, default=float).encode()).hexdigest()


def _atomic_write(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".part")
    tmp.write_text(json.dumps(obj, indent=1, default=float) + "\n")
    os.replace(tmp, path)


# ------------------------------------------------------------------------------------------------ 1. base readouts
class BaseReadouts:
    """Measured base readouts at each setting the search varies, one record per (setting, seed).

    runner(setting_name, settings, seed) -> dict of readouts (JSON-able). It may be slow (a short simulation); each
    finished (setting, seed) is written at once, so a killed run loses at most the record in flight and a relaunch
    skips everything on disk. Readouts are cached under cache_dir/<setting>/seed<k>.json."""

    def __init__(self, cache_dir, runner, settings: dict, seeds, prepare=None):
        self.dir, self.runner, self.settings, self.seeds = Path(cache_dir), runner, dict(settings), [int(s) for s in seeds]
        self.prepare = prepare  # optional: one call before the per-record loop (e.g. launch a batched simulation)

    def path(self, name, seed) -> Path:
        return self.dir / name / f"seed{seed}.json"

    def missing(self):
        return [(n, s) for n in self.settings for s in self.seeds if not self.path(n, s).exists()]

    def run(self, budget_s: float = 1800.0) -> bool:
        """Fill missing records until done or the budget is spent (a budget, not a deadline for the record in flight).
        Returns True when every record is on disk."""
        todo = self.missing()
        if todo and self.prepare:
            self.prepare(todo)
        t0 = time.time()
        for name, seed in todo:
            if time.time() - t0 > budget_s:
                break
            rec = self.runner(name, self.settings[name], seed)
            _atomic_write(self.path(name, seed), {"setting": name, "settings": self.settings[name], "seed": seed,
                                                  "written_at": now_utc(), "readouts": rec})
        return not self.missing()

    def load(self) -> dict:
        assert not self.missing(), f"base readouts missing: {self.missing()[:5]}"
        return {n: [json.loads(self.path(n, s).read_text())["readouts"] for s in self.seeds] for n in self.settings}

    def fingerprint(self) -> str:
        return sha256_obj(self.load())


# ------------------------------------------------------------------------------------------------ 2. invariants
# A backend factory: factory(rule, n, rng) -> a population of n independent cells with
#   .lesson(dg, cal), .attempt(kinds, dg, cal)  (kinds 1 success / 0 failure, per cell; dg per cell),
#   .decay_to(cal), and arrays .theta, .theta0, .L (limit), .G, .r (retrievability); .tot() = theta + G (1 - r).
# The same checks run on the abstract model and on the simulator's code; the code result is the CODE-VERIFIED one.
TOL = 1e-9


def _fresh(factory, rule, n, rng, gain=(0.05, 0.4)):
    pop = factory(rule, n, rng)
    pop.lesson(rng.uniform(*gain, n), 0)
    return pop


def check_conservation(factory, rule, rng, n=200, gaps=(3, 10, 30, 90)) -> dict:
    """No strength created by bookkeeping: one lesson, a gap of t days (one call), then a successful retrieval with no
    gain. Theta after the retrieval must not exceed theta at the end of the lesson (the most a retrieval can restore is
    what was there). CHAIN fails (its kept share is restored a second time)."""
    worst = -math.inf
    for t in gaps:
        pop = _fresh(factory, rule, n, rng)
        top = pop.theta.copy()
        pop.decay_to(t)
        pop.attempt(np.ones(n, int), np.zeros(n), t)
        worst = max(worst, float(np.max(pop.theta - top)))
    return {"pass": worst <= TOL, "max_restored_minus_top": worst,
            "what": "lesson, gap t in {3,10,30,90} d, one success with no gain: theta never above the lesson's top"}


def check_monotone_gap(factory, rule, rng, n=200, gaps=(1, 7, 14, 30, 90, 180, 365), daily=False, primed=True,
                       practised=False) -> dict:
    """Kept share never rises with the gap: one lesson (and one success, if primed), then for each gap t a fresh copy
    decayed to t (one call, as the long-gap readouts do; daily=True steps day by day). kept(t) = (theta(t) - theta_pre)
    / (theta_end - theta_pre) must be non-increasing in t, cell by cell. SLEEP as first built (fc2edf9) fails."""
    seed = int(rng.integers(1 << 30))
    kept = []
    for t in gaps:
        r2 = np.random.default_rng(seed)
        pop = factory(rule, n, r2)
        pre = pop.theta.copy()
        pop.lesson(r2.uniform(0.05, 0.4, n), 0)
        t0 = 0
        if primed:
            pop.attempt(np.ones(n, int), np.zeros(n), 0)
        if practised:
            for d in range(1, 29):
                pop.decay_to(d)
                if d % 7 == 0:
                    pop.attempt(np.ones(n, int), np.zeros(n), d)
            t0 = 28
        end = pop.theta.copy()
        for d in (range(t0 + 1, t0 + t + 1) if daily else (t0 + t,)):
            pop.decay_to(d)
        kept.append((pop.theta - pre) / np.maximum(end - pre, 1e-12))
    k = np.array(kept)
    rise = float(np.max(np.diff(k, axis=0))) if len(gaps) > 1 else 0.0
    return {"pass": rise <= 1e-9, "max_rise": rise, "mean_kept": {str(t): float(k[j].mean()) for j, t in enumerate(gaps)},
            "what": f"one lesson{' and a success' if primed else ''}{', weekly successes to day 28' if practised else ''}, "
                    f"decay to t ({'daily' if daily else 'one call'}): kept share non-increasing in t, per cell"}


def check_bounded(factory, rule, rng, n=100, n_ops=40) -> dict:
    """Random lessons, attempts and gaps: theta stays in [theta0, limit] and the latent trace G stays >= 0."""
    pop = factory(rule, n, rng)
    cal, worst = 0, 0.0
    for step in range(n_ops):
        u = 0.4 if step == 0 else rng.random()
        if u < 0.35:
            cal += int(rng.integers(1, 61))
            pop.decay_to(cal)
        elif u < 0.5:
            pop.lesson(rng.uniform(0, 0.2, n), cal)
        else:
            pop.attempt(rng.integers(0, 2, n), rng.uniform(0, 0.1, n), cal)
            if rng.random() < 0.3:
                cal += 1
        worst = max(worst, float(np.max(pop.theta0 - pop.theta)), float(np.max(pop.theta - pop.L)), float(np.max(-pop.G)))
    return {"pass": worst <= 1e-9, "max_violation": worst,
            "what": "random lessons, attempts and gaps: theta0 <= theta <= limit and G >= 0 after every operation"}


def check_never_lowers(factory, rule, base_rule, rng, n=200) -> dict:
    """Direction: the same event sequence under the rule and under the base (the rule off, same setting). A
    consolidation rule moves labile strength to durable, so on average theta after a long gap must not fall below the
    base's. Per cell it may (the moved strength no longer rebounds with the labile trace on the next success), so the
    pass is on the mean, and the share of cells below and the worst cell are reported beside it."""
    seed = int(rng.integers(1 << 30))
    th = {}
    for nm in (rule, base_rule):
        r2 = np.random.default_rng(seed)
        pop = factory(nm, n, r2)
        cal = 0
        pop.lesson(r2.uniform(0.05, 0.3, n), 0)
        for _ in range(25):
            if r2.random() < 0.4:
                cal += int(r2.integers(1, 40))
                pop.decay_to(cal)
            else:
                pop.attempt(r2.integers(0, 2, n), r2.uniform(0, 0.05, n), cal)
        pop.decay_to(cal + 120)
        th[str(nm)] = pop.theta.copy()
    d = th[str(rule)] - th[str(base_rule)]
    return {"pass": float(d.mean()) >= -1e-9, "mean_rule_minus_base": float(d.mean()),
            "share_cells_lower": float(np.mean(d < -1e-9)), "min_rule_minus_base": float(d.min()),
            "what": "same random course and a 120-d gap: theta under the rule not below the base on average"}


def check_path(factory, rule, base_rule, rng, n=200, gaps=(7, 14, 30, 90, 180)) -> dict:
    """Step-size independence: a gap taken in one decay call (the evaluator's delayed checks) and day by day (school
    days) should leave the same kept share. Two protocols: one lesson and a success, and three massed lessons. The
    measure is the largest difference in kept share (theta(t) - theta_pre) / (theta_end - theta_pre), per cell; the
    base's own difference (its decay floor is re-read per call) plus .01 is the allowance."""
    seed = int(rng.integers(1 << 30))

    def kept(nm, proto, t, daily):
        r2 = np.random.default_rng(seed)
        pop = factory(nm, n, r2)
        pre = pop.theta.copy()
        dg = r2.uniform(0.05, 0.4, n)
        if proto == "lesson+success":
            pop.lesson(dg, 0)
            pop.attempt(np.ones(n, int), np.zeros(n), 0)
        else:
            for _ in range(3):
                pop.lesson(dg / 3, 0)
        end = pop.theta.copy()
        for d in (range(1, t + 1) if daily else (t,)):
            pop.decay_to(d)
        return (pop.theta - pre) / np.maximum(end - pre, 1e-12)
    dev = {}
    for lab, nm in (("rule", rule), ("base", base_rule)):
        dev[lab] = max(float(np.max(np.abs(kept(nm, pr, t, False) - kept(nm, pr, t, True))))
                       for pr in ("lesson+success", "three massed lessons") for t in gaps)
    return {"pass": dev["rule"] <= dev["base"] + 0.01, "max_abs_kept_one_call_minus_daily": dev,
            "what": "one lesson and a success, and three massed lessons, then a gap in one decay call vs day by day: "
                    "kept share the same (the base's difference + .01 as allowance)"}


INVARIANTS = ("conservation", "monotone_gap", "monotone_gap_practised", "monotone_gap_daily", "bounded", "never_lowers",
              "path")


def invariants(factory, rules, base_rule, seed=20261207) -> dict:
    """Every invariant for every rule on one backend. rules: {label: rule spec the factory understands}; base_rule: the
    base spec, or a function rule -> its base (the same setting with the rule off, so never-lowers compares like with
    like)."""
    base_of = base_rule if callable(base_rule) else (lambda r: base_rule)
    out = {}
    for lab, rule in rules.items():
        rng = np.random.default_rng([seed, stable_int(lab)])
        out[lab] = {"conservation": check_conservation(factory, rule, rng),
                    "monotone_gap": check_monotone_gap(factory, rule, rng),
                    "monotone_gap_practised": check_monotone_gap(factory, rule, rng, practised=True),
                    "monotone_gap_daily": check_monotone_gap(factory, rule, rng, gaps=(1, 7, 14, 30, 90, 180), daily=True),
                    "bounded": check_bounded(factory, rule, rng)}
        if rule != base_of(rule):
            out[lab]["never_lowers"] = check_never_lowers(factory, rule, base_of(rule), rng)
            out[lab]["path"] = check_path(factory, rule, base_of(rule), rng)
        out[lab]["pass"] = all(v["pass"] for k, v in out[lab].items() if isinstance(v, dict))
    return out


def correspondence(abstract_factory, code_factory, rules, ops=40, n=40, runs=10, seed=7) -> dict:
    """The bridge: the abstract model reproduces the code's theta, G and ret after every operation of random sequences
    (max relative error per rule). An invariant found on the abstract model is only trusted where this holds."""
    out = {}
    for lab, rule in rules.items():
        err = 0.0
        for run in range(runs):
            rng = np.random.default_rng([seed, run, stable_int(lab)])
            sd = int(rng.integers(1 << 30))
            pa, pc = abstract_factory(rule, n, np.random.default_rng(sd)), code_factory(rule, n, np.random.default_rng(sd))
            cal = 0
            for step in range(ops):
                u = 0.4 if step == 0 else rng.random()
                if u < 0.35:
                    cal += int(rng.integers(1, 61))
                    for p in (pa, pc):
                        p.decay_to(cal)
                else:
                    dg = rng.uniform(0, 0.15, n)
                    if u < 0.5:
                        for p in (pa, pc):
                            p.lesson(dg, cal)
                    else:
                        kinds = rng.integers(0, 2, n)
                        for p in (pa, pc):
                            p.attempt(kinds, dg, cal)
                    if rng.random() < 0.3:
                        cal += 1
                a = np.stack([pa.theta, pa.G, pa.r]); c = np.stack([pc.theta, pc.G, pc.r])
                err = max(err, float(np.max(np.abs(a - c) / (1 + np.abs(c)))))
        out[lab] = {"max_rel_err": err, "pass": err < 1e-9}
    return out


# ------------------------------------------------------------------------------------------------ 2b. Python tiers
def property_search(prop, strategy, max_examples=300, label="") -> dict:
    """Hypothesis: search for an input on which prop(x) is False (a counterexample) and shrink it to a minimal one.
    prop(x) -> True when the invariant holds, or (holds, score): the score (the size of the violation, positive when it
    fails) steers the search with hypothesis.target, which finds narrow regions random draws miss. Derandomized, so a
    rerun finds the same case. Returns pass, examples tried, and the minimal counterexample."""
    from hypothesis import HealthCheck, find, settings, target
    from hypothesis.errors import NoSuchExample
    n = [0]

    def bad(x):
        n[0] += 1
        r = prop(x)
        if isinstance(r, tuple):
            r, score = r
            target(float(score))
        return not r
    st = settings(max_examples=max_examples, database=None, derandomize=True, deadline=None,
                  suppress_health_check=list(HealthCheck))
    try:
        x = find(strategy, bad, settings=st)
    except NoSuchExample:
        return {"pass": True, "examples": n[0], "label": label}
    return {"pass": False, "examples": n[0], "minimal_counterexample": x, "label": label}


Z3_STATUS = {"unsat": "PROVED", "sat": "REFUTED", "unknown": "UNDECIDED"}


def solver_prove(claim, variables: dict, box: dict, assume=(), timeout_ms=60000, confirm=None) -> dict:
    """Z3: prove `claim` (a z3 BoolRef over `variables`, {name: z3 Real}) for every point of `box` ({name: (lo, hi)},
    closed) that satisfies `assume`. unsat of (box, assume, not claim) is PROVED; sat is REFUTED with the witness, which
    `confirm(witness) -> bool` re-checks in the code's own float arithmetic (an unconfirmed witness is UNDECIDED);
    unknown or a timeout is UNDECIDED, never a pass."""
    import z3
    s = z3.Solver()
    s.set("timeout", int(timeout_ms))
    for k, (lo, hi) in box.items():
        s.add(variables[k] >= lo, variables[k] <= hi)
    for a in assume:
        s.add(a)
    s.add(z3.Not(claim))
    t0 = time.time()
    r = str(s.check())
    out = {"status": Z3_STATUS.get(r, "UNDECIDED"), "z3": r, "seconds": round(time.time() - t0, 2),
           "box": {k: list(v) for k, v in box.items()}, "assume": [str(a) for a in assume], "claim": str(claim)}
    if r == "unknown":
        out["reason"] = s.reason_unknown()
    if r == "sat":
        m = s.model()
        w = {}
        used = " ".join([str(claim), *map(str, assume)])
        for k, v in variables.items():
            if k not in box and k not in used.replace("(", " ").replace(")", " ").replace(",", " ").split():
                continue
            val = m.eval(v, model_completion=True)
            w[k] = float(val.as_fraction()) if z3.is_rational_value(val) else float(val.approx(17).as_fraction())
        out["witness"] = w
        if confirm is not None:
            ok = bool(confirm(w))
            out["witness_confirmed"] = ok
            if not ok:
                out["status"] = "UNDECIDED"
                out["reason"] = "the solver's witness did not reproduce in float arithmetic"
    out["label"] = "SOLVER-PROVED" if out["status"] in ("PROVED", "REFUTED") else None
    return out


# ------------------------------------------------------------------------------------------------ 3. calls
def call(predicted: dict, conditions: list, err: dict | None = None) -> dict:
    """predicted {statistic: value or (lo, hi)}; err {statistic: half-width} (the model's misfit on the base).
    FEASIBLE when every interval lies inside its pass region, INFEASIBLE when some interval lies wholly outside,
    DEPENDS otherwise, naming each straddled condition. A statistic with no prediction makes the call DEPENDS on it."""
    err = err or {}
    straddle, miss = [], []
    for c in conditions:
        s = c["statistic"]
        if s not in predicted or predicted[s] is None:
            straddle.append(f"{s}: not predicted by the screen")
            continue
        v = predicted[s]
        lo, hi = (v, v) if not isinstance(v, (list, tuple)) else v
        e = float(err.get(s, 0.0))
        lo, hi = lo - e, hi + e
        plo, phi = F._pass_region(c)
        if hi < plo or lo > phi:
            miss.append(f"{s} [{lo:.3f}, {hi:.3f}] outside {_region(c)}")
        elif not (plo <= lo and hi <= phi):
            straddle.append(f"{s} [{lo:.3f}, {hi:.3f}] straddles {_region(c)}")
    if miss:
        return {"call": "INFEASIBLE", "because": miss, "depends_on": straddle}
    if straddle:
        return {"call": "DEPENDS", "depends_on": straddle}
    return {"call": "FEASIBLE"}


def _region(c):
    if c["op"] == "ge":
        return f">= {c['threshold']:g}"
    if c["op"] == "le":
        return f"<= {c['threshold']:g}"
    return f"[{c['band'][0]:g}, {c['band'][1]:g}]"


# ------------------------------------------------------------------------------------------------ the record
def git_head(path=ROOT) -> str:
    r = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or "unknown"


def lean_status(lean_dir: str | Path | None, claims: dict | None = None, timeout=1800) -> dict:
    """`lake build` in lean_dir when the toolchain is on PATH; otherwise records that it was not run and why. claims:
    {claim: lemma name} the screen relies on; they are LEAN-PROVED only on a passing build in this run, otherwise they
    carry the earlier build that proved them (their `proved_at`) and the screen still runs."""
    out = {"dir": str(lean_dir) if lean_dir else None, "claims": claims or {}}
    lake = shutil.which("lake")
    if not lean_dir or not lake:
        out.update(lake_build="not run", reason="no Lean toolchain on PATH (optional: the screen runs without it)")
        return out
    t0 = time.time()
    r = subprocess.run([lake, "build"], cwd=str(lean_dir), capture_output=True, text=True, timeout=timeout)
    out.update(lake_build="pass" if r.returncode == 0 else "fail", seconds=round(time.time() - t0, 1),
               tail=(r.stdout + r.stderr)[-2000:])
    return out


class Screen:
    """The committed record of one screen. Written once, named by its UTC time; never overwritten."""

    def __init__(self, search_id: str, question: str, search_ref: str, posthoc: bool = False,
                 inputs_matched: bool | None = None):
        self.d = {"schema": 1, "search_id": search_id, "question": question, "search_ref": search_ref,
                  "posthoc": bool(posthoc), "inputs_matched": inputs_matched, "candidates": [], "flags": [],
                  "invariants": {}, "base_readouts": {}, "lean": None, "notes": []}

    def base(self, fingerprint: str, settings: dict, seeds, source: str, fit: dict | None = None):
        self.d["base_readouts"] = {"fingerprint": fingerprint, "settings": settings, "seeds": list(seeds),
                                   "source": source, "model_fit_to_base": fit or {}}

    def invariant_results(self, backend: str, label: str, res: dict):
        assert label in LABELS
        self.d["invariants"][backend] = {"label": label, "results": res}

    def candidate(self, name: str, setting: dict, verdict: dict, predicted: dict, label: str, err: dict | None = None,
                  invariants_pass: bool | None = None, note: str = ""):
        assert label in LABELS and verdict["call"] in CALLS, (label, verdict)
        self.d["candidates"].append({"candidate": name, "setting": setting, **verdict, "label": label,
                                     "predicted": predicted, "err": err or {}, "invariants_pass": invariants_pass,
                                     "note": note})

    def tier(self, tier: str, name: str, results: dict):
        """A Python or Lean tier's results (Hypothesis per tree, SymPy derivations, Z3 claims), each entry carrying its
        own label or status."""
        assert tier in TIERS, tier
        self.d.setdefault("tiers", {}).setdefault(tier, {})[name] = results

    def flag(self, name: str, what: str, label: str, evidence: dict | None = None, call: str | None = None):
        assert label in LABELS
        self.d["flags"].append({"flag": name, "what": what, "label": label, "call": call, "evidence": evidence or {}})

    def flag_tiers(self, name: str, caught_by: dict):
        """Which tiers caught a flag: {tier: True | False | None (not run)} for the last flag of that name."""
        for f in self.d["flags"]:
            if f["flag"] == name:
                f["caught_by"] = caught_by

    def note(self, text: str):
        self.d["notes"].append(text)

    def write(self, out_dir, lean: dict | None = None, results_read: str = "none") -> Path:
        """results_read: what of the search's own results had been read when the calls were made (a post-hoc screen
        says which). The file name carries the time; an existing file is never replaced."""
        ts = now_utc()
        self.d.update(written_at=ts, repo_head=git_head(), lean=lean, results_read=results_read)
        self.d["calls_sha256"] = sha256_obj([self.d["candidates"], self.d["flags"]])
        path = Path(out_dir) / f"formal-screen-{self.d['search_id']}-{ts.replace(':', '').replace('+0000', 'Z')}.json"
        assert not path.exists(), path
        _atomic_write(path, self.d)
        return path


# ------------------------------------------------------------------------------------------------ the score log
SCORE_FIELDS = ("search_id", "calls_file", "calls_written_at", "scored_at", "posthoc", "inputs_matched", "verdict_calls",
                "verdict_right", "verdict_wrong", "verdict_input_changed", "windows", "windows_held", "flags",
                "flags_confirmed", "note")


def log_score(entry: dict, path: Path = SCORES) -> dict:
    """Append one scored search. verdict_wrong counts calls wrong as stated; verdict_input_changed those wrong because
    the study changed an input the screen held fixed (they count against the screen's inputs, not its logic). tiers
    (from 7 Dec 2026): {tier: {"run": bool, "caught": [flag names]}} for each of TIERS, which the Lean rule reads."""
    missing = [k for k in ("search_id", "posthoc", "inputs_matched", "verdict_calls", "verdict_right", "verdict_wrong",
                           "verdict_input_changed") if k not in entry]
    assert not missing, missing
    assert entry["verdict_right"] + entry["verdict_wrong"] + entry["verdict_input_changed"] <= entry["verdict_calls"]
    for t, v in (entry.get("tiers") or {}).items():
        assert t in TIERS and isinstance(v, dict) and "run" in v and "caught" in v, (t, v)
    e = {"scored_at": now_utc(), **entry}
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as fh:
        fh.write(json.dumps(e, sort_keys=False, default=float) + "\n")
    return e


def read_scores(path: Path = SCORES) -> list:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def adopt_drop(scores: list) -> dict:
    """The rule. Counted searches: not post-hoc, inputs matched (base readouts measured at the searched settings).
    DROP when any counted search has a verdict call wrong as stated. ADOPT-EVERYWHERE when the first two counted
    searches that made window calls (windows > 0) both held every window and no verdict was wrong. A counted search
    with no window calls (a reader check, say) counts toward DROP but neither for nor against the window test
    (7 Dec 2026: the mastery-claim reader check made no windows and would otherwise have capped the rule at
    USE-FOR-SOME). Otherwise PENDING."""
    counted = [s for s in scores if not s.get("posthoc") and s.get("inputs_matched")]
    wrong = [s["search_id"] for s in counted if s.get("verdict_wrong", 0) > 0]
    if wrong:
        return {"status": "DROP", "because": f"a verdict-level call failed with matched inputs: {wrong}",
                "counted": len(counted)}
    first2 = [s for s in counted if s.get("windows", 0) > 0][:2]
    held = [s for s in first2 if s.get("windows", 0) > 0 and s.get("windows_held") == s.get("windows")]
    if len(first2) == 2 and len(held) == 2:
        return {"status": "ADOPT-EVERYWHERE", "because": "windows held on two searches with matched inputs",
                "counted": len(counted)}
    if len(first2) == 2:
        return {"status": "USE-FOR-SOME", "because": "two counted searches, windows did not all hold; verdicts held",
                "counted": len(counted)}
    return {"status": "PENDING", "because": f"{len(first2)} of 2 counted searches with window calls scored ({len(counted)} "
                                            "counted in all; post-hoc and unmatched searches are logged, not "
                                            "counted)", "counted": len(counted)}


def lean_rule(scores: list) -> dict:
    """Drop Lean if, over the first three counted searches scored from LEAN_RULE_FROM with per-tier records, Lean caught
    nothing the Python tiers missed. A search where Lean was not run contributes no Lean catch."""
    counted = [s for s in scores if not s.get("posthoc") and s.get("inputs_matched") and s.get("tiers")
               and str(s.get("scored_at", "")) >= LEAN_RULE_FROM][:3]
    only = {}
    for s in counted:
        t = s["tiers"]
        py = set().union(*[set(t.get(k, {}).get("caught", [])) for k in PYTHON_TIERS])
        lean_only = sorted(set(t.get("lean", {}).get("caught", [])) - py)
        if lean_only:
            only[s["search_id"]] = lean_only
    if only:
        return {"status": "KEEP-LEAN", "because": f"Lean caught what the Python tiers missed: {only}",
                "counted": len(counted)}
    if len(counted) == 3:
        return {"status": "DROP-LEAN", "because": "three counted searches; Lean caught nothing the Python tiers missed",
                "counted": 3}
    return {"status": "PENDING", "because": f"{len(counted)} of 3 counted searches with per-tier records",
            "counted": len(counted)}


# ------------------------------------------------------------------------------------------------ self-test
class _ToyPop:
    """A two-trace toy for the self-test: base, a conserving transfer, a CHAIN-like double count, and a rule whose kept
    share rises with the gap, and one whose transfer depends on the decay call's step. Each invariant must fail on the rule built to break it and pass on the others."""

    def __init__(self, rule, n, rng):
        self.rule, self.n = rule, n
        self.theta0 = rng.uniform(0.01, 0.1, n)
        self.theta, self.L = self.theta0.copy(), self.theta0 + 50.0
        self.G, self.r, self.S, self.tev, self.cal = np.zeros(n), np.ones(n), np.full(n, 5.0), 0.0, 0

    def tot(self):
        return self.theta + self.G * (1 - self.r)

    def _setr(self, new):
        self.theta = np.maximum(self.theta + self.G * (new - self.r), self.theta0)
        self.r = new

    def lesson(self, dg, cal):
        self._setr(np.ones(self.n)); self.tev = cal
        self.theta = self.theta + dg; self.G = self.G + dg

    def attempt(self, kinds, dg, cal):
        self._setr(np.ones(self.n)); self.tev = cal
        self.theta = self.theta + dg; self.G = self.G + dg

    def decay_to(self, cal):
        new = np.exp(-(cal - self.tev) / self.S)
        if self.rule == "chain":  # keeps a share of the fall in theta but leaves G whole
            self.theta = np.maximum(self.theta + 0.5 * self.G * (new - self.r), self.theta0); self.r = new
        elif self.rule == "transfer":  # conserving: moves half the fall out of G first
            F = self.G * (self.r - new) * 0.5
            self.theta = self.theta + F * (1 - self.r); self.G = self.G - F; self._setr(new)
        elif self.rule == "rising":  # latent strength consolidated however long ago it was lost
            self._setr(new)
            T = (1 - 0.99 ** max(cal - self.cal, 0)) * self.G
            self.theta = self.theta + T * (1 - self.r); self.G = self.G - T
        elif self.rule == "stepped":  # transfers the fall only when one call spans more than three days
            F = self.G * (self.r - new) * (cal - self.cal > 3)
            self.theta = self.theta + F * (1 - self.r); self.G = self.G - F; self._setr(new)
        else:
            self._setr(new)
        self.cal = cal


def self_test() -> list:
    f = lambda rule, n, rng: _ToyPop(rule, n, rng)  # noqa: E731
    rng = np.random.default_rng(1)
    fails = []
    want = {"base": True, "transfer": True, "chain": False}
    for rule, ok in want.items():
        if check_conservation(f, rule, rng)["pass"] != ok:
            fails.append(f"conservation on {rule}: expected {'pass' if ok else 'fail'}")
    if check_monotone_gap(f, "rising", rng)["pass"]:
        fails.append("monotone_gap passed the rising rule")
    if not check_monotone_gap(f, "transfer", rng)["pass"]:
        fails.append("monotone_gap failed the conserving transfer")
    if check_never_lowers(f, "base", "transfer", rng)["pass"]:
        fails.append("never_lowers passed base against transfer (base keeps less)")
    if not check_never_lowers(f, "transfer", "base", rng)["pass"]:
        fails.append("never_lowers failed transfer against base")
    if check_path(f, "stepped", "base", rng)["pass"]:
        fails.append("path passed the step-size-dependent rule")
    if not check_path(f, "base", "base", rng)["pass"]:
        fails.append("path failed the base against itself")
    c = [band("x", 0.4, 1.5)]
    if call({"x": 0.9}, c)["call"] != "FEASIBLE" or call({"x": 0.2}, c)["call"] != "INFEASIBLE" or \
            call({"x": 0.42}, c, {"x": 0.05})["call"] != "DEPENDS":
        fails.append("call() does not separate FEASIBLE / INFEASIBLE / DEPENDS")
    from hypothesis import strategies as hst
    toy = lambda rule: (lambda t: check_conservation(f, rule, np.random.default_rng(int(t)), n=5, gaps=(t,))["pass"])  # noqa: E731
    if property_search(toy("chain"), hst.integers(1, 90), 30)["pass"] or \
            not property_search(toy("transfer"), hst.integers(1, 90), 30)["pass"]:
        fails.append("property_search does not separate the double count from the conserving transfer")
    import z3
    x = z3.Real("x")
    if solver_prove(x * x >= 0, {"x": x}, {"x": (-2, 2)})["status"] != "PROVED" or \
            solver_prove(x < 0.5, {"x": x}, {"x": (0, 1)}, confirm=lambda w: not w["x"] < 0.5)["status"] != "REFUTED" or \
            solver_prove(x < 0.5, {"x": x}, {"x": (0, 1)}, confirm=lambda w: False)["status"] != "UNDECIDED":
        fails.append("solver_prove does not separate PROVED / REFUTED / UNDECIDED")
    sc = [{"search_id": f"s{j}", "posthoc": False, "inputs_matched": True, "scored_at": "2026-12-08",
           "tiers": {"z3": {"run": True, "caught": ["a"]}, "lean": {"run": True, "caught": ["a"]}}} for j in range(3)]
    if lean_rule(sc)["status"] != "DROP-LEAN" or \
            lean_rule([{**sc[0], "tiers": {"lean": {"run": True, "caught": ["b"]}}}])["status"] != "KEEP-LEAN":
        fails.append("lean_rule does not drop Lean on three searches with no Lean-only catch")
    s = [{"search_id": "a", "posthoc": False, "inputs_matched": True, "verdict_wrong": 1}]
    if adopt_drop(s)["status"] != "DROP" or adopt_drop([{**s[0], "posthoc": True}])["status"] != "PENDING":
        fails.append("adopt_drop does not drop on a matched wrong verdict, or counts a post-hoc search")
    return fails


def main(argv):
    if "--self-test" in argv:
        f = self_test()
        print("\n".join(f) if f else "formal_screen self-test: every invariant check fails on the rule built to break it")
        return 1 if f else 0
    if "--scores" in argv:
        sc = read_scores()
        for s in sc:
            print(f"{s['search_id']:40s} posthoc={s['posthoc']!s:5s} matched={s['inputs_matched']!s:5s} verdicts "
                  f"{s['verdict_right']}/{s['verdict_calls']} right, {s['verdict_wrong']} wrong, "
                  f"{s['verdict_input_changed']} input-changed; windows {s.get('windows_held')}/{s.get('windows')}")
        print("screen:", json.dumps(adopt_drop(sc)))
        print("lean:  ", json.dumps(lean_rule(sc)))
        return 0
    if "--lean" in argv:
        print(json.dumps(lean_status(argv[argv.index("--lean") + 1]), indent=1))
        return 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
