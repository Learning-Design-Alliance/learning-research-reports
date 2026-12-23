"""Diagnostic after the read (13 Dec 2026), not a registered verdict. The registered Duolingo read stopped at the
IRLS cap (25) and, refitted with a cap of 60, diverged (R about 1e5): its fixed-effect logit does not converge on
Duolingo's real outcomes, although every planted world converged in 10-11 iterations. This refits each corpus after
dropping rows in fixed-effect groups (learner x gap band, item) whose outcome does not vary, repeated until none is
left (the standard step in fixed-effect GLMs: Correia, Guimaraes & Zylkin 2020, ppmlhdfe; Berge, fixest). Where the
MLE of the driver terms exists it is unchanged by the drop, so the three corpora that converged should read the
same; Duolingo's value here is reported as a diagnostic, not as its registered verdict.
Result: assist17, bridge06 and xes3g5m read the same to three decimals (their reads stand); Duolingo still diverges
after the drop (111,483 rows dropped, cap 60 reached, R about 1e5), so its divergence is not from non-varying
groups. A candidate cause, untested: the item-level drivers' main and missing-indicator columns (DIFF, LEXLEN, POSV),
absorbed by the item effect, leave only the residue of warm-started, incomplete projections for the solver.
Reads the same scratch designs as uneven.py (FU_SCRATCH); writes out/diag-separation.json (per corpus, resumable)."""
import json
import sys

import numpy as np

import instrument_u as U
import uneven as UN

OUTP = UN.OUT / "diag-separation.json"


def varying_rows(C, y):
    m = C.P.copy()
    band = np.where(C.gb >= 0, U.BAND_OF_BIN[np.maximum(C.gb, 0)], 0)
    cell = C.D["user"].astype(np.int64) * U.NBAND + band
    item = C.D["item"].astype(np.int64)
    dropped = 0
    while True:
        bad = np.zeros(len(m), bool)
        for g in (cell, item):
            gm = g[m]
            n = np.bincount(gm, minlength=g.max() + 1)
            s = np.bincount(gm, weights=y[m], minlength=g.max() + 1)
            const = np.minimum(s, n - s) == 0
            bad[m] |= const[gm]
        if not bad.any():
            return m, dropped
        dropped += int(bad.sum())
        m &= ~bad


def main(cs):
    U.GLM_ITERS = 60
    res = json.loads(OUTP.read_text()) if OUTP.exists() else {}
    for c in cs:
        if c in res:
            continue
        C = UN.corpus(c)
        y = np.load(UN.FU / f"{c}-y.npy").astype(np.float32)
        m, nd = varying_rows(C, y)
        R = U.run(C, y, U.DRIVERS[c], seed=UN.READ_SEED, rows_mask=m)
        res[c] = {"dropped_rows": nd, "n_rows": R["n_rows"], "glm_iters": R["glm_iters"], "glm_iters_cap": U.GLM_ITERS,
                  "drivers": {d: {k: v.get(k) for k in ("R", "ci", "absR_lo", "absR_hi")} for d, v in R["drivers"].items()}}
        OUTP.write_text(json.dumps(res, indent=1) + "\n")
        print(c, nd, R["glm_iters"], {d: (round(v["R"], 3), [round(x, 3) for x in v["ci"]]) if v.get("R") is not None
                                       else None for d, v in R["drivers"].items()}, flush=True)


if __name__ == "__main__":
    main(sys.argv[1].split(",") if len(sys.argv) > 1 else UN.CORPORA)
