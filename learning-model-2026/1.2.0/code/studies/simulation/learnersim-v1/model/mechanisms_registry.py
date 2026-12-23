"""
The model map (PLAYBOOK §5b): a certainty record per mechanism in mechanisms.yaml, checked and rolled up.

Each mechanism entry carries `certainty:` with
  equation, sources (term, source, read_level), null_model, conditions (the five §5b keys plus claim_support: state,
  performance or both, with D, C and lag), construct_coverage (facets observed / represented / externally validated,
  or `unspecified`), support (constants by constants.yaml role; tier direct | inferred | insufficient; basis),
  rung (none | C0..C6), rung_evidence (one entry per rung reached: paths or decision ids), rung_blockers,
  performance (held-out targets, passing, misses with their level), influence (targets_depending and where the count
  came from), prerequisite_of (observation-measurement and state-estimation only), suspected_causes, next_step
  (action, rung_it_reaches, horizon now | weeks | months | years, needs_people), focus_score and its inputs.

  focus = influence x max(0, 5 - rung) x open misses, rung none counted as -1 (distance 6). Influence is the number of
  targets.yaml keys the mechanism's ablation moves by |z| >= 3 (out/discrimination-v2/result-fixed.json, or a named trace), or, with no
  ablation, the targets its harness reads; for the two prerequisite mechanisms it is the number of performance-claim
  targets (PLAYBOOK §5b, "A state claim is not a performance claim"), and their held-out targets are the held-out
  performance-claim targets. Open misses are its held-out targets whose pattern is not carried on the registration the
  misses are judged on: out/ledger/pattern-status.json (cleanup, 10 Nov 2026), the base-s2 pattern table
  (seeds 0-4) frozen from a working note not in this repository with its provenance. --check, --compute and --export read only that file;
  the next registration replaces it with its own table.

    python3 mechanisms_registry.py --check     exit 1 on a problem: fewer than two rivals or no null; a rung claimed
                                               without evidence for it and every rung below (paths must exist,
                                               decision ids must be in the earlier decision log (not in this repository)); a conditions key
                                               missing; no next_step or a horizon outside the four; a target named that
                                               is not in targets.yaml; a constant named that is not in constants.yaml or
                                               role counts that differ from it; a focus score that differs from its
                                               inputs; computed performance or influence that differ from the files;
                                               validation_levels not {isolated, subsystem, integrated} rungs, integrated
                                               not the certainty rung, an isolated or subsystem rung above none without
                                               isolation.harness exists, a harness outside exists | planned | none, or
                                               an isolation block or bus inputs that differ from out/ledger/subsystems.json
                                               (python3 subsystems.py --export, then --write-yaml; without
                                               the private band file a block resting on held-out statistics'
                                               ablation z is SEALED and its block_without_held_out is checked,
                                               D0069); an
                                               isolation.rung_evidence entry whose rung, evidence or target_row differ
                                               from the record, or a rung judged against a provisional or
                                               diagnostic row and not marked provisional: true, or marked so when the
                                               row is neither (tests: python3 test_mechanisms_registry.py)
    python3 mechanisms_registry.py --export    out/ledger/model-map.json: mechanisms, mechanism-target links,
                                               mechanism-item links, per-target claim type and aggregation, the
                                               coverage matrix and the model's mastery readouts
    python3 mechanisms_registry.py --compute   print the computed fields (performance, influence, support counts,
                                               focus) for every mechanism, as JSON, for writing into mechanisms.yaml
    python3 mechanisms_registry.py --freeze-pattern-status
                                               write out/ledger/pattern-status.json from a working note not in this repository (once, 10
                                               Nov 2026; the only command that reads the archive); refuses to
                                               overwrite a file whose table differs

Standard library, PyYAML. Nothing here reads anything unpublished.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

import layout  # noqa: E402  (model/layout.py: where things sit in this repository)
import targets_files  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = layout.repo(HERE)
MECH = HERE / "mechanisms.yaml"
CONSTANTS = HERE / "constants.yaml"
DISCRIM = HERE / "out" / "discrimination-v2" / "result-fixed.json"  # the landed and fixed arms (was out/discrimination-v2/result-fixed.json, 2 Nov)
STATUS = HERE / "archive" / "STATUS.md"  # retired 10 Nov; read only by --freeze-pattern-status
PATTERN_STATUS = HERE / "out" / "ledger" / "pattern-status.json"  # the registry source for open misses (cleanup)
BASIS = ("out/ledger/pattern-status.json (base-s2 pattern table frozen from a working note not in this repository, seeds 0-4; "
         "carried = passes >= 3 of 5)")
# The string mechanisms.yaml's computed performance blocks carried before the registry source (10 Nov 2026). --check
# accepts it in place of BASIS, and only it, until mechanisms.yaml is next edited (a simulator agent held it when the
# source changed); it reports how many mechanisms still carry it.
LEGACY_BASIS = "STATUS.md pattern table (base-s2, seeds 0-4; carried = passes >= 3 of 5)"
FLAGS = HERE / "reviews" / "mapping-fill" / "FLAGS.yaml"
# Passes voided by a decision after pattern-status.json was frozen: the frozen table still reads the pattern carried, but
# the band it was carried under is withdrawn, so the target counts as a miss at the level the decision names.
import sealed_bands as _SB  # held-out bands are read from a private file (D0068)
VOIDED_PASSES = _SB.restore("model/mechanisms_registry.py:VOIDED_PASSES", {
    "AT4_r": ("target", "passed only under the retired band [N, N]; staged band [N, N] is a cross-sectional "
                        "level r, harness a 2-year prior-independent forward accumulation ("
                        "out/audit/at4r-miss-audit-2026-11-12.md); comparison voided"),
})
ITEMS = HERE / "out" / "ledger" / "items.ndjson"
DECISIONS = layout.repo(HERE) / "decisions"   # the decision log: one D-record per file (decisions/README.md)
RESTATED = {"an earlier decision", "a literature note"}   # pointers the move restated: what they named is not here (D0019)
PROVISIONAL_RULE = "D0019"         # the provisional-rung rule, cited by every provisional rung
EXPORT = HERE / "out" / "ledger" / "model-map.json"
SUBSYSTEMS = HERE / "out" / "ledger" / "subsystems.json"
LEVELS = ("isolated", "subsystem", "integrated")
HARNESS = {"exists", "planned", "none"}

RUNGS = ["none", "C0", "C1", "C2", "C3", "C4", "C5", "C6"]
CONDITION_KEYS = ("assessment_support", "performance_regime", "measurement_assumptions", "temporal_scope",
                  "population_context", "claim_support")
HORIZONS = {"now", "weeks", "months", "years"}
TIERS = {"direct", "inferred", "insufficient"}
ROLES = ("sourced", "fitted", "judgement", "structural")
PREREQUISITES = ("observation-measurement", "state-estimation")

# Claim type per target (PLAYBOOK §5b): performance when the harness statistic includes an observed score, response or
# logged behaviour; state when it reads only latent variables; unspecified when targets.yaml does not say what the
# harness computes. Read from targets.yaml harness.statistic (4 Nov 2026); never from the key's name alone.
# For every performance target the observation model between state and score is not validated (`no`), since
# observation-measurement is at C2 and validated for no task distribution or context.
LATENT_AND_OBSERVED = {
    "AT3_quit": "latent mindset vs observed quitting", "AT4_r": "latent mindset vs an observed test",
    "B1_test": "latent belonging vs an observed test", "G2_partial": "true gaming state vs an observed test",
    "G3_pap": "observed gaming rate vs latent goal", "G4_map": "latent goal vs observed harvesting",
    "G4_wa": "latent goal vs observed harvesting", "NWa_r": "latent capacity vs observed search",
    "V8E_ach_to_value": "observed test predicting latent value", "V8E_r_value_pre": "latent value readout vs an observed test",
}
PERFORMANCE = {
    "AT5_d", "D1_interactivity", "D1_trap", "G4_skip", "H1_bottom_1101b", "H1_top_1101b", "IL1_d1", "KPa_intuitive",
    "KPg_gap", "LA_diff", "LA_r", "LC_rho", "LF_rt", "M4_density", "N2_bottom", "NWi_wicked", "P10_spurt",
    "P10_var_ratio", "P1_gain_1101b", "P1_share_1101b", "P3_d10", "P4_expert", "P4_novice", "P7_level_ratio",
    "P8_pre_gain", "P8_pre_post", "RF1_d", "TF_ratio", "TG_routine", "TK_trap", "Z3_increase", *LATENT_AND_OBSERVED,
    # staged for the next registration: iAFM fitted to logged first attempts
    "IAFM_theta", "IAFM_theta_below_mastery", "IAFM_delta", "IAFM_delta_positive",
}
STATE = _SB.restore("model/mechanisms_registry.py:STATE", {
    "AT1_d": ("weighted-average", "mean over the learner's sampled attributions (fixed weights 2 / 1 / N)"),
    "AT3_beta": ("unspecified", "one domain-level latent per learner; no component aggregation"),
    "V8E_stab_value": ("unspecified", "one domain-level latent per learner; no component aggregation"),
    "P2-SC": ("unspecified", "one domain-level latent per learner; no component aggregation"),
})

# The model's mastery readouts and the aggregation each uses (a definition, not a result; PLAYBOOK §5b, "An aggregate
# criterion is a claim definition, not a model result"). Lines in world.py as of 4 Nov 2026.
READOUTS = [
    {"readout": "known state", "where": "world.py 1174-1176", "aggregation": "minimum-essential",
     "definition": "per component: sigmoid(KN_K (theta/L - AUTOMATED .75)); no claim combines components"},
    {"readout": "automated component", "where": "world.py 1437-1448", "aggregation": "minimum-essential",
     "definition": "per component: theta/L > .75"},
    {"readout": "chunk readiness", "where": "world.py 1455-1458", "aggregation": "minimum-essential",
     "definition": "min over the hyperedge's components of theta/L, over CHUNK_LEVEL"},
    {"readout": "chunk formed", "where": "world.py 1826-1829", "aggregation": "task-specific",
     "definition": "pK >= .5 on the hyperedge"},
    {"readout": "attainment carried to a new cycle", "where": "world.py 2214", "aggregation": "weighted-average",
     "definition": "mean theta/L over the taught components (equal weights)"},
    {"readout": "level for friendship and middle-school sorting", "where": "world.py 2184, 2247",
     "aggregation": "weighted-average", "definition": "mean theta/L over all 48 components"},
    {"readout": "prior level in a domain", "where": "world.py 1249-1251", "aggregation": "weighted-average",
     "definition": "mean theta over the domain's components, standardised"},
]


def decision_ids() -> set:
    """The ids of the decision log's records (decisions/D0001-....md and on)."""
    return {p.name[:5] for p in DECISIONS.glob("D[0-9][0-9][0-9][0-9]-*.md")}


def load_yaml(p):
    return yaml.safe_load(p.open())


def rung_num(r):
    return RUNGS.index(r) - 1


def targets():
    return {e["key"]: e for e in targets_files.load(HERE)["entries"]}


def constants():
    return {e["name"]: e for e in load_yaml(CONSTANTS)["entries"]}


def status_table():
    """Pattern -> (state, base passes) parsed from a working note not in this repository's pattern table. Used only to freeze the registry
    source; nothing else reads the archive."""
    out = {}
    for line in STATUS.read_text().splitlines():
        m = re.match(r"\| ([A-Za-z0-9-]+) \| ([a-z ,/]+) \| (\d)/5 \|", line)
        if m:
            out[m.group(1)] = (m.group(2).strip(), int(m.group(3)))
    return out


def freeze_pattern_status():
    """Write out/ledger/pattern-status.json from a working note not in this repository, with its provenance. Refuses to replace a file whose
    table differs: a new registration writes its own table and provenance instead."""
    import subprocess
    table = status_table()
    commit = subprocess.run(["git", "log", "-1", "--format=%H", "--", str(STATUS)], cwd=HERE, capture_output=True,
                            text=True).stdout.strip() or "unknown"
    rec = {"about": "Pattern state on the registration mechanisms_registry.py judges open misses on (PLAYBOOK §5b): the "
                    "base-s2 pattern table, frozen. Written by `mechanisms_registry.py --freeze-pattern-status`; the next "
                    "registration replaces it with its own table and provenance.",
           "registration": "base-s2 (world defaults with the deciding harnesses, re-run after S1 and S2, 2 Nov 2026)",
           "seeds": [0, 1, 2, 3, 4],
           "rule": "carried = passes >= 3 of 5 (states starting 'carried'); every other state is an open miss",
           "built_by": "a working note not in this repository, 4 Nov 2026 (before graded counting); never regenerated",
           "frozen_from": {"path": (layout.MODEL_REL + '/archive/STATUS.md'), "commit": commit},
           "patterns": {k: {"state": s, "base_passes": n} for k, (s, n) in sorted(table.items())}}
    if PATTERN_STATUS.exists():
        old = json.load(PATTERN_STATUS.open())
        if old.get("patterns") != rec["patterns"]:
            sys.exit(f"{PATTERN_STATUS.name} exists with a different table: not overwritten")
        rec["frozen_from"] = old.get("frozen_from", rec["frozen_from"])
    PATTERN_STATUS.write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    return PATTERN_STATUS


def pattern_status():
    """Pattern -> state on the judged registration, from the registry source out/ledger/pattern-status.json."""
    return {k: v["state"] for k, v in json.load(PATTERN_STATUS.open())["patterns"].items()}


def flags():
    out = {}
    for f in load_yaml(FLAGS)["flags"]:
        lvl = "harness" if re.search(r"harness|estimand", f["problem"], re.I) else "target"
        out.setdefault(f["key"], (lvl, f["problem"].split(".")[0][:160]))
    return out


def moved_by(ablation, T):
    """Targets.yaml keys moved |z| >= 3 by an ablation: a key of out/discrimination-v2/result-fixed.json, or a trace file."""
    if ablation.endswith((".txt", ".md")):
        p = HERE / ablation
        keys = set()
        for line in p.read_text().splitlines():
            m = re.match(r"\s+(\S+)\s+\S+ -> \S+ \(([\d.]+|\[sealed\]) SD\)( moved)?", line)
            # a held-out row's z is sealed (D0069); whether it moved stays written, as in the z map's `moved` lists
            if m and (m.group(3) if m.group(2) == "[sealed]" else float(m.group(2)) >= 3):
                keys.add(m.group(1))
        return sorted(k for k in keys if k in T)
    return sorted(k for k in json.load(DISCRIM.open())["moved"][ablation] if k in T)


def claim_type(key):
    if key in PERFORMANCE:
        return "performance"
    if key in STATE:
        return "state"
    return "unspecified"


def staged(e) -> bool:
    """A target registered for the next registration (targets.yaml `effective: next-registration`): named in reads,
    but neither a held-out test, a miss nor influence until the registration scores it."""
    return e.get("effective") == "next-registration"


def compute(m, T, C, PS, FL, all_mechs):
    c = m["certainty"]
    inputs = c.get("inputs", {})
    abl = inputs.get("ablations", [])
    reads = [k for k in inputs.get("reads", []) if not (k in T and staged(T[k]))]
    moved = sorted({k for a in abl for k in moved_by(a, T)})
    if m["id"] in PREREQUISITES:
        dependants = sorted(k for k in T if claim_type(k) == "performance" and not staged(T[k]))
        dep_mechs = sorted(x["id"] for x in all_mechs if x["id"] not in PREREQUISITES
                           and str(x["certainty"]["conditions"]["claim_support"]).startswith(("performance", "both", "mixed")))
        influence = {"targets_depending": len(dependants), "from": "prerequisite of every performance-claim target "
                     "(PLAYBOOK §5b); claim types from mechanisms_registry.PERFORMANCE",
                     "mechanisms_depending": len(dep_mechs)}
        prereq = {"targets": dependants, "mechanisms": dep_mechs}
    elif abl:
        influence = {"targets_depending": len(moved), "from": ", ".join(
            f"out/discrimination-v2/result-fixed.json {a}" if not a.endswith((".txt", ".md")) else a for a in abl) + " (|z| >= 3)"}
        prereq = None
    else:
        influence = {"targets_depending": len(reads), "from": "harness reads (no ablation)"}
        prereq = None
    held = sorted({k for k in moved + reads if T[k]["role"] == "held-out"})
    if prereq:  # a performance claim cannot reach C5 without these two (PLAYBOOK §5b): its held-out rows are theirs
        held = sorted(k for k in prereq["targets"] if T[k]["role"] == "held-out")
    misses, passing = [], []
    for k in held:
        st = PS.get(T[k]["pattern"], "unspecified")
        if k in VOIDED_PASSES:
            lvl, note = VOIDED_PASSES[k]
            misses.append({"target": k, "level": lvl, "note": f"pattern {T[k]['pattern']} {st}, pass voided; {note}"})
        elif st.startswith("carried"):
            passing.append(k)
        else:
            lvl, note = FL.get(k, ("unspecified", ""))
            misses.append({"target": k, "level": lvl, "note": f"pattern {T[k]['pattern']} {st}" + (f"; {note}" if note else "")})
    perf = {"held_out_targets": held, "passing": len(passing), "passing_targets": passing, "misses": misses,
            "basis": BASIS}
    names = c.get("support", {}).get("constant_names", [])
    counts = {r: sum(1 for n in names if n in C and C[n]["role"] == r) for r in ROLES}
    rn = rung_num(c["rung"])
    dist = max(0, 5 - rn)
    focus = influence["targets_depending"] * dist * len(misses)
    return {"performance": perf, "influence": influence, "prerequisite_of": prereq, "constants": counts,
            "focus_score": focus, "focus_inputs": {"influence": influence["targets_depending"], "distance_to_C5": dist,
                                                   "open_misses": len(misses)}}


def path_ok(p):
    p = p.split(" ")[0]
    return (HERE / p).exists() or (ROOT / p).exists()


PLAN_KINDS = {"mechanism", "build", "source", "decision", "limit"}
PLAN_DONE = {"mechanism": "adopted", "build": "built", "source": "read", "decision": "adopted", "limit": "disclosed"}


def world_switches():
    """Module-level integer or float switches in world.py, by name (literal assignments only)."""
    out = {}
    for line in (HERE / "world.py").read_text().splitlines():
        mm = re.match(r"([A-Z][A-Z0-9_]*)\s*=\s*(-?[0-9.]+)\b", line)
        if mm:
            out[mm.group(1)] = float(mm.group(2))
    return out


def check_planned(M, decisions):
    """planned_changes: a switch may not be on while a piece it needs is open (David, 21 Nov 2026)."""
    probs, W = [], world_switches()
    for m in M:
        for ch in m.get("planned_changes") or []:
            cid = f"{m['id']}/{ch.get('id')}"
            reqs = ch.get("requires") or []
            open_ = []
            for r in reqs:
                k = r.get("kind")
                if k not in PLAN_KINDS or not r.get("id") or not r.get("what"):
                    probs.append(f"{cid}: requirement {r.get('id')!r} needs id, what and a kind in {sorted(PLAN_KINDS)}")
                    continue
                done = PLAN_DONE[k]
                if r.get("status") not in ("open", done):
                    probs.append(f"{cid}/{r['id']}: status {r.get('status')!r} is not open or {done}")
                if r.get("status") == done:
                    ev = r.get("evidence") or []
                    if not ev:
                        probs.append(f"{cid}/{r['id']}: {done} with no evidence")
                    for e in ev:
                        if re.fullmatch(r"D\d{4}", e):
                            if e not in decisions:
                                probs.append(f"{cid}/{r['id']}: evidence {e} is not in the decision log")
                        elif e not in RESTATED and not path_ok(e):
                            probs.append(f"{cid}/{r['id']}: evidence path {e} does not exist")
                else:
                    open_.append(r["id"])
            for sw in ch.get("switches") or []:
                if sw in W and W[sw] != 0 and open_:
                    probs.append(f"{cid}: {sw} is on in world.py while {', '.join(open_)} are open")
            for w in ch.get("waiting_on_this") or []:
                if not (w.get("id") and w.get("what")):
                    probs.append(f"{cid}: a waiting_on_this entry needs id and what")
            if ch.get("status") == "adopted" and open_:
                probs.append(f"{cid}: marked adopted with {', '.join(open_)} open")
    return probs


def requires_report():
    M = load_yaml(MECH)["mechanisms"]
    W, lines = world_switches(), []
    for m in M:
        for ch in m.get("planned_changes") or []:
            sw = ", ".join(f"{x}={'absent' if x not in W else int(W[x]) if W[x] == int(W[x]) else W[x]}"
                           for x in ch.get("switches") or [])
            reqs = ch.get("requires") or []
            op = [r for r in reqs if r.get("status") != PLAN_DONE.get(r.get("kind"))]
            lines.append(f"{m['id']}/{ch['id']} (row {ch.get('row')}, {ch.get('status')}; {sw}): "
                         f"{len(reqs) - len(op)} of {len(reqs)} done")
            for r in op:
                lines.append(f"  open  {r['kind']:<9} {r['id']}")
            for w in ch.get("waiting_on_this") or []:
                lines.append(f"  waits {w['id']} (row {w.get('row')})")
    return "\n".join(lines) or "no planned changes"


def check():
    M = load_yaml(MECH)["mechanisms"]
    T, C, PS, FL = targets(), constants(), pattern_status(), flags()
    decisions = decision_ids()
    SUB = __import__("subsystems").load()  # exported first when missing
    probs, legacy = [], []
    for m in M:
        i = m["id"]
        c = m.get("certainty")
        if not c:
            probs.append(f"{i}: no certainty record")
            continue
        rv = m.get("rivals") or []
        if len(rv) < 2 or not all((r.get("id") or r.get("name")) for r in rv):
            probs.append(f"{i}: fewer than two named rivals")
        if not c.get("null_model"):
            probs.append(f"{i}: no null named")
        if c.get("rung") not in RUNGS:
            probs.append(f"{i}: rung {c.get('rung')!r} not in {RUNGS}")
            continue
        got = {e["rung"]: e["evidence"] for e in c.get("rung_evidence") or []}
        for r in RUNGS[1:RUNGS.index(c["rung"]) + 1]:
            if not got.get(r):
                probs.append(f"{i}: rung {c['rung']} claimed with no evidence for {r}")
            for ev in got.get(r, []):
                if re.fullmatch(r"D\d{4}", ev):
                    if ev not in decisions:
                        probs.append(f"{i}: {r} evidence {ev} is not in the decision log")
                elif ev not in RESTATED and not path_ok(ev):
                    probs.append(f"{i}: {r} evidence path {ev} does not exist")
        for r in got:
            if r not in RUNGS or RUNGS.index(r) > RUNGS.index(c["rung"]):
                probs.append(f"{i}: evidence listed for {r}, above the claimed rung {c['rung']}")
        cond = c.get("conditions") or {}
        for k in CONDITION_KEYS:
            if not cond.get(k):
                probs.append(f"{i}: conditions.{k} missing")
        ns = c.get("next_step") or {}
        for k in ("action", "rung_it_reaches", "horizon", "needs_people"):
            if not ns.get(k):
                probs.append(f"{i}: next_step.{k} missing")
        if ns.get("horizon") not in HORIZONS:
            probs.append(f"{i}: horizon {ns.get('horizon')!r} not in {sorted(HORIZONS)}")
        if ns.get("rung_it_reaches") in RUNGS and RUNGS.index(ns["rung_it_reaches"]) <= RUNGS.index(c["rung"]):
            probs.append(f"{i}: next step reaches {ns['rung_it_reaches']}, not above {c['rung']}")
        if "construct_coverage" not in c:
            probs.append(f"{i}: construct_coverage missing")
        sup = c.get("support") or {}
        if sup.get("tier") not in TIERS:
            probs.append(f"{i}: support.tier {sup.get('tier')!r} not in {sorted(TIERS)}")
        for n in sup.get("constant_names", []):
            if n not in C:
                probs.append(f"{i}: constant {n} not in constants.yaml")
        named = set((c.get("inputs") or {}).get("reads", []))
        for mm in (c.get("performance") or {}).get("misses", []):
            named.add(mm["target"])
        named |= set((c.get("performance") or {}).get("held_out_targets", []))
        for f in (c.get("construct_coverage") or {}).get("facets") or []:
            if isinstance(f, dict):
                named |= set(f.get("observed_by") or [])
        for k in sorted(named - set(T)):
            probs.append(f"{i}: target {k} not in targets.yaml")
        for a in (c.get("inputs") or {}).get("ablations", []):
            if a.endswith((".txt", ".md")):
                if not (HERE / a).exists():
                    probs.append(f"{i}: ablation file {a} missing")
            elif a not in json.load(DISCRIM.open())["moved"]:
                probs.append(f"{i}: ablation {a} not in out/discrimination-v2/result-fixed.json")
        try:
            comp = compute(m, T, C, PS, FL, M)
        except (KeyError, FileNotFoundError) as e:
            probs.append(f"{i}: cannot compute ({e!r})")
            continue
        if c.get("focus_score") != comp["focus_score"] or c.get("focus_inputs") != comp["focus_inputs"]:
            probs.append(f"{i}: focus {c.get('focus_score')} {c.get('focus_inputs')} differs from computed "
                         f"{comp['focus_score']} {comp['focus_inputs']}")
        perf = c.get("performance")
        if isinstance(perf, dict) and perf.get("basis") == LEGACY_BASIS:
            legacy.append(i)
            perf = {**perf, "basis": BASIS}
        if perf != comp["performance"]:
            probs.append(f"{i}: performance differs from the files (re-run --compute)")
        if c.get("influence") != comp["influence"]:
            probs.append(f"{i}: influence differs from the files (re-run --compute)")
        if sup.get("constants") != comp["constants"]:
            probs.append(f"{i}: support.constants {sup.get('constants')} differs from constants.yaml {comp['constants']}")
        if i in PREREQUISITES and c.get("prerequisite_of") != comp["prerequisite_of"]:
            probs.append(f"{i}: prerequisite_of differs from the computed dependants")
        probs += check_levels(m, SUB, T, decisions)
    probs += check_planned(M, decisions)
    if legacy:
        print(f"note: {len(legacy)} mechanism(s) still carry the pre-registry basis string {LEGACY_BASIS!r}; "
              f"write {BASIS!r} at the next mechanisms.yaml edit (counts unchanged)")
    return probs


def target_row_state(e):
    """The state of a targets.yaml row: what an isolation pass judged against it may claim."""
    return {"provisional": bool(e.get("provisional")), "role": e.get("role")}


def check_level_evidence(i, vl, iso, T, decisions):
    """isolation.rung_evidence (optional): per level, the pass that grants the rung and the target row it was judged
    against. a pass against a provisional or diagnostic row grants the rung only marked `provisional: true`
    (with `reverts_if`, citing); the recorded `target_row` must equal the row now, so a row whose mapping is
    completed (or that becomes provisional) makes the record stale until the pass is re-judged."""
    out = []
    for e in iso.get("rung_evidence") or []:
        lv = e.get("level")
        if lv not in ("isolated", "subsystem"):
            out.append(f"{i}: isolation.rung_evidence level {lv!r} not isolated | subsystem")
            continue
        if e.get("rung") != vl.get(lv) or e.get("rung") in (None, "none"):
            out.append(f"{i}: isolation.rung_evidence names {lv} {e.get('rung')} but validation_levels.{lv} is {vl.get(lv)}")
        lad = e.get("ladder") or {}
        if e.get("rung") in RUNGS[1:]:
            miss = [r for r in RUNGS[1:RUNGS.index(e["rung"]) + 1] if not lad.get(r)]
            if miss:
                out.append(f"{i}: isolation.rung_evidence ({lv} {e['rung']}) ladder names no evidence for {miss}")
        ev = e.get("evidence") or []
        if not ev:
            out.append(f"{i}: isolation.rung_evidence ({lv}) names no evidence")
        for x in ev:
            if re.fullmatch(r"D\d{4}", x):
                if decisions is not None and x not in decisions:
                    out.append(f"{i}: isolation.rung_evidence {x} is not in the decision log")
            elif x not in RESTATED and not path_ok(x):
                out.append(f"{i}: isolation.rung_evidence path {x} does not exist")
        k = e.get("target")
        if k is None:
            continue
        if T is None or k not in T:
            out.append(f"{i}: isolation.rung_evidence target {k} is not in targets.yaml")
            continue
        now = target_row_state(T[k])
        if e.get("target_row") != now:
            out.append(f"{i}: isolation.rung_evidence target_row {e.get('target_row')} differs from targets.yaml {k} {now}"
                       " (re-judge the pass against the row as it stands)")
        needs = now["provisional"] or now["role"] == "diagnostic"
        if needs and e.get("provisional") is not True:
            out.append(f"{i}: {lv} {e.get('rung')} rests on {k}, a provisional or diagnostic row, and is not marked "
                       "provisional")
        if e.get("provisional") is True:
            if not needs:
                out.append(f"{i}: {lv} {e.get('rung')} is marked provisional but {k} is neither provisional nor "
                           "diagnostic now: re-judge the pass and clear the marker")
            if not e.get("reverts_if"):
                out.append(f"{i}: provisional {lv} rung names no reverts_if")
            if PROVISIONAL_RULE not in ev:
                out.append(f"{i}: provisional {lv} rung does not cite {PROVISIONAL_RULE} in its evidence")
    return out


SEALED_BLOCKS: list = []  # mechanisms whose isolation.block rests on held-out z, not checkable without the private file


def check_levels(m, S, T=None, decisions=None):
    """validation_levels and isolation (PLAYBOOK 5b, "Validation hierarchy") against out/ledger/subsystems.json."""
    i, c = m["id"], m["certainty"]
    out = []
    vl = m.get("validation_levels")
    iso = m.get("isolation")
    if not isinstance(vl, dict) or set(vl) != set(LEVELS):
        return [f"{i}: validation_levels must have exactly {list(LEVELS)}"]
    for k in LEVELS:
        if vl[k] not in RUNGS:
            out.append(f"{i}: validation_levels.{k} {vl[k]!r} not in {RUNGS}")
    if vl["integrated"] != c["rung"]:
        out.append(f"{i}: validation_levels.integrated {vl['integrated']} is not its certainty rung {c['rung']}")
    if not isinstance(iso, dict):
        return out + [f"{i}: isolation block missing"]
    for k in ("block", "boundary_inputs", "harness"):
        if k not in iso:
            out.append(f"{i}: isolation.{k} missing")
    out += check_level_evidence(i, vl, iso, T, decisions)
    if iso.get("harness") not in HARNESS:
        out.append(f"{i}: isolation.harness {iso.get('harness')!r} not in {sorted(HARNESS)}")
    for k in ("isolated", "subsystem"):
        if vl[k] != "none" and iso.get("harness") != "exists":
            out.append(f"{i}: validation_levels.{k} is {vl[k]} with no isolation harness (harness must be exists)")
    if not S:
        return out + [f"{i}: out/ledger/subsystems.json missing (python3 subsystems.py --export)"]
    node = {n["id"]: n for n in S["nodes"]}.get(i)
    if node is None:
        return out + [f"{i}: not a node of out/ledger/subsystems.json (re-run subsystems.py --export)"]
    # A block can rest on held-out statistics' ablation z (D0069). Without the private file (subsystems.json
    # held_out_z "sealed") the export gives the block without them, so block_without_held_out is checked and the block
    # itself is SEALED (no verdict); with it both are checked.
    pub = iso.get("block_without_held_out", iso.get("block"))
    if S.get("held_out_z") == "sealed":
        if pub != node["block"]:
            out.append(f"{i}: isolation.block_without_held_out {pub!r} differs from subsystems.json {node['block']!r}"
                       " (built without the held-out z)")
        elif "block_without_held_out" in iso:
            SEALED_BLOCKS.append(i)
    else:
        if iso.get("block") != node["block"]:
            out.append(f"{i}: isolation.block {iso.get('block')!r} differs from subsystems.json {node['block']!r}")
        if pub != node.get("block_without_held_out", node["block"]):
            out.append(f"{i}: isolation.block_without_held_out {pub!r} differs from subsystems.json "
                       f"{node.get('block_without_held_out')!r}")
    bi = iso.get("boundary_inputs") or []
    want = {f"bus: {g}" for g in node["reads_buses"]}
    if not want <= set(bi):
        out.append(f"{i}: isolation.boundary_inputs lacks the buses it reads: {sorted(want - set(bi))}")
    single = {p["block"]: p for p in S["isolation_candidates_single"]}.get(i)
    if single and single["harness"] != iso.get("harness") and iso.get("harness") != "exists":
        out.append(f"{i}: isolation.harness {iso.get('harness')} differs from subsystems.json {single['harness']}")
    return out


def export():
    M = load_yaml(MECH)["mechanisms"]
    T = targets()
    items = [json.loads(l) for l in ITEMS.open()]
    ids = {m["id"] for m in M}
    mechs, links, item_links, coverage = [], [], [], []
    for m in M:
        c = m["certainty"]
        mechs.append({"id": m["id"], "title": m.get("title") or m["id"], "status": m.get("status"), "rung": c["rung"],
                      "focus_score": c["focus_score"], "focus_inputs": c["focus_inputs"], "support": c["support"],
                      "conditions": c["conditions"], "construct_coverage": c["construct_coverage"],
                      "performance": c["performance"], "influence": c["influence"], "next_step": c["next_step"],
                      "horizon": c["next_step"]["horizon"], "prerequisite_of": c.get("prerequisite_of"),
                      "validation_levels": m.get("validation_levels"), "isolation": m.get("isolation")})
        perf = c["performance"]
        for k in (c.get("inputs") or {}).get("reads", []):
            links.append({"mechanism": m["id"], "target": k, "via": "harness reads"})
        for k in perf["held_out_targets"]:
            links.append({"mechanism": m["id"], "target": k, "via": "held-out",
                          "passing": k in perf["passing_targets"]})
        for a in (c.get("inputs") or {}).get("ablations", []):
            for k in moved_by(a, T):
                links.append({"mechanism": m["id"], "target": k, "via": f"ablation {a}"})
        facets = (c["construct_coverage"] or {}).get("facets")
        if isinstance(facets, list):
            for f in facets:
                ext = f.get("external_validation", "none")
                cell = ("externally validated" if ext not in ("none", None) else
                        "observed" if f.get("observed_by") else
                        "represented" if not str(f.get("represented", "no")).startswith("no") else "none")
                coverage.append({"mechanism": m["id"], "facet": f["facet"], "cell": cell,
                                 "observed_by": f.get("observed_by") or [], "represented": f.get("represented"),
                                 "external_validation": ext})
        else:
            coverage.append({"mechanism": m["id"], "facet": "unspecified", "cell": "unspecified"})
    for e in items:
        for mid in e.get("mechanism") or []:
            if mid in ids:
                item_links.append({"item": e["item"], "mechanism": mid, "state": e["state"], "date": e["date"],
                                   "via": "mechanism field"})
    tgt = []
    for k, e in T.items():
        ct = claim_type(k)
        row = {"key": k, "pattern": e["pattern"], "role": e["role"], "claim_type": ct,
               "provisional": bool(e.get("provisional"))}
        if ct == "performance":
            row["observation_model_validated"] = "no"
            row["observation_model_basis"] = ("observation-measurement is at C2; no observation model is validated "
                                              "for this target's task distribution, context or lag")
            if k in LATENT_AND_OBSERVED:
                row["claim_basis"] = LATENT_AND_OBSERVED[k] + " (the latent side is read with no observation model)"
        if ct == "state":
            agg, how = STATE[k]
            row["aggregation"], row["aggregation_basis"] = agg, how
            row["source_definition"] = "unspecified (targets.yaml gives no aggregate criterion)"
            row["aggregation_mismatch"] = "none found"
        tgt.append(row)
    out = {"generated_from": ["mechanisms.yaml", "targets.yaml", "constants.yaml", "out/discrimination-v2/result-fixed.json",
                              "out/ledger/pattern-status.json", "reviews/mapping-fill/FLAGS.yaml", "out/ledger/items.ndjson"],
           "focus_rule": "influence x max(0, 5 - rung) x open misses (rung none = -1)",
           "mechanisms": sorted(mechs, key=lambda x: -x["focus_score"]), "mechanism_target_links": links,
           "item_links": item_links, "targets": tgt, "coverage_matrix": coverage, "mastery_readouts": READOUTS,
           "fields_to_add_to_targets_yaml": ["claim_type", "observation_model_validated", "aggregation",
                                             "source_definition"]}
    EXPORT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    return EXPORT


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--compute", action="store_true")
    ap.add_argument("--freeze-pattern-status", action="store_true")
    ap.add_argument("--requires", action="store_true", help="list the open pieces of every planned change")
    a = ap.parse_args()
    if a.requires:
        print(requires_report())
    if a.freeze_pattern_status:
        print(freeze_pattern_status())
    if a.compute:
        M = load_yaml(MECH)["mechanisms"]
        T, C, PS, FL = targets(), constants(), pattern_status(), flags()
        print(json.dumps({m["id"]: compute(m, T, C, PS, FL, M) for m in M}, indent=1))
    if a.check:
        p = check()
        for x in p:
            print(x)
        if SEALED_BLOCKS:
            print(f"isolation.block SEALED for {len(SEALED_BLOCKS)} mechanism(s) whose block rests on held-out "
                  f"statistics' ablation z ({', '.join(SEALED_BLOCKS)}): their block_without_held_out was checked; "
                  "the block itself needs LEARNERSIM_SEALED_BANDS (D0069)")
        print(f"{len(p)} problem(s)")
        if p:
            sys.exit(1)
    if a.export:
        print(export())


if __name__ == "__main__":
    main()
