"""
The target registry (PLAYBOOK §4.1; David's decisions, 4 Nov 2026, effective from the next
registration): targets.yaml, one record per banded statistic, checked against the code.

every target carries a mapping record (source; estimand: population and age, unit, instrument and reliability,
timing, contrast, controls, estimator, observed or latent; the simulator statistic; every mismatch stated with a
conversion or a declared mismatch). A band without a complete mapping is PROVISIONAL, not a full test.
every target has a role set before any fit: tuned (a fit uses it), held-out (a test, never used to choose
anything) or diagnostic (reported, never decides); the scorer refuses to count a tuned row as evidence for the change
it was fitted to (score.apply_target_registry, on when a registration's Spec sets target_registry=True).

    python3 target_registry.py --check         exit 1 on a problem: a banded key with no entry (or an entry for no
                                               banded key), a band that differs from the code, a mapping marked
                                               complete that is not (or a complete one still marked provisional), a
                                               mismatch without its handling, a role that contradicts the code's
                                               in-doubt / not-credited / calibration sets, a fit record (constants.yaml
                                               fit.target_rows, the fit rules in traces/, FIT_RECORDS below) whose row
                                               is not tuned or does not name the constant, and a registered scorer
                                               (Spec.target_registry) that counts a row tuned by a constant it fitted
    python3 target_registry.py --provisional   provisional rows by pattern, with the fields still unspecified
    python3 target_registry.py --assumptions   each PROCESS 24 assumption and whether lets it carry its field
    python3 target_registry.py --grade-worklist [--blind]  ungraded targets (held-out first), clauses awaiting a second
                                               blind grade and open band re-derivations; --blind prints ids and clause
                                               text only (no grade, role or basis); without it, a warning that grades show.
                                               --check enforces the clause rules (PLAYBOOK §4.4, target_grades.py):
                                               role follows evidence grade and band adequacy; two blind grades reconciled;
                                               hazy and contested print their counterfactual; a band admitting the null
                                               under firm or soft evidence carries a re-derivation task
                                               New targets staged for the next registration (targets.STAGED_HELDOUT_1,
) are banded keys with `effective: next-registration`; their pattern
                                               is not yet live in the scorer, which is checked when the registration
                                               moves them into targets.current()
                                               Draft rows (targets.STAGED_DRAFT_1) carry `effective: draft`:
                                               checked like any row, never held-out, read by no scorer
    python3 target_registry.py --ladder        each target's rung on the target ladder (T0 sourced .. T4
                                               discriminating, OVERVIEW.md §5.9) and the count reaching each rung
    python3 target_registry.py --ladder --record   also append it to out/ledger/target-ladder.ndjson if it changed
                                               (a working note not in this repository records it on every rebuild and shows the change)
    python3 target_registry.py --uncertainty   declared-uncertainty records (unreported fields), levels, widened bands
    python3 target_registry.py --summary       counts by type, role and age; the PLAYBOOK §4.3 headline: held-out
                                               targets that are counted, credited, age-matched and discriminating
    python3 target_registry.py --add-missing   append a skeleton entry for every banded key with none (filled from
                                               the code, target-ages.json and out/discrimination.json; everything
                                               else `unspecified`); never rewrites an existing entry

"unspecified" means nobody has established the field; it is never a guess and never the same as "none". It is written
`unspecified` or `unspecified: <reason>` and nothing else; any value starting with the word reads as unspecified, and
--check fails on any other spelling (6 Nov). A mapping is
complete when every field is established (MAPPING_FIELDS) and `harness.mismatches` is a list (empty only when
the fields were compared and none differs). An estimand field the source does not establish may stay
`unspecified: <reason>` and still count when an `assumptions:` entry carries it with its sensitivity (PROCESS 24), and only
under two conditions: the assumption was recorded before the target's first outcome was read
(`first_outcome_read`), and the full source text was checked and does not state the field (`full_text_checked`;
`assumption_status`); such a row is a full test conditional on its assumptions, listed by --summary. Uncertainty and licence are recorded but are not part of 
completeness test.

Uncertainty mapping (David, 9 Nov 2026: "instead of having clear binaries we start doing more uncertainty mapping ...
we use this but we have this level of uncertainty because it's not reported in the published research"). An estimand
field the FULL source text was checked for and does not report may also be carried by an `unreported:` record:
`{field: estimand.<f>, checked_in, consequence, uncertainty: low | medium | high, written_by, recorded, blind: true,
widening (reliability only): {kind: reliability, range: [lo, hi], range_source} | {owed: <what is needed>}}`. It states a fact about the
document, not an assumption about the world, so timing rule does not apply; it must be written by someone who
read no model value for the target (`blind: true`), and only when source.read_level is FULL. The row is then
"mapped with declared uncertainty" (uncertain_keys(), listed by --summary and --uncertainty), never silently complete.
For reliability, `widening.range` gives the plausible reliability range of the source's instrument (from a cited
`range_source`); widened_band() turns it into the band the harness's value is read against, the hull of the band and
the band scaled by 1/sqrt(r) over the range. It is reported now and applies to scoring only from a registration that
adopts it. A record with `widening: {owed: ...}` carries its field as a label only, and --summary counts it as owed.

Proxy targets (David, 1 Dec 2026: "a way of saying 'we theorize this is important and this is the closest target we
can find' and have a clear way of producing to that target"). An optional `proxy:` block beside `estimand` and
`harness` keeps a target whose source measured something nearby:
    proxy:
      construct:      what we theorize matters, in the simulator's terms
      stands_in_for:  what the source actually measured (contrast, instrument, population, timing)
      why_closest:    {searched: where and how, with the terms; date: YYYY-MM-DD; by: the reader, with its role}
      production:     how the simulator produces the closest analogue, field by field, as a T3 mapping
      transport:      why the measured contrast should move with the construct, and when it would not
      wanted:         the study that would measure the construct directly
The block is allowed only when every field is filled; --check refuses `unspecified` and placeholders (proxy_problems).
At T3 `production` counts as the harness mapping (it carries harness.statistic; the mismatches are still compared).
--ladder labels proxies; a block on a retired key covers the key it was restated as (proxy_keys). A proxy is read
with a transport variance and is never the sole basis of a reported finding: both are the reading's rules, set in its
band review, not here.
Modelled on constants_registry.py. Standard library, PyYAML, and the repo's own modules.
"""
from __future__ import annotations

import argparse
import ast
import collections
import functools
import json
import re
import sys
from pathlib import Path

import yaml

import sealed_bands as SB  # noqa: E402  (held-out records read back from the private file, D0068)
import targets_files  # noqa: E402  (the registry's parts read as one)

HERE = Path(__file__).resolve().parent
REGISTRY = HERE / "targets.yaml"
AGES = HERE / "target-ages.json"
DISCRIM = HERE / "out" / "discrimination.json"
CONSTANTS = HERE / "constants.yaml"
STAGED_NEW = "targets.STAGED_HELDOUT_1"  # band_from of a new target staged for the next registration
STAGED_DRAFT = "targets.STAGED_DRAFT_1"  # band_from of a DRAFT row: checked, adopted by no registration
SCORED_ON = "targets.SCORED_ON"  # band_from of a row scored on a restated band and readout

U = "unspecified"
TYPES = {"constant", "sign", "ordering", "distribution", "function"}
ROLES = {"tuned", "held-out", "diagnostic"}
# Rows the maintainer moved from held out to calibration by decision, before any constant is fitted to them: tuned with
# no fitted_by. A fit record that later uses one names its constant as for any tuned row.
CALIBRATION_BY_DECISION = {
    "IL1_d1": "the maintainer's decision of 4 Dec 2026: no longer held out (its band was seen during the programme's "
              "fitting work, and a review could not establish that a battery reading from the same source is a "
              "different statistic, so the two are compared openly); a calibration target (D0069)",
    **{k: "the maintainer's decision of 7 Dec 2026: a development target from one learner half of KDD Cup 2010 "
          "Bridge to Algebra 2008-09 that another analysis had already read, so a fitting row, never held out or "
          "confirmatory (D0072)" for k in ("MF_longgap_drop", "MF_longgap_vs_short", "ES_day_carry_r")},
}
AGE = {"ON", "PART", "OFF", U}
HANDLING = {"conversion", "declared"}
READ_LEVELS = {"FULL", "ABSTRACT", "SECONDARY", "NONE", U}
ESTIMAND = ("population_age", "unit", "instrument", "reliability", "timing_lag", "contrast", "controls", "estimator",
            "observed_or_latent")
MAPPING_FIELDS = (("source", "citation"), ("source", "locator"), ("source", "read_level"),
                  *(("estimand", f) for f in ESTIMAND), ("harness", "statistic"), ("harness", "function"))
# The optional `proxy:` block (a target kept as the closest measure of a construct theory says matters, when no source
# measures the construct itself). Allowed only with every field filled: `unspecified` and TODO are refused.
PROXY_FIELDS = ("construct", "stands_in_for", "why_closest", "production", "transport", "wanted")
PROXY_WHY_FIELDS = ("searched", "date", "by")

# Short labels the fit records use for banded keys (constants.yaml fit.target_rows, trace prose).
ALIASES = {"TE1": "V8F_TE1_r_effort_score", "TE3": "V8F_TE3_effort_given_sc", "PF2": "V8E4_PF2_value_direct",
           "VS9": "V8E_stab_value", "VS6": "V8E6_VS6_within_ar", "EY1": "V8E_r_value_beta", "EY4": "V8F_EY4_within_r",
           "r(SC readout, pre)": "V8E2_r_sc_pre"}

# Fit rules whose named rows are in prose or a script rather than constants.yaml's fit block (decisions -and
# traces/). (constant, [rows], record). The checker requires each row to be tuned and to name the constant.
# RE2 joins the sigma/tau re-fit's rows (2 Dec 2026): traces/sigtau_refit.py accepts a (sigma, tau) point only if every
# self-concept calibration row of score_v8g_c2 is in band, RE2 among them, so RE2 constrains both live constants.
FIT_RECORDS = [
    ("V8F_CA", ["V8E_ach_to_value", "V8E_r_value_pre"], "; traces/ca_refit.py; out/audit/ca-refit.txt"),
    ("V8F_BI", ["V8F_TE1_r_effort_score", "V8F_TE3_effort_given_sc"], "; traces/bi_refit.py; out/audit/bi-refit.txt"),
    ("GAME_BASE", ["G2_share"], "; out/audit/gbase-refit.txt (G2_share nearest .035)"),
    ("V8F_CA", ["V8E_ach_to_value", "V8E_r_value_pre"], "; traces/value_pre_trace.md (c_A .27 not adopted)"),
    ("V8F_H", ["V8E_stab_value"], "; traces/v8fh_refit.md (choice: nearest .559; none qualified)"),
    ("V8F_CA95", ["V8E_r_value_pre"], "; traces/v8faf_fit.md step 1 (nearest .21)"),
    ("V8F_CA", ["V8E_r_value_pre"], "; traces/v8faf_fit.md step 1 (R1, R3 level)"),
    ("V8F_CS", ["V8E_r_value_beta", "V8F_EY4_within_r"], "; traces/v8faf_fit.md step 2 (nearest .72, EY4 in band)"),
    ("GOAL_SCALE", ["G1R_map", "G1R_pap", "G1R_pav", "G2_share", "H1_bottom", "H1_top", "S1_harvesters"],
     "traces/goal_refit.py; out/audit/goal-refit.txt (distance to band centres; choice .30, unchanged)"),
    ("V8E2_SIGMA", ["RE1", "RE4_coef", "RE4_r", "RE2"], "traces/sigtau_refit.py; out/audit/sigtau-refit.txt"),
    ("V8E2_TAU", ["RE1", "RE4_coef", "RE4_r", "RE2"], "traces/sigtau_refit.py; out/audit/sigtau-refit.txt"),
]


# --- the code's view --------------------------------------------------------------------------------------------

def _T():
    import targets as T
    return T


def banded_keys() -> dict:
    """Every banded statistic the code holds: key -> (band, where). Restated old names are included (retired)."""
    T = _T()
    out = {k: (tuple(v), "targets.current") for k, v in T.current().items()}
    for src, d in (("targets.BANDS_1101B", T.BANDS_1101B), ("targets.V8F_CALIB", T.V8F_CALIB),
                   ("targets.V8F_SC_ROWS", T.V8F_SC_ROWS), ("targets.V8F_RE_ROWS", T.V8F_RE_ROWS)):
        out.update({k: (tuple(v), src) for k, v in d.items()})
    out["RE2"] = (tuple(T.V8F_RE2), "targets.V8F_RE2")
    out["P2-SC"] = (tuple(T.V8F_P2_SC), "targets.V8F_P2_SC")
    # the band these rows are scored on (with its readout) supersedes their V8F_SC_ROWS / V8F_CALIB entry
    out.update({k: (tuple(v), SCORED_ON) for k, v in T.SCORED_FROM.items()})
    # new targets staged for the next registration: registered and graded before any model value is read; no
    # scorer reads them until the registration moves them into targets.current()
    out.update({k: (tuple(v), STAGED_NEW) for k, v in T.STAGED_HELDOUT_1.items()})
    # draft rows: registered so --check holds them to the schema; no scorer reads them, and a decision moves
    # one into STAGED_HELDOUT_1 or a registration
    out.update({k: (tuple(v), STAGED_DRAFT) for k, v in getattr(T, "STAGED_DRAFT_1", {}).items()})
    return out


def home(key: str, where: str) -> str:
    """The calibration set a row belongs to: for a SCORED_ON row, the dict it was registered in."""
    if where != SCORED_ON:
        return where
    T = _T()
    return "targets.V8F_CALIB" if key in T.V8F_CALIB else "targets.V8F_SC_ROWS"


def pattern_of(key: str, where: str = "") -> str:
    T = _T()
    where = home(key, where)
    if where in ("targets.V8F_CALIB",):
        return "V8F calibration"
    if where in ("targets.V8F_SC_ROWS", "targets.V8F_RE_ROWS", "targets.V8F_RE2", "targets.V8F_P2_SC"):
        return "self-concept calibration"
    old = {new: o for o, new in T.RESTATED.items()}.get(key, key)
    p = T.pattern_id(old)
    return {"KPa": "KP-a", "KPb": "KP-b", "KPbT": "KP-b", "KPc": "KP-c", "KPg": "KP-g", "NWa": "NW-a", "NWc": "NW-c",
            "NWi": "NW-i", "G1R": "G1", "C4S": "C4"}.get(p, p)


def _staged():
    """key -> (kind, note, registration decision) from targets.STAGED_* (applied at the next registration)."""
    T = _T()
    out = {}
    for name, dec in (("STAGED_OFF_AGE_1", "off-age bands batch 1 (4 Nov 2026)"), ("STAGED_OFF_AGE_2", "off-age bands batch 2 (4 Nov 2026)")):
        for kind, d in getattr(T, name).items():
            for spec, note in d.items():
                note = note if isinstance(note, str) else f"band {note}"
                for k in _expand(spec):
                    out[k] = (kind, note, f"{name} {kind} ({dec})")
    return out


def _expand(spec: str) -> list:
    keys = banded_keys()
    out = []
    for part in re.split(r",\s*", spec):
        part = part.strip()
        if part.endswith("*"):
            out += [k for k in keys if k.startswith(part[:-1])]
        elif part == "H1":
            out += ["H1_bottom", "H1_top", "H1_bottom_1101b", "H1_top_1101b"]
        elif part in keys:
            out.append(part)
    return out


NOT_ON_STACK = {"off-stack", "inert-on-stack"}  # constants.yaml flags: a fitted constant the release stack does not read


def fit_records() -> dict:
    """Banded key -> {constant: record} from constants.yaml's fitted entries and FIT_RECORDS."""
    keys = banded_keys()
    out = collections.defaultdict(dict)
    reg = yaml.safe_load(CONSTANTS.read_text())
    for e in reg["entries"]:
        if e.get("role") != "fitted":
            continue
        if NOT_ON_STACK & set(e.get("flags") or []):  # not read on the release stack: its fit is history, not a current fit
            continue
        f = e.get("fit") or {}
        for row in f.get("target_rows") or []:
            k = resolve_row(str(row), keys)
            if k:
                out[k].setdefault(e["name"], f"constants.yaml {e['name']} fit ({f.get('record', '')})".strip())
    off = {e["name"] for e in reg["entries"] if NOT_ON_STACK & set(e.get("flags") or [])}
    for const, rows, rec in FIT_RECORDS:
        if const in off:
            continue
        for r in rows:
            prev = out[r].get(const)
            out[r][const] = rec if not prev else (prev if rec in prev else f"{prev}; {rec}")
    return dict(out)


def resolve_row(row: str, keys) -> str | None:
    if row in ALIASES:
        return ALIASES[row]
    if row in keys:
        return row
    head = re.split(r"[\s(<]", row.strip(), maxsplit=1)[0]
    head = ALIASES.get(head, head)
    return head if head in keys else None


def age_entry(key: str, ages: dict):
    if key in ages:
        return ages[key]
    for r, v in ages.items():  # the catalogue keys a few rows with a label, e.g. "V8E_stab_value (VS9)"
        if r.split(" (")[0] == key:
            return v
    return None


def age_status(key: str, ages: dict) -> str:
    a = age_entry(key, ages)
    return a["match"] if a and a.get("match") in AGE else U


def harness_functions() -> dict:
    """Stat key -> 'module.function' for every string literal used as a dict key or subscript in a harness module."""
    out = {}
    for mod in ("patterns", "explore_selfconcept", "open_tasks", "facts", "srl", "choice"):
        p = HERE / f"{mod}.py"
        if not p.exists():
            continue
        tree = ast.parse(p.read_text())
        for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
            for n in ast.walk(fn):
                ks = []
                if isinstance(n, ast.Dict):
                    ks = [k.value for k in n.keys if isinstance(k, ast.Constant) and isinstance(k.value, str)]
                elif isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Store) and isinstance(n.slice, ast.Constant):
                    ks = [n.slice.value] if isinstance(n.slice.value, str) else []
                for k in ks:
                    out.setdefault(k, f"{mod}.{fn.name}")
    return out


def discriminating(key: str, d: dict | None):
    if not d:
        return {"value": U, "basis": "out/discrimination.json not found"}
    abl = list(d["moved"])
    if not any(f"{a}|{key}" in d["z"] for a in abl):
        return {"value": U, "basis": "statistic not in out/discrimination.json (2 Nov base)"}
    n = sum(key in d["moved"][a] for a in abl)
    return {"value": "yes" if 0 < n < len(abl) else "no",
            "basis": f"moved (|z| >= 3) by {n} of {len(abl)} ablations, out/discrimination.json (2 Nov base, seeds 0-1)"}


def band_type(band) -> tuple:
    lo, hi = band
    zero = lambda x: abs(x) <= 1e-9
    if (zero(lo) and hi == float("inf")) or (lo == float("-inf") and zero(hi)):
        return "sign", "band shape: one-sided at zero"
    return "constant", "band shape: a scalar band"


def propose_role(key: str, where: str, fits: dict, staged: dict) -> tuple:
    """(role, basis) from the code's sets, in order: tuned (a fit uses it), then diagnostic, else held-out."""
    import score as S
    T = _T()
    pid = pattern_of(key, where)
    where = home(key, where)
    if key in fits:
        return "tuned", "fitted: " + "; ".join(f"{c} ({r})" for c, r in fits[key].items())
    if key in CALIBRATION_BY_DECISION:
        return "tuned", "a calibration target by " + CALIBRATION_BY_DECISION[key]
    if where == "targets.V8F_CALIB":
        return "tuned", "targets.V8F_CALIB calibration row (registration r3)"
    if where.startswith("targets.V8F_") or where == "targets.V8F_RE2":
        return "tuned", f"{where} calibration row"
    if pid in T.SETTLED_AS_CALIBRATION and key == "P2_self_concept":
        return "tuned", "targets.SETTLED_AS_CALIBRATION (v7t2 review)"
    if pid in T.SETTLED_AS_CALIBRATION:
        return "diagnostic", f"pattern settled as calibration (targets.SETTLED_AS_CALIBRATION: {T.SETTLED_AS_CALIBRATION[pid]})"
    if key in T.RESTATED:
        return "diagnostic", f"retired: restated as {T.RESTATED[key]} (targets.RESTATED)"
    if key in T.STAT_IN_DOUBT:
        return "diagnostic", f"targets.STAT_IN_DOUBT: {T.STAT_IN_DOUBT[key]}"
    if pid.replace("-", "") in T.TARGET_IN_DOUBT or pid in T.TARGET_IN_DOUBT:
        return "diagnostic", f"targets.TARGET_IN_DOUBT: {T.TARGET_IN_DOUBT.get(pid, T.TARGET_IN_DOUBT.get(pid.replace('-', '')))}"
    if pid in S.SCORE_EXCLUDED:
        return "diagnostic", "score.SCORE_EXCLUDED (consolidate.EXCLUDED; built-in or plumbing)"
    if pid in S.NOT_CREDITED:
        return "diagnostic", f"score.NOT_CREDITED: {S.NOT_CREDITED[pid][:160]}"
    if key in ("P1_share", "P1_gain", "H1_bottom", "H1_top"):
        return "diagnostic", "pre-review harness; HARNESS_1101B's *_1101b keys decide (targets.BANDS_1101B)"
    if key in staged and staged[key][0] == "report_only":
        return "diagnostic", f"{staged[key][2]}: {staged[key][1]}"
    return "held-out", f"banded statistic of live pattern {pid}, used in no fit record"


def skeleton(key: str, band, where: str, ctx: dict) -> dict:
    ages, fns, disc, fits, staged = ctx["ages"], ctx["fns"], ctx["disc"], ctx["fits"], ctx["staged"]
    a = age_entry(key, ages) or {}
    typ, tb = band_type(band)
    if key in staged and staged[key][0] in ("sign_only", "corrected") and band_type(band)[0] != "sign":
        typ, tb = "sign", f"{staged[key][2]}: {staged[key][1]}"
    role, basis = propose_role(key, where, fits, staged)
    instr = {"T": "test", "G": "grades", "SR": "self-report", "Obs": "observation or log", "Lab": "lab or online task"}
    e = {
        "key": key, "pattern": pattern_of(key, where), "band": list(band), "band_from": where, "type": typ,
        "type_basis": tb,
        "source": {"citation": a.get("source", U), "locator": U, "read_level": U, "licence": U,
                   "catalogue": "out/audit/target-ages.md (repo-memory agent, 3 Nov)" if a else U},
        "estimand": {f: U for f in ESTIMAND},
        "harness": {"statistic": U, "function": fns.get(key, U), "mismatches": U},
        "uncertainty": {"source_se": U, "mc_se": ctx["mc"].get(key, U), "reference_reliability": U, "declared_mismatch": U},
        "age_status": age_status(key, ages),
        "age_note": a.get("source_age", U),
        "discriminating": discriminating(key, disc),
        "role": role, "role_basis": basis,
    }
    if a.get("source_age"):
        e["estimand"]["population_age"] = a["source_age"]
    if a.get("instrument"):
        codes = [instr.get(c.strip().split(" ")[0], None) for c in re.split(r"[/,]", a["instrument"])]
        if all(codes):
            e["estimand"]["instrument"] = f"{' / '.join(codes)} (catalogue code {a['instrument']})"
    if role == "tuned":
        e["fitted_by"] = [{"constant": c, "record": r} for c, r in fits.get(key, {}).items()]
    if key in staged:
        e["staged"] = f"{staged[key][2]}: {staged[key][1]}"
    e["provisional"] = bool(missing(e))
    return e


def mc_table() -> dict:
    """Stat -> between-seed SD of the pooled base (out/harm-reference.json, 25 seeds): Monte Carlo error per seed."""
    p = HERE / "out" / "harm-reference.json"
    if not p.exists():
        return {}
    ref = json.loads(p.read_text())
    out = {}
    for pid, r in ref["patterns"].items():
        for k, s in (r.get("stats") or {}).items():
            if s.get("sd") is not None:
                out[k] = {"per_seed_sd": round(float(s["sd"]), 4), "seeds": len(ref["seeds"]),
                          "basis": "out/harm-reference.json, pooled base re-runs"}
    return out


def context() -> dict:
    ages = SB.restore_record_map("model/target-ages.json", json.loads(AGES.read_text()))
    disc = json.loads(DISCRIM.read_text()) if DISCRIM.exists() else None
    return {"ages": ages, "fns": harness_functions(), "disc": disc, "fits": fit_records(), "staged": _staged(),
            "mc": mc_table()}


# --- the registry -----------------------------------------------------------------------------------------------

def load(path=REGISTRY) -> dict:
    # targets.yaml is the first of several parts (targets_files.py): read them all, never the first alone
    reg = targets_files.load_path(path) if Path(path).exists() else None
    return reg or {"version": 1, "entries": []}


def _unset(v) -> bool:
    # "unspecified: <reason>" is still unspecified (a sentinel with a reason is not a value; caught 4 Nov when the
    # mapping-fill fragments wrote reasons after the word). Any value that STARTS with the word, in any case and with any
    # punctuation after it ("unspecified (reason)", "unspecified in what was read", "Unspecified; ..."), is unspecified
    # too: until 6 Nov only the bare word and the colon form were, so nine such values counted as established and
    # incomplete targets read as complete (out/audit/fulltext-2026-11-06/APPLIED.md). check() refuses every spelling
    # but the two canonical ones (_bad_unspecified), so the wording cannot drift back.
    return v is None or (isinstance(v, str) and (not v.strip() or v.strip().lower().startswith(U)))


# subtrees that are history (a replaced value, a superseded grade): recorded as written, never rewritten, so not checked
_HISTORY_KEYS = ("superseded", "replaced")


def _bad_unspecified(x, path="") -> list:
    """Paths of string values that start with "unspecified" but are neither the bare word nor `unspecified: <reason>`."""
    out = []
    if isinstance(x, dict):
        for k, v in x.items():
            if k not in _HISTORY_KEYS:
                out += _bad_unspecified(v, f"{path}.{k}" if path else str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            out += _bad_unspecified(v, f"{path}[{i}]")
    elif isinstance(x, str):
        t = x.strip()
        if t.lower().startswith(U) and not (t == U or (t.startswith(U + ":") and t[len(U) + 1:].strip())):
            out.append(path)
    return out


def _when(v):
    """An ISO date or datetime (str or a YAML date/datetime) as an aware UTC datetime; None when absent or unreadable."""
    import datetime as dt
    if v is None:
        return None
    if isinstance(v, dt.datetime):
        return v if v.tzinfo else v.replace(tzinfo=dt.timezone.utc)
    if isinstance(v, dt.date):
        return dt.datetime(v.year, v.month, v.day, tzinfo=dt.timezone.utc)
    try:
        x = dt.datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except ValueError:
        return None
    return x if x.tzinfo else x.replace(tzinfo=dt.timezone.utc)


def assumption_status(e: dict, a: dict) -> str:
    """'conditional' when a PROCESS 24 assumption may carry its field under (David, 4 Nov 2026, strict form of
), else the reason it may not. Both conditions must hold:
      (1) `recorded` (when the assumption was written) is earlier than the entry's `first_outcome_read.at` (when the
          first model or corpus outcome for this target was read; first_outcome() gives git's earliest record of one,
          an upper bound, so the recorded value may be earlier but never later);
      (2) `full_text_checked` names where the FULL source text was checked and found not to state the field (an
          abstract or a secondary account does not qualify)."""
    if _unset(a.get("assumption")) or _unset(a.get("sensitivity")):
        return "assumption or sensitivity missing"
    rec, first = _when(a.get("recorded")), _when((e.get("first_outcome_read") or {}).get("at"))
    if rec is None:
        return "no `recorded` time (condition 1)"
    if first is None and not_yet_read(e):
        pass  # no outcome exists yet (staged, git holds none): a recorded assumption precedes every outcome
    elif first is None:
        return "entry has no first_outcome_read.at (condition 1)"
    elif not rec < first:
        return f"recorded {rec:%Y-%m-%d %H:%M} after the first outcome was read ({first:%Y-%m-%d %H:%M}) (condition 1)"
    if _unset(a.get("full_text_checked")):
        return "full text not checked (condition 2)"
    return "conditional"


NOT_YET = "none-yet"


def not_yet_read(e: dict) -> bool:
    """condition 1 for a target no outcome exists for yet (staged held-out targets): first_outcome_read.at
    is `none-yet`, the entry is staged for the next registration (`effective: next-registration`, so no scorer or run
    computes it), and git holds no outcome record for its key. The moment git holds one, this is False and the entry
    must record when its first outcome was read; an assumption recorded before then keeps condition 1."""
    fo = e.get("first_outcome_read") or {}
    return (str(fo.get("at")) == NOT_YET and not _unset(fo.get("basis")) and e.get("effective") == "next-registration"
            and first_outcome(e.get("key", ""), True) is None)


def _grade_records(x):
    """Every grade record in a clauses block (a dict naming its grader or time: `grader`, `graded_by` or `graded_at`;
    a clause, which carries `grades`, is not one), superseded ones included."""
    if isinstance(x, dict):
        if "grades" not in x and any(f in x for f in ("grader", "graded_by", "graded_at")):
            yield x
        for v in x.values():
            yield from _grade_records(v)
    elif isinstance(x, list):
        for v in x:
            yield from _grade_records(v)


def first_read_of(e: dict):
    """The earliest recorded model read of an entry: first_outcome_read.at, or first_model_read (a time or {at}) when
    earlier. None when neither is a readable time."""
    fm = e.get("first_model_read")
    ts = [_when((e.get("first_outcome_read") or {}).get("at")), _when(fm.get("at") if isinstance(fm, dict) else fm)]
    ts = [t for t in ts if t is not None]
    return min(ts) if ts else None


def adoption_problems(e: dict) -> list:
    """: why the 'first read made by the adopting registration' exception may NOT apply, empty when it may.
    (1) the registration's rule file (`active_in`, reviews/...md) names the key; (2) every grade (`graded_at`, in
    clauses, superseded grades included) and every assumption (`recorded`) has a readable time strictly earlier than
    the first read. A grade or assumption with no time cannot be shown to predate the read, so it fails."""
    import re
    why = []
    key = str(e.get("key", ""))
    m = re.search(r"reviews/[\w.-]+\.md", str(e.get("active_in") or ""))
    first = first_read_of(e)
    if not m or not (HERE / m.group(0)).exists():
        return ["active_in names no existing reviews/...md registration file"]
    if first is None:
        return ["no readable first read time"]
    text = (HERE / m.group(0)).read_text(errors="replace")
    if not key or not re.search(rf"(?<![\w]){re.escape(key)}(?![\w])", text):
        why.append(f"{m.group(0)} does not name the key")
    grades = [g.get("graded_at") for g in _grade_records(e.get("clauses") or [])]
    if not grades:
        why.append("no recorded grade")
    for g in grades:
        if _when(g) is None or not _when(g) < first:
            why.append(f"grade graded_at {g!r} does not predate the first read {first:%Y-%m-%d %H:%M}")
    for a in e.get("assumptions") or []:
        r = a.get("recorded") if isinstance(a, dict) else None
        if _when(r) is None or not _when(r) < first:
            why.append(f"assumption recorded {r!r} does not predate the first read {first:%Y-%m-%d %H:%M}")
    return why


def regrade_problems(e: dict) -> list:
    """The other route for a staged held-out target read before it was graded (PLAYBOOK 4.4: "re-grade blind before it
    counts"): why it is NOT met, empty when it is. Every clause needs a blind re-grade made after the first read
    (`blind: true`, `regrade: true`, a readable `graded_at` strictly later than the first read, a named `graded_by`)
    that agrees with the clause's in-force grade; a clause whose post-read blind grades disagree with it, or that
    changes grade after the read, needs two post-read blind grades by different graders. This route never relaxes the
    adopting-registration exception (adoption_problems), which is checked on its own."""
    first = first_read_of(e)
    if first is None:
        return ["no readable first read time for a blind re-grade to follow"]
    why = []
    for c in e.get("clauses") or []:
        cid = c.get("id", "?") if isinstance(c, dict) else "?"
        post = [g for g in (c.get("grades") or []) if isinstance(g, dict) and g.get("regrade") is True
                and g.get("blind") is True and not _unset(g.get("graded_by"))
                and _when(g.get("graded_at")) is not None and _when(g.get("graded_at")) > first]
        if not post:
            why.append(f"clause {cid}: no blind re-grade after the first read")
        elif any(g.get("grade") != c.get("grade") for g in post) and len({g.get("grader") for g in post}) < 2:
            why.append(f"clause {cid}: a post-read grade differs from the in-force grade; two blind re-grades by "
                       f"different graders are needed")
    if not e.get("clauses"):
        why.append("no graded clauses")
    return why


def active_in_registration(e: dict) -> bool:
    """A staged new held-out target read for the first time by the runs of the registration that adopts it ("the
    registration that adopts them ... turns HARNESS_IAFM on") is not a read outside the procedure: `active_in` names that
    registration's file (reviews/...md), the file exists, and git committed it no later than the first outcome. A read
    before the registration was committed still needs a blind re-grade. the exception holds only when the
    registration's rule file names the key and every grade and assumption predates the first read (adoption_problems)."""
    import re
    import subprocess
    m = re.search(r"reviews/[\w.-]+\.md", str(e.get("active_in") or ""))
    first = _when((e.get("first_outcome_read") or {}).get("at"))
    if not m or first is None or not (HERE / m.group(0)).exists() or adoption_problems(e):
        return False
    try:
        r = subprocess.run(["git", "log", "--reverse", "--format=%aI", "--", m.group(0)], cwd=HERE, capture_output=True,
                           text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return False
    line = next((l for l in r.stdout.splitlines() if l.strip()), None)
    return bool(line) and _when(line) is not None and _when(line) <= first


def assumed(e: dict) -> dict:
    """PROCESS 24 assumptions that carry their estimand field (as made strict by): `assumptions: [{field:
    estimand.<f>, assumption, sensitivity, recorded, full_text_checked}]`. A field the source does not establish stays
    `unspecified: <reason>` in place and counts toward a complete mapping only through an assumption that passes
    assumption_status(); the row is then complete but CONDITIONAL (conditional_keys), never unconditional. Only
    estimand fields qualify: source and harness fields are facts about a document or the code."""
    out = {}
    for a in e.get("assumptions") or []:
        if isinstance(a, dict) and str(a.get("field", "")).startswith("estimand.") and assumption_status(e, a) == "conditional":
            out[a["field"]] = a
    return out


# generated maps that list target KEYS (names, never values): excluded only when asking whether any outcome exists yet
NAME_MAPS = (":(exclude)out/ledger/model-map.json", ":(exclude)out/ledger/subsystems.json",
             ":(exclude)out/ledger/subsystems-phase.json", ":(exclude)out/ledger/graph-analysis.json",
             ":(exclude)out/flight1-gated-rows.json")  # score_flight1 --gated: keys and their owner mechanisms, no value


GATED_ROWS = ("out/flight1-gated-rows.json",)  # names-only gated-row files: keys and owners, never a number
_NUMERIC = re.compile(r"^\s*[-+]?(\d+(\.\d*)?|\.\d+)([eE][-+]?\d+)?\s*%?\s*$|^\s*[-+]?(inf|infinity|nan)\s*$", re.I)


def _numbers_in(x) -> int:
    """How many numbers a parsed JSON value holds: numeric values (not booleans), and keys or strings that are a number
    on their own ('0.041', '4%', 'inf'). A key name with digits in it (C2, V8E2_r_sc_pre) is a name, not a number."""
    if isinstance(x, bool) or x is None:
        return 0
    if isinstance(x, (int, float)):
        return 1
    if isinstance(x, str):
        return 1 if _NUMERIC.match(x) else 0
    if isinstance(x, dict):
        return sum(_numbers_in(k) + _numbers_in(v) for k, v in x.items())
    if isinstance(x, list):
        return sum(_numbers_in(v) for v in x)
    return 0


def _numbers_in_text(text: str):
    """Numbers in a names-only file's text, or None when it is not JSON (then it is not names-only either)."""
    try:
        return _numbers_in(json.loads(text))
    except ValueError:
        return None


@functools.lru_cache(maxsize=None)
def gated_rows_problems() -> tuple:
    """: a names-only gated-row file is excluded from first_outcome only because it lists keys and never a
    value. It is refused (and NOT excluded) if the working copy or any committed version holds a number or is not JSON.
    Messages give counts and commits, never the numbers themselves, so a blind agent can run the check."""
    import subprocess
    out = []
    for f in GATED_ROWS:
        p = HERE / f
        if p.exists():
            n = _numbers_in_text(p.read_text(errors="replace"))
            if n != 0:
                out.append((f, "working copy", "not JSON" if n is None else f"{n} number(s)"))
        try:
            r = subprocess.run(["git", "log", "--format=%h", "--", f], cwd=HERE, capture_output=True, text=True, timeout=60)
            for h in r.stdout.split():
                s = subprocess.run(["git", "show", f"{h}:./{f}"], cwd=HERE, capture_output=True, text=True, timeout=60)
                if s.returncode:
                    continue  # deleted in that commit
                n = _numbers_in_text(s.stdout)
                if n != 0:
                    out.append((f, h, "not JSON" if n is None else f"{n} number(s)"))
        except (OSError, subprocess.SubprocessError):
            out.append((f, "git", "history unreadable"))
    return tuple(out)


def name_maps() -> tuple:
    """NAME_MAPS without any gated-row file refuses: a file holding a number may record an outcome."""
    bad = {f for f, _, _ in gated_rows_problems()}
    return tuple(x for x in NAME_MAPS if x.split(":(exclude)", 1)[-1] not in bad)


UNCERTAINTY_LEVELS = ("low", "medium", "high")


def unreported_status(e: dict, u: dict) -> str:
    """'declared' when an `unreported:` record may carry its field (uncertainty mapping, David 9 Nov 2026), else why
    not. See the module docstring."""
    if not isinstance(u, dict):
        return "not a mapping"
    f = str(u.get("field", ""))
    if not f.startswith("estimand."):
        return "only estimand fields qualify"
    if not _unset((e.get("estimand") or {}).get(f.split(".", 1)[1])):
        return "the field holds a value; an unreported record is for a field the source does not report"
    if not str((e.get("source") or {}).get("read_level", "")).upper().startswith("FULL"):
        return "source.read_level is not FULL: an unread full text is a gap, not a declared uncertainty"
    for k in ("checked_in", "consequence", "written_by", "recorded"):
        if _unset(u.get(k)):
            return f"`{k}` missing"
    if _when(u.get("recorded")) is None:
        return "`recorded` is not a readable time"
    if u.get("uncertainty") not in UNCERTAINTY_LEVELS:
        return f"uncertainty must be one of {UNCERTAINTY_LEVELS}"
    if u.get("blind") is not True:
        return "written by someone who read a model value for the target (blind must be true)"
    w = u.get("widening")
    if f != "estimand.reliability":
        return "declared" if w is None else "only a reliability field takes a widening (other fields carry a label only)"
    if not isinstance(w, dict) or not (("range" in w) ^ ("owed" in w)):
        return "widening must be {kind, range, range_source} or {owed: <what is needed>}"
    if "range" in w:
        r = w.get("range")
        if not (isinstance(r, list) and len(r) == 2 and all(isinstance(x, (int, float)) for x in r)
                and 0 < r[0] <= r[1] <= 1):
            return "widening.range must be [lo, hi] with 0 < lo <= hi <= 1"
        if _unset(w.get("range_source")) or w.get("kind") != "reliability":
            return "a numeric widening needs kind: reliability and a range_source"
    elif _unset(w.get("owed")):
        return "widening.owed must say what is needed"
    return "declared"


def declared(e: dict) -> dict:
    """Fields carried by an `unreported:` record that passes unreported_status()."""
    return {u["field"]: u for u in e.get("unreported") or [] if unreported_status(e, u) == "declared"}


def uncertain_keys(reg: dict | None = None) -> set:
    """Complete mappings that rest on at least one declared-uncertainty record (mapped with declared uncertainty)."""
    reg = load() if reg is None else reg
    return {k for k, e in entries(reg).items() if not missing(e) and declared(e)}


def widened_band(e: dict):
    """The band the harness value is read against once a numeric reliability widening is declared: the hull of the band
    and the band scaled by 1/sqrt(r) for r over the declared range (attenuated and disattenuated readings both
    admitted). None when no numeric widening is declared. Infinite edges stay infinite."""
    import math
    u = declared(e).get("estimand.reliability")
    w = (u or {}).get("widening") or {}
    if "range" not in w:
        return None
    lo, hi = (float(x) for x in e.get("band", [0, 0]))
    facs = [1.0, 1 / math.sqrt(w["range"][0]), 1 / math.sqrt(w["range"][1])]
    edge = lambda x, pick: x if not math.isfinite(x) else pick(x * f for f in facs)
    return [edge(lo, min), edge(hi, max)]


@functools.lru_cache(maxsize=None)
def shallow_clone() -> bool:
    """True when this checkout is a shallow clone. git log then starts at the graft commit, which carries every file, so
    first_outcome() and the registration-commit time read the graft's date for every key: later than the true first read.
    The timing checks would then pass entries they must refuse (found 9 Nov 2026 in a depth-50 cloud clone, where
    every held-out key's first outcome read as the graft, 8 Nov). check refuses to run its git checks there."""
    import subprocess
    try:
        r = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=HERE, capture_output=True, text=True,
                           timeout=30)
    except (OSError, subprocess.SubprocessError):
        return False
    return r.stdout.strip() == "true"


@functools.lru_cache(maxsize=None)
def first_outcome(key: str, names_only_maps_excluded: bool = False):
    """git's earliest commit that records an outcome for `key` (a simulator output under out/, or STATUS.md /
    PREREGISTRATION.md): (iso time, commit) or None. An upper bound on when an outcome was first read."""
    import subprocess
    try:
        r = subprocess.run(["git", "log", "--reverse", "--format=%aI %h", f"-S\"{key}\"", "--", "out/", "STATUS.md",
                            "PREREGISTRATION.md", ":(exclude)out/audit/*-floor.json",
                            *(name_maps() if names_only_maps_excluded else ())], cwd=HERE, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    line = next((l for l in r.stdout.splitlines() if l.strip()), None)
    return tuple(line.split()) if line else None


def _todo(v) -> bool:
    """A placeholder left in a value: TODO, TBD or FIXME as a word, in any case."""
    return isinstance(v, str) and re.search(r"\b(TODO|TBD|FIXME)\b", v, re.IGNORECASE) is not None


def proxy_problems(e: dict) -> list:
    """Why an entry's `proxy:` block cannot stand ([] when it has none, or when every field is filled). A proxy keeps a
    target as the closest measure of a construct that no source measures directly, so each field must say something:
    `unspecified` (any spelling _unset reads) and placeholders (_todo) are refused, as are fields not in the schema."""
    if "proxy" not in e:
        return []
    p = e["proxy"]
    if not isinstance(p, dict):
        return ["proxy must be a mapping of " + ", ".join(PROXY_FIELDS)]
    out = [f"proxy.{f} is not a proxy field ({', '.join(PROXY_FIELDS)})" for f in p if f not in PROXY_FIELDS]
    for f in PROXY_FIELDS:
        if f == "why_closest":
            continue
        v = p.get(f)
        if not isinstance(v, str) or _unset(v) or _todo(v):
            out.append(f"proxy.{f} must be filled (a sentence, not `unspecified` or a placeholder)")
    w = p.get("why_closest")
    if not isinstance(w, dict):
        out.append("proxy.why_closest must be a mapping of " + ", ".join(PROXY_WHY_FIELDS))
        return out
    out += [f"proxy.why_closest.{f} is not a why_closest field ({', '.join(PROXY_WHY_FIELDS)})"
            for f in w if f not in PROXY_WHY_FIELDS]
    for f in ("searched", "by"):
        v = w.get(f)
        if not isinstance(v, str) or _unset(v) or _todo(v):
            out.append(f"proxy.why_closest.{f} must be filled (a sentence, not `unspecified` or a placeholder)")
    import datetime as dt
    d = w.get("date")
    if _unset(d) or _todo(d) or _when(d) is None:
        out.append("proxy.why_closest.date must be the search's date (YYYY-MM-DD)")
    elif _when(d) > dt.datetime.now(dt.timezone.utc):
        out.append(f"proxy.why_closest.date {d} is in the future")
    return out


def is_proxy(e: dict) -> bool:
    """A target read as a proxy: it carries a `proxy:` block that passes proxy_problems()."""
    return "proxy" in e and not proxy_problems(e)


def proxy_keys(reg: dict | None = None) -> dict:
    """Key -> the entry whose block makes it a proxy. A retired key's block also covers the key it was restated as
    (targets.RESTATED): the block names the restated statistic in `production`, and the reading uses that key."""
    reg = load() if reg is None else reg
    restated = getattr(_T(), "RESTATED", {}) or {}
    out = {}
    for k, e in entries(reg).items():
        if is_proxy(e):
            out[k] = k
            if k in restated:
                out[restated[k]] = k
    return out


def missing(e: dict) -> list:
    """fields not established in an entry (a field carried by a recorded PROCESS 24 assumption is established). A proxy's
    `production` is its harness mapping (PROXY-BLOCK rule: at T3 it counts as the mapping), so it carries
    harness.statistic; the mismatches with the source are still compared field by field."""
    asm = {**assumed(e), **declared(e)}
    if is_proxy(e):
        asm["harness.statistic"] = e["proxy"]["production"]
    out = [f"{a}.{b}" for a, b in MAPPING_FIELDS if _unset((e.get(a) or {}).get(b)) and f"{a}.{b}" not in asm]
    mm = (e.get("harness") or {}).get("mismatches")
    if not isinstance(mm, list):
        out.append("harness.mismatches")
    else:
        out += [f"harness.mismatches[{i}].source" for i, m in enumerate(mm) if isinstance(m, dict) and _unset(m.get("source"))]
    return out


def conditional_keys(reg: dict | None = None) -> set:
    """Complete mappings that rest on at least one PROCESS 24 assumption (reported as conditional)."""
    reg = load() if reg is None else reg
    return {k for k, e in entries(reg).items() if not missing(e) and any(
        _unset((e.get(f.split(".")[0]) or {}).get(f.split(".")[1])) for f in assumed(e))}


def entries(reg: dict) -> dict:
    return {e["key"]: e for e in reg.get("entries") or [] if isinstance(e, dict) and e.get("key")}


def provisional_keys(reg: dict | None = None) -> set:
    reg = load() if reg is None else reg
    return {k for k, e in entries(reg).items() if e.get("provisional") or missing(e)}


def tuned_by(reg: dict | None = None) -> dict:
    """Key -> set of constants a fit chose with it (tuned rows only)."""
    reg = load() if reg is None else reg
    return {k: {f["constant"] for f in e.get("fitted_by") or []} for k, e in entries(reg).items() if e.get("role") == "tuned"}


def check(reg: dict) -> list:
    import score as S
    T = _T()
    P = []
    if shallow_clone():
        P.append("shallow clone: git history starts at a graft, so every first-read and registration time is read late "
                 "and the timing checks cannot be trusted; run `git fetch --unshallow origin` and re-check")
    keys = banded_keys()
    ents = entries(reg)
    raw = reg.get("entries") or []
    if len(ents) != len(raw):
        P.append(f"{len(raw) - len(ents)} entr(y/ies) without a key, or a key registered twice")
    seen = collections.Counter(e.get("key") for e in raw if isinstance(e, dict))
    P += [f"{k}: registered {n} times" for k, n in seen.items() if n > 1]
    P += [f"{k}: banded in {keys[k][1]} but has no entry in targets.yaml" for k in sorted(keys) if k not in ents]
    # a held-out record still a stub (no private band file, D0068): its band and fields are withheld, so it is not checked here
    sealed = {k for k, e in ents.items() if SB.STUB in e}
    P += [f"{k}: entry for a statistic no code holds a band for" for k in sorted(ents) if k not in keys and k not in sealed]
    ages = SB.restore_record_map("model/target-ages.json", json.loads(AGES.read_text()))
    fits = fit_records()
    for k, e in sorted(ents.items()):
        if k not in keys or k in sealed:
            continue
        band, where = keys[k]
        if [float(x) for x in e.get("band", [])] != [float(x) for x in band]:
            P.append(f"{k}: registered band {e.get('band')} differs from {where} {list(band)}")
        if e.get("type") not in TYPES:
            P.append(f"{k}: type {e.get('type')!r} not in {sorted(TYPES)}")
        if _unset(e.get("type_basis")):
            P.append(f"{k}: type_basis is empty")
        role = e.get("role")
        if role not in ROLES:
            P.append(f"{k}: role {role!r} not in {sorted(ROLES)}")
        if _unset(e.get("role_basis")):
            P.append(f"{k}: role_basis is empty (say why this role)")
        if e.get("age_status") not in AGE:
            P.append(f"{k}: age_status {e.get('age_status')!r} not in {sorted(AGE)}")
        elif e.get("age_status") != age_status(k, ages):
            P.append(f"{k}: age_status {e.get('age_status')} differs from target-ages.json ({age_status(k, ages)})")
        rl = (e.get("source") or {}).get("read_level")
        if rl not in READ_LEVELS:
            P.append(f"{k}: source.read_level {rl!r} not in {sorted(READ_LEVELS)}")
        for f in ESTIMAND:
            if f not in (e.get("estimand") or {}):
                P.append(f"{k}: estimand.{f} absent (write `unspecified` if nobody has established it)")
        for f in ("source_se", "mc_se", "reference_reliability", "declared_mismatch"):
            if f not in (e.get("uncertainty") or {}):
                P.append(f"{k}: uncertainty.{f} absent (write `unspecified`)")
        mm = (e.get("harness") or {}).get("mismatches")
        if isinstance(mm, list):
            for i, m in enumerate(mm):
                # a mismatch whose source side nobody has established is an incomplete comparison: it keeps the entry
                # provisional (missing()), not a structural problem
                if not isinstance(m, dict) or any(_unset(m.get(x)) for x in ("field", "harness")):
                    P.append(f"{k}: mismatch {i} needs field and harness")
                elif m.get("handling") not in HANDLING:
                    P.append(f"{k}: mismatch {m.get('field')} handling {m.get('handling')!r} not in {sorted(HANDLING)}")
                elif m["handling"] == "conversion" and _unset(m.get("conversion")):
                    P.append(f"{k}: mismatch {m.get('field')} is handled by a conversion but none is stated")
        elif not _unset(mm):
            P.append(f"{k}: harness.mismatches must be a list or `unspecified`")
        for a in e.get("assumptions") or []:
            if not isinstance(a, dict) or not str(a.get("field", "")).startswith("estimand.") \
                    or a.get("field", "").split(".", 1)[-1] not in ESTIMAND:
                P.append(f"{k}: assumption {a!r} must name an estimand field (estimand.<one of {', '.join(ESTIMAND)}>)")
            elif _unset(a.get("assumption")) or _unset(a.get("sensitivity")):
                P.append(f"{k}: assumption on {a['field']} needs both `assumption` and `sensitivity` (PROCESS 24)")
        if e.get("assumptions"):
            fo = (e.get("first_outcome_read") or {})
            if str(fo.get("at")) == NOT_YET:
                if not not_yet_read(e):
                    P.append(f"{k}: first_outcome_read.at is {NOT_YET} but the entry is not staged, has no basis, or git "
                             f"holds an outcome for it: record when the first outcome was read")
            elif _when(fo.get("at")) is None or _unset(fo.get("basis")):
                P.append(f"{k}: carries assumptions but no first_outcome_read {{at, basis}}")
            else:
                g = first_outcome(k, True)  # names-only maps (NAME_MAPS) list keys, never values: not an outcome
                if g and _when(g[0]) and _when(fo["at"]) > _when(g[0]):
                    P.append(f"{k}: first_outcome_read {fo['at']} is later than git's earliest outcome record {g[0]} ({g[1]})")
        for u in e.get("unreported") or []:
            st = unreported_status(e, u)
            if st != "declared":
                P.append(f"{k}: unreported record on {u.get('field', '?') if isinstance(u, dict) else '?'} does not carry "
                         f"its field: {st}")
        miss = missing(e)
        if miss and not e.get("provisional"):
            P.append(f"{k}: mapping incomplete ({', '.join(miss)}) but not flagged provisional")
        if not miss and e.get("provisional"):
            P.append(f"{k}: mapping complete but still flagged provisional (clear the flag)")
        # roles against the code's sets
        pid = pattern_of(k, where)
        staged_new = where == STAGED_NEW
        if staged_new and e.get("effective") != "next-registration":
            P.append(f"{k}: staged in {where} but not marked `effective: next-registration`")
        if not staged_new and e.get("effective") == "next-registration":
            P.append(f"{k}: marked effective at the next registration but its band is live in {where}")
        if (where == STAGED_DRAFT) != (e.get("effective") == "draft"):
            P.append(f"{k}: a row is `effective: draft` exactly when its band is in {STAGED_DRAFT} (band in {where})")
        if where == STAGED_DRAFT and role == "held-out":
            P.append(f"{k}: a draft row is not a held-out test; a decision adopting it sets the role")
        if role == "held-out" and staged_new:
            read = e.get("first_model_read") or str((e.get("first_outcome_read") or {}).get("at", NOT_YET)) != NOT_YET
            if read and not active_in_registration(e) and regrade_problems(e):
                why = (adoption_problems(e) if e.get("active_in") else []) + regrade_problems(e)
                P.append(f"{k}: staged new held-out target with a recorded model read: re-grade blind before it counts"
                         + (f" (adopting-registration exception refused,: {'; '.join(why)})" if why else ""))
        elif role == "held-out":
            if k in T.STAT_IN_DOUBT or k in T.RESTATED:
                P.append(f"{k}: held-out but in targets.{'STAT_IN_DOUBT' if k in T.STAT_IN_DOUBT else 'RESTATED'} (diagnostic)")
            if not S.live(pid):
                P.append(f"{k}: held-out but its pattern {pid} is not live in the scorer (score.live)")
            if pid in S.NOT_CREDITED or pid in S.SCORE_EXCLUDED or pid in T.TARGET_IN_DOUBT or pid.replace('-', '') in T.TARGET_IN_DOUBT:
                P.append(f"{k}: held-out but its pattern {pid} is not credited, excluded or in doubt (diagnostic)")
        if home(k, where) == "targets.V8F_CALIB" and role != "tuned":
            P.append(f"{k}: a V8F_CALIB row must be tuned")
        named = {f.get("constant") for f in e.get("fitted_by") or [] if isinstance(f, dict)}
        if role == "tuned" and not named and home(k, where) not in ("targets.V8F_CALIB", "targets.V8F_SC_ROWS", "targets.V8F_RE_ROWS",
                                                           "targets.V8F_RE2", "targets.V8F_P2_SC") and k != "P2_self_concept" \
                and k not in CALIBRATION_BY_DECISION:
            P.append(f"{k}: tuned but fitted_by names no constant")
        for c in fits.get(k, {}):
            if role != "tuned":
                P.append(f"{k}: a fit record ({c}: {fits[k][c][:80]}) uses this row, so it is tuned, not {role}")
            elif c not in named:
                P.append(f"{k}: fitted_by does not name {c} ({fits[k][c][:80]})")
    P += scorer_problems(reg)
    for f, where, what in gated_rows_problems():  # 
        P.append(f"{f} ({where}): a names-only gated-row file holds {what}; it is refused and counts as an outcome record")
    import target_grades as TG  # PLAYBOOK §4.4: clause grades (an ungraded target is reported, not failed)
    for k, e in sorted(ents.items()):
        P += [f"{k}: {p}" for p in proxy_problems(e)]
        P += TG.check_entry(k, e)
        P += [f"{k}: {p} spells an unspecified value {_bad_unspecified_value(e, p)!r}; write `unspecified` or "
              f"`unspecified: <reason>`" for p in _bad_unspecified(e)]
    return P


def _bad_unspecified_value(e, path):
    import re
    x = e
    for part in re.findall(r"[^.\[\]]+|\[\d+\]", path):
        x = x[int(part[1:-1])] if part.startswith("[") else x[part]
    return str(x)[:60]


SEALED_SCORERS: list = []  # registered scorers this checkout cannot build without the private band file (D0068)


def scorer_problems(reg: dict) -> list:
    """Registered scorers (Spec.target_registry True): no counted test on a row tuned by a constant the change fitted."""
    import importlib
    P = []
    tb = tuned_by(reg)
    for p in sorted(HERE.glob("score_*.py")):
        src = p.read_text()
        if "target_registry=True" not in src:
            continue  # registered before (prospective): past verdicts stand
        try:
            mod = importlib.import_module(p.stem)
        except (SB.SealedValue, KeyError):
            if SB.available():
                raise
            SEALED_SCORERS.append(p.name)  # builds its spec from held-out bands: checked where the private file is set
            continue
        spec = getattr(mod, "SPEC", None)
        if spec is None:
            P.append(f"{p.name}: sets target_registry but exposes no SPEC")
            continue
        if spec.fits is None:
            P.append(f"{p.name}: target_registry on but Spec.fits undeclared (the constants this change fitted)")
            continue
        for name, t in spec.counted.items():
            hit = tb.get(t.key, set()) & set(spec.fits)
            if hit:
                P.append(f"{p.name}: counted test {name} ({t.key}) is tuned by {sorted(hit)}, which this change fitted")
    return P


# --- reports ----------------------------------------------------------------------------------------------------

def provisional_report(reg: dict) -> str:
    by = collections.defaultdict(list)
    for k, e in sorted(entries(reg).items()):
        if e.get("provisional") or missing(e):
            by[e.get("pattern", "?")].append((k, e.get("role"), missing(e)))
    out = []
    for pid in sorted(by):
        out.append(f"## {pid} ({len(by[pid])})")
        for k, role, m in by[pid]:
            out.append(f"  {k:<32} {role:<10} missing: {', '.join(m)}")
    fields = collections.Counter(f for v in by.values() for _, _, m in v for f in m)
    out.append("")
    out.append("fields most often missing: " + ", ".join(f"{f} {n}" for f, n in fields.most_common()))
    return "\n".join(out)


def headline(reg: dict) -> dict:
    """PLAYBOOK §4.3: held-out targets that are counted (decide a live pattern now), credited, age-matched (ON) and
    discriminating (moved by some but not every ablation); and of those, how many carry a complete mapping."""
    import score as S
    ents = entries(reg)
    held = [k for k, e in ents.items() if e.get("role") == "held-out"]
    deciding = {}
    for k in held:
        pid = ents[k]["pattern"]
        if pid not in deciding:
            deciding[pid] = {x for x, _ in S.deciding_keys(pid)} if S.live(pid) else set()
    counted = [k for k in held if k in deciding[ents[k]["pattern"]]]
    credited = [k for k in counted if ents[k]["pattern"] not in S.NOT_CREDITED]
    aged = [k for k in credited if ents[k].get("age_status") == "ON"]
    disc = [k for k in aged if (ents[k].get("discriminating") or {}).get("value") == "yes"]
    full = [k for k in disc if not (ents[k].get("provisional") or missing(ents[k]))]
    return {"held-out": len(held), "counted": len(counted), "credited": len(credited), "age-matched": len(aged),
            "discriminating": disc, "complete mapping": full,
            "counted, credited, discriminating (any age)": sum(
                1 for k in credited if (ents[k].get("discriminating") or {}).get("value") == "yes")}


def staged_age_line(reg: dict, h: dict) -> str:
    """The funnel if the staged age matches (`age_match_staged`, rule out/audit/age-match-rule-2026-11-09.md) were
    adopted: credited held-out keys that would be ON, and of those how many discriminate. Reported, never scored."""
    ents = entries(reg)
    st = sorted(k for k, e in ents.items() if e.get("role") == "held-out" and e.get("age_match_staged"))
    on = set(h["discriminating"]) | {k for k, e in ents.items() if e.get("role") == "held-out" and e.get("age_status") == "ON"}
    import score as S
    cred = {k for k, e in ents.items() if e.get("role") == "held-out" and e["pattern"] not in S.NOT_CREDITED
            and S.live(e["pattern"]) and k in {x for x, _ in S.deciding_keys(e["pattern"])}}
    aged = (on | set(st)) & cred
    disc = sorted(k for k in aged if (ents[k].get("discriminating") or {}).get("value") == "yes")
    flagged = sorted(k for k in disc if (ents[k].get("age_match_staged") or {}).get("decision_flag"))
    return (f"  staged age matches (adopted at the next registration): {len(st)}" + (f" ({', '.join(st)})" if st else "")
            + f"; the funnel would read {len(aged)} age-matched -> {len(disc)} discriminating ({', '.join(disc)})"
            + f"; of those, {len(flagged)} carry a decision flag (on-age evidence does not support the clause as written: "
            + f"{', '.join(flagged) or 'none'}), so {len(disc) - len(flagged)} are clean"
            + (f"; band width to decide on {', '.join(bw)}" if (bw := sorted(k for k in disc if (ents[k].get("age_match_staged") or {}).get("band_width_flag"))) else "")
            + f"; test-capable once adopted (no construct uncertainty, and every reconciled band clause firm or soft): "
            + f"{len(tc := test_capable(ents, disc))} ({', '.join(tc) or 'none'})")


def staged_disc_lines(reg: dict) -> list:
    """The funnel if the staged discrimination re-run (`discriminating_staged`, discrimination_v2.py,
    out/discrimination-v2/result.json) replaced each held-out key's `discriminating`. Reported, never scored."""
    import copy
    ents = entries(reg)
    st = [k for k, e in ents.items() if e.get("discriminating_staged")]
    if not st:
        return []
    r2 = copy.deepcopy(reg)
    for e in r2.get("entries") or []:
        if isinstance(e, dict) and e.get("discriminating_staged"):
            e["discriminating"] = {k: v for k, v in e["discriminating_staged"].items() if k in ("value", "basis")}
    h2 = headline(r2)
    changed = sorted(k for k in st if (ents[k].get("discriminating") or {}).get("value")
                     != ents[k]["discriminating_staged"].get("value"))
    return [f"  staged discrimination re-run (discriminating_staged, {len(st)} keys; {len(changed)} change value"
            + (f": {', '.join(changed)}" if changed else "") + f"): the headline would read {h2['age-matched']} age-matched (ON) -> "
            + f"{len(h2['discriminating'])} discriminating ({', '.join(h2['discriminating']) or 'none'}); counted, credited and "
            + f"discriminating at any age: {h2['counted, credited, discriminating (any age)']}",
            "  with the staged age matches too:" + staged_age_line(r2, h2).split(";", 1)[1].split("; of those")[0]]


def test_capable(ents: dict, keys) -> list:
    """Of `keys`, those that could act as a test once the staged evidence is adopted: no `construct_uncertainty`
    (a model-coded construct without a human reference, CLAUDE.md) and, where staged evidence carries reconciled
    grades, every dir/size clause reconciled firm or soft; keys without staged grades use their live clause roles."""
    import target_grades as TG
    out = []
    for k in sorted(keys):
        e = ents[k]
        if e.get("construct_uncertainty"):
            continue
        rec = [g for g in ((e.get("age_match_staged") or {}).get("grades_reconciled") or []) if g["clause"] in ("dir", "size")]
        if rec:
            ok = all(g["reconciled"] in ("firm", "soft") for g in rec)
        else:
            cl = [c for c in e.get("clauses") or [] if c.get("id") in TG.BAND_CLAUSES and c.get("status") == "in-force"]
            ok = bool(cl) and all(c.get("role") in ("acceptance", "fit-band") for c in cl)
        if ok:
            out.append(k)
    return out


def summary(reg: dict) -> str:
    ents = entries(reg)
    c = lambda f: collections.Counter(f(e) for e in ents.values())
    prov = provisional_keys(reg)
    h = headline(reg)
    lines = [f"{len(ents)} targets; {len(prov)} provisional (mapping incomplete), {len(ents) - len(prov)} complete",
             "by type: " + ", ".join(f"{k} {v}" for k, v in c(lambda e: e.get("type")).most_common()),
             "by role: " + ", ".join(f"{k} {v}" for k, v in c(lambda e: e.get("role")).most_common()),
             "by age status: " + ", ".join(f"{k} {v}" for k, v in c(lambda e: e.get("age_status")).most_common()),
             "provisional by role: " + ", ".join(f"{k} {v}" for k, v in collections.Counter(
                 ents[k].get("role") for k in prov).most_common()),
             f"headline (PLAYBOOK §4.3): {h['held-out']} held-out -> {h['counted']} counted -> {h['credited']} credited -> "
             f"{h['age-matched']} age-matched (ON) -> {len(h['discriminating'])} discriminating"
             + (f" ({', '.join(h['discriminating'])})" if h["discriminating"] else "")
             + f"; {len(h['complete mapping'])} of them with a complete mapping (full tests under)",
             f"  (counted, credited and discriminating at any age: {h['counted, credited, discriminating (any age)']})",
             staged_age_line(reg, h),
             *staged_disc_lines(reg),
             "complete only conditional on recorded PROCESS 24 assumptions: "
             + (", ".join(sorted(conditional_keys(reg))) or "none")]
    unc = uncertain_keys(reg)
    owed = sorted(k for k in unc if "owed" in ((declared(ents[k]).get("estimand.reliability") or {}).get("widening") or {}))
    lines.append(f"mapped with declared uncertainty (unreported in the full source text; David 9 Nov): {len(unc)}"
                 + (f" ({', '.join(sorted(unc))})" if unc else "")
                 + f"; numeric widening owed on {len(owed)}"
                 + (f" ({', '.join(owed)})" if owed else ""))
    import target_grades as TG  # PLAYBOOK §4.4
    lines.append("evidence grades (PLAYBOOK §4.4): " + TG.summary(ents).replace("\n", "; "))
    return "\n".join(lines)


def add_missing(reg: dict, path=REGISTRY) -> int:
    keys = banded_keys()
    ents = entries(reg)
    new = [k for k in keys if k not in ents]
    if not new:
        return 0
    ctx = context()
    reg.setdefault("entries", [])
    for k in sorted(new):
        reg["entries"].append(skeleton(k, keys[k][0], keys[k][1], ctx))
    dump(reg, path)
    return len(new)


def dump(reg: dict, path=REGISTRY):
    if Path(path).name == "targets.yaml":  # written back as parts, the leading comment block kept (targets_files.py)
        targets_files.dump(reg, Path(path).parent)
        return
    text = Path(path).read_text() if Path(path).exists() else ""
    head = ""
    for ln in text.splitlines():  # keep the leading comment block (the field reference)
        if not ln.startswith("#"):
            break
        head += ln + "\n"
    body = yaml.safe_dump(reg, sort_keys=False, allow_unicode=True, width=120)
    Path(path).write_text(head + body)


# The ladder has no gaps (maintainer decisions, 1 Dec 2026). T5 on-age is retired: age is a lever, not a rung (the
# simulator runs at a source's ages, world.AGE_CYCLES). Firmness is off the ladder: most education research is graded
# soft, and a gate on it left one target above T3. It is reported beside the ladder (firmness()) and carried as
# uncertainty in the reading. Discriminating, formerly T6, is now T4; records written before this carry no `rungs` list
# and are read with the old six rungs (LADDER_V1).
LADDER = ("T0 sourced", "T1 estimand stated", "T2 graded", "T3 mapped", "T4 discriminating")
LADDER_V1 = ("T0 sourced", "T1 estimand stated", "T2 graded", "T3 mapped", "T4 firm", "T6 discriminating")
_BAND_CLAUSES = ("dir", "size", "no-effect")


def estimand_unstated(e: dict) -> list:
    """The estimand fields (ESTIMAND) a target has not established: missing, or `unspecified` (with or without a
    reason), unless a PROCESS 24 assumption that passes assumption_status() carries the field (assumed()). This is the
    same rule a complete mapping uses for the estimand half of MAPPING_FIELDS."""
    es = e.get("estimand") or {}
    open_ = [f for f in ESTIMAND if _unset(es.get(f))]
    if open_ and e.get("assumptions"):
        carried = assumed(e)
        open_ = [f for f in open_ if f"estimand.{f}" not in carried]
    return open_


def estimand_stated(e: dict) -> bool:
    """T1: every estimand field is established, or carried by a valid assumption."""
    return not estimand_unstated(e)


def ladder_rungs(e: dict) -> list:
    """Which of the target ladder's conditions a target meets (OVERVIEW.md §5.9), in rung order. Each rung needs the
    ones before it; ladder_rung() reads the highest consecutive one. T1 needs every estimand field (estimand_stated)."""
    cl = e.get("clauses") or []
    return [bool((e.get("source") or {}).get("citation")),
            estimand_stated(e),
            bool(cl) and all(c.get("status") == "in-force" for c in cl),
            e.get("provisional") is False,
            (e.get("discriminating") or {}).get("value") == "yes"]


def firmness(e: dict) -> str:
    """Beside the ladder, not on it: `firm` when every clause the band tests is graded firm (`role: acceptance`),
    otherwise `soft`. A soft target still counts; the reading carries its grade as uncertainty and reports whether a
    finding survives without it."""
    cl = e.get("clauses") or []
    band = [c for c in cl if str(c.get("id", "")).split(".")[-1] in _BAND_CLAUSES] or cl
    return "firm" if band and all(c.get("role") == "acceptance" for c in band) else "soft"


def ladder_rung(e: dict) -> int:
    """Index of the highest consecutive rung met (-1: not even T0)."""
    r = -1
    for i, ok in enumerate(ladder_rungs(e)):
        if not ok:
            break
        r = i
    return r


LADDER_LOG = Path(__file__).resolve().parent / "out" / "ledger" / "target-ladder.ndjson"


def ladder_counts(reg: dict) -> dict:
    """The ladder as data: count reaching each rung, held-out count reaching each, and each target's rung index."""
    ents = entries(reg)
    rung = {k: ladder_rung(e) for k, e in ents.items()}
    return {"targets": len(ents), "rungs": list(LADDER),
            "reach": [sum(1 for r in rung.values() if r >= i) for i in range(len(LADDER))],
            "reach_held_out": [sum(1 for k, r in rung.items() if r >= i and ents[k].get("role") == "held-out")
                               for i in range(len(LADDER))],
            "rung": rung}


def ladder_last() -> dict | None:
    """The last recorded ladder (out/ledger/target-ladder.ndjson), or None."""
    if not LADDER_LOG.exists():
        return None
    lines = [l for l in LADDER_LOG.read_text().splitlines() if l.strip()]
    return json.loads(lines[-1]) if lines else None


def ladder_record(reg: dict, date: str) -> bool:
    """Append the current ladder to the log when it differs from the last record; True when a line was written. The
    log is append-only: it is how the ladder's movement over time is read (a working note not in this repository shows the change since the last)."""
    cur = ladder_counts(reg)
    last = ladder_last()
    if last and last.get("rung") == cur["rung"] and last.get("targets") == cur["targets"]:
        return False
    LADDER_LOG.parent.mkdir(parents=True, exist_ok=True)
    with LADDER_LOG.open("a") as f:
        f.write(json.dumps({"date": date, **cur}, sort_keys=True) + "\n")
    return True


def ladder_moves(cur: dict, last: dict | None) -> list[str]:
    """Targets whose rung changed since the last record, and targets added or removed."""
    if not last:
        return []
    out = []
    a, b = last.get("rung", {}), cur["rung"]
    old = tuple(last.get("rungs") or LADDER_V1)
    if old != LADDER:  # the rungs themselves changed: compare by name, not by index
        names = [n.split(" ", 1)[1] for n in LADDER]  # matched by meaning: old "T6 discriminating" is now T4

        def carry(r):  # an old rung that no longer exists reads as the highest surviving rung below it
            while r >= 0 and old[r].split(" ", 1)[1] not in names:
                r -= 1
            return names.index(old[r].split(" ", 1)[1]) if r >= 0 else -1
        a = {k: carry(r) for k, r in a.items()}
    for k in sorted(set(a) | set(b)):
        if k not in a:
            out.append(f"{k} added at {LADDER[b[k]] if b[k] >= 0 else 'none'}")
        elif k not in b:
            out.append(f"{k} removed")
        elif a[k] != b[k]:
            out.append(f"{k} {LADDER[a[k]].split()[0] if a[k] >= 0 else 'none'} -> {LADDER[b[k]].split()[0] if b[k] >= 0 else 'none'}")
    return out


def ladder(reg: dict) -> str:
    """Each target's rung, the count reaching each rung, and where held-out targets stop (OVERVIEW.md §5.9)."""
    ents = entries(reg)
    rung = {k: ladder_rung(e) for k, e in ents.items()}
    out = [f"target ladder (OVERVIEW.md §5.9): {len(ents)} targets; each rung needs the ones before it"]
    for i, name in enumerate(LADDER):
        n = sum(1 for r in rung.values() if r >= i)
        h = sum(1 for k, r in rung.items() if r >= i and ents[k].get("role") == "held-out")
        out.append(f"  {name:22} {n:4d} reach it  ({h} held-out)")
    top = [k for k, r in rung.items() if r == len(LADDER) - 1]
    nf = sum(1 for k in top if firmness(ents[k]) == "firm")
    out.append(f"beside the ladder: of the {len(top)} at {LADDER[-1].split()[0]}, {nf} firm and {len(top) - nf} soft "
               "(firmness is carried as uncertainty, not gated)")
    prox = proxy_keys(reg)
    if prox:
        out.append("proxies (a label, not a gate; read with a transport variance, never the sole basis of a finding): "
                   + ", ".join(k if b == k else f"{k} (block on {b})" for k, b in sorted(prox.items())))
    gaps = collections.Counter(f for e in ents.values() for f in estimand_unstated(e))
    if gaps:
        out.append("estimand fields not yet established (targets missing each; T1 needs all of "
                   f"{', '.join(ESTIMAND)}): " + ", ".join(f"{f} {n}" for f, n in gaps.most_common()))
    out.append("highest rung per target (role):")
    for k in sorted(ents, key=lambda k: (-rung[k], k)):
        out.append(f"  {k:28} {LADDER[rung[k]] if rung[k] >= 0 else 'none':22} {ents[k].get('role', '?')}"
                   + ("  proxy" if k in prox else ""))
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    for f in ("--check", "--provisional", "--summary", "--add-missing", "--assumptions", "--grade-worklist", "--ladder",
              "--uncertainty"):
        g.add_argument(f, action="store_true")
    ap.add_argument("--record", action="store_true", help="with --ladder: append the ladder to "
                    "out/ledger/target-ladder.ndjson when it changed since the last record")
    ap.add_argument("--blind", action="store_true", help="with --grade-worklist: ids and clause text only (no grade, role "
                    "or basis), the list a blind grader may be given")
    a = ap.parse_args(argv)
    reg = load()
    if a.check:
        P = check(reg)
        for p in P:
            print(p)
        moves = ladder_moves(ladder_counts(reg), ladder_last())
        if moves:  # a note, not a problem: a working note not in this repository's next rebuild records it
            print(f"note: the target ladder moved since its last record ({'; '.join(moves[:5])}"
                  f"{'; ...' if len(moves) > 5 else ''}); `--ladder --record` or a working note not in this repository rebuild records it")
        if SEALED_SCORERS:
            print(f"note: {len(SEALED_SCORERS)} registered scorer(s) build on held-out bands and were not checked here "
                  f"(set {SB.ENV}, D0068): {', '.join(SEALED_SCORERS)}")
        print(f"target registry: {len(entries(reg))} entries, {len(provisional_keys(reg))} provisional, {len(P)} problem(s)")
        return 1 if P else 0
    if a.add_missing:
        print(f"{add_missing(reg)} skeleton entr(y/ies) added")
    elif a.provisional:
        print(provisional_report(reg))
    elif a.grade_worklist:  # PLAYBOOK §4.4: ungraded targets, held-out first; clauses awaiting a second blind grade
        import target_grades as TG
        if not a.blind:
            print("WARNING: --grade-worklist shows grades, roles and bases; a blind grader gets --grade-worklist --blind",
                  file=sys.stderr)
        print(TG.worklist(entries(reg), blind=a.blind))
    elif a.ladder:
        print(ladder(reg))
        if a.record:
            import datetime as dt
            wrote = ladder_record(reg, dt.date.today().isoformat())
            print("recorded in out/ledger/target-ladder.ndjson" if wrote else "unchanged since the last record")
    elif a.uncertainty:  # declared-uncertainty records, their level, and the widened band where numeric
        for k, e in sorted(entries(reg).items()):
            for u in e.get("unreported") or []:
                w = (u.get("widening") or {}) if isinstance(u, dict) else {}
                print(f"{k:24} {u.get('field', '?'):28} {u.get('uncertainty', '?'):7} {unreported_status(e, u):10} "
                      + (f"widened band {widened_band(e)} (band {e.get('band')})" if "range" in w
                         else f"widening owed: {w['owed']}" if "owed" in w else "label only"))
    elif a.assumptions:  # each recorded assumption and whether it may carry its field
        for k, e in sorted(entries(reg).items()):
            for x in e.get("assumptions") or []:
                print(f"{k:24} {x.get('field', '?'):28} {assumption_status(e, x)}")
    else:
        print(summary(reg))
    return 0


if __name__ == "__main__":
    sys.exit(main())
