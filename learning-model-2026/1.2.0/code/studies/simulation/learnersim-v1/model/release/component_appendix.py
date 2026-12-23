"""
Component appendix: each mechanism record in model/mechanisms.yaml, written out in full as one table.

The release article's appendix holds every component's record: its claim, its equation with the code that carries
it, its sources by term with the level at which each was read, its rivals with their predictions, its null, its
falsification signature, its conditions and the tests run on it. This script writes that appendix from the registry
and from nothing else, so the appendix cannot say more than the registry does.

Inputs (read only):
    model/mechanisms.yaml    the records, in registry order
    model/code_anchors.yaml  each mechanism's code spans, resolved against model/world.py at build time by
                             code_anchors.resolve(); a broken anchor stops the build
    model/constants.yaml     value, role and source read level of each constant a record names in
                             certainty.support.constant_names
    model/world.py           only to resolve the anchors

Output: model/out/release/component-appendix.md

Rules:
  - A field the registry does not hold prints as "not recorded". Nothing is inferred, summarized or filled in.
  - Line numbers written inside a record's equation text are those of the world.py revision the text was written
    against, and are printed as written. The "Code" row gives the lines the record's anchors resolve to in the
    world.py that was built from, whose SHA-256 the appendix header prints.
  - A cell whose text names a held-out statistic (checks/sealed-keys.json) prints as sealed_keys.WITHHELD, as the
    explorer does: a held-out statistic's value never enters this repository (D0047), and a record's prose can carry
    numbers beside the name that the sealed-value check cannot tell from its value.
  - Deterministic: registry order, no dates or timestamps, inputs identified by content hash. Two builds from the
    same inputs are byte-identical.

    python3 model/release/component_appendix.py            write the appendix
    python3 model/release/component_appendix.py --check    exit 1 if the committed appendix differs from a fresh build
    python3 model/release/component_appendix.py --gaps     list records missing a field the appendix needs

Standard library and PyYAML. Reads no data and nothing unpublished.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

import yaml

MODEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODEL))
import code_anchors  # noqa: E402

sys.path.insert(0, str(MODEL.parent / "checks"))
import sealed_keys  # noqa: E402

MECH = MODEL / "mechanisms.yaml"
ANCHORS = MODEL / "code_anchors.yaml"
CONSTANTS = MODEL / "constants.yaml"
WORLD = MODEL / "world.py"
OUT = MODEL / "out" / "release" / "component-appendix.md"

NR = "not recorded"
CONDITION_KEYS = [
    ("assessment_support", "assessment support"),
    ("performance_regime", "performance regime"),
    ("measurement_assumptions", "measurement assumptions"),
    ("temporal_scope", "temporal scope"),
    ("population_context", "population and context"),
    ("claim_support", "claim support"),
]


def cell(v) -> str:
    """One Markdown table cell from a registry value: one line, pipes and markup characters escaped."""
    if v is None or (isinstance(v, (str, list, dict)) and not v):
        return NR
    if isinstance(v, dict):
        v = "; ".join(f"{k}: {cell(x)}" for k, x in v.items())
    elif isinstance(v, list):
        v = "; ".join(cell(x) for x in v)
    s = " ".join(str(v).split())
    for a, b in (("\\", "\\\\"), ("|", "\\|"), ("*", "\\*"), ("<", "&lt;"), (">", "&gt;"), ("`", "\\`")):
        s = s.replace(a, b)
    return s


def sealed(s: str) -> str:
    """A rendered cell, or the withheld notice when it names a held-out statistic (D0047)."""
    return sealed_keys.WITHHELD if sealed_keys.names_sealed(s) else s


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load():
    mechs = yaml.safe_load(MECH.read_text())["mechanisms"]
    anchors = yaml.safe_load(ANCHORS.read_text())["mechanisms"]
    spans = code_anchors.resolve(WORLD.read_text(), anchors)
    consts = {c["name"]: c for c in yaml.safe_load(CONSTANTS.read_text())["entries"]}
    return mechs, anchors, spans, consts


def code_row(mid, anchors, spans):
    if mid not in anchors or not anchors[mid]:
        return NR
    return "; ".join(f"model/world.py {a}-{b} ({s['fn']})" if a != b else f"model/world.py {a} ({s['fn']})"
                     for s, (a, b) in zip(anchors[mid], spans[mid]))


def constant_row(names, consts):
    if not names:
        return NR
    out = []
    for n in names:
        c = consts.get(n)
        if c is None:
            out.append(f"{n}: not in constants.yaml")
            continue
        rl = (c.get("source") or {}).get("read_level") or NR
        out.append(f"{n} = {c.get('value', NR)} ({c.get('role') or NR}; source read {rl})")
    return out


def rival_rows(r):
    name = r.get("id") or r.get("name") or NR
    rows = [(f"Rival: {name}", r.get("mechanism"))]
    preds = []
    for p in r.get("predictions") or []:
        preds.append(f"against {p.get('vs', NR)} ({p.get('kind', NR)}): {p.get('statement', NR)}")
    if r.get("discriminating_prediction"):
        preds.append(r["discriminating_prediction"])
    rows.append(("prediction", preds))
    if r.get("discriminating_targets"):
        rows.append(("discriminating targets", r["discriminating_targets"]))
    rows.append(("falsification signature", r.get("falsification_signature")))
    return rows


def tests_row(t):
    if isinstance(t, dict):
        return f"{t.get('date', NR)}, {t.get('id', NR)}: {t.get('result', NR)}"
    return t


def record(m, anchors, spans, consts):
    c = m.get("certainty") or {}
    rows = [
        ("Status", m.get("status")),
        ("Claim", m.get("claim")),
        ("Equation", c.get("equation")),
        ("Code", code_row(m["id"], anchors, spans)),
        ("Constants", constant_row((c.get("support") or {}).get("constant_names"), consts)),
    ]
    srcs = c.get("sources") or []
    if not srcs:
        rows.append(("Source", None))
    for s in srcs:
        rows.append((f"Source: {s.get('term') or NR}", f"{s.get('source') or NR} (read: {s.get('read_level') or NR})"))
    rivals = m.get("rivals") or []
    if not rivals:
        rows.append(("Rival", None))
    for r in rivals:
        rows.extend(rival_rows(r))
    rows += [
        ("Null model", c.get("null_model")),
        ("Null signature", c.get("null_signature")),
        ("Falsification signature", c.get("falsification_signature")),
    ]
    cond = c.get("conditions") or {}
    for k, label in CONDITION_KEYS:
        rows.append((f"Condition: {label}", cond.get(k)))
    tests = m.get("tests_run") or []
    if not tests:
        rows.append(("Test run", None))
    for t in tests:
        rows.append(("Test run", tests_row(t)))
    if c.get("data_tests"):
        rows.append(("Data tests", c["data_tests"]))
    rows.append(("Validation rung", c.get("rung")))
    for e in c.get("rung_evidence") or []:
        rows.append((f"Rung {e.get('rung', NR)} evidence", e.get("evidence")))
    rows.append(("Rung blockers", c.get("rung_blockers")))

    title = m.get("title")
    head = f"### {m['id']}" + (f": {cell(title)}" if title else "")
    lines = [head, "", "| Field | Entry |", "| --- | --- |"]
    lines += [f"| {cell(k)} | {sealed(cell(v))} |" for k, v in rows]
    return "\n".join(lines) + "\n"


def gaps(mechs, anchors):
    """[(id, missing field)] for fields the appendix's columns need."""
    out = []
    for m in mechs:
        c = m.get("certainty") or {}
        need = {"claim": m.get("claim"), "certainty.equation": c.get("equation"),
                "certainty.sources": c.get("sources"), "rivals": m.get("rivals"),
                "certainty.null_model": c.get("null_model"),
                "certainty.falsification_signature": c.get("falsification_signature"),
                "tests_run": m.get("tests_run"), "code anchors": anchors.get(m["id"])}
        out += [(m["id"], k) for k, v in need.items() if not v]
        for k, _ in CONDITION_KEYS:
            if not (c.get("conditions") or {}).get(k):
                out.append((m["id"], f"certainty.conditions.{k}"))
        for i, s in enumerate(c.get("sources") or []):
            for k in ("term", "source", "read_level"):
                if not s.get(k):
                    out.append((m["id"], f"certainty.sources[{i}].{k}"))
        for i, r in enumerate(m.get("rivals") or []):
            if not (r.get("id") or r.get("name")):
                out.append((m["id"], f"rivals[{i}].id"))
            if not r.get("mechanism"):
                out.append((m["id"], f"rivals[{i}].mechanism"))
            if not (r.get("predictions") or r.get("discriminating_prediction")):
                out.append((m["id"], f"rivals[{i}] ({r.get('id') or r.get('name')}).prediction"))
    return out


def build() -> str:
    mechs, anchors, spans, consts = load()
    head = [
        "# Process-model appendix",
        "",
        "Generated by `model/release/component_appendix.py` from the mechanism registry; do not edit by hand.",
        "",
        "Inputs (SHA-256):",
        "",
    ]
    for p in (MECH, ANCHORS, CONSTANTS, WORLD):
        head.append(f"- `model/{p.name}` {sha(p)}")
    head += [
        "",
        f"{len(mechs)} process models (what the code calls mechanisms), in registry order, each with its entry in full: "
        "the entry in the model's "
        "registry giving its equation, sources, rival explanations and how far it has been tested. A field the "
        "registry does not hold reads "
        f"\"{NR}\". Line numbers inside an equation are those of the code revision the equation was written "
        "against; the Code row gives the lines its anchors resolve to in the `model/world.py` above. Paths in a "
        "process model's entry are relative to the repository root, except those beginning `out/`, `traces/` or `reviews/`, "
        "which are relative to `model/`. Read levels are printed as the registry records them (FULL, ABSTRACT, "
        "SECONDARY or NONE, given per source where a term has several).",
        "",
        "| Process model | Status | Validation rung |",
        "| --- | --- | --- |",
    ]
    for m in mechs:
        head.append(f"| {cell(m['id'])} | {cell(m.get('status'))} | {cell((m.get('certainty') or {}).get('rung'))} |")
    body = [record(m, anchors, spans, consts) for m in mechs]
    return "\n".join(head) + "\n\n" + "\n".join(body)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true")
    g.add_argument("--gaps", action="store_true")
    a = ap.parse_args(argv)
    if a.gaps:
        mechs, anchors, _, _ = load()
        for mid, f in gaps(mechs, anchors):
            print(f"{mid}\t{f}")
        return 0
    text = build()
    if a.check:
        if not OUT.exists() or OUT.read_text() != text:
            print(f"{OUT.relative_to(MODEL.parent)} is stale: run python3 model/release/component_appendix.py",
                  file=sys.stderr)
            return 1
        print(f"{OUT.relative_to(MODEL.parent)} matches a fresh build")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(MODEL.parent)} ({text.count(chr(10))} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
