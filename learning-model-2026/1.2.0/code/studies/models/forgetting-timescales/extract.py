"""
Design extraction for forgetting-timescales (timescales.py): one compact design file per corpus, outcomes kept apart.

DATA. Reads four registered corpora (data/data-sources.json), raw files in the scratchpad only:
  duolingo   `duolingo-hlr` (CC BY-NC 4.0), $DUOLINGO_GZ, streamed from the .gz (MD5 checked by data_sources.py --fetch)
  bridge06   `kddcup2010-bridge06` (DataShop terms: research use, no redistribution), $LDA_SCRATCH_DIR/kddcup2010/
  assist17   `assist-longitudinal` (ASSISTments terms), $ASSIST_LONG or $LDA_SCRATCH_DIR/assist-longitudinal/full.csv
  xes3g5m    `xes3g5m` (MIT), $XES_DIR/attempts.tsv
Writes $FTS_SCRATCH/<corpus>-design.npz (no outcome) and $FTS_SCRATCH/<corpus>-y.npy (the outcome, opened only by
the reading after registration). Nothing here is committed; only counts reach out/.

Per answer row (sorted by user, then time):
  user, sess      compact ids; a session is a Duolingo timestamp, or in the school corpora a run of a learner's answers
                  with no pause of 30 minutes or more
  kc, item        the component (Duolingo: the lexeme; bridge06: the KC(SubSkills) string; assist17: skill; xes3g5m:
                  the first concept) and the item (Duolingo: the lexeme; bridge06: problem + step; assist17: problemId;
                  xes3g5m: question)
  t               seconds
  gap             seconds since this learner's previous answer on the component (Duolingo: `delta`); NaN on a first
  absence         seconds from the last answer of the previous
                  session to this session's first answer; NaN in the learner's first session
  npri            prior answers on the component (Duolingo: history_seen)
  prev            row index of the previous answer on the component in this file, -1 if none
  hist            Duolingo only: history_correct / history_seen before the session (the prior accuracy when the
                  previous session is not in the file)
Cap: learners are kept in order of a stable hash of their id until 2,500,000 rows (registered in timescales.py).
"""
from __future__ import annotations

import gzip
import hashlib
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "shared"))
from paths import scratch_root  # noqa: E402

SCR = scratch_root()
FTS = Path(os.environ.get("FTS_SCRATCH", str(SCR / "fts")))
CAP = 2_500_000
PAUSE = 1800.0


def _h(s: str) -> int:
    return int(hashlib.sha1(s.encode()).hexdigest()[:12], 16)


def cap_users(users: pd.Series) -> np.ndarray:
    """Learners kept, in order of a stable hash, until CAP rows."""
    cnt = users.value_counts()
    order = sorted(cnt.index, key=lambda u: _h(str(u)))
    keep, tot = [], 0
    for u in order:
        if tot + cnt[u] > CAP and keep:
            continue
        keep.append(u)
        tot += cnt[u]
        if tot >= CAP:
            break
    return np.asarray(keep)


def finish(name: str, df: pd.DataFrame, duo: bool = False) -> dict:
    """df: user, kc, item, t, y (+ delta, hist, npri for Duolingo). Writes the design and the outcome."""
    keep = set(cap_users(df.user))
    df = df[df.user.isin(keep)].copy()
    df["u"] = pd.factorize(df.user)[0]
    df.sort_values(["u", "t"], kind="mergesort", inplace=True)
    df.reset_index(drop=True, inplace=True)
    n = len(df)
    u = df.u.values
    t = df.t.values.astype(np.float64)
    newu = np.r_[True, u[1:] != u[:-1]]
    dt_prev = np.r_[np.nan, np.diff(t)]
    dt_prev[newu] = np.nan
    if duo:
        news = newu | (dt_prev > 0)          # a session is one timestamp
    else:
        news = newu | (dt_prev >= PAUSE)
    sess = np.cumsum(news) - 1
    # absence: from the previous session's last answer to this session's first answer
    first_idx = np.flatnonzero(news)
    absence_s = np.full(len(first_idx), np.nan)
    for_prev = ~newu[first_idx]
    absence_s[for_prev] = dt_prev[first_idx][for_prev]
    absence = absence_s[sess].astype(np.float32)
    kc = pd.factorize(df.kc)[0].astype(np.int32)
    item = pd.factorize(df["item"])[0].astype(np.int32)
    key = u.astype(np.int64) * (int(kc.max()) + 1) + kc
    o = np.lexsort((np.arange(n), key))     # stable within key: time order kept
    ko = key[o]
    samek = np.r_[False, ko[1:] == ko[:-1]]
    prev = np.full(n, -1, np.int64)
    prev[o[samek]] = o[np.flatnonzero(samek) - 1]
    # rank within key
    grp_start = np.flatnonzero(~samek)
    rank = np.empty(n, np.int64)
    rank[o] = np.arange(n) - np.repeat(grp_start, np.diff(np.r_[grp_start, n]))
    if duo:
        gap = df.delta.values.astype(np.float32)
        npri = df.npri.values.astype(np.int32)
        hist = df["hist"].values.astype(np.float32)
    else:
        gap = np.full(n, np.nan, np.float32)
        has = prev >= 0
        gap[has] = (t[has] - t[prev[has]]).astype(np.float32)
        npri = rank.astype(np.int32)
        hist = np.full(n, np.nan, np.float32)
    FTS.mkdir(parents=True, exist_ok=True)
    np.savez(FTS / f"{name}-design.npz", user=u.astype(np.int32), sess=sess.astype(np.int32), kc=kc, item=item,
             t=t, gap=gap, absence=absence, npri=npri, prev=prev.astype(np.int32), hist=hist)
    np.save(FTS / f"{name}-y.npy", df.y.values.astype(np.float32))
    return {"rows": n, "learners": int(u.max()) + 1, "sessions": int(sess.max()) + 1}


def duolingo() -> dict:
    gz = Path(os.environ.get("DUOLINGO_GZ", str(SCR / "duolingo/learning_traces.13m.csv.gz")))
    cols = ["p_recall", "timestamp", "delta", "user_id", "lexeme_id", "history_seen", "history_correct"]
    df = pd.read_csv(gz, usecols=cols, compression="gzip",
                     dtype={"p_recall": np.float32, "timestamp": np.int64, "delta": np.int64, "user_id": str,
                            "lexeme_id": str, "history_seen": np.int32, "history_correct": np.int32})
    out = pd.DataFrame({"user": df.user_id, "kc": df.lexeme_id, "item": df.lexeme_id, "t": df.timestamp,
                        "y": df.p_recall, "delta": df.delta, "npri": df.history_seen,
                        "hist": df.history_correct / df.history_seen.clip(lower=1)})
    del df
    return finish("duolingo", out, duo=True)


def bridge06() -> dict:
    p = SCR / "kddcup2010/bridge_to_algebra_2006_2007_train.txt"
    df = pd.read_csv(p, sep="\t", usecols=["Anon Student Id", "Problem Name", "Step Name", "First Transaction Time",
                                           "Correct First Attempt", "KC(SubSkills)"], dtype=str)
    df = df[df["KC(SubSkills)"].notna() & df["First Transaction Time"].notna()]
    t = pd.to_datetime(df["First Transaction Time"], errors="coerce")
    ok = t.notna()
    df, t = df[ok], t[ok]
    out = pd.DataFrame({"user": df["Anon Student Id"], "kc": df["KC(SubSkills)"],
                        "item": df["Problem Name"] + "|" + df["Step Name"],
                        "t": ((t - pd.Timestamp("1970-01-01")).dt.total_seconds()).astype(np.int64), "y": df["Correct First Attempt"].astype(float)})
    return finish("bridge06", out)


def assist17() -> dict:
    p = Path(os.environ.get("ASSIST_LONG", str(SCR / "assist-longitudinal/full.csv")))
    df = pd.read_csv(p, usecols=["studentId", "skill", "problemId", "startTime", "correct", "original"],
                     encoding="ISO-8859-1")
    df = df[(df.original == 1) & df.skill.notna()]
    out = pd.DataFrame({"user": df.studentId.astype(str), "kc": df.skill.astype(str), "item": df.problemId.astype(str),
                        "t": df.startTime.astype(np.int64), "y": df.correct.astype(float)})
    out = out[(out.y == 0) | (out.y == 1)]
    return finish("assist17", out)


def xes3g5m() -> dict:
    p = Path(os.environ.get("XES_DIR", str(SCR / "xes3g5m"))) / "attempts.tsv"
    df = pd.read_csv(p, sep="\t", header=None, names=["user", "item", "kc", "y", "t"], dtype=str)
    out = pd.DataFrame({"user": df.user, "kc": df.kc.str.split("_").str[0], "item": df["item"],
                        "t": (df.t.astype(np.int64) // 1000), "y": df.y.astype(float)})
    return finish("xes3g5m", out)


CORPORA = {"duolingo": duolingo, "bridge06": bridge06, "assist17": assist17, "xes3g5m": xes3g5m}

if __name__ == "__main__":
    for c in sys.argv[1:] or list(CORPORA):
        print(c, CORPORA[c](), flush=True)
