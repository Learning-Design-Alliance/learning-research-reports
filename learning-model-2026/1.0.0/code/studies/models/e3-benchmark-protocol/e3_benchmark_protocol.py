#!/usr/bin/env python3
"""
e3_benchmark_protocol.py: E3 as flown in flight 2 (E3-A12) under the knowledge-tracing benchmark's protocol, as
aggregates for release learning-model-2026 (research/article/an-open-learning-model-specification.md, Section 5.4,
Tables 7 and 8). Written 28 Nov 2026 (corrections-1, reproduction 1 O1, scope audit 1a F2 and 1b F6).

WHY THIS EXISTS. Tables 7 and 8 print E3-A12's numbers beside the published rows of release
knowledge-tracing-benchmark-2026, which held E3 back. Those numbers lived only in the benchmark's per-job aggregates
and in its per-rival table (out/plan2/rival-table-2026-11-15-e3a12.json), which also carries the two masked benchmark
arms (E0 and E5; R0553) and so cannot ship as it is. This script writes the E3-A12 numbers alone, computed the way the
benchmark computes its own published rows, so the article's E3 cells have a shipped source.

WHAT IT DOES. It collects E3-A12's committed per-job aggregates with the benchmark's own collector
(studies/models/state-estimator-benchmark/rivals/collect.py, job_records(), with its list of reported models replaced by
E3-A12 alone, so its counting rules hold: a job counts when a "done" aggregate was pushed for it, the copy committed
first counts, and a later copy that differs is reported). It then computes, as that release's tables.py does for every
other model (build(): "main" and "regimes"):
  main     per corpus: the mean test AUC over the five learner folds of the all-learner fits, its lowest and highest
           fold, and the mean log loss in nats per answer;
  regimes  per corpus and regime (quarter = 25% of the training learners, tenth = 10%, fiftieth = 2%, each over five
           draws, and history-fifty, history-twenty = training histories cut to their first 50 or 20 answers): the mean
           test AUC over the regime's fits and its difference from the main mean (minus_main);
  floors   per corpus and regime: the F1 prediction floor under the benchmark's Amendment 6 (25% on all three corpora,
           2% on half A and EDM Cup), from the floor aggregates (O, G_E, G_N, G_E - G_N with intervals, reading) and the
           lane reports (out/plan2/e3a12-f1-<lane>/REPORT.json), whose `limit` is copied where a lane records one
           (the EDM Cup floors ran on a local route; Amendment 6, section 4).
It checks each main mean against the per-rival table's value for E3-A12 and stops on any difference.

READS NO CORPUS. Every input is a committed aggregate over one fold's test learners (thousands of rows); no learner,
row or prediction is read or written. The corpora behind them are KDD Cup 2010 Algebra I 2006-07 half A, Bridge to
Algebra 2006-07 and EDM Cup 2023 (data/data-sources.json: kddcup2010-algebra0607, kddcup2010-bridge06,
edmcup2023).

    python3 studies/models/e3-benchmark-protocol/e3_benchmark_protocol.py build    # writes out/e3a12-benchmark.json
    python3 studies/models/e3-benchmark-protocol/e3_benchmark_protocol.py verify   # rebuilds and compares byte for byte

Deterministic: floats unrounded, keys sorted, indent 1. Needs git (the collector dates each aggregate by the commit
that added it), so it runs in the research repository, which holds the aggregates; the release ships the output.
"""
from __future__ import annotations

import importlib.util
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BENCH = ROOT / "studies/models/state-estimator-benchmark"
OUT = HERE / "out" / "e3a12-benchmark.json"
MODEL = "E3-A12"
CORPORA = ["kddcup2010-algebra0607:halfA", "kddcup2010-bridge06", "edmcup2023"]
REGIMES = ["quarter", "tenth", "fiftieth", "history-fifty", "history-twenty"]
RIVAL_TABLE = BENCH / "out/plan2/rival-table-2026-11-15-e3a12.json"
LANE_REPORTS = {"kddcup2010-algebra0607:halfA": "out/plan2/e3a12-f1-halfA/REPORT.json",
                "kddcup2010-bridge06": "out/plan2/e3a12-f1-bridge06/REPORT.json",
                "edmcup2023": "out/plan2/e3a12-f1-edmcup/REPORT.json"}


def collector():
    spec = importlib.util.spec_from_file_location("bench_collect", BENCH / "rivals/collect.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.SID_MODEL = {MODEL: MODEL}           # the collector's reported-model list, narrowed to E3-A12
    return mod


def build() -> dict:
    recs = [r for r in collector().job_records() if r["model"] == MODEL]
    fits = [r for r in recs if r["record"] == "fit"]
    out = {"what": "E3 as flown in flight 2 (E3-A12) under the knowledge-tracing benchmark's protocol: "
                   "main fits, thinning regimes and F1 floors (e3_benchmark_protocol.py)",
           "model": MODEL, "label": "E3, as flown in flight 2", "main": {}, "regimes": {}, "floors": {},
           "jobs": {}}
    for c in CORPORA:
        main = sorted((r for r in fits if r["corpus"] == c and r["regime"] == "main"), key=lambda r: r["fold"])
        assert [r["fold"] for r in main] == [0, 1, 2, 3, 4], c
        aucs = [r["auc"] for r in main]
        out["main"][c] = {"auc_mean": statistics.fmean(aucs), "auc_min": min(aucs), "auc_max": max(aucs),
                          "auc_folds": aucs, "log_loss_mean": statistics.fmean(r["log_loss"] for r in main),
                          "test_learners": sum(r["n_test_learners"] for r in main),
                          "test_rows": sum(r["n_test_rows"] for r in main)}
        for g in REGIMES:
            a = [r["auc"] for r in fits if r["corpus"] == c and r["regime"] == g]
            if a:
                out["regimes"].setdefault(c, {})[g] = {
                    "n_fits": len(a), "auc_mean": statistics.fmean(a), "auc_min": min(a), "auc_max": max(a),
                    "minus_main": statistics.fmean(a) - out["main"][c]["auc_mean"]}
        out["jobs"][c] = len([r for r in recs if r["corpus"] == c])
    reports = {c: json.loads((BENCH / p).read_text()) for c, p in LANE_REPORTS.items()}
    for r in recs:
        if r["record"] != "floor":
            continue
        rep = reports[r["corpus"]]["floors"].get(r["job"], {})
        assert rep.get("reading") == r["reading"], r["job"]
        f = {k: r[k] for k in ("O", "O_se", "G_E", "G_N", "G_N_ci95", "G_E_minus_G_N", "G_E_minus_G_N_ci95",
                               "reading", "n_test_learners", "n_test_rows")}
        if "limit" in rep:
            f["limit"] = rep["limit"]
        f["job"] = r["job"]
        out["floors"].setdefault(r["corpus"], {})[r["regime"]] = f
    table = json.loads(RIVAL_TABLE.read_text())
    for row in table["rows"]:
        if row["model"] == MODEL:
            got = out["main"][row["corpus"]]
            assert row["main_auc_mean"] == got["auc_mean"], (row["corpus"], row["main_auc_mean"], got["auc_mean"])
            assert row["main_auc_range"] == [got["auc_min"], got["auc_max"]], row["corpus"]
    out["checked_against"] = str(RIVAL_TABLE.relative_to(ROOT)) + " (E3-A12 rows: main_auc_mean, main_auc_range)"
    return out


def text() -> str:
    return json.dumps(build(), indent=1, sort_keys=True) + "\n"


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build":
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(text())
        print(f"wrote {OUT.relative_to(ROOT)}")
    elif cmd == "verify":
        same = OUT.read_text() == text()
        print("IDENTICAL" if same else "DIFFERS")
        sys.exit(0 if same else 1)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
