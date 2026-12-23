"""
The release base, defined once (D0002).

Every study on the simulator reads its comparisons on the release base unless it says why not. Since row 404 (D0026)
world.py's own defaults are the release base (WORLD_DEFAULTS_ARE_REL is True, and the fast tier's BASE check fails
otherwise), so a run with no override is the release base; each switch's earlier setting is reached by OVERRIDE (e.g.
QUIT_CURVE=0). A change to the base sets REL here and world.py's default together. Studies still take the base from
here:

  - A study imports this module and takes the base from it: REL for a clone_lab spec's "set", REL_OVERRIDE for an
    "override" list or the OVERRIDE environment variable, HARNESS for the evaluator flags.
  - A study that reuses stored runs checks the runs' settings with assert_settings(), not only their code digests.
  - A new diag/*.py that is not on the release base says so on a line starting "BASE:" in its docstring, with the
    reason (a data-only count, a deliberate world-defaults reading, ...). check_staged() refuses a newly added diag
    script that does neither.

Nothing that imports this needed to change when world.py's defaults became the release base: REL still holds.

Changing the base is a decision: edit REL here, in the same commit as the decision record (decisions/), and name the
record in SOURCES.

    python3 release_base.py              # print the base and how it differs from world.py's defaults
    python3 release_base.py --check-staged   # the staged-diag check
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# The world settings. Rows 72/73's flags and ELIM_NO_CORRECT stay at world.py's defaults (0, 0, 1).
REL = {"G9": 5, "G9_F1_SESS": 4, "G9_F1_RTRACE": True, "G9_R102": 1, "OCC_SD": 0.32, "FACT_FIX": 1,
       "FACT_FIX_GROWTH": 1, "QUIT_CURVE": 2, "FACT_FIX_SHOWN": 1,
       "R56_POT": 0.11248,
       "G9_R102_AS": 0.0625, "G9_T1": 1.7435547991921907,
       "R188_RED": 2, "R188_KNOWN": 4, "R188_TAU": 0.0, "R188_RED_C": 32.0,
       "WD_CLOCK": 1, "R401_CS": 1, "R401_T": 13.649, "R401_SIGMA": 1.0, "R401_RHO": 0.0, "R401_TS": 1.896,
       "R401_IOTA": 0.0, "R401_TAU": 0.0, "R401_BRANCH": 0, "R401_SD": 3,
       "V8E2": 1, "V8E4": 1, "VALUE_UNITS": 1, "V8E5": 1, "V8F": 1, "V8F_BV": 0.0, "V8F_BI": 0.40, "V8E2_PSI": 0.0,
       "V8F_CA": 0.30,
       "R401_SDF": 2, "NOTICE_K": 8.0, "SKIP_PAV": 0.53, "Q_RUN": 0.74, "SKIP_FORM": 1, "SKIP_K": 2.0, "SKIP_BASE": -5.36,
       "EFF_HALF": 0.44414069820090835, "ENG_EPISODE": 1,
       "G9_GFIX": 1, "G9_M1_M": 5.0, "G9_M1_S1": 33.6053,
       "IL_D1": 1, "D1_C0": 0.0, "D1_SIM_MAX": 1.0, "D1_G": 0.092, "IL_D2": 1, "D2_G": 0.1, "D2_B": 0.5,
       "ATT_ETA0": 3.40044, "ATT_ETA0_OBS": 0, "C4S_DIAG": 1, "C4_ETA0": 1.34405, "ASK_DT": 0.220698,
       "G_LESSON": 0.159941, "G_PRACTICE": 0.0416837}
# The evaluator flags read with it.
HARNESS = {"evaluate.R58_DESIGN_FIX": True}
SOURCES = {"G9": "D0063", "G9_F1_SESS": "D0005", "G9_F1_RTRACE": "D0005", "G9_R102": "D0006", "OCC_SD": "D0007",
           "FACT_FIX": "D0008", "FACT_FIX_GROWTH": "D0008", "QUIT_CURVE": "D0009", "FACT_FIX_SHOWN": "D0008",
           "R56_POT": "D0010", "G9_R102_AS": "D0006", "G9_T1": "D0006", "R188_RED": "D0011", "R188_KNOWN": "D0011",
           "R188_TAU": "D0011", "R188_RED_C": "D0011", "WD_CLOCK": "D0012", "R401_CS": "D0012", "R401_T": "D0012",
           "R401_SIGMA": "D0012", "R401_RHO": "D0012", "R401_TS": "D0012", "R401_IOTA": "D0012", "R401_TAU": "D0012",
           "R401_BRANCH": "D0012", "R401_SD": "D0025", "V8E2": "D0027", "V8E4": "D0027", "VALUE_UNITS": "D0027",
           "V8E5": "D0027", "V8F": "D0027", "V8F_BV": "D0027", "V8F_BI": "D0027", "V8E2_PSI": "D0027", "V8F_CA": "D0027",
           **{k: "D0029" for k in ("R401_SDF", "NOTICE_K", "SKIP_PAV", "Q_RUN", "SKIP_FORM", "SKIP_K", "SKIP_BASE", "EFF_HALF",
                                   "ENG_EPISODE")},
           **{k: "D0063" for k in ("G9_GFIX", "G9_M1_M", "IL_D1", "D1_C0", "D1_SIM_MAX", "D1_G", "IL_D2",
                                   "D2_G", "D2_B")},
           "G9_M1_S1": "D0064",
           **{k: "D0064" for k in ("ATT_ETA0", "ATT_ETA0_OBS", "C4S_DIAG", "C4_ETA0", "ASK_DT", "G_LESSON", "G_PRACTICE")},
           "evaluate.R58_DESIGN_FIX": "D0002"}
REL_OVERRIDE = [f"{k}={int(v) if isinstance(v, bool) else v}" for k, v in REL.items()]


def world_defaults(path: Path = HERE / "world.py") -> dict:
    """world.py's module-level defaults for the keys in REL, read from the source (no import, no side effects)."""
    # ast, not a regex: world.py sets several defaults on one line (QUIT_CURVE, QC_GAMMA, ... = 0, 0.433, ...), which
    # a "^KEY =" pattern misses, so WORLD_DEFAULTS_ARE_REL could never become True (item release-base-world-defaults-regex).
    import ast
    found = {}
    for node in ast.parse(path.read_text()).body:  # module level only; the last assignment wins, as at import
        if not isinstance(node, ast.Assign):
            continue
        for tgt in node.targets:
            names = [tgt] if isinstance(tgt, ast.Name) else list(tgt.elts) if isinstance(tgt, ast.Tuple) else []
            vals = [node.value] if isinstance(tgt, ast.Name) else (
                list(node.value.elts) if isinstance(node.value, ast.Tuple) and len(node.value.elts) == len(names) else [])
            for n, v in zip(names, vals):
                if isinstance(n, ast.Name) and n.id in REL:
                    try:
                        found[n.id] = ast.literal_eval(v)
                    except ValueError:
                        found[n.id] = None  # not a literal: never read as matching the base
    return {k: found.get(k) for k in REL}


def differs_from_world() -> dict:
    wd = world_defaults()
    return {k: (wd[k], v) for k, v in REL.items() if wd[k] != v}


WORLD_DEFAULTS_ARE_REL = not differs_from_world()


def assert_settings(settings: dict, where: str = "") -> None:
    """Refuse settings (a run's recorded set/override, a module's attributes) that are not the release base."""
    bad = {k: (settings.get(k), v) for k, v in REL.items()
           if (settings.get(k) if k in settings else (None if not WORLD_DEFAULTS_ARE_REL else v)) != v}
    if bad:
        raise AssertionError(f"not the release base{' (' + where + ')' if where else ''}: "
                             + ", ".join(f"{k} {a!r} != {b!r}" for k, (a, b) in bad.items()))


def assert_module(W) -> None:
    """After a spec is applied: the imported world module carries the release base."""
    assert_settings({k: getattr(W, k) for k in REL}, getattr(W, "__file__", "world"))


def check_staged(root: Path | None = None) -> list[str]:
    """Newly added whole-model diag scripts that neither import this module nor carry a BASE: line."""
    root = root or Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
    added = subprocess.check_output(["git", "diff", "--cached", "--name-only", "--diff-filter=A"],
                                    cwd=root, text=True).split()
    prefix = str(HERE.relative_to(root)) + "/diag/"
    bad = []
    for f in added:
        if not (f.startswith(prefix) and f.endswith(".py")):
            continue
        src = subprocess.check_output(["git", "show", f":{f}"], cwd=root, text=True)
        if re.search(r"^\s*(import release_base|from release_base import)", src, re.M):
            continue
        if re.search(r"^BASE:\s*\S", src, re.M):
            continue
        bad.append(f)
    return bad


if __name__ == "__main__":
    if "--check-staged" in sys.argv:
        bad = check_staged()
        for f in bad:
            print(f"release_base: {f} neither imports release_base nor states 'BASE: <why not>' in its docstring",
                  file=sys.stderr)
        sys.exit(1 if bad else 0)
    print("release base:", REL, "| harness:", HARNESS)
    print("override:", ",".join(REL_OVERRIDE))
    d = differs_from_world()
    print("world.py defaults are the release base" if not d else
          "differs from world.py defaults: " + ", ".join(f"{k} {a!r} -> {b!r}" for k, (a, b) in d.items()))
