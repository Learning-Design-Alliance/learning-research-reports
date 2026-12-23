"""The re-flight's loader: one learner half of a KDD Cup 2010 step file into flight 1's row cache, with the other half
dropped BEFORE any outcome column is parsed (bundle pre-flight registration, Amendment 1 M6 (b); PROCESS 39 (4)).

DATA:
  kddcup2010-bridge06    Bridge to Algebra 2006-07 train ($KDD_BRIDGE06; DataShop terms, research use, no
                         redistribution). SPENT by flight 1: the M6 rehearsal runs here, with a bridge06-only
                         salt, so its halves mean nothing beyond the rehearsal.
  kddcup2010-algebra0607 Algebra I 2006-07 train ($KDD_ALGEBRA0607; same terms). HELD OUT: half A is the re-flight's
                         corpus, half B untouched (reflight_split.py v1). This module REFUSES this corpus unless it is
                         given the re-flight's reviewed registration (`--registration`), a non-DRAFT file carrying the
                         line `Half A may be opened: yes`. Nothing here has been run on it.
Raw rows stay on scratch; the cache written (rows-main.npz, rows-no10.npz, rows.json, users-<variant>.txt) is scratch.

HOW THE DROP HAPPENS BEFORE ANY OUTCOME IS PARSED (two passes, as flight 1 streamed through `cut`):
  pass 1  `tail -n +2 FILE | cut -f2`: Python sees the learner column only, applies the half rule
          (`reflight_split.half`'s rule: sha256(SALT + NUL + id)[0] even -> A, with the corpus's salt) and writes the
          kept learner ids to scratch, with the number of kept rows.
  pass 2  `awk` (keeps the header and every row whose field 2 is a kept id) | `cut -f <run fields>` | pandas: a
          dropped learner's row never reaches Python, so none of its bytes is parsed. Then the loader asserts that
          the parsed rows number exactly pass 1's kept-row count and that their learner set equals the kept set.
  After the split the processing is flight 1's `build_rows` line for line (a separate study
  flight1_bridge06.py, pinned, so it is copied here rather than edited): Gervet's prepare_kddcup10 order, the 10-row
  filter as variant main, the same arrays and dtypes. With `--keep all` the cache must equal flight 1's byte for byte
  (the rehearsal checks it), which is what makes the copy safe.

THE POISON CHECK (`--poison dropped|kept1`, rehearsal only): before pass 2's filter, an upstream `awk` overwrites
every outcome field (Correct First Attempt, Incorrects, Hints, Corrects, the correctness-split times and durations)
with the string POISON on (dropped) every row of the dropped half, or (kept1) every row of one kept learner. If the
drop happens before parsing, `dropped` leaves the cache byte-identical to the clean run; `kept1` is the negative
control and must make the load fail or differ (POISON cannot be parsed as a 0/1 outcome).

    KDD_BRIDGE06=... python3 reflight_loader.py --corpus bridge06 --keep A --out DIR [--poison dropped|kept1]
    KDD_ALGEBRA0607=... python3 reflight_loader.py --corpus algebra0607 --keep A --out DIR --registration <file>
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import shlex
import subprocess
import sys
import time
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
import layout  # noqa: E402  (model/layout.py: where things sit in this repository)
ROOT = layout.repo(HERE)
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
from shared.paths import data_path  # noqa: E402
import reflight_split as RS  # noqa: E402

COMMON = ["Row", "Anon Student Id", "Problem Hierarchy", "Problem Name", "Problem View", "Step Name",
          "Step Start Time", "First Transaction Time", "Correct Transaction Time", "Step End Time",
          "Step Duration (sec)", "Correct Step Duration (sec)", "Error Step Duration (sec)", "Correct First Attempt",
          "Incorrects", "Hints", "Corrects"]
CORPORA = {
    "bridge06": {"env": "KDD_BRIDGE06", "kc": "KC(SubSkills)", "opp": "Opportunity(SubSkills)",
                 "salt": "lda-wholemodel-reflight-REHEARSAL-kddcup2010-bridge_to_algebra_2006_2007-v1", "held_out": False},
    "algebra0607": {"env": "KDD_ALGEBRA0607", "kc": "KC(Default)", "opp": "Opportunity(Default)",
                    "salt": RS.SALT, "held_out": True},
}
OUTCOME = ["Correct First Attempt", "Incorrects", "Hints", "Corrects", "Correct Transaction Time",
           "Step Duration (sec)", "Correct Step Duration (sec)", "Error Step Duration (sec)"]
MIN_ROWS = 10
DAY = 86400.0
OPEN_LINE = "Half A may be opened: yes"


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def half(salt: str, learner_id: str) -> str:
    """reflight_split.half's rule, with the corpus's salt."""
    h = hashlib.sha256((salt + "\x00" + learner_id).encode("utf-8")).digest()
    return "A" if h[0] % 2 == 0 else "B"


def gate(corpus: str, registration: str | None):
    """A held-out corpus opens only when reflight.run_open holds (review condition 4, M4): the committed, reviewed
    registration with the open line, the pre-flight GO, M6, H0, the full-path rehearsal and the code check. The
    registration passed must be the one run_open found."""
    if not CORPORA[corpus]["held_out"]:
        return
    p = Path(registration) if registration else None
    if p is None or not p.exists() or "DRAFT" in p.name or OPEN_LINE not in p.read_text().splitlines():
        raise SystemExit(f"REFUSED: {corpus} is held out; pass the re-flight's reviewed registration (a non-DRAFT "
                         f"file with the line '{OPEN_LINE}')")
    import reflight
    ok, why, reg = reflight.run_open(corpus)
    if not ok or reg is None or Path(reg).resolve() != p.resolve():
        raise SystemExit(f"REFUSED: {corpus} is held out and reflight.run_open is shut ({why})")


def load(corpus: str, keep: str, out: Path, poison: str | None = None, registration: str | None = None) -> dict:
    gate(corpus, registration)
    cfg = CORPORA[corpus]
    if poison and cfg["held_out"]:
        raise SystemExit("the poison check is a rehearsal on spent data only")
    if cfg["held_out"] and keep != "A":               # code check m2: in load() itself, not only in main()
        raise SystemExit("REFUSED: only half A of a held-out corpus is reserved (half B stays untouched)")
    if cfg["held_out"] and not os.environ.get(cfg["env"]):   # code check m1: never the registry default (auto-fetch)
        raise SystemExit(f"REFUSED: set ${cfg['env']} to the fetched, MD5-checked file")
    path = data_path(cfg["env"])
    header = COMMON + [cfg["kc"], cfg["opp"]]
    run_fields = ["Anon Student Id", "Problem Name", "Problem View", "Step Name", "First Transaction Time",
                  "Correct First Attempt", "Incorrects", "Hints", cfg["kc"]]
    # code check m3: the header line only, through `head`, so no data-row block is buffered into Python
    head = subprocess.run(["head", "-n", "1", str(path)], capture_output=True, check=True).stdout.decode(
        "utf-8").rstrip("\r\n").split("\t")   # universal newlines, as readline() gave
    assert head == header, f"header differs from the 19-column KDD step format for {corpus}: {head}"
    assert head[1] == RS.HEADER
    out.mkdir(parents=True, exist_ok=True)
    rec = {"corpus": corpus, "keep": keep, "salt": cfg["salt"], "poison": poison}

    # pass 1: the learner column only
    t0 = time.time()
    p1 = subprocess.Popen(f"tail -n +2 {shlex.quote(str(path))} | cut -f2", shell=True, stdout=subprocess.PIPE)
    rows_per = {}
    for line in io.TextIOWrapper(p1.stdout, encoding="utf-8"):
        x = line.rstrip("\n")
        rows_per[x] = rows_per.get(x, 0) + 1
    assert p1.wait() == 0
    halves = {x: half(cfg["salt"], x) for x in rows_per}
    kept = sorted(x for x, h in halves.items() if keep == "all" or h == keep)
    dropped = sorted(x for x in rows_per if x not in set(kept))
    n_kept_rows = sum(rows_per[x] for x in kept)
    rec["pass1"] = {"learners": {"A": sum(h == "A" for h in halves.values()), "B": sum(h == "B" for h in halves.values())},
                    "rows": {h: sum(rows_per[x] for x in rows_per if halves[x] == h) for h in "AB"},
                    "kept_learners": len(kept), "kept_rows": n_kept_rows, "dropped_learners": len(dropped),
                    "seconds": round(time.time() - t0)}
    ids_file = out / "kept-ids.txt"
    ids_file.write_text("".join(x + "\n" for x in kept))
    log("pass 1", json.dumps(rec["pass1"]))

    # pass 2: drop, then cut, then parse
    q = shlex.quote
    fields = [head.index(c) + 1 for c in run_fields]
    keep_awk = "awk -F'\\t' 'NR==FNR{k[$0]=1;next} FNR==1 || ($2 in k)'"
    if poison:
        targets = dropped if poison == "dropped" else kept[:1]
        tfile = out / f"poison-{poison}-ids.txt"
        tfile.write_text("".join(x + "\n" for x in targets))
        oix = ",".join(str(head.index(c) + 1) for c in OUTCOME)
        poison_awk = ("awk -F'\\t' -v OFS='\\t' -v O=" + oix + " 'BEGIN{n=split(O,a,\",\")} NR==FNR{t[$0]=1;next} "
                      "FNR>1 && ($2 in t){for(j=1;j<=n;j++) $(a[j])=\"POISON\"} {print}'")
        cmd = (f"{poison_awk} {q(str(tfile))} {q(str(path))} | {keep_awk} {q(str(ids_file))} - "
               f"| cut -f {','.join(map(str, fields))}")
        rec["poisoned_learners"] = len(targets)
    else:
        cmd = f"{keep_awk} {q(str(ids_file))} {q(str(path))} | cut -f {','.join(map(str, fields))}"
    rec["pass2_command"] = cmd.replace(str(path), "$" + cfg["env"]).replace(str(out), "$OUT")
    proc = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE)
    raw = pd.read_csv(io.TextIOWrapper(proc.stdout, encoding="utf-8"), sep="\t", dtype=str, quoting=3,
                      keep_default_na=False, na_values=[""])
    assert proc.wait() == 0 and list(raw.columns) == run_fields, list(raw.columns)
    # the drop happened before this parse: exactly the kept rows, exactly the kept learners
    assert len(raw) == n_kept_rows, ("rows reaching the parser differ from pass 1's kept rows", len(raw), n_kept_rows)
    got = set(raw["Anon Student Id"].unique())
    assert got == set(kept), "learners reaching the parser differ from the kept half"
    assert not got.intersection(dropped)
    rec["pass2"] = {"rows_parsed": int(len(raw)), "learners_parsed": len(got)}
    raw = raw.rename(columns={cfg["kc"]: "KC(SubSkills)"})

    # flight 1's build_rows, line for line from here
    n0 = len(raw)
    cfa = pd.to_numeric(raw["Correct First Attempt"], errors="coerce")
    keep01 = cfa.isin([0, 1]).values
    h3_dropped = int((~keep01).sum())
    raw = raw[keep01].copy()
    raw = raw[raw["KC(SubSkills)"].notna()]
    ft = pd.to_datetime(raw["First Transaction Time"])
    df = pd.DataFrame({"user": raw["Anon Student Id"].values, "item": (raw["Problem Name"] + ":" + raw["Step Name"]).values,
                       "problem": raw["Problem Name"].values, "view": raw["Problem View"].astype(int).values,
                       "kcs": raw["KC(SubSkills)"].values,
                       "ts": ((ft - ft.min()).dt.total_seconds()).astype(np.int64).values,
                       "cfa": raw["Correct First Attempt"].astype(int).values,
                       "inc": raw["Incorrects"].astype(int).values, "hints": raw["Hints"].astype(int).values,
                       "file_order": raw.index.values.astype(np.int64)})
    del raw
    df = df.drop_duplicates(["user", "item", "ts"])
    n_u = df.groupby("user")["user"].transform("size").values
    df["keep10"] = n_u >= MIN_ROWS
    df = df.sort_values(["user", "ts", "file_order"], kind="stable").reset_index(drop=True)
    rj = {"h3_dropped_correct_not01": h3_dropped, "raw_rows": n0}
    arrs = {}
    for v, mask in (("main", df.keep10.values), ("no10", np.ones(len(df), bool))):
        d = df[mask].reset_index(drop=True)
        users_sorted, uid = np.unique(d.user.values, return_inverse=True)
        uid = uid.astype(np.int64)
        iid = np.unique(d.item.values, return_inverse=True)[1].astype(np.int64)
        kc_names = sorted(set(k for s in pd.unique(d.kcs) for k in s.split("~~")))
        kc_ix = {k: j for j, k in enumerate(kc_names)}
        n_items = int(iid.max()) + 1
        Q = np.zeros((n_items, len(kc_names)), np.int8)
        for i_, s_ in zip(iid, d.kcs.values):
            for k in s_.split("~~"):
                Q[i_, kc_ix[k]] = 1
        combo_of_item = np.unique(Q, axis=0, return_inverse=True)[1].ravel()
        combo = combo_of_item[iid].astype(np.int64)
        g = pd.DataFrame({"u": uid, "i": iid, "p": d.problem.values, "v": d.view.values, "k": combo, "t": d.ts.values})
        first_try = (g.groupby(["u", "i"], sort=False).cumcount().values == 0)
        first_step = (g.groupby(["u", "p", "v"], sort=False).cumcount().values == 0)
        opp = g.groupby(["u", "k"], sort=False).cumcount().values
        prev = g.groupby(["u", "k"], sort=False)["t"].shift(1).values
        gap_days = (g.t.values - prev) / DAY
        arrs[v] = dict(user_id=uid, item_id=iid, combo=combo, ts=d.ts.values.astype(np.int64),
                       cfa=d.cfa.values.astype(np.int8), inc=d.inc.values.astype(np.int16),
                       hints=d.hints.values.astype(np.int16), view1=(d.view.values == 1), first_try=first_try,
                       first_step=first_step, opp=opp.astype(np.int64), gap_days=gap_days, Q=Q)
        rj[v] = {"rows": int(len(d)), "learners": int(uid.max()) + 1, "items": n_items, "kcs": len(kc_names),
                 "kc_combinations": int(combo_of_item.max()) + 1}
        (out / f"users-{v}.txt").write_text("".join(x + "\n" for x in users_sorted))
    for v, a in arrs.items():
        np.savez(out / f"rows-{v}.npz", **a)
    rj["md5"] = {v: hashlib.md5((out / f"rows-{v}.npz").read_bytes()).hexdigest() for v in arrs}
    (out / "rows.json").write_text(json.dumps(rj, indent=1))
    rec["rows"] = rj
    import reflight                                   # code check M3: the loader's own closure, measured here
    rec["unpinned_modules"] = reflight.closure()
    (out / "load.json").write_text(json.dumps(rec, indent=1))
    log("rows", json.dumps(rj))
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", choices=sorted(CORPORA), required=True)
    ap.add_argument("--keep", choices=("A", "B", "all"), required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--poison", choices=("dropped", "kept1"))
    ap.add_argument("--registration")
    a = ap.parse_args()
    if a.corpus == "algebra0607" and a.keep != "A":
        raise SystemExit("REFUSED: only half A of algebra0607 is reserved (half B stays untouched)")
    load(a.corpus, a.keep, Path(a.out), a.poison, a.registration)


if __name__ == "__main__":
    main()
