"""
The constants registry for world.py (PROCESS section 20): constants.yaml, checked against the code.

    python3 constants_registry.py --check      exit 1 if a module-level UPPER_CASE constant assigned in world.py is
                                               missing from constants.yaml, a registered value differs from world.py's,
                                               a required field is empty, a range block is malformed or disagrees with
                                               the value, or a registered literal's pattern is gone
    python3 constants_registry.py --flags      every flagged entry, grouped by flag
    python3 constants_registry.py --worklist   constants to re-derive independently first: fitted or sourced constants
                                               read on the v8f r7 / v8g c1 stack, ranked by how many calibration rows
                                               or patterns they drive (constants.yaml `drives`, from the fit records)
    python3 constants_registry.py --summary    counts by role and by flag

Modelled on data/data_sources.py --check. world.py is parsed, never imported, so the check needs no numpy and runs no
model; OVERRIDE in the environment cannot change what it compares. Standard library + PyYAML only.
"""
from __future__ import annotations

import argparse
import ast
import collections
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "world.py")
REGISTRY = os.path.join(HERE, "constants.yaml")

ROLES = {"sourced", "fitted", "judgement", "structural"}
READ_LEVELS = {"FULL", "ABSTRACT", "SECONDARY", "NONE"}
VERDICTS = {"yes", "no", "partial", "n/a"}
STACK = {"v8f-r7", "v8g-c1"}
REQUIRED = ("name", "role", "quantity_measured", "quantity_used", "verified_by")
SOURCE_REQUIRED = ("citation", "doi", "locator", "read_level")
FIT_REQUIRED = ("target_rows", "grid", "selection_rule", "record")
RANGE_SCALES = {"linear", "log"}
RANGE_KINDS = {"judgement", "analogue", "sourced"}


def _value(src: str, node: ast.AST):
    """A literal as Python sees it (tuples as lists), else the expression's source text."""
    try:
        v = ast.literal_eval(node)
    except Exception:
        return ast.get_source_segment(src, node)
    return _lists(v)


def _lists(v):
    if isinstance(v, (tuple, list)):
        return [_lists(x) for x in v]
    if isinstance(v, dict):
        return {k: _lists(x) for k, x in v.items()}
    return v


def world_constants(path: str = WORLD) -> dict[str, tuple[object, int]]:
    """Every module-level UPPER_CASE name assigned in world.py: name -> (value, line). Later assignments win."""
    src = open(path).read()
    out: dict[str, tuple[object, int]] = {}
    for node in ast.parse(src).body:
        if not isinstance(node, (ast.Assign, ast.AnnAssign)) or node.value is None:
            continue
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        for t in targets:
            if isinstance(t, ast.Name) and t.id.isupper():
                out[t.id] = (_value(src, node.value), node.lineno)
            elif isinstance(t, ast.Tuple):
                names = [e.id if isinstance(e, ast.Name) else None for e in t.elts]
                if isinstance(node.value, ast.Tuple) and len(node.value.elts) == len(names):
                    for n, e in zip(names, node.value.elts):
                        if n and n.isupper():
                            out[n] = (_value(src, e), node.lineno)
                else:  # unpacking a call, e.g. range(6): register "<expr>[i]"
                    seg = ast.get_source_segment(src, node.value)
                    for i, n in enumerate(names):
                        if n and n.isupper():
                            out[n] = (f"{seg}[{i}]", node.lineno)
    return out


def load(path: str = REGISTRY) -> dict:
    with open(path) as f:
        return yaml.safe_load(f)


def _same(a, b) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return float(a) == float(b)
    if isinstance(a, str) and isinstance(b, str):
        return re.sub(r"\s+", " ", a).strip() == re.sub(r"\s+", " ", b).strip()
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    return False


def _empty(v) -> bool:
    return v is None or (isinstance(v, str) and not v.strip()) or (isinstance(v, (list, dict)) and not v)


def _number(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        try:
            return float(eval(v, {"__builtins__": {}}, {}))  # literal arithmetic only, e.g. "1 / 3"
        except Exception:
            return None
    return None


def check_range(name: str, e: dict, rng) -> list[str]:
    """An entry's optional `range`: the interval a search would sample it over, and where that interval came from."""
    p: list[str] = []
    if not isinstance(rng, dict):
        return [f"{name}: range must be a mapping"]
    lo, hi = rng.get("low"), rng.get("high")
    if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (lo, hi)):
        p.append(f"{name}: range.low and range.high must be numbers")
    elif lo > hi:
        p.append(f"{name}: range.low {lo} is above range.high {hi}")
    elif rng.get("scale") == "log" and lo <= 0:
        p.append(f"{name}: a log-scale range needs low > 0")
    if rng.get("scale") not in RANGE_SCALES:
        p.append(f"{name}: range.scale {rng.get('scale')!r} not in {sorted(RANGE_SCALES)}")
    if rng.get("kind") not in RANGE_KINDS:
        p.append(f"{name}: range.kind {rng.get('kind')!r} not in {sorted(RANGE_KINDS)}")
    if _empty(rng.get("basis")):
        p.append(f"{name}: range.basis is empty")
    if rng.get("kind") in ("analogue", "sourced") and not rng.get("sources"):
        p.append(f"{name}: range.kind {rng.get('kind')} needs range.sources")
    for s in rng.get("sources") or []:
        if not isinstance(s, dict) or any(_empty(s.get(k)) for k in SOURCE_REQUIRED):
            p.append(f"{name}: each range.sources entry needs {SOURCE_REQUIRED}")
        elif s.get("read_level") not in READ_LEVELS | {"PARTIAL"}:
            p.append(f"{name}: range source read_level {s.get('read_level')!r} not in {sorted(READ_LEVELS | {'PARTIAL'})}")
    for r in rng.get("rival_ranges") or []:
        if not isinstance(r, dict) or _empty(r.get("reason")) or not all(
                isinstance(r.get(k), (int, float)) for k in ("low", "high")) or r["low"] > r["high"]:
            p.append(f"{name}: each range.rival_ranges entry needs low <= high and a reason")
    v = _number(e.get("value"))
    if "off_value" in rng and v is not None and v == _number(rng["off_value"]):
        v = None  # a switch at its off value: the range is for when it is on
    if v is not None and isinstance(lo, (int, float)) and isinstance(hi, (int, float)):
        outside = not (lo <= v <= hi)
        if outside != bool(rng.get("value_outside", False)):
            p.append(f"{name}: value {'is' if outside else 'is not'} outside range [{lo}, {hi}] but range.value_outside"
                     f" says {bool(rng.get('value_outside', False))}")
        if outside and "value-outside-sourced-range" not in (e.get("flags") or []):
            p.append(f"{name}: value outside its range but no value-outside-sourced-range flag")
    return p


def check(reg: dict, world: dict) -> list[str]:
    problems: list[str] = []
    entries = reg.get("entries") or []
    seen: dict[str, dict] = {}
    for i, e in enumerate(entries):
        name = e.get("name") if isinstance(e, dict) else None
        if not name:
            problems.append(f"entry {i}: no name")
            continue
        if name in seen:
            problems.append(f"{name}: registered twice")
        seen[name] = e
    for name in world:
        if name not in seen:
            problems.append(f"{name}: assigned in world.py (line {world[name][1]}) but not in constants.yaml")
    for name, e in seen.items():
        if name not in world:
            problems.append(f"{name}: in constants.yaml but no longer assigned in world.py")
            continue
        wv, line = world[name]
        if isinstance(e.get("line"), int) and e["line"] != line:  # 4 Nov: 236 of 362 lines had drifted unchecked
            problems.append(f"{name}: registered line {e['line']} but world.py assigns it at line {line}")
        if "value" not in e:
            problems.append(f"{name}: no value")
        elif not _same(e["value"], wv):
            problems.append(f"{name}: registered value {e['value']!r} differs from world.py line {line}: {wv!r}")
        for k in REQUIRED:
            if _empty(e.get(k)):
                problems.append(f"{name}: required field '{k}' is empty")
        role = e.get("role")
        if role not in ROLES:
            problems.append(f"{name}: role {role!r} not in {sorted(ROLES)}")
        s = e.get("source")
        if not isinstance(s, dict):
            problems.append(f"{name}: source must be a mapping with {SOURCE_REQUIRED}")
        else:
            for k in SOURCE_REQUIRED:
                if _empty(s.get(k)):
                    problems.append(f"{name}: source.{k} is empty (write NONE if there is none)")
            if s.get("read_level") not in READ_LEVELS:
                problems.append(f"{name}: source.read_level {s.get('read_level')!r} not in {sorted(READ_LEVELS)}")
            if role == "sourced" and s.get("citation") in (None, "NONE"):
                problems.append(f"{name}: role sourced but source.citation is NONE")
        m = e.get("match")
        if not isinstance(m, dict) or m.get("verdict") not in VERDICTS or _empty(m.get("reason")):
            problems.append(f"{name}: match needs a verdict in {sorted(VERDICTS)} and a reason")
        elif role == "sourced" and m.get("verdict") == "n/a":
            problems.append(f"{name}: a sourced constant needs a match verdict (yes/no/partial)")
        elif m.get("verdict") in ("no", "partial") and not (e.get("flags") or []):
            problems.append(f"{name}: quantity_measured does not match quantity_used ({m['verdict']}) but no flag says so")
        if role == "fitted":
            f = e.get("fit")
            if not isinstance(f, dict):
                problems.append(f"{name}: fitted but no fit block")
            else:
                for k in FIT_REQUIRED:
                    if _empty(f.get(k)):
                        problems.append(f"{name}: fit.{k} is empty")
        if "range" in e:
            problems += check_range(name, e, e["range"])
        if not isinstance(e.get("flags", []), list):
            problems.append(f"{name}: flags must be a list")
        if not isinstance(e.get("drives", []), list):
            problems.append(f"{name}: drives must be a list")
    src = open(WORLD).read()
    for lit in reg.get("literals") or []:
        pat = lit.get("pattern")
        if not pat or not re.search(pat, src):
            problems.append(f"literal '{lit.get('name')}': pattern {pat!r} no longer found in world.py")
    return problems


def flags_report(reg: dict) -> str:
    by = collections.defaultdict(list)
    for e in reg["entries"]:
        for f in e.get("flags") or []:
            by[f].append(e)
    out = []
    for f in sorted(by, key=lambda k: (-len(by[k]), k)):
        out.append(f"## {f} ({len(by[f])})")
        for e in by[f]:
            stack = "stack" if STACK & set(e.get("configs") or []) else "off-stack"
            sv = e.get("stack_values") or {}
            val = str(e["value"])[:20] + "".join(f" [{k} {v}]" for k, v in sv.items() if not _same(v, e["value"]))
            out.append(f"  {e['name']:<16} {val[:44]:<44} {e['role']:<10} {stack}")
    return "\n".join(out)


def worklist(reg: dict) -> list[dict]:
    rows = []
    for e in reg["entries"]:
        if e.get("role") not in ("fitted", "sourced"):
            continue
        if not STACK & set(e.get("configs") or []):
            continue
        drives = e.get("drives") or []
        rows.append({"name": e["name"], "role": e["role"], "n": len(drives), "flags": e.get("flags") or [],
                     "record": (e.get("fit") or {}).get("record") or e["source"].get("locator"),
                     "verified": e.get("verified_by", "unverified")})
    rows.sort(key=lambda r: (r["verified"] != "unverified", -r["n"], -len(r["flags"]), r["name"]))
    return rows


def summary(reg: dict) -> str:
    roles = collections.Counter(e["role"] for e in reg["entries"])
    flags = collections.Counter(f for e in reg["entries"] for f in e.get("flags") or [])
    on = [e for e in reg["entries"] if STACK & set(e.get("configs") or [])]
    lines = [f"{len(reg['entries'])} entries, {len(on)} read on the v8f r7 / v8g c1 stack, "
             f"{sum(1 for e in reg['entries'] if e.get('verified_by') != 'unverified')} independently verified",
             "roles: " + ", ".join(f"{k} {v}" for k, v in roles.most_common()),
             "roles on the stack: " + ", ".join(f"{k} {v}" for k, v in collections.Counter(e['role'] for e in on).most_common()),
             "flags: " + ", ".join(f"{k} {v}" for k, v in flags.most_common())]
    return "\n".join(lines)


def reline(path: str = REGISTRY) -> int:
    """Re-sync every entry's `line` with where world.py assigns it now (text edit, so comments survive)."""
    import re
    world = world_constants()
    lines = open(path).read().split("\n")
    cur, done, n = None, set(), 0
    for i, l in enumerate(lines):
        m = re.match(r"^- name:\s*(\S+)", l)
        if m:
            cur = m.group(1)
            continue
        m = re.match(r"^(\s+)line:\s*(\d+)\s*$", l)
        if m and cur and cur not in done and cur in world:
            if int(m.group(2)) != world[cur][1]:
                lines[i] = f"{m.group(1)}line: {world[cur][1]}"
                n += 1
            done.add(cur)
    open(path, "w").write("\n".join(lines))
    return n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--flags", action="store_true")
    g.add_argument("--worklist", action="store_true")
    g.add_argument("--summary", action="store_true")
    g.add_argument("--reline", action="store_true", help="re-sync recorded lines with world.py")
    ap.add_argument("--registry", default=REGISTRY)
    a = ap.parse_args(argv)
    reg = load(a.registry)
    if a.check:
        problems = check(reg, world_constants())
        for p in problems:
            print(p)
        n = len(reg.get("entries") or [])
        print(f"constants registry: {n} entries, {len(problems)} problem(s)")
        return 1 if problems else 0
    if a.reline:
        print(f"relined {reline(a.registry)} entr(y/ies)")
        return 0
    if a.flags:
        print(flags_report(reg))
    elif a.worklist:
        print(f"{'rank':<5}{'constant':<16}{'role':<9}{'drives':>7}  flags / record")
        for i, r in enumerate(worklist(reg), 1):
            print(f"{i:<5}{r['name']:<16}{r['role']:<9}{r['n']:>7}  {', '.join(r['flags']) or '-'}")
            print(f"{'':<37}{r['record']}")
    else:
        print(summary(reg))
    return 0


if __name__ == "__main__":
    sys.exit(main())
