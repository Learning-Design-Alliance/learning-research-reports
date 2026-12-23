"""
Registration-time feasibility screen (3 Dec 2026; maintainer's request after the independent review of lesson-encoding,
studies/simulation/lesson-encoding/out/review-fable-2026-12-03.md, findings 1, 2 and 13).

WHY. lesson-encoding's NO CANDIDATE was fixed before its run, and nothing at registration could have said so:
  - its precondition's lower edge (FIRST .789) sat on the model's measured ceiling; even the largest planted gain (PL90,
    every target at .923 of the limit) gave FIRST .756 [.748, .764];
  - its registered pass counts {2, 4, 8} could not reach the knowledge needed: each lesson pass closes about 10% of the
    remaining room, so K .95 needs about 26 passes (K after 8 passes .61);
  - its detection floor checked that the readout moves with a plant, never that some planted world returns the PASS
    verdict;
  - its amended floor check FL2 on CRIT was true by construction (the stop fraction is recorded at the pass where the
    loop's own `go` turned false, which is >= c by definition), so it verified the code against itself.
Earlier studies had already printed the ceiling (spacing-e5 C100: FIRST .789 at K .95). Eight fresh seeds were spent.

WHAT A STUDY DOES AT REGISTRATION (before the first real seed):

    sys.path.insert(0, str(REPO / "shared")); import feasibility as F
    reg = F.Registration(__file__)
    v = reg.verdict("PRE", pass_string="X: CANDIDATE ...", fail_string="X: PRECONDITION NOT MET ...",
                    conditions=[F.band("FIRST", .789, .939), F.ge("FIRST_EFF", .875)])
    # each arm's reachable range of the deciding statistic(s), from its formula or from a planted run:
    v.arm("CRIT", {"FIRST": (.35, .62)}, F.formula("K_n = 1 - (1 - K1) r^(n-1), K1 .219, r .90, n <= 8 -> K .61; "
          "FIRST = .756 + .44 (K - .923)", K1=.219, r=.90, n_max=8))
    v.arm("PL90", {"FIRST": (.748, .764), "FIRST_EFF": (.885, .899)},
          F.plant(seeds=[0], setting="every target at .923 of the limit (most favourable)", planted_pass_world=True))
    v.arm("REL", {"FIRST": (.30, .40)}, F.formula(...), expected="UNANSWERABLE IN THIS RESPONSE MODEL: ...")
    # the floor: a planted world that returns PASS and a null world that returns FAIL, with the values it gave
    v.floor_world("pass", "PL-K1", {"FIRST": .80, "FIRST_EFF": .93}, F.plant(seeds=[0], setting="K = 1"))
    v.floor_world("null", "REL", {"FIRST": .35, "FIRST_EFF": .60}, F.plant(seeds=[0], setting="release"))
    # every floor check, with an input on which it returns False (a mutation test)
    reg.floor_check("FL2", fl2_check, mutations={"CRIT stops at .5": broken_output, ...})
    reg.write()          # -> out/feasibility.json (or out/feasibility-<stem>.json beside a second script)

THE FOUR CHECKS (judge(); the gate, board/feasibility_gate.py, recomputes them from the record, never trusting a
stored verdict):
  1. PRODUCIBILITY. Each pass verdict must be producible by at least one arm. An arm's `reachable` is computed from its
     range and the verdict's conditions: false if the range misses some condition's pass region; true if it overlaps
     every pass region (formula: with positive width; plant: the plant's interval lies inside); partial otherwise (a
     formula range touching an edge, a plant interval straddling one). A verdict no arm can produce is UNPRODUCIBLE.
     (Renamed 4 Dec 2026 from REACHABLE / UNREACHABLE, inference audit 2.7: under the inference stance "reachable" means
     a setting that is not ruled out at the implausibility cut, a different question. The record's `reachable` field
     keeps its name; a stored `status` of REACHABLE or UNREACHABLE reads as its new name through STATUS_ALIASES.)
     An arm may be registered unreachable on purpose: it then states the verdict string it expects ("UNANSWERABLE
     ...") in `expected=`, and counts as declared, not as a failure. A verdict whose arms are all unreachable passes
     only if every one of them is declared.
  2. A FLOOR THAT CAN PASS. Each verdict's floor holds a world whose recorded values return the pass string and a null
     world whose values return the fail string (evaluated here from the conditions, not stated by the study).
  3. CHECKS THAT CAN FAIL. Each floor check records at least one input (a mutated output, a broken form, a shifted
     plant) on which it returned False. A check with mutations that all returned True cannot fail as built: that is
     lesson-encoding's amended FL2. Expensive checks may record an already-run result (`observed=`), with its basis.

  4. IDENTIFIABILITY UNDER THE PROTOCOL (7 Dec 2026, the one "adopt now" verdict of the Lean methods review,
     studies/simulation/whole-model/search/LEAN-METHODS-REVIEW.md section 3). A verdict whose target is latent (a
     state the study infers, not a statistic it reads off its data) is registered with `latent=` and screened:

         v = reg.verdict("DUR", ..., latent="mean durable level theta/L of k at +7 d")
         scr = reg.identifiability("DUR-ID", verdict="DUR", target="theta/L of k at +7 d", margin=.05, n=1500,
                                   channels=["rep_cells"], min_effect=None)
         scr.pair("durable vs item trace", make_pair, F.plant(seeds=[0], setting="G_PRACTICE x .7, MEM_DUR 1.6"))

     make_pair() returns two worlds, each F.world(label, target, {channel: {statistic: per-unit values}}): the value
     of the target in that world and, per observation channel, the per-unit values (one per learner, say) of each
     statistic the study reads. The screen keeps each statistic's mean, variance and simulated count, so the gate
     recomputes everything from the record. A pair TIES on a channel when, at the study's own sample size n per world,
     the study could not tell the two apart: every statistic's difference lies within its tolerance (min_effect when
     the study's detection floor gives one, else the minimum detectable difference at n, (z(1-alpha/2) + z(power))
     x sqrt((var_a + var_b) / n)), and the omnibus noncentrality sum((d/se)^2), less the simulation noise it carries,
     is under the one a chi-square test at alpha detects with the given power. The statistics are treated as
     independent: give the study's own summaries, not overlapping ones. A pair whose worlds TIE on every registered
     channel and whose targets differ by at least the decision margin is a same-law pair: the screen reads NOT
     IDENTIFIABLE and names it, and every arm of its verdict must then be declared expected="UNANSWERABLE ...". A
     study escapes only by adding an observation that separates the pair (for the durable versus item-trace pair,
     delayed answers on new items): register that channel and the pair no longer ties. With no such pair among the
     declared candidates the screen reads IDENTIFIABLE-UNDER-PROTOCOL; that is a statement about the candidates
     tried, not a proof. A verdict declared `latent` with no screen is refused. Each check fails on some input
     (`python3 shared/feasibility.py --self-test`: a pair that ties, one that does not, one whose targets agree).

     SCREEN VERSIONS (14 Dec 2026; studies/identifiability/screen-v2/). The tie rule above is version 1, and every
     record written before version 2 existed carries no `version` field and is judged by it, so its verdicts stand.
     Version 1 asks an omnibus question (could the study tell world A from ANY other law?): it sets the critical
     noncentrality at k statistics, so a channel of twelve gap bins needs 17.3 where one statistic needs 7.85, and it
     separates a pair whenever any single statistic's difference passes its tolerance, which with many noisy
     statistics separates pairs no test could tell apart (the mechanism-recovery benchmark's instrument screen did, on
     pairs its reference screen tied). Version 2 asks the question the screen exists for, A against B, whose most
     powerful test (Neyman-Pearson, Gaussian summaries) is the discriminant on the mean difference: one degree of
     freedom whatever the number of statistics. A pair ties unless
         lambda_adj - guard_z sd > lambda_crit(k = 1),
     lambda_adj the same noise-corrected sum((d/se)^2) as version 1, sd = sqrt(sum 2 nu_i^2) its standard deviation
     when the two laws are identical (each (d_i/se_i)^2 is then nu_i chi-square(1), nu_i the simulation-noise term),
     guard_z 1.645: so a pair whose laws are identical is separated with probability about 5% or less however few units
     the screen simulated, where version 1 separated such pairs freely once the study held several times the simulated
     units. A rival guard that also charged the sampling error of a true difference (adding 4 nu_i (lambda_i - nu_i))
     was tried and not taken: on the paired-worlds example (n_sim = n = 1500) it tied pairs at lambda 21 that
     version 1 separates, a more cautious screen than version 1 wherever a study simulates no more units than it holds. min_effect, when given, must also be exceeded by some statistic's difference. Every term scales with n,
     so separation is monotone in the sample size, and the rule is symmetric in the pair. The statistics must be
     independent (or whitened: whiten_pair() decorrelates per-unit vectors by their pooled covariance), as in
     version 1. Select it with reg.identifiability(..., version=2) or channel_tie(..., version=2); the record stores
     `version`. DEFAULT_SCREEN_VERSION is the version a new registration gets when it names none.
     ADOPTED 14 Dec 2026 (studies/identifiability/screen-v2/, read on fresh seeds 301-310: FE+SCR2 minus FE+SCR
     +.121 [+.107, +.135], tied-claim difference 0 in every shape, tied-claim rate .009): version 2 is the default for
     registrations from 15 Dec 2026 (SCREEN_V2_FROM). Registration.identifiability() keeps version 1 for a study whose
     feasibility record was written before that date (default_screen_version), so re-running an older registration's
     screen does not change its tie rule; past verdicts are not re-read. channel_tie() and Screen() called directly
     keep their own defaults (1 and DEFAULT_SCREEN_VERSION). M-identifiability-screen@2.

The record also carries the script's SHA-256 and the SHA-256 of its module docstring (the registration): the gate
refuses a record whose registration hash differs from the staged script's (an edited VERDICT section needs a refreshed
record) and warns when only the code below the docstring changed.

The study record's `prediction` block (shared/study_yaml.py; docs/specs/RELEASE-REPORT-FORMAT.md) is written from
the record, never retyped: `prediction_block(rec)` gives one entry per registered verdict (verdict, pass, fail,
threshold from its first condition, `when` holding every condition verbatim, and sign). The sign is inferred only
where the thresholds settle it (every condition `ge` a value >= 0 gives "+", `le` a value <= 0 gives "-", a band
around 0 gives "0");
anywhere else it is written TODO, which study_yaml.py refuses, so the registering study states the direction itself.

    python3 shared/feasibility.py <record.json>     # judge a record and print it
    python3 shared/feasibility.py --prediction <record.json>   # the study.yaml prediction block, as YAML
    python3 shared/feasibility.py --self-test       # the identifiability screen's checks fail where they should
"""
from __future__ import annotations

import ast
import datetime as _dt
import hashlib
import json
import math
import sys
from pathlib import Path

SCHEMA = 1
OPS = ("ge", "le", "band")


# ------------------------------------------------------------------------------------------------ conditions and bases
def ge(statistic: str, threshold: float) -> dict:
    """Pass when statistic >= threshold (higher passes)."""
    return {"statistic": statistic, "op": "ge", "threshold": float(threshold)}


def le(statistic: str, threshold: float) -> dict:
    """Pass when statistic <= threshold (lower passes)."""
    return {"statistic": statistic, "op": "le", "threshold": float(threshold)}


def band(statistic: str, lo: float, hi: float) -> dict:
    """Pass when lo <= statistic <= hi."""
    assert lo <= hi, (statistic, lo, hi)
    return {"statistic": statistic, "op": "band", "band": [float(lo), float(hi)]}


def formula(arithmetic: str, **inputs) -> dict:
    """A closed-form bound: the arithmetic in words and numbers (start level, share per pass, passes, ceilings)."""
    assert arithmetic.strip(), "formula basis needs its arithmetic written out"
    return {"kind": "formula", "arithmetic": arithmetic, "inputs": inputs}


def plant(seeds, setting: str, planted_pass_world: bool = False, spent: bool = True, note: str = "") -> dict:
    """A short planted run on spent seed(s) at the arm's most favourable registered setting."""
    seeds = [int(s) for s in (seeds if isinstance(seeds, (list, tuple)) else [seeds])]
    assert seeds and setting.strip(), "plant basis needs its seeds and its setting"
    assert spent, "a feasibility plant runs on SPENT seeds only (whole-model/holdout.yaml)"
    return {"kind": "plant", "seeds": seeds, "setting": setting, "planted_pass_world": bool(planted_pass_world),
            "spent": True, "note": note}


def _pass_region(c):
    if c["op"] == "ge":
        return c["threshold"], math.inf
    if c["op"] == "le":
        return -math.inf, c["threshold"]
    return tuple(c["band"])


def passes(conditions, values: dict) -> bool:
    """Does a point (statistic -> value) meet every condition?"""
    for c in conditions:
        x = values.get(c["statistic"])
        if x is None:
            return False
        lo, hi = _pass_region(c)
        if not lo <= float(x) <= hi:
            return False
    return True


def reachable(conditions, rng: dict, kind: str) -> str:
    """'true', 'partial' or 'false' for an arm's range against the verdict's conditions (see the module docstring)."""
    states = []
    for c in conditions:
        r = rng.get(c["statistic"])
        if r is None:
            return "false"   # no range for a deciding statistic: nothing shows the arm can reach it
        a, b = float(r[0]), float(r[1])
        if a > b:
            a, b = b, a
        lo, hi = _pass_region(c)
        olo, ohi = max(a, lo), min(b, hi)
        if olo > ohi:
            states.append("false")
        elif kind == "plant":
            states.append("true" if lo <= a and b <= hi else "partial")
        else:
            states.append("true" if ohi > olo or a == b else "partial")
    if "false" in states:
        return "false"
    return "true" if all(s == "true" for s in states) else "partial"


# ------------------------------------------------------------------------------------------------ registration
class Verdict:
    def __init__(self, name, pass_string, fail_string, conditions, latent: str | None = None):
        assert pass_string and fail_string and pass_string != fail_string, name
        assert conditions, f"{name}: a verdict states its pass condition"
        for c in conditions:
            assert c.get("op") in OPS, c
        self.d = {"name": name, "pass": pass_string, "fail": fail_string, "conditions": list(conditions),
                  "arms": [], "floor_worlds": []}
        if latent:  # the latent target the verdict reads (check 4): it must carry an identifiability screen
            self.d["latent"] = str(latent)

    def arm(self, arm: str, rng: dict, basis: dict, expected: str | None = None):
        """The arm's reachable range per deciding statistic ({stat: (lo, hi)}), its basis, and, for an arm registered
        unreachable on purpose, the verdict string it expects in place of a pass/fail reading."""
        assert basis.get("kind") in ("formula", "plant"), basis
        self.d["arms"].append({"arm": arm, "range": {k: [float(v[0]), float(v[1])] for k, v in rng.items()},
                               "basis": basis, "expected": expected})
        return self

    def floor_world(self, kind: str, world: str, values: dict, basis: dict):
        """A floor world: kind 'pass' (built to pass) or 'null', with the statistic values it gave or must give."""
        assert kind in ("pass", "null"), kind
        self.d["floor_worlds"].append({"kind": kind, "world": world, "values": {k: float(v) for k, v in values.items()},
                                       "basis": basis})
        return self


class Registration:
    def __init__(self, script, out: str | Path | None = None):
        self.script = Path(script).resolve()
        self.out = Path(out) if out else self.script.parent / "out"
        self.verdicts: list[Verdict] = []
        self.checks: list[dict] = []
        self.screens: list[Screen] = []
        self.formal = None

    def formal_screen(self, status: str, reason: str | None = None, file: str | None = None):
        """Required on every registration from 7 Dec 2026 (David: a regular part of how we build, screen and
        analyze): the formal pre-registration screen (shared/formal_screen.py, docs/specs/FORMAL-SCREEN.md). status
        'run' names its committed calls file; 'not applicable' gives the reason (no candidate or readout is a
        closed-form update of a small state, and no box or band question can be put to Z3). board/feasibility_gate.py
        refuses a record written after FORMAL_REQUIRED_FROM without one."""
        assert status in ("run", "not applicable"), status
        assert (file if status == "run" else reason), "run needs file=; not applicable needs reason="
        self.formal = {"status": status, **({"file": file} if file else {}), **({"reason": reason} if reason else {})}

    def verdict(self, name, pass_string, fail_string, conditions, latent: str | None = None) -> Verdict:
        v = Verdict(name, pass_string, fail_string, conditions, latent=latent)
        self.verdicts.append(v)
        return v

    def identifiability(self, name, verdict, target, channels, n, margin, min_effect=None, alpha=0.05,
                        power=0.8, version=None) -> "Screen":
        """Check 4: the screen of `verdict`'s latent target under the protocol's observation channels. version: the
        tie rule (SCREEN VERSIONS in the module docstring); None takes default_screen_version(self.out)."""
        if version is None:
            version = default_screen_version(self.out)
        s = Screen(name, verdict, target, channels, n, margin, min_effect, alpha, power, version)
        self.screens.append(s)
        return s

    def floor_check(self, name: str, check=None, mutations: dict | None = None, observed: list | None = None,
                    what: str = ""):
        """A floor check and its mutation test. `check(input) -> bool` is run on each mutation (description -> input);
        `observed` records results already run elsewhere: [{"input": description, "returned": bool, "basis": ...}]."""
        rows = []
        for desc, x in (mutations or {}).items():
            try:
                got = bool(check(x))
                rows.append({"input": desc, "returned": got})
            except Exception as e:  # a check that raises has not returned False; say so
                rows.append({"input": desc, "returned": None, "error": f"{type(e).__name__}: {e}"})
        for o in observed or []:
            assert "input" in o and "returned" in o, o
            rows.append(dict(o))
        self.checks.append({"name": name, "what": what, "mutations": rows})

    def record(self) -> dict:
        src = self.script.read_text()
        rec = {"schema": SCHEMA, "script": self.script.name, "script_sha256": sha256(src),
               "registration_sha256": sha256(docstring(src)),
               "written_at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
               "verdicts": [v.d for v in self.verdicts], "floor_checks": self.checks}
        if self.screens:
            rec["identifiability"] = [x.d for x in self.screens]
        if self.formal:
            rec["formal_screen"] = self.formal
        return annotate(rec)

    def write(self, path: str | Path | None = None) -> dict:
        rec = self.record()
        if path is None:
            name = "feasibility.json" if not (self.out / "feasibility.json").exists() or \
                _record_script(self.out / "feasibility.json") == self.script.name else f"feasibility-{self.script.stem}.json"
            path = self.out / name
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(rec, indent=1) + "\n")
        for line in report(rec):
            print(line)
        return rec


def _record_script(p: Path):
    try:
        return json.loads(p.read_text()).get("script")
    except Exception:
        return None


# ------------------------------------------------------------------------------------------------ identifiability (check 4)
ID_OK, ID_NOT, ID_SEP, ID_NOGAP = "IDENTIFIABLE-UNDER-PROTOCOL", "NOT IDENTIFIABLE", "SEPARATED", "NO TARGET GAP"
SCREEN_VERSIONS = (1, 2)
DEFAULT_SCREEN_VERSION = 2   # the version a registration gets when it names none (see SCREEN VERSIONS above)
SCREEN_V2_FROM = "2026-12-15"   # version 2 is the default for registrations from this date (screen-v2 adopted it)
GUARD_Z = 1.645              # version 2: one-sided 95% on the screen's own simulation noise


def world(label: str, target: float, obs: dict) -> dict:
    """One world of a candidate pair: its target value and, per channel, {statistic: per-unit values} (one value per
    learner, or per whatever unit the study samples n of). Only the mean, variance and count are kept."""
    out = {}
    for ch, stats in obs.items():
        out[ch] = {}
        for st, vals in stats.items():
            xs = [float(x) for x in (vals.tolist() if hasattr(vals, "tolist") else vals)]
            assert len(xs) >= 2, f"{label}/{ch}/{st}: give per-unit values, not a summary"
            m = sum(xs) / len(xs)
            out[ch][st] = {"mean": m, "var": sum((x - m) ** 2 for x in xs) / (len(xs) - 1), "n_sim": len(xs)}
    return {"label": label, "target": float(target), "obs": out}


def default_screen_version(out) -> int:
    """The version a registration that names none gets. A study whose feasibility record was written before
    SCREEN_V2_FROM keeps version 1 when it re-runs its screen, so a rerun never changes its registered tie rule;
    any other registration gets DEFAULT_SCREEN_VERSION."""
    p = Path(out) / "feasibility.json"
    try:
        written = json.loads(p.read_text()).get("written_at") or ""
    except (OSError, ValueError):
        return DEFAULT_SCREEN_VERSION
    return 1 if written and written[:10] < SCREEN_V2_FROM else DEFAULT_SCREEN_VERSION


class Screen:
    def __init__(self, name, verdict, target, channels, n, margin, min_effect=None, alpha=0.05, power=0.8,
                 version=None):
        channels = [channels] if isinstance(channels, str) else list(channels)
        version = DEFAULT_SCREEN_VERSION if version is None else int(version)
        assert channels and target and n > 0 and margin > 0, name
        assert 0 < alpha < 1 and 0 < power < 1, name
        assert version in SCREEN_VERSIONS, f"{name}: screen version {version} (known: {SCREEN_VERSIONS})"
        self.d = {"name": name, "verdict": verdict, "target": target, "channels": channels, "n": int(n),
                  "margin": float(margin), "min_effect": None if min_effect is None else float(min_effect),
                  "alpha": float(alpha), "power": float(power), "pairs": []}
        if version != 1:   # a record with no `version` is version 1 (every record written before version 2)
            self.d["version"] = version

    def pair(self, label: str, make, basis: dict):
        """A candidate pair: make() -> (world(...), world(...)); basis says how the worlds were built (F.plant on spent
        seeds, or F.formula for an analytic pair)."""
        assert basis.get("kind") in ("formula", "plant"), basis
        a, b = make()
        self.d["pairs"].append({"pair": label, "basis": basis, "worlds": [a, b]})
        return self


def _z(p: float) -> float:
    from statistics import NormalDist
    return NormalDist().inv_cdf(p)


def _lambda_crit(k: int, alpha: float, power: float) -> float:
    """The noncentrality at which a chi-square test on k statistics at level alpha has the given power."""
    from scipy import stats as st
    c = st.chi2.ppf(1 - alpha, k)
    lo, hi = 0.0, 1.0
    while st.ncx2.sf(c, k, hi) < power:
        hi *= 2
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if st.ncx2.sf(c, k, mid) < power else (lo, mid)
    return hi


def channel_tie(sa: dict, sb: dict, n: int, min_effect=None, alpha=0.05, power=0.8, version: int = 1,
                guard_z: float = GUARD_Z) -> dict:
    """Could a study with n units per world tell two worlds apart on one channel? {stat: {mean, var, n_sim}} each.
    version 1 (the default here, so every caller written before version 2 is unchanged): the omnibus rule; version 2:
    the directed rule with the simulation-noise guard (module docstring, SCREEN VERSIONS)."""
    assert set(sa) == set(sb), f"the two worlds report different statistics: {sorted(set(sa) ^ set(sb))}"
    if int(version) == 2:
        return _channel_tie_v2(sa, sb, n, min_effect, alpha, power, guard_z)
    assert int(version) == 1, f"screen version {version} (known: {SCREEN_VERSIONS})"
    zz = _z(1 - alpha / 2) + _z(power)
    rows, lam, noise = [], 0.0, 0.0
    for st in sorted(sa):
        a, b = sa[st], sb[st]
        d = a["mean"] - b["mean"]
        se = math.sqrt(max(a["var"] + b["var"], 1e-12) / n)
        tol = float(min_effect) if min_effect is not None else zz * se
        lam += (d / se) ** 2
        noise += (a["var"] / a["n_sim"] + b["var"] / b["n_sim"]) / se ** 2  # what simulation noise alone adds
        rows.append({"stat": st, "diff": d, "se": se, "tol": tol, "within": abs(d) <= tol})
    lam_adj = lam - noise
    crit = _lambda_crit(len(rows), alpha, power)
    return {"stats": rows, "lambda": lam_adj, "lambda_crit": crit,
            "ties": all(r["within"] for r in rows) and lam_adj <= crit}


def _channel_tie_v2(sa, sb, n, min_effect, alpha, power, guard_z) -> dict:
    """Version 2: A against B on the discriminant (k = 1), separated only beyond the screen's own simulation noise."""
    rows, lam, noise, var = [], 0.0, 0.0, 0.0
    for st in sorted(sa):
        a, b = sa[st], sb[st]
        d = a["mean"] - b["mean"]
        se = math.sqrt(max(a["var"] + b["var"], 1e-12) / n)
        li = (d / se) ** 2
        nu = (a["var"] / a["n_sim"] + b["var"] / b["n_sim"]) / se ** 2
        lam += li
        noise += nu
        var += 2 * nu ** 2       # the null's variance of (d_i/se_i)^2: nu_i chi-square(1)
        rows.append({"stat": st, "diff": d, "se": se, "lambda": li, "noise": nu,
                     "beyond_min_effect": min_effect is None or abs(d) > float(min_effect)})
    lam_adj, sd = lam - noise, math.sqrt(var)
    crit = _lambda_crit(1, alpha, power)
    sep = lam_adj - guard_z * sd > crit and any(r["beyond_min_effect"] for r in rows)
    return {"version": 2, "stats": rows, "lambda": lam_adj, "lambda_sd": sd, "guard_z": float(guard_z),
            "lambda_crit": crit, "ties": not sep}


def whiten_pair(A, B, miss_max: float = 0.10):
    """Per-unit statistic vectors of two worlds (units x statistics, NaN where a unit lacks one) -> the same vectors
    decorrelated by the pooled covariance's inverse Cholesky factor, so that channel_tie's sum over statistics is a
    Mahalanobis distance. A statistic missing in more than miss_max of either world's units is dropped; other missing
    values take the statistic's mean. Returns (A_w, B_w, kept mask)."""
    import numpy as np
    A, B = np.asarray(A, float), np.asarray(B, float)
    keep = (np.isnan(A).mean(0) <= miss_max) & (np.isnan(B).mean(0) <= miss_max)
    A, B = A[:, keep].copy(), B[:, keep].copy()
    if not keep.any():
        return A, B, keep
    for M_ in (A, B):
        mu = np.nanmean(M_, 0)
        idx = np.where(np.isnan(M_))
        M_[idx] = np.take(mu, idx[1])
    C = (np.cov(A, rowvar=False) * (len(A) - 1) + np.cov(B, rowvar=False) * (len(B) - 1)) / (len(A) + len(B) - 2)
    C = np.atleast_2d(C)
    C = C + 1e-9 * np.trace(C) / len(C) * np.eye(len(C))
    Li = np.linalg.inv(np.linalg.cholesky(C))
    return A @ Li.T, B @ Li.T, keep


def judge_pair(p: dict, scr: dict) -> dict:
    """A pair's reading under the screen's protocol (its channels, n, margin): derived, never stored as truth."""
    a, b = p["worlds"]
    gap = abs(a["target"] - b["target"])
    out = {"target_gap": gap, "channels": {}}
    for ch in scr["channels"]:
        if ch not in a["obs"] or ch not in b["obs"]:
            out["channels"][ch] = {"missing": True, "ties": False}
            continue
        out["channels"][ch] = channel_tie(a["obs"][ch], b["obs"][ch], scr["n"], scr.get("min_effect"),
                                          scr.get("alpha", .05), scr.get("power", .8), version=scr.get("version", 1))
    missing = [ch for ch, c in out["channels"].items() if c.get("missing")]
    if missing:
        out["status"], out["missing"] = "MISSING CHANNEL", missing
    elif gap < scr["margin"]:
        out["status"] = ID_NOGAP
    elif all(c["ties"] for c in out["channels"].values()):
        out["status"] = ID_NOT
    else:
        out["status"] = ID_SEP
        out["separated_by"] = [ch for ch, c in out["channels"].items() if not c["ties"]]
    return out


def judge_screen(scr: dict) -> dict:
    """Fill a screen's derived fields: each pair's reading and the screen's status."""
    for p in scr.get("pairs", []):
        p["reading"] = judge_pair(p, scr)
    bad = [p["pair"] for p in scr.get("pairs", []) if p["reading"]["status"] == ID_NOT]
    scr["status"] = ID_NOT if bad else ID_OK
    scr["same_law_pairs"] = bad
    return scr


# ------------------------------------------------------------------------------------------------ judging
def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def docstring(src: str) -> str:
    """The module docstring (the registration), or '' if the source has none or does not parse."""
    try:
        return ast.get_docstring(ast.parse(src), clean=False) or ""
    except SyntaxError:
        return ""


STATUS_ALIASES = {"REACHABLE": "PRODUCIBLE", "UNREACHABLE": "UNPRODUCIBLE"}  # records written before 4 Dec 2026


def status_name(s: str) -> str:
    """A verdict's stored status under its current name (an older record's REACHABLE reads as PRODUCIBLE)."""
    return STATUS_ALIASES.get(s, s)


def annotate(rec: dict) -> dict:
    """Fill every derived field from the raw ones (ranges, conditions, values, mutation results, screens)."""
    not_id = {}
    for scr in rec.get("identifiability", []):
        judge_screen(scr)
        if scr["status"] == ID_NOT:
            not_id.setdefault(scr["verdict"], []).extend(f"{scr['name']}: {p}" for p in scr["same_law_pairs"])
    for v in rec.get("verdicts", []):
        conds = v["conditions"]
        for a in v["arms"]:
            a["reachable"] = reachable(conds, a["range"], a["basis"]["kind"])
        states = [a["reachable"] for a in v["arms"]]
        if any(s == "true" for s in states):
            v["reachable"] = "true"
        elif any(s == "partial" for s in states):
            v["reachable"] = "partial"
        else:
            v["reachable"] = "false"
        undeclared = [a["arm"] for a in v["arms"] if a["reachable"] == "false" and not a.get("expected")]
        if v["name"] in not_id:  # check 4: a same-law pair; every arm is declared UNANSWERABLE or the verdict fails
            v["not_identifiable"] = not_id[v["name"]]
            v["status"] = "EXPECTED UNANSWERABLE" if v["arms"] and all(
                str(a.get("expected") or "").startswith("UNANSWERABLE") for a in v["arms"]) else "NOT IDENTIFIABLE"
        elif v["reachable"] == "false":
            v["status"] = "EXPECTED UNANSWERABLE" if v["arms"] and not undeclared else "UNPRODUCIBLE"
        else:
            v["status"] = "PRODUCIBLE" if v["reachable"] == "true" else "PARTIAL"
        for w in v["floor_worlds"]:
            w["returns"] = v["pass"] if passes(conds, w["values"]) else v["fail"]
            w["ok"] = w["returns"] == (v["pass"] if w["kind"] == "pass" else v["fail"])
    for c in rec.get("floor_checks", []):
        c["can_fail"] = any(m.get("returned") is False for m in c["mutations"])
    return rec


def judge(rec: dict) -> tuple[list[str], list[str]]:
    """(problems that refuse, warnings) for a record. Recomputes every derived field first."""
    rec = annotate(json.loads(json.dumps(rec)))
    bad, warn = [], []
    if rec.get("schema") != SCHEMA:
        bad.append(f"schema {rec.get('schema')!r}, expected {SCHEMA}")
    if not rec.get("verdicts"):
        bad.append("no verdict registered: each deciding verdict states its pass condition")
    names = {v["name"] for v in rec.get("verdicts", [])}
    screened = {s["verdict"] for s in rec.get("identifiability", [])}
    for scr in rec.get("identifiability", []):
        if scr["verdict"] not in names:
            bad.append(f"identifiability screen {scr['name']}: names verdict {scr['verdict']!r}, which is not registered")
        if not scr.get("pairs"):
            bad.append(f"identifiability screen {scr['name']}: no candidate pair recorded")
        for p in scr.get("pairs", []):
            if p["reading"]["status"] == "MISSING CHANNEL":
                bad.append(f"identifiability screen {scr['name']}/{p['pair']}: no values for registered channel(s) "
                           f"{', '.join(p['reading']['missing'])}")
        if scr.get("pairs") and all(p["reading"]["status"] == ID_NOGAP for p in scr["pairs"]):
            warn.append(f"identifiability screen {scr['name']}: no candidate pair differs on the target by the margin "
                        f"{scr['margin']:g}, so the screen tried nothing that could fail it")
    for v in rec.get("verdicts", []):
        n = v["name"]
        if not v["arms"]:
            bad.append(f"{n}: no arm's reachable range recorded")
        if v.get("latent") and n not in screened:
            bad.append(f"{n}: declares the latent target {v['latent']!r} but no identifiability screen names it "
                       f"(reg.identifiability(..., verdict={n!r}))")
        if v["status"] == "NOT IDENTIFIABLE":
            und = [a["arm"] for a in v["arms"] if not str(a.get("expected") or "").startswith("UNANSWERABLE")]
            bad.append(f"{n}: NOT IDENTIFIABLE under the protocol: same-law pair(s) {'; '.join(v['not_identifiable'])}; "
                       f"undeclared: {', '.join(und)} (declare expected='UNANSWERABLE ...' or register an observation "
                       f"that separates the pair)")
            continue
        if v["status"] == "UNPRODUCIBLE":
            und = [a["arm"] for a in v["arms"] if a["reachable"] == "false" and not a.get("expected")]
            rng = "; ".join(f"{a['arm']} {_fmt_range(a['range'])}" for a in v["arms"])
            bad.append(f"{n}: UNPRODUCIBLE: no arm can produce {v['pass']!r} ({_fmt_conds(v['conditions'])}; {rng}); "
                       f"undeclared: {', '.join(und)} (state expected='UNANSWERABLE ...' or change the design)")
        elif v["status"] == "PARTIAL":
            warn.append(f"{n}: only partially producible (an arm's range touches or straddles the pass edge)")
        for a in v["arms"]:
            if a.get("expected") and a["reachable"] != "false" and not v.get("not_identifiable"):
                warn.append(f"{n}/{a['arm']}: declared {a['expected']!r} but its range is {a['reachable']} producible")
        if v["status"] == "EXPECTED UNANSWERABLE":
            continue
        kinds = {w["kind"]: w for w in v["floor_worlds"] if w["ok"]}
        if "pass" not in kinds:
            got = [f"{w['world']} -> {w['returns']!r}" for w in v["floor_worlds"] if w["kind"] == "pass"]
            bad.append(f"{n}: the floor has no world that returns the pass verdict"
                       + (f" (pass worlds recorded: {'; '.join(got)})" if got else " (none recorded)"))
        if "null" not in kinds:
            bad.append(f"{n}: the floor has no null world that returns the fail verdict")
    for c in rec.get("floor_checks", []):
        if not c["mutations"]:
            bad.append(f"floor check {c['name']}: no mutation test recorded")
        elif not c["can_fail"]:
            bad.append(f"floor check {c['name']}: CANNOT FAIL as built: every recorded input "
                       f"({'; '.join(m['input'] for m in c['mutations'])}) returned True")
    return bad, warn


def _fmt_conds(conds):
    out = []
    for c in conds:
        if c["op"] == "band":
            out.append(f"{c['statistic']} in [{c['band'][0]:g}, {c['band'][1]:g}]")
        else:
            out.append(f"{c['statistic']} {'>=' if c['op'] == 'ge' else '<='} {c['threshold']:g}")
    return " and ".join(out)


def _fmt_range(r):
    return ", ".join(f"{k} [{round(v[0], 3):g}, {round(v[1], 3):g}]" for k, v in r.items())


def condition_text(c: dict) -> str:
    if c.get("op") == "band":
        return f"{c.get('statistic')} in {c.get('band')}"
    return f"{c.get('statistic')} {c.get('op')} {c.get('threshold')}"


def _sign(conds: list) -> str:
    signs = []
    for c in conds:
        if c.get("op") == "band" and c["band"][0] < 0 < c["band"][1]:
            signs.append("0")
        elif c.get("op") == "ge" and c.get("threshold") >= 0:   # the pass region lies wholly at or above 0
            signs.append("+")
        elif c.get("op") == "le" and c.get("threshold") <= 0:   # wholly at or below 0
            signs.append("-")
        else:
            return "TODO the registered direction (+, -, 0 or none): the thresholds do not settle it"
    return signs[0] if signs and len(dict.fromkeys(signs)) == 1 else \
        "TODO the registered direction (+, -, 0 or none): the conditions disagree"


def prediction_block(rec: dict) -> list[dict]:
    """The study.yaml `prediction` list from a feasibility record (see the module docstring)."""
    out = []
    for v in rec.get("verdicts") or []:
        conds = v.get("conditions") or []
        c0 = conds[0] if conds else {}
        thr = {"statistic": c0.get("statistic"), "op": c0.get("op")}
        if c0.get("op") == "band":
            thr["band"] = list(c0["band"])
        else:
            thr["value"] = c0.get("threshold")
        out.append({"verdict": v["name"], "pass": v["pass"], "fail": v["fail"], "threshold": thr,
                    "sign": _sign(conds), "when": [condition_text(c) for c in conds]})
    return out


def report(rec: dict) -> list[str]:
    rec = annotate(json.loads(json.dumps(rec)))
    lines = [f"feasibility: {rec.get('script')}"]
    for v in rec.get("verdicts", []):
        lines.append(f"  {v['name']}: {v['status']} ({_fmt_conds(v['conditions'])})")
        for a in v["arms"]:
            b = a["basis"]
            basis = "formula" if b["kind"] == "formula" else f"plant seeds {b['seeds']}"
            lines.append(f"    {a['arm']:<14} {a['reachable']:<8} {_fmt_range(a['range'])}  [{basis}]"
                         + (f"  expects {a['expected']!r}" if a.get("expected") else ""))
        for w in v["floor_worlds"]:
            lines.append(f"    floor {w['kind']:<4} {w['world']}: returns {'PASS' if w['returns'] == v['pass'] else 'FAIL'}"
                         f" ({'ok' if w['ok'] else 'WRONG'})")
    for scr in rec.get("identifiability", []):
        lines.append(f"  identifiability {scr['name']} (verdict {scr['verdict']}, target {scr['target']}; channels "
                     f"{', '.join(scr['channels'])}; n {scr['n']}, margin {scr['margin']:g}): {scr['status']}")
        for p in scr.get("pairs", []):
            r = p["reading"]
            ch = "; ".join(f"{c} {'ties' if x.get('ties') else 'separates'}"
                           + ("" if x.get("missing") else f" (lambda {x['lambda']:.1f} vs {x['lambda_crit']:.1f})")
                           for c, x in r["channels"].items())
            lines.append(f"    pair {p['pair']}: {r['status']}, target gap {r['target_gap']:.3g}; {ch}")
    for c in rec.get("floor_checks", []):
        lines.append(f"  check {c['name']}: {'can fail' if c['can_fail'] else 'CANNOT FAIL'} "
                     f"({sum(m.get('returned') is False for m in c['mutations'])} of {len(c['mutations'])} inputs false)")
    fs = rec.get("formal_screen")
    lines.append("  formal screen: " + (f"{fs['status']} ({fs.get('file') or fs.get('reason')})" if fs else
                                         "NOT RECORDED (required since 7 Dec 2026; docs/specs/FORMAL-SCREEN.md)"))
    bad, warn = judge(rec)
    lines += [f"  REFUSED: {b}" for b in bad] + [f"  warning: {w}" for w in warn]
    lines.append("  feasibility: " + ("FAILS" if bad else "PASSES"))
    return lines


def self_test() -> list[str]:
    """Check 4's checks fail where they should. Analytic Bernoulli worlds, n 400 per world, seeded; returns failures.
    Tie: both worlds answer repeated items at .60 and differ on the target by .20 -> NOT IDENTIFIABLE.
    No tie: the second answers at .75 -> SEPARATED (the law check fails). No gap: targets .50 and .52 against a
    margin of .05 -> NO TARGET GAP (the target check fails). Separating channel: the tie pair plus delayed new items
    at .70 against .50 -> SEPARATED by that channel. And the judge: the tie pair on a verdict with an undeclared arm is
    refused, with the arm declared UNANSWERABLE it passes, and a latent verdict with no screen is refused."""
    import random
    n = 400

    def bern(p, seed):
        r = random.Random(seed)
        return [1.0 if r.random() < p else 0.0 for _ in range(n)]

    def make(pa, pb, ta, tb, new=None):
        oa, ob = {"rep": {"acc": bern(pa, 1)}}, {"rep": {"acc": bern(pb, 2)}}
        if new:
            oa["new"], ob["new"] = {"acc": bern(new[0], 3)}, {"acc": bern(new[1], 4)}
        return lambda: (world("A", ta, oa), world("B", tb, ob))

    basis = formula("Bernoulli worlds, self-test")
    fails = []

    def status(scr, label, mk, version=1):
        s = Screen("S", "V", "t", scr, n, 0.05, version=version)
        s.pair(label, mk, basis)
        return judge_screen(s.d)["pairs"][0]["reading"]

    for version in SCREEN_VERSIONS:
      for label, ch, mk, want in [
            ("tie", ["rep"], make(.60, .60, .70, .50), ID_NOT),
            ("no tie", ["rep"], make(.60, .75, .70, .50), ID_SEP),
            ("no gap", ["rep"], make(.60, .60, .50, .52), ID_NOGAP),
            ("tie on rep, separated by new", ["rep", "new"], make(.60, .60, .70, .50, new=(.70, .50)), ID_SEP)]:
        got = status(ch, label, mk, version)["status"]
        if got != want:
            fails.append(f"version {version}, {label}: {got}, expected {want}")

    def rec(expected, latent=True, screen=True):
        r = Registration(__file__)
        v = r.verdict("V", "V: PASS", "V: FAIL", [ge("acc", .5)], latent="t" if latent else None)
        v.arm("A1", {"acc": (.55, .65)}, formula("self-test"), expected=expected)
        v.floor_world("pass", "P", {"acc": .6}, formula("self-test"))
        v.floor_world("null", "N", {"acc": .4}, formula("self-test"))
        if screen:
            r.identifiability("S", "V", "t", ["rep"], n, .05).pair("tie", make(.60, .60, .70, .50), basis)
        return {"schema": SCHEMA, "verdicts": [x.d for x in r.verdicts], "floor_checks": [],
                **({"identifiability": [x.d for x in r.screens]} if r.screens else {})}

    if not any("NOT IDENTIFIABLE" in b for b in judge(rec(None))[0]):
        fails.append("judge passed a same-law pair with an undeclared arm")
    if judge(rec("UNANSWERABLE UNDER THIS PROTOCOL: durable vs item trace"))[0]:
        fails.append(f"judge refused a declared arm: {judge(rec('UNANSWERABLE x'))[0]}")
    if not any("latent" in b for b in judge(rec(None, screen=False))[0]):
        fails.append("judge passed a latent verdict with no screen")
    for conds, want in [([ge("d", 0)], "+"), ([le("d", 0)], "-"), ([band("d", -.03, .03)], "0"),
                        ([le("hi", -.01)], "-"), ([ge("acc", .5)], "+"),
                        ([ge("lo", -.03)], None), ([ge("d", 0), le("e", 0)], None)]:
        got = prediction_block({"verdicts": [{"name": "V", "pass": "P", "fail": "F", "conditions": conds}]})[0]["sign"]
        if (want is None and not got.startswith("TODO")) or (want is not None and got != want):
            fails.append(f"prediction sign for {[condition_text(c) for c in conds]}: {got!r}, expected {want or 'TODO'}")
    return fails


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        f = self_test()
        print("\n".join(f) if f else "identifiability self-test: every check fails where it should (4 pairs x 2 versions, 3 judge cases)")
        sys.exit(1 if f else 0)
    if len(sys.argv) == 3 and sys.argv[1] == "--prediction":
        import yaml
        blk = prediction_block(json.loads(Path(sys.argv[2]).read_text()))
        print(yaml.safe_dump({"prediction": blk}, sort_keys=False, allow_unicode=True, width=120), end="")
        sys.exit(0)
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    r = json.loads(Path(sys.argv[1]).read_text())
    print("\n".join(report(r)))
    sys.exit(1 if judge(r)[0] else 0)
