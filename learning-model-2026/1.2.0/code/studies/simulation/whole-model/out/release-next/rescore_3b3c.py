"""Re-score the paper's Tables 3b and 3c (tuned targets by age match; tuned misses) against a newer band registry.

Question (release plan PLAN.md, sections 2 and 4): learning-model-2026's abstract says the calibrated model reproduces
"22 of the 27 scored findings" it was tuned to, Table 3b's count from the final calibration's confirmation (stage C) on
the version 1 base. The release base did not move in 1.1.0, so the base's readings in
`studies/simulation/learnersim-v1/model/diag/out/final-calibration/stage-c.json` (`direct.B1`, four spent seeds of 1,500
learners) still stand; only the bands, grades, roles and age statuses in LearnerSim's target registry moved (PR-4a, -4b,
-4c: D0044, D0045, D0046). This script re-applies stage C's own rule to those readings under each registry.

The rule, copied from LearnerSim `model/diag/final_calibration.py` (registered 26 Nov 2026, unchanged since v1.0.0):
  scored   a targets.yaml entry of role `tuned` whose target_uncertainty.build() record (live evidence) has form
           `interval` or `direction` (`rows_scored()`), AND whose key the calibration's readout computed (present in
           stage-c.json `direct.B1`; a row the readout does not compute has nothing to score);
  inside   `lo <= mean <= hi` on the entry's raw `band` (stage C's per-row "STAYS IN / MOVED INTO" line), inclusive.
  miss     the distance from the nearer edge, from the unrounded mean (Table 3c), signed: above / below.
Table 3b's age groups are the entry's `age_status`: ON = match, PART = in part, OFF = do not match.

Old = the registry at LearnerSim tag v1.0.0 (byte-identical to the release's pinned copy
`studies/simulation/learnersim-v1/model/targets.yaml`); new = the registry at the ref given (default origin/main).
Each first-parent merge commit between them is also read, so that every change to a tuned row is attributed to the
merge (and the decision record, decisions/D*.md, it added) that made it.

Sealed values: stage-c.json is read through shared/sealed.py's redact(); the registry is read in a subprocess that drops
every key in the sealed set (this repository's sealed.json via shared/sealed.py, and LearnerSim's checks/sealed-keys.json
at each ref, names and families) before anything leaves it, and prints nothing for non-tuned rows beyond role, age
status, effective flag and whether its clauses are graded (any grade; and an in-force grade, i.e. not
`pending-second-grade`). A tuned row in the sealed set is skipped and named.
No held-out or diagnostic row's band and no model value of any held-out row is read.
From LearnerSim D0068 the held-out bands and the literals that build them live in a private file; this script never
reads it. Without it each held-out literal reads as NaN inside the child, which leaves every tuned row's band, form, age
status and inside verdict as the registry records them, but can leave a tuned row's implausibility terms undefined
(the target-uncertainty build shares terms across rows); such a row is given no implausibility rather than a wrong one.
The registry counts also give the graded targets among those not held out, because a held-out record's clauses are
withheld from D0068 on.

Also printed: Section 4.3's registry counts (targets; tuned / held out / diagnostic; age_status ON / PART / OFF /
unspecified; targets whose band clauses carry a grade) at both refs.

    python3 studies/simulation/whole-model/out/release-next/rescore_3b3c.py [--learnersim <LearnerSim clone>]
        [--old v1.0.0] [--new origin/main] [--json out.json]

Reads LearnerSim through `git archive` into a temporary directory; never changes that checkout's branch.
Standard library and PyYAML (LearnerSim's own modules).
"""
from __future__ import annotations

import argparse
import json
import os
import math
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "shared"))
import sealed  # noqa: E402

STAGE_C = ROOT / "studies/simulation/learnersim-v1/model/diag/out/final-calibration/stage-c.json"
AGE_LABEL = {"ON": "Match the simulated ages", "PART": "Match in part", "OFF": "Do not match"}

# Runs inside an archived LearnerSim tree (cwd = its model/). Emits JSON: no sealed key, and for non-tuned rows no band.
CHILD = r"""
import json, sys, fnmatch
sys.path.insert(0, ".")
sys.path.insert(0, sys.argv[1])            # this repository's shared/
import sealed as LS
try:                                       # LearnerSim from D0068: held-out literals live in a private file; without
    import sealed_bands as SB              # it each reads as NaN here. Only held-out rows use one, and every held-out
    if not SB.available():                 # row is dropped below, so no tuned row's record depends on it.
        SB.lit = lambda site: float("nan")
except ImportError:
    pass
import targets_files as TF
import target_uncertainty as TU
from pathlib import Path
names, fams = set(), []
p = Path("../checks/sealed-keys.json")
if p.exists():
    d = json.loads(p.read_text())
    names, fams = set(d.get("names") or []), list(d.get("families") or [])
def is_sealed(k):
    return LS.is_sealed(k) or k in names or any(k.startswith(f) for f in fams)
def disc_sd(rec, ent):  # final_calibration.disc_sd, copied (registered 26 Nov 2026)
    fam = TU._family(rec["key"], ent)
    if fam.startswith("r"):
        return 0.05
    if fam.startswith("d"):
        return 0.10
    c = rec.get("centre")
    base = abs(c) if c is not None else abs(rec.get("edge") or 0.0)
    return max(0.005, 0.2 * base)
E = TF.load()["entries"]
recs = TU.build()
recs = recs["targets"] if isinstance(recs, dict) and "targets" in recs else recs
out = {"all": [], "tuned": {}, "sealed_tuned": []}
for e in E:
    k = e["key"]
    graded = any(c.get("grade") for c in e.get("clauses") or [])
    in_force = any(c.get("grade") and c.get("status") == "in-force" for c in e.get("clauses") or [])
    out["all"].append({"key": k, "role": e.get("role"), "age_status": e.get("age_status"),
                       "effective": e.get("effective"), "graded": graded, "graded_in_force": in_force})
    if e.get("role") != "tuned":
        continue
    if is_sealed(k):
        out["sealed_tuned"].append(k)
        continue
    r = recs.get(k, {})
    grades = {c.get("id"): c.get("grade") for c in e.get("clauses") or [] if c.get("status") == "in-force"}
    out["tuned"][k] = {"band": e.get("band"), "age_status": e.get("age_status"), "form": r.get("form"),
                       "notes": r.get("notes"), "grades": grades, "duplicate_of": e.get("duplicate_of"),
                       "effective": e.get("effective"), "centre": r.get("centre"), "sd": r.get("sd"),
                       "edge": r.get("edge"), "sign": r.get("sign"), "disc_sd": disc_sd(r, e) if r else None}
print(json.dumps(out, default=str))
"""


def git(repo, *a) -> str:
    return subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout.strip()


def read_registry(repo: Path, ref: str) -> dict:
    with tempfile.TemporaryDirectory() as td:
        arch = subprocess.run(["git", "-C", str(repo), "archive", ref, "model", "checks"], check=True,
                              capture_output=True).stdout
        subprocess.run(["tar", "-x", "-C", td], input=arch, check=True)
        r = subprocess.run([sys.executable, "-c", CHILD, str(ROOT / "shared")], cwd=Path(td) / "model",
                           capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"registry read failed at {ref}:\n{r.stderr[-2000:]}")
        return json.loads(r.stdout.strip().splitlines()[-1])


def readings() -> dict:
    d = sealed.redact(json.loads(STAGE_C.read_text()))
    return d["direct"]["B1"]


def stage_c_term(t: dict):
    """final_calibration.score_terms for one record: interval rows at the record's centre with sd^2 + disc^2,
    direction rows one-sided with disc^2 (stance (ii): the implausibility rule, beside the descriptive inside count)."""
    if t.get("disc_sd") is None:
        return None
    if any(isinstance(t.get(f), float) and math.isnan(t[f]) for f in ("centre", "sd", "edge", "disc_sd")):
        return None   # a record built without the held-out literals (D0068): no implausibility, not a false one
    if t["form"] == "interval" and t.get("centre") is not None and t.get("sd") is not None:
        return {"form": "interval", "z": float(t["centre"]), "v": float(t["sd"]) ** 2 + t["disc_sd"] ** 2}
    if t["form"] == "direction" and t.get("edge") is not None:
        return {"form": "direction", "edge": float(t["edge"]), "sign": t.get("sign"), "v": t["disc_sd"] ** 2}
    return None


def implaus(term: dict, mu: float, var_model: float) -> float:
    """final_calibration.implaus, copied; |I| < 3 is non-implausible."""
    if term["form"] == "interval":
        return (mu - term["z"]) / math.sqrt(term["v"] + var_model)
    e, s = term["edge"], term.get("sign")
    up = s in ("+", "positive", "above", ">", 1, ">=")
    miss = (e - mu) if up and mu < e else (mu - e) if (not up and mu > e) else 0.0
    return miss / math.sqrt(term["v"] + var_model)


def score(reg: dict, B1: dict) -> dict:
    rows = {}
    for k, t in sorted(reg["tuned"].items()):
        computed = k in B1
        scored = computed and t["form"] in ("interval", "direction")
        why = None if scored else ("not computed by the calibration's readout" if not computed else
                                   f"form {t['form']}: " + "; ".join(t.get("notes") or []))
        row = {"age": t["age_status"], "band": t["band"], "form": t["form"], "grades": t["grades"],
               "scored": scored, "why_not": why}
        if scored:
            lo, hi = (float(x) for x in t["band"])
            m = float(B1[k]["mean"])
            row.update(mean=m, se=float(B1[k]["se"]), inside=lo <= m <= hi)
            if not row["inside"]:
                row["miss"] = ("above", m - hi) if m > hi else ("below", lo - m)
            term = stage_c_term(t)
            if term:
                se = row["se"]
                row["I"] = implaus(term, m, se ** 2)
                row["I_zero"] = implaus(term, 0.0, se ** 2)
        rows[k] = row
    return rows


def table3b(rows: dict) -> dict:
    t = {}
    for g in ("ON", "PART", "OFF", "unspecified"):
        rs = [r for r in rows.values() if r["age"] == g]
        sc = [r for r in rs if r["scored"]]
        t[g] = {"tuned": len(rs), "not_scored": len(rs) - len(sc), "scored": len(sc),
                "inside": sum(r["inside"] for r in sc), "outside": sum(not r["inside"] for r in sc),
                "non_implausible": sum(abs(r.get("I", 99)) < 3 for r in sc if "I" in r),
                "with_I": sum("I" in r for r in sc),
                "zero_not_ruled_out": sum(abs(r["I_zero"]) < 3 for r in sc if "I_zero" in r)}
    t["total"] = {c: sum(t[g][c] for g in ("ON", "PART", "OFF", "unspecified")) for c in t["ON"]}
    return t


def registry_counts(reg: dict) -> dict:
    A = reg["all"]
    c = lambda f: {v: sum(1 for e in A if f(e) == v) for v in sorted({str(f(e)) for e in A})}  # noqa: E731
    return {"targets": len(A), "role": c(lambda e: str(e["role"])), "age_status": c(lambda e: str(e["age_status"])),
            "effective": c(lambda e: str(e["effective"])), "graded": sum(e["graded"] for e in A),
            "graded_in_force": sum(e.get("graded_in_force", e["graded"]) for e in A),
            "graded_in_force_not_held_out": sum(e.get("graded_in_force", e["graded"]) for e in A
                                                if e["role"] != "held-out"),
            "not_held_out": sum(e["role"] != "held-out" for e in A)}


def drecords(repo: Path, merge: str) -> list:
    try:
        names = git(repo, "diff", "--name-only", "--diff-filter=A", f"{merge}^1", merge, "--", "decisions/")
    except subprocess.CalledProcessError:
        return []
    return [Path(n).stem.split("-")[0] for n in names.splitlines() if n]


def attribute(repo: Path, old: str, new: str, keys) -> dict:
    """For each tuned key, the first-parent merges between old and new at which its band, form, age or role changed."""
    merges = git(repo, "rev-list", "--first-parent", "--reverse", f"{old}..{new}").split()
    prev = read_registry(repo, old)
    hist = {k: [] for k in keys}
    for m in merges:
        cur = read_registry(repo, m)
        for k in keys:
            a, b = prev["tuned"].get(k), cur["tuned"].get(k)
            fa = a and (a["band"], a["form"], a["age_status"])
            fb = b and (b["band"], b["form"], b["age_status"])
            if fa != fb:
                subj = git(repo, "log", "-1", "--format=%s", m)
                hist[k].append({"merge": m[:12], "subject": subj, "d": drecords(repo, m),
                                "from": fa, "to": fb})
        prev = cur
    return hist


def fmt_band(b):
    return "[" + ", ".join(f"{float(x):g}" for x in b) + "]" if b else "none"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--learnersim", default=os.environ.get("LS_DIR", "learnersim"),
                    help="a LearnerSim clone (default: $LS_DIR, else ./learnersim)")
    ap.add_argument("--old", default="v1.0.0")
    ap.add_argument("--new", default="origin/main")
    ap.add_argument("--json")
    ap.add_argument("--no-attribution", action="store_true")
    ap.add_argument("--stage-c", help="readings in stage-c.json's shape (default: the version 1 base's stage-c.json; "
                    "the 1.1.0 base's is studies/simulation/release-1-1-0-reread/out/stage-c-b1-1.1.0.json)")
    a = ap.parse_args(argv)
    global STAGE_C
    if a.stage_c:
        STAGE_C = Path(a.stage_c).resolve()
    repo = Path(a.learnersim)
    old_sha, new_sha = git(repo, "rev-parse", a.old), git(repo, "rev-parse", a.new)
    B1 = readings()
    R = {"old": read_registry(repo, a.old), "new": read_registry(repo, a.new)}
    S = {w: score(R[w], B1) for w in R}
    T = {w: table3b(S[w]) for w in S}
    out = {"old_ref": f"{a.old} {old_sha}", "new_ref": f"{a.new} {new_sha}", "readings": str(STAGE_C.relative_to(ROOT)),
           "sealed_tuned_skipped": {w: R[w]["sealed_tuned"] for w in R},
           "table3b": T, "rows": S, "registry": {w: registry_counts(R[w]) for w in R}}
    keys = sorted(set(S["old"]) | set(S["new"]))
    changed = []
    for k in keys:
        o, n = S["old"].get(k), S["new"].get(k)
        sig = lambda r: r and (r["scored"], r.get("inside"), r["age"])  # noqa: E731
        if sig(o) != sig(n) or (o and n and o["band"] != n["band"]):
            changed.append(k)
    out["changed"] = changed
    if not a.no_attribution:
        out["history"] = attribute(repo, a.old, a.new, changed)

    for w in ("old", "new"):
        t = T[w]["total"]
        print(f"{w} ({out[w + '_ref']}): tuned {t['tuned']}, not scored {t['not_scored']}, scored {t['scored']}, "
              f"inside {t['inside']}, outside {t['outside']}")
        for g in ("ON", "PART", "OFF", "unspecified"):
            r = T[w][g]
            print(f"  {g:12s} " + "  ".join(f"{c} {r[c]}" for c in r))
        print(f"  registry: {out['registry'][w]}")
        print(f"  sealed tuned rows skipped: {out['sealed_tuned_skipped'][w] or 'none'}")
    print("\nrows whose band, scoring, verdict or age status changed:")
    for k in changed:
        o, n = S["old"].get(k) or {}, S["new"].get(k) or {}
        m = n.get("mean", o.get("mean"))
        v = lambda r: ("not tuned" if not r else ("not scored" if not r["scored"] else  # noqa: E731
                       ("inside" if r["inside"] else f"outside, {r['miss'][0]} by {r['miss'][1]:.3f}")))
        print(f"  {k}: age {o.get('age')} -> {n.get('age')}; band {fmt_band(o.get('band'))} -> {fmt_band(n.get('band'))}; "
              f"reading {m if m is None else f'{m:+.4f}'}; {v(o)} -> {v(n)}")
        for h in out.get("history", {}).get(k, []):
            print(f"      {h['merge']} {','.join(h['d']) or '-'} {h['subject'][:70]}")
    print("\noutside the band (new):")
    for k, r in S["new"].items():
        if r["scored"] and not r["inside"]:
            print(f"  {k}: {r['mean']:+.4f} (se {r['se']:.4f}) band {fmt_band(r['band'])} {r['miss'][0]} by "
                  f"{r['miss'][1]:.3f}; age {r['age']}")
    print("\nimplausibility at the base (stance (ii); stage C's components: band sd, family discrepancy, seed SE):")
    for w in ("old", "new"):
        t = T[w]["total"]
        print(f"  {w}: {t['non_implausible']} of {t['with_I']} non-implausible (|I| < 3); a zero effect is not ruled "
              f"out at the cut on {t['zero_not_ruled_out']} of them")
    for k, r in sorted(S["new"].items()):
        if "I" in r:
            print(f"  {k:30s} I {r['I']:+6.2f}  I at 0 {r['I_zero']:+6.2f}  "
                  f"{'inside' if r['inside'] else 'outside'}{'' if abs(r['I']) < 3 else '  IMPLAUSIBLE'}"
                  f"{'  uninformative about the effect at the cut' if abs(r['I_zero']) < 3 else ''}")
    if a.json:
        Path(a.json).write_text(sealed.redacted_dumps(out, indent=1, default=str) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
