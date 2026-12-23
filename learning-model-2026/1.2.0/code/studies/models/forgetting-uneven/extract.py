"""
Design extraction for forgetting-uneven (uneven.py): forgetting-timescales' designs plus the driver columns.

DATA. Reads the four corpora forgetting-timescales read (data/data-sources.json), raw files in the scratchpad only:
  duolingo   `duolingo-hlr` (CC BY-NC 4.0), $DUOLINGO_GZ; adds lexeme_string and learning_language
  bridge06   `kddcup2010-bridge06` (DataShop terms), $LDA_SCRATCH_DIR/kddcup2010/; adds Step Duration (sec)
  assist17   `assist-longitudinal` (ASSISTments terms), $ASSIST_LONG; adds problemType and timeTaken
  xes3g5m    `xes3g5m` (MIT), $XES_DIR/attempts.tsv and metadata/questions.json (the question `type`)
The row selection, cap (2,500,000 rows by a stable learner hash), sorting, sessions, gaps and chains are
forgetting-timescales' (`finish` there, imported); this file only carries extra per-row columns through the same
sort. Writes $FU_SCRATCH/<corpus>-design.npz (no outcome) and $FU_SCRATCH/<corpus>-y.npy (the outcome, opened only by
`uneven.py read` after registration). Nothing here is committed.

Extra columns (NaN where not defined):
  type     1 selected response (Duolingo: none; xes3g5m 单选 single choice; assist17 radio, popup menu or checkbox),
           0 constructed (xes3g5m 填空 fill-in; assist17 text field or algebra field), NaN otherwise
  lexlen   Duolingo: surface-form length in characters; NaN elsewhere
  lang     Duolingo: learning-language code index; -1 elsewhere
  posv     Duolingo: 1 verb (<vblex>, <vbmod>, <vbser>, <vbhaver>, <vbdo>), 0 noun (<n>), NaN otherwise
  dur      seconds spent on the row (bridge06 Step Duration; assist17 timeTaken); NaN elsewhere
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "shared"))
sys.path.insert(0, str(HERE.parent / "forgetting-timescales"))
import extract as X1  # noqa: E402  forgetting-timescales' extraction
from paths import scratch_root  # noqa: E402

SCR = scratch_root()
FU = Path(os.environ.get("FU_SCRATCH", str(SCR / "fu")))
EXTRA = ("type", "lexlen", "lang", "posv", "dur")
VERBS = ("vblex", "vbmod", "vbser", "vbhaver", "vbdo")


def finish2(name: str, df: pd.DataFrame, duo: bool = False) -> dict:
    """forgetting-timescales' finish, with the extra columns carried through its own sort."""
    for c in EXTRA:
        if c not in df:
            df[c] = -1 if c == "lang" else np.nan
    keep = set(X1.cap_users(df.user))
    df = df[df.user.isin(keep)].copy()
    df["u"] = pd.factorize(df.user)[0]
    df.sort_values(["u", "t"], kind="mergesort", inplace=True)
    df.reset_index(drop=True, inplace=True)
    ex = {c: df[c].values.astype(np.float32 if c != "lang" else np.int16) for c in EXTRA}
    # finish() re-applies the cap (idempotent: every kept learner is kept again) and the identical stable sort
    old = X1.FTS
    X1.FTS = FU
    try:
        info = X1.finish(name, df.drop(columns=["u", *EXTRA]), duo=duo)
    finally:
        X1.FTS = old
    D = dict(np.load(FU / f"{name}-design.npz"))
    assert len(D["user"]) == len(df), (len(D["user"]), len(df))
    assert np.array_equal(D["t"], df.t.values.astype(np.float64)), "row order differs from finish()'s"
    np.savez(FU / f"{name}-design.npz", **D, **ex)
    return info


def duolingo() -> dict:
    gz = Path(os.environ.get("DUOLINGO_GZ", str(SCR / "duolingo/learning_traces.13m.csv.gz")))
    cols = ["p_recall", "timestamp", "delta", "user_id", "learning_language", "lexeme_id", "lexeme_string",
            "history_seen", "history_correct"]
    df = pd.read_csv(gz, usecols=cols, compression="gzip",
                     dtype={"p_recall": np.float32, "timestamp": np.int64, "delta": np.int64, "user_id": str,
                            "learning_language": str, "lexeme_id": str, "lexeme_string": str,
                            "history_seen": np.int32, "history_correct": np.int32})
    surf = df.lexeme_string.str.split("/", n=1).str[0]
    tag = df.lexeme_string.str.extract(r"<([^>]+)>", expand=False)
    posv = np.where(tag.isin(VERBS), 1.0, np.where(tag == "n", 0.0, np.nan))
    out = pd.DataFrame({"user": df.user_id, "kc": df.lexeme_id, "item": df.lexeme_id, "t": df.timestamp,
                        "y": df.p_recall, "delta": df.delta, "npri": df.history_seen,
                        "hist": df.history_correct / df.history_seen.clip(lower=1),
                        "lexlen": surf.str.len().astype(float), "lang": pd.factorize(df.learning_language)[0],
                        "posv": posv})
    del df
    return finish2("duolingo", out, duo=True)


def bridge06() -> dict:
    p = SCR / "kddcup2010/bridge_to_algebra_2006_2007_train.txt"
    df = pd.read_csv(p, sep="\t", usecols=["Anon Student Id", "Problem Name", "Step Name", "First Transaction Time",
                                           "Correct First Attempt", "KC(SubSkills)", "Step Duration (sec)"], dtype=str)
    df = df[df["KC(SubSkills)"].notna() & df["First Transaction Time"].notna()]
    t = pd.to_datetime(df["First Transaction Time"], errors="coerce")
    ok = t.notna()
    df, t = df[ok], t[ok]
    out = pd.DataFrame({"user": df["Anon Student Id"], "kc": df["KC(SubSkills)"],
                        "item": df["Problem Name"] + "|" + df["Step Name"],
                        "t": ((t - pd.Timestamp("1970-01-01")).dt.total_seconds()).astype(np.int64),
                        "y": df["Correct First Attempt"].astype(float),
                        "dur": pd.to_numeric(df["Step Duration (sec)"], errors="coerce")})
    return finish2("bridge06", out)


SELECTED = {"radioquestion", "interfaceradioquestion", "interfaceradioquestion1", "popupmenuquestion",
            "interfacepopupmenuquestion1", "checkboxquestion"}
CONSTRUCTED = {"textfieldquestion", "interfacetextfieldquestion", "interfacetextfieldquestion1",
               "algebrafieldquestion", "algebrafieldquestion1", "algebra"}


def assist17() -> dict:
    p = Path(os.environ.get("ASSIST_LONG", str(SCR / "assist-longitudinal/full.csv")))
    df = pd.read_csv(p, usecols=["studentId", "skill", "problemId", "problemType", "startTime", "timeTaken",
                                 "correct", "original"], encoding="ISO-8859-1")
    df = df[(df.original == 1) & df.skill.notna()]
    pt = df.problemType.astype(str)
    out = pd.DataFrame({"user": df.studentId.astype(str), "kc": df.skill.astype(str), "item": df.problemId.astype(str),
                        "t": df.startTime.astype(np.int64), "y": df.correct.astype(float),
                        "type": np.where(pt.isin(SELECTED), 1.0, np.where(pt.isin(CONSTRUCTED), 0.0, np.nan)),
                        "dur": pd.to_numeric(df.timeTaken, errors="coerce")})
    out = out[(out.y == 0) | (out.y == 1)]
    return finish2("assist17", out)


def xes3g5m() -> dict:
    d = Path(os.environ.get("XES_DIR", str(SCR / "xes3g5m")))
    df = pd.read_csv(d / "attempts.tsv", sep="\t", header=None, names=["user", "item", "kc", "y", "t"], dtype=str)
    q = json.loads((d / "XES3G5M/metadata/questions.json").read_text())
    typ = {k: (1.0 if v.get("type") == "单选" else 0.0 if v.get("type") == "填空" else np.nan) for k, v in q.items()}
    out = pd.DataFrame({"user": df.user, "kc": df.kc.str.split("_").str[0], "item": df["item"],
                        "t": (df.t.astype(np.int64) // 1000), "y": df.y.astype(float),
                        "type": df["item"].map(typ).astype(float)})
    return finish2("xes3g5m", out)


CORPORA = {"duolingo": duolingo, "bridge06": bridge06, "assist17": assist17, "xes3g5m": xes3g5m}

if __name__ == "__main__":
    for c in sys.argv[1:] or list(CORPORA):
        print(c, CORPORA[c](), flush=True)
