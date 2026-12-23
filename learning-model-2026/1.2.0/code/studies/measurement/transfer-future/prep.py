"""Positivity for the transfer battery's family (4), THE FUTURE (QUEUE 12f'(4)). Reads XES3G5M (data/data-sources.json
`xes3g5m`, MIT; raw data stays outside the repo) through the battery's core: TRAIN learners only (sha256(uid)[:8] mod 5
!= 0); TEST is never parsed. Counts from timestamps and ids only: no EVAL response is converted here. The COVAR map is
family (1)'s instrument, built (as in the battery) from MAP learners' answers only, which are not targets.

Episode: an EVAL learner's answer that follows the learner's previous answer by >= 24 h (band G1) or >= 168 h (band G7,
nested in G1); both timestamps must be after 2015-01-01 (a few rows carry epoch-era stamps). Targets of an episode: in
the returning session (rows on the episode row's local day), the first row on each unit B, on a single-unit item, with
>= MIN_PRIOR answers before the gap. XES3G5M holds no repeated items, so every target is a first attempt on a new item.
Distance 0: B was answered before the gap. Cold targets (B never answered before the gap) are counted by the COVAR hop
distances 1, 2, 3 at which the learner had met some unit before the gap.

    python3 prep.py positivity     -> out/positivity.json
"""
from __future__ import annotations

import importlib.util as _ilu
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TB = ROOT / "studies/measurement/transfer-battery"
sys.path.insert(0, str(ROOT))
from shared.paths import data_path  # noqa: E402


def _load(name, path):
    spec = _ilu.spec_from_file_location(name, path)
    m = _ilu.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


C = _load("battery_core", TB / "core.py")
H1, H7 = 24 * 3600, 168 * 3600
T_MIN = 1420070400          # 2015-01-01 UTC
SESSION = "local day"


def times(e) -> np.ndarray:
    """Seconds since epoch for every exposure row (from the file's line numbers; ids and timestamps only)."""
    if "T" in e:
        return e["T"]
    want = e["line"]
    T = np.empty(len(want), np.int64)
    j = 0
    with open(data_path("XES_DIR") / "attempts.tsv") as f:
        for ln, line in enumerate(f):
            if j < len(want) and ln == want[j]:
                T[j] = int(line.rsplit("\t", 1)[1]) // 1000
                j += 1
    assert j == len(want)
    e["T"] = T
    return T


def episodes(e) -> dict:
    """Per EVAL learner gap episodes and their targets (exposure only)."""
    T = times(e)
    U, D, RN, Q = e["U"], e["D"], e["RN"], e["Q"]
    single = e["QN"][:, 1] < 0
    start = np.r_[e["start"], len(U)]
    out = {k: [] for k in ("u", "row", "gap_row", "b", "gap")}
    for li in np.flatnonzero(e["eval"]):
        a, z = start[li], start[li + 1]
        t = T[a:z]
        gap = np.r_[0, np.diff(t)]
        ok = (gap >= H1) & (t >= T_MIN) & (np.r_[T_MIN - 1, t[:-1]] >= T_MIN)
        ok[0] = False
        for gr in np.flatnonzero(ok):
            if gr < C.MIN_PRIOR:
                continue
            day = D[a + gr]
            r = gr
            seen = set()
            while r < z - a and D[a + r] == day and (r == gr or gap[r] < H1):
                row = a + r
                b = RN[row, 0]
                if single[Q[row]] and b not in seen:
                    seen.add(b)
                    out["u"].append(li); out["row"].append(row); out["gap_row"].append(a + gr)
                    out["b"].append(b); out["gap"].append(gap[gr])
                elif not single[Q[row]]:
                    seen.update(int(x) for x in RN[row] if x >= 0)
                r += 1
    return {k: np.array(v) for k, v in out.items()}


def positivity():
    e = C.exposure()
    ep = episodes(e)
    y_map = np.zeros(len(e["U"]), np.int8)
    m = ~e["eval"][e["U"]]
    y_map[m] = C.responses({"raw": e["raw"][m]})       # MAP learners only: the COVAR instrument
    G = C.graphs(e, y_map.astype(float), llm=np.zeros((e["n"], e["n"])))
    DC = G["COVAR"]
    fi = e["fi"]
    met = fi[ep["u"]] < ep["gap_row"][:, None]          # units answered before the gap
    d0 = met[np.arange(len(ep["b"])), ep["b"]]
    Db = DC[ep["b"]]
    hop = {d: (met & (Db == d)).any(1) for d in (1, 2, 3)}
    res = {"session": SESSION, "min_prior": C.MIN_PRIOR, "covar_edges": G["covar_edges"],
           "eval_learners": int(e["eval"].sum())}
    for band, h in (("G1", H1), ("G7", H7)):
        s = ep["gap"] >= h
        epi = np.unique(ep["gap_row"][s])
        r = {"episodes": int(len(epi)), "learners_with_episode": int(len(np.unique(ep["u"][s]))),
             "targets": int(s.sum()), "D0_targets": int((s & d0).sum()),
             "D0_learners": int(len(np.unique(ep["u"][s & d0]))), "cold_targets": int((s & ~d0).sum())}
        for d in (1, 2, 3):
            c = s & ~d0 & hop[d]
            r[f"D{d}_targets"] = int(c.sum())
            r[f"D{d}_learners"] = int(len(np.unique(ep["u"][c])))
        c = s & ~d0 & hop[1] & hop[2] & hop[3]
        r["ALLD_targets"] = int(c.sum())
        r["gap_hours_quartiles"] = [float(x) for x in np.quantile(ep["gap"][s] / 3600, [.25, .5, .75])]
        res[band] = r
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out/positivity.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"positivity": positivity}[sys.argv[1]]()
