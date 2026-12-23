"""The held-out budget (PROCESS 39): simulator seeds and real corpora, read from one checked registry.

The registry is studies/simulation/whole-model/holdout.yaml (10 Nov 2026). Before it, the seed ledger and the held-out
corpus ledger lived in a one-time handoff (whole-model HANDOFF.md, 2 Nov), and the corpus state was kept in three places
that disagreed: that table, the SPENT/HELD_OUT literals in shared/semisynth.py, and the notes in data/data-sources.json.
semisynth.py now derives its lists from here, data/data_sources.py --check validates the cross-references, and the
unpinned flight loaders `require` the state they rely on before they read.

    python3 shared/holdout.py --check     exit 1 on a problem
    python3 shared/holdout.py             the budget as a table

What --check holds to: closed state vocabularies; seed ranges contiguous from 0, non-overlapping, one open range last;
every evidence path exists; every `source` is a data/data-sources.json id; file stems unique; and every seed a
whole-model script names in a COUNTED_SEEDS or SEALED_SEEDS constant lies in a range that records a use (not `free`), so
a counted test on new seeds cannot be written without the ledger saying so.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WM = ROOT / "studies/simulation/whole-model"
REGISTRY = WM / "holdout.yaml"
SEED_STATES = {"spent", "burned", "reserved", "named", "free", "not-established"}
CORPUS_STATES = {"untouched", "reserved", "spent", "not-established"}


class HoldoutError(RuntimeError):
    """A corpus or part is not in the state the caller relies on."""


def load(path: Path = REGISTRY) -> dict:
    return yaml.safe_load(Path(path).read_text())


def _states(c: dict) -> list[str]:
    return [p["state"] for p in c.get("parts", [])] or [c["state"]]


def corpus(cid: str, reg: dict | None = None) -> dict:
    """The record whose `id` or `source` (a data-sources.json id) is cid."""
    for c in (reg or load())["corpora"]:
        if cid in (c["id"], c.get("source")):
            return c
    raise HoldoutError(f"{cid!r} is not in the held-out budget ({REGISTRY.relative_to(ROOT)})")


def require(cid: str, part: str | None = None, state: str | None = None) -> dict:
    """Raise unless corpus cid (and its part) is registered and, if state is given, in that state. Returns the record."""
    c = corpus(cid)
    rec = c
    if part is not None:
        rec = next((p for p in c.get("parts", []) if p["part"] == part), None)
        if rec is None:
            raise HoldoutError(f"{cid} has no part {part!r} in the held-out budget")
    if state is not None and rec["state"] != state:
        raise HoldoutError(f"{cid}{' part ' + part if part else ''} is {rec['state']!r} in the held-out budget, "
                           f"not {state!r} (PROCESS 39)")
    return rec


def spent_sources(reg: dict | None = None) -> dict[str, str]:
    """data-sources id -> note, for corpora spent whole (every part spent): outcomes may be read to fit a generator."""
    out = {}
    for c in (reg or load())["corpora"]:
        if c.get("source") and all(s == "spent" for s in _states(c)):
            out[c["source"]] = f"spent by {c.get('by') or ', '.join(p.get('by', '') for p in c.get('parts', []))}" + (
                f" ({c['ref']})" if c.get("ref") else "")
    return out


def held_out_stems(reg: dict | None = None) -> dict[str, str]:
    """file stem -> label, for corpora with any part not spent: refused by name for outcomes (and, by default, structure)."""
    return {c["file_stem"]: c.get("label", c["id"]) for c in (reg or load())["corpora"]
            if c.get("file_stem") and any(s != "spent" for s in _states(c))}


def seed_state(seed: int, reg: dict | None = None) -> dict:
    for r in (reg or load())["seeds"]["ranges"]:
        if r["first"] <= seed and (r["last"] is None or seed <= r["last"]):
            return r
    raise HoldoutError(f"seed {seed} is in no range")


def _exists(p: str) -> bool:
    return (WM / p).exists() or (ROOT / p).exists()


def seeds_named_in_code() -> dict[int, list[str]]:
    """Seeds in COUNTED_SEEDS / SEALED_SEEDS constants of whole-model scripts (top level and traces/)."""
    rx = re.compile(r"^(?:COUNTED_SEEDS|SEALED_SEEDS)\s*=\s*[\[(]([0-9,\s]+)[\])]", re.M)
    out: dict[int, list[str]] = {}
    for f in sorted(list(WM.glob("*.py")) + list(WM.glob("traces/*.py"))):
        for m in rx.finditer(f.read_text(errors="ignore")):
            for s in re.findall(r"\d+", m.group(1)):
                out.setdefault(int(s), []).append(str(f.relative_to(WM)))
    return out


def check(reg: dict | None = None) -> list[str]:
    reg = reg or load()
    probs = []
    rs = reg["seeds"]["ranges"]
    nxt = 0
    for i, r in enumerate(rs):
        if r["state"] not in SEED_STATES:
            probs.append(f"seeds {r['first']}-{r['last']}: unknown state {r['state']!r}")
        if r["first"] != nxt:
            probs.append(f"seeds: range starting {r['first']} should start at {nxt} (gap or overlap)")
        if r["last"] is None:
            if i != len(rs) - 1:
                probs.append("seeds: only the last range may be open (last: null)")
            nxt = None
        else:
            if r["last"] < r["first"]:
                probs.append(f"seeds {r['first']}-{r['last']}: last before first")
            nxt = r["last"] + 1
        for e in r.get("evidence", []):
            if not _exists(e):
                probs.append(f"seeds {r['first']}-{r['last']}: evidence {e} does not exist")
    if rs and rs[-1]["last"] is not None:
        probs.append("seeds: the last range must be open (last: null), so every seed has a state")
    for s, files in sorted(seeds_named_in_code().items()):
        try:
            st = seed_state(s, reg)["state"]
        except HoldoutError as e:
            probs.append(str(e))
            continue
        if st == "free":
            probs.append(f"seed {s} is named as counted or sealed in {', '.join(files)} but the ledger says free")
    try:
        sources = {s["id"] for s in json.loads((ROOT / "data/data-sources.json").read_text())["sources"]}
    except (OSError, ValueError):
        sources = None
    stems, ids = set(), set()
    for c in reg["corpora"]:
        if c["id"] in ids:
            probs.append(f"corpus {c['id']}: duplicate id")
        ids.add(c["id"])
        for st in _states(c):
            if st not in CORPUS_STATES:
                probs.append(f"corpus {c['id']}: unknown state {st!r}")
        if c.get("parts") and "state" in c:
            probs.append(f"corpus {c['id']}: state is given per part; drop the corpus-level state")
        if c.get("source") and sources is not None and c["source"] not in sources:
            probs.append(f"corpus {c['id']}: source {c['source']!r} is not a data/data-sources.json id")
        if c.get("file_stem"):
            if c["file_stem"] in stems:
                probs.append(f"corpus {c['id']}: file stem {c['file_stem']} is listed twice")
            stems.add(c["file_stem"])
        for rec in [c] + c.get("parts", []):
            for e in rec.get("evidence", []):
                if not _exists(e):
                    probs.append(f"corpus {c['id']}: evidence {e} does not exist")
            if rec.get("sealed") and rec.get("state") != "reserved":
                probs.append(f"corpus {c['id']}: a sealed part must be reserved")
    return probs


def table(reg: dict | None = None) -> str:
    reg = reg or load()
    L = ["seeds (" + reg["seeds"]["namespace"].split(" (")[0] + ")"]
    for r in reg["seeds"]["ranges"]:
        span = f"{r['first']}-{r['last']}" if r["last"] is not None else f"{r['first']}+"
        L.append(f"  {span:8s} {r['state']:15s} {r['use']}")
    L.append("corpora")
    for c in reg["corpora"]:
        if c.get("parts"):
            for p in c["parts"]:
                L.append(f"  {c['id'] + ' ' + p['part']:15s} {p['state'] + (' (sealed)' if p.get('sealed') else ''):17s} "
                         f"{p.get('by', '')}")
        else:
            L.append(f"  {c['id']:15s} {c['state']:17s} {c.get('by', '')}")
    return "\n".join(L)


if __name__ == "__main__":
    if "--check" in sys.argv:
        p = check()
        for x in p:
            print(f"  FAIL  {x}")
        print(f"held-out budget: {len(load()['seeds']['ranges'])} seed ranges, {len(load()['corpora'])} corpora; "
              f"{len(p)} problem(s)")
        sys.exit(1 if p else 0)
    print(table())
