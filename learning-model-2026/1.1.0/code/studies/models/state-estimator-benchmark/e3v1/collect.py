"""Collect version 1's E3 EDM Cup aggregates into the Table 7 / Table 8 row (REGISTRATION-E3V1-EDMCUP.md section 3).

Reads only the gated aggregates in ../out/e3v1-edmcup/push/ and E3-A12's committed row
(studies/models/e3-benchmark-protocol/out/e3a12-benchmark.json); reads no corpus. Computes what
e3_benchmark_protocol.py computes for E3-A12: the mean, lowest and highest of the five all-learner folds' AUC, the mean
log loss, and each regime's mean AUC over its fits minus the all-learner mean, from unrounded values. Writes
../out/e3v1-edmcup/summary.json.

    python3 collect.py [--partial]
"""
from __future__ import annotations

import glob
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
OUT = STUDY / "out" / "e3v1-edmcup"
REPO = STUDY.parents[2]
E3A12 = REPO / "studies/models/e3-benchmark-protocol/out/e3a12-benchmark.json"
EXPECT = {"main": 5, "quarter": 5, "fiftieth": 25, "history-twenty": 5}
# the published benchmark's EDM Cup rows as V1's Table 7 and Table 8 print them (rounded there; descriptive only)
PUBLISHED = {"AKT": {"auc": ".8381 [.8354, .8423]", "log_loss": ".446", "fiftieth": "-.079", "history-twenty": "-.051"},
             "Best-LR": {"auc": ".8211 [.8173, .8244]", "log_loss": ".467", "fiftieth": "-.071",
                         "history-twenty": "-.066"}}


def metrics(f):
    return {r["name"]: r for r in json.loads(Path(f).read_text())["metrics"]}


def regime_of(job: str) -> str:
    for r in ("history-twenty", "fiftieth", "quarter", "main"):
        if f"_E3-A12_{r}_" in job:
            return r
    raise ValueError(job)


def main(partial: bool) -> int:
    fits = {r: [] for r in EXPECT}
    for f in sorted(glob.glob(str(OUT / "push/e3v1_edmcup_E3-A12_*/*-0.json"))):
        job = Path(f).parent.name
        m = metrics(f)
        fits[regime_of(job)].append({"job": job, "auc": m["auc"]["value"], "log_loss": m["log_loss"]["value"],
                                     "n_rows": m["auc"]["n_rows"], "n_learners": m["auc"]["n_learners"]})
    missing = {r: EXPECT[r] - len(v) for r, v in fits.items() if len(v) != EXPECT[r]}
    if missing and not partial:
        print("incomplete:", missing)
        return 1
    ref = json.loads(E3A12.read_text())
    out = {"what": "version 1's default E3 (E3-A12 with learning-simulator v1.0.0's ACT-R forgetting) on EDM Cup 2023 "
                   "under the benchmark protocol; REGISTRATION-E3V1-EDMCUP.md", "complete": not missing,
           "missing": missing, "fits": fits}
    main_ = fits["main"]
    if main_:
        a = [x["auc"] for x in main_]
        out["main"] = {"n_fits": len(a), "auc_mean": statistics.fmean(a), "auc_min": min(a), "auc_max": max(a),
                       "log_loss_mean": statistics.fmean(x["log_loss"] for x in main_)}
        rm = ref["main"]["edmcup2023"]
        out["e3a12_main"] = {k: rm[k] for k in ("auc_mean", "auc_min", "auc_max", "log_loss_mean")}
        out["v1_minus_e3a12"] = {"auc_mean": out["main"]["auc_mean"] - rm["auc_mean"],
                                 "log_loss_mean": out["main"]["log_loss_mean"] - rm["log_loss_mean"],
                                 "per_fold_auc": [x["auc"] - y for x, y in zip(main_, rm["auc_folds"])]}
        out["regimes"] = {}
        for r in ("quarter", "fiftieth", "history-twenty"):
            v = [x["auc"] for x in fits[r]]
            if not v:
                continue
            e = ref["regimes"]["edmcup2023"][r]
            out["regimes"][r] = {"n_fits": len(v), "auc_mean": statistics.fmean(v), "auc_min": min(v), "auc_max": max(v),
                                 "minus_main": statistics.fmean(v) - out["main"]["auc_mean"],
                                 "e3a12_minus_main": e["minus_main"]}
    st = json.loads((OUT / "state.json").read_text())["jobs"]
    out["floors"] = {}
    for reg in ("quarter", "fiftieth"):
        sid = f"e3v1_edmcup2023_F1-{reg}_score"
        f = OUT / "push" / sid / f"{sid}-0.json"
        if f.exists():
            m = metrics(f)
            out["floors"][reg] = {"reading": m["f1_ge_minus_gn"].get("reading"),
                                  "G_E_minus_G_N": m["f1_ge_minus_gn"]["value"], "ci": m["f1_ge_minus_gn"]["ci"],
                                  "G_N": m["f1_gn"]["value"], "G_N_ci": m["f1_gn"]["ci"],
                                  "O": m["f1_oracle_gain"]["value"], "O_equal_committed": st[sid]["o_check"]["equal"]}
    out["fit_integrity_all_valid"] = all(fi.get("valid") for j in st.values() for fi in j.get("fit_integrity", []))
    out["published_rows"] = PUBLISHED
    out["limits"] = ["comparisons unpaired and descriptive; no difference tested",
                     "a benchmark reading of a corpus not used to develop E3, not a held-out confirmatory test",
                     "E3-A12's EDM Cup scores were known when this route was chosen",
                     "local route; its identity with the rented pods is shown for E3-A12's real-data fit (identity.json)"]
    (OUT / "summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out.get(k) for k in ("complete", "missing", "main", "e3a12_main", "regimes")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main("--partial" in sys.argv))
