"""(h8d) corpus arm: stream KDD Cup Bridge to Algebra 2008-09 HALF A (traced skills) to a compact layout in the
scratchpad, and, only in read mode, its first-attempt outcome. Reads `kddcup2010-bridge0809` (data/data-sources.json;
licence there: DataShop terms, research use, no redistribution). Nothing but aggregates is committed: the arrays stay
in the scratchpad (scratch_root()/h8d-bridge).

GOVERNANCE. holdout.yaml bridge0809: half A SPENT by flight 3 (R1171); reuse under R1173 is development only, each use
logged in its use_log. Half B is SEALED: the stream passes through flight3_loader.load_half_a, field 2 of each row is
split off and hashed by flight3_split rule v1, and a half-B row goes no further. The MD5, byte count, both halves'
learner and row counts and id hashes are checked against out/flight3-split-structure.json, as
search/h8d_bridge0809_counts.py does; on a mismatch nothing is written.

  layout mode (`--layout`): learner, KC(KTracedSkills) per row, file order. No outcome column is split or parsed.
  read mode (`--read`): the same rows plus `Correct First Attempt`. Refused unless the registration commit and a
     passing floor (out/floor.json outcome FLOOR PASSES) are committed at HEAD; the row layout is checked equal (sha256)
     to the layout the floor ran on before the outcome array is saved.
Rows with an empty traced-skill tag are dropped (as the counts did).
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WM = ROOT / "studies" / "simulation" / "whole-model"
for _p in (ROOT / "shared", WM, WM / "search"):
    sys.path.insert(0, str(_p))
from paths import scratch_root  # noqa: E402

# $KDD_BRIDGE0809 is the absolute path of the corpus file (data/data-sources.json kddcup2010-bridge0809).
URL = "file://" + os.environ.get("KDD_BRIDGE0809", "")
MD5 = "0ca37d1f46a483e14c37de068f5b9201"
BYTES = 5688376916
SPLIT = WM / "out" / "flight3-split-structure.json"
KC = "KC(KTracedSkills)"
STORE = scratch_root() / "h8d-bridge"


def layout_hash(learner, ks):
    h = hashlib.sha256()
    h.update(np.ascontiguousarray(learner, np.int32).tobytes())
    h.update(np.ascontiguousarray(ks, np.int32).tobytes())
    return h.hexdigest()


def reader(with_outcome):
    def read(url, keep):
        import flight3_split as SP
        t0 = time.time()
        proc = subprocess.Popen(["curl", "-sL", "--fail", url], stdout=subprocess.PIPE, bufsize=1 << 20)
        f = proc.stdout
        md5 = hashlib.md5()
        head = f.readline()
        md5.update(head)
        names = head.decode("utf-8").rstrip("\r\n").split("\t")
        assert names[1] == "Anon Student Id", names[:3]
        ik = names.index(KC)
        iy = names.index("Correct First Attempt") if with_outcome else None
        memo, rows, nbytes = {}, {"A": 0, "B": 0}, len(head)
        lid_of, set_of, skill_of = {}, {}, {}
        L, S, Y = [], [], []
        for line in f:
            md5.update(line)
            nbytes += len(line)
            lid = line.split(b"\t", 2)[1]
            h = memo.get(lid)
            if h is None:
                h = memo[lid] = bool(keep(lid.decode("utf-8")))
            if not h:
                rows["B"] += 1
                continue
            rows["A"] += 1
            p = line.rstrip(b"\r\n").split(b"\t")
            kc = p[ik].decode("utf-8", "replace") if ik < len(p) else ""
            names_k = sorted({k for k in kc.split("~~") if k.strip()})
            if not names_k:
                continue
            ids = tuple(sorted(skill_of.setdefault(k, len(skill_of)) for k in names_k))
            L.append(lid_of.setdefault(lid, len(lid_of)))
            S.append(set_of.setdefault(ids, len(set_of)))
            if with_outcome:
                Y.append(int(p[iy]))
        assert proc.wait() == 0, "download failed"
        ida = [k.decode("utf-8") for k, v in memo.items() if v]
        idb = [k.decode("utf-8") for k, v in memo.items() if not v]
        sp = json.loads(SPLIT.read_text())
        checks = {"md5": md5.hexdigest() == MD5, "bytes": nbytes == BYTES,
                  "A_learners": len(ida) == sp["halves"]["A"]["learners"],
                  "A_rows": rows["A"] == sp["halves"]["A"]["rows"],
                  "B_learners": len(idb) == sp["halves"]["B"]["learners"],
                  "B_rows": rows["B"] == sp["halves"]["B"]["rows"],
                  "A_ids": SP.id_hash(ida) == sp["halves"]["A"]["ids_sha256"],
                  "all_ids": SP.id_hash(ida + idb) == sp["total"]["ids_sha256"]}
        if not all(checks.values()):
            raise SystemExit("REFUSED: " + json.dumps(checks))
        learner = np.asarray(L, np.int32)
        ks = np.asarray(S, np.int32)
        sets = [list(k) for k, _ in sorted(set_of.items(), key=lambda kv: kv[1])]
        return {"checks": checks, "rows": rows, "seconds": round(time.time() - t0), "learner": learner, "ks": ks,
                "sets": sets, "n_skills": len(skill_of), "y": np.asarray(Y, np.int8) if with_outcome else None}
    return read


def _committed(rel):
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"HEAD:{rel}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def main(mode):
    import flight3_loader as FL
    STORE.mkdir(parents=True, exist_ok=True)
    rel = HERE.relative_to(ROOT)
    if mode == "read":
        fl = _committed(f"{rel}/out/floor.json")
        if not fl or not json.loads(fl).get("outcome", "").startswith("FLOOR PASSES"):
            raise SystemExit("REFUSED: no committed passing floor (out/floor.json) at HEAD")
        lay = json.loads(_committed(f"{rel}/out/layout.json"))
    rec = FL.load_half_a(URL, reader(mode == "read"))
    h = layout_hash(rec["learner"], rec["ks"])
    meta = {"checks": rec["checks"], "rows_streamed": rec["rows"], "rows_kept": int(len(rec["ks"])),
            "learners": int(rec["learner"].max() + 1), "skills": rec["n_skills"], "skill_sets": len(rec["sets"]),
            "layout_sha256": h, "seconds": rec["seconds"]}
    if mode == "read":
        if h != lay["layout_sha256"]:
            raise SystemExit("REFUSED: the streamed layout differs from the floor's")
        np.save(STORE / "y.npy", rec["y"])
        return meta
    np.save(STORE / "learner.npy", rec["learner"])
    np.save(STORE / "ks.npy", rec["ks"])
    (STORE / "sets.json").write_text(json.dumps(rec["sets"]))
    return meta


if __name__ == "__main__":
    mode = "read" if "--read" in sys.argv else "layout"
    m = main(mode)
    (STORE / f"stream-{mode}.json").write_text(json.dumps(m, indent=1))
    print(json.dumps(m, indent=1))
