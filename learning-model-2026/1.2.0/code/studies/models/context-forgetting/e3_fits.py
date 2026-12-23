"""The E3 forecasts e3_context.py screens: E3 with the forgetting curve it flew with, fitted on five learner folds.

e3_context.py reads held-out predictions that study e3-forgetting-actr made with the knowledge-tracing benchmark's
harness. Neither harness is published whole, so this file holds the parts that make those predictions, copied from
actr_real.py (structure, fit), bench_fit.py (structure's two file formats), bench_nondeep.py (frame, and fit_e3 for the
one arm used), bench_floors.py (test_rows and the selection split's seeds) and bench_score.py (split_fold). E3 itself is
the packaged one, studies/simulation/learnersim-v1/model/preflight2.py run_e3, with the forgetting curve
r = (1 + 0.1 t)^-0.5, t in days, that run_e3 installs. Left out: the other models, the ACT-R arm, half A of Algebra I, the planted
worlds, the harness's checks of its own runs, and the option to write a long fit in parts, which gives the same
predictions.

DATA. READS CORPORA when run (row tables in the scratch folder: kddcup2010-bridge06 under DataShop's terms, edmcup2023
under ASSISTments' Data Terms of Use, the second built by bench_edmcup.build). It writes predictions to the scratch folder only.

    LDA_SCRATCH_DIR=<folder> python3 e3_fits.py <bridge06|edmcup> <fold 0-4>
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
for _p in (REPO, REPO / "shared", REPO / "studies/measurement/kt-pipeline-check",
           REPO / "studies/simulation/learnersim-v1/model"):
    if str(_p) not in sys.path:
        sys.path.append(str(_p))
import paths as _paths  # noqa: E402
import kt_check  # noqa: E402

SCR = _paths.scratch_root() / "actr2"
CORPORA = {   # name -> (corpus id, rows file, format)
    "bridge06": ("kddcup2010-bridge06", "flight1/rows-main.npz", "flight1"),
    "edmcup": ("edmcup2023", "actr2/edmcup/edmcup-rows.npz", "bench"),
}
E3_GAP = "step+dose@all"                      # flight2.GAP_FORM (the bundle the re-flight flew)
SELECTION_SHARE = 0.10
SELECTION_SEED = (7100000, 7100001, 7100002, 7100003, 7100004)      # by fold


def structure(name: str, outcomes: bool):
    """The corpus's rows as a semisynth Template (user, item, component, time; outcomes only when asked for)."""
    import semisynth
    corpus, rows, fmt = CORPORA[name]
    rows = str(_paths.scratch_root() / rows)
    if fmt == "flight1":
        return semisynth.from_flight1_cache(rows, outcomes=outcomes), None
    z = np.load(rows, allow_pickle=False)
    y = z["y"] if outcomes else None
    tpl = semisynth.from_arrays(corpus, z["learner"], z["item"], z["combo"], z["t"].astype(float), y=y)
    return tpl, np.asarray(z["step_id"])


def split_fold(users: np.ndarray, fold: int, selection_seed: int) -> dict:
    groups = kt_check.folds(np.unique(users))
    test = np.sort(groups[fold])
    train = np.setdiff1d(np.unique(users), test)
    rng = np.random.default_rng(selection_seed + fold)
    k = int(round(SELECTION_SHARE * len(train)))
    selection = np.sort(rng.choice(train, size=k, replace=False))
    fit = np.setdiff1d(train, selection)
    return {"test": test, "selection": selection, "fit": fit}


def test_rows(tpl, fold: int = 0) -> np.ndarray:
    """Fold `fold`'s test rows: every row of a test learner after its first (kt_check's folds)."""
    test = np.asarray(kt_check.folds(np.unique(tpl.user))[fold])
    first = np.r_[True, tpl.user[1:] != tpl.user[:-1]]
    return np.flatnonzero(np.isin(tpl.user, test) & ~first)


def frame(tpl, y):
    import pandas as pd
    return pd.DataFrame({"user_id": tpl.user, "item_id": tpl.item, "timestamp": tpl.t.astype(np.int64),
                         "correct": np.asarray(y, np.int32), "skill_id": tpl.comp, "combo": tpl.comp, "t": tpl.t,
                         "mc": np.zeros(tpl.n, bool), "help": np.zeros(tpl.n, np.int8)})


def fit_e3(tpl, y, fit_learners):
    """E3 with the settings of its second flight (CAL_KW_A12), calibrated on fit_learners; a forecast for every other row."""
    import preflight2 as PF
    df = frame(tpl, y)
    te = ~np.isin(tpl.user, np.asarray(fit_learners))      # run_e3 calibrates on ~te: the fit learners' rows only
    out, fitted, integ = PF.run_e3(df, np.asarray(y, float), te, E3_GAP, arms=False, variant="cur",
                                   cal_kw=PF.CAL_KW_A12)
    p = np.full(tpl.n, np.nan)
    if out is not None:
        p[out["rows"]] = out["E3"]
    return p, integ


def fit(name: str, fold: int) -> int:
    pf = SCR / "preds" / f"real-{name}-f{fold}-pow50.npz"
    if pf.exists():
        return 0
    pf.parent.mkdir(parents=True, exist_ok=True)
    tpl, _ = structure(name, outcomes=True)
    y = tpl.outcomes()
    sp = split_fold(tpl.user, fold, SELECTION_SEED[fold])
    test = test_rows(tpl, fold)
    p, integ = fit_e3(tpl, y, sp["fit"])
    pt = np.asarray(p[test], float)
    if not np.all(np.isfinite(pt)):
        raise SystemExit(f"{name} fold {fold} has a test row with no prediction: {integ.get('error')}")
    np.savez(pf, p=pt, y=np.asarray(y, float)[test].astype(np.int8), learner=tpl.user[test],
             gap_days=np.asarray(tpl.gap_days)[test])
    return 0


if __name__ == "__main__":
    sys.exit(fit(sys.argv[1], int(sys.argv[2])))
