"""
Context-dependent forgetting, phase 1: which recorded contexts change how fast a component is forgotten, read WITHIN
each spent public corpus with the shared retention check's conditioning (ledger item `context-dependent-forgetting`;
handoffs studies/simulation/whole-model/out/audit/practice-schedule-retention-handoff-2026-12-06.md and
e3-simulator-coordination-response-2026-12-06.md sections 9-9b; methods note docs/literature/CONTEXT-FORGETTING-REVIEW.md).

Registered 6 Dec 2026, before any real moderator reading. The floor below ran on drawn outcomes first; no real
outcome had been read by this script when this docstring was committed (the shared reference curves of
studies/models/e3-gap-decomposition were read, which is why the corpora's pooled drops are known).

WHY. The 30-day drops after the registered conditioning differ by corpus (EDM Cup -.010, ASSISTments 2012 -.018,
XES3G5M -.066, Bridge 2006-07 -.100). The simulator's 3d-7d step turned out to be curriculum composition (the component
being taught against review). Before either model takes a context-dependent forgetting rate, the contexts are measured
where the platform is fixed (within a corpus), so corpus and context are not confounded, and the corpus is then
tested as a rival explanation.

DATA. READS CORPORA (aggregates only are written; no learner row, item, skill or assignment name leaves the scratchpad):
  edmcup2023           EDM Cup 2023 (ASSISTments Data Terms of Use). The retention check's row table, rebuilt by
                       bench_edmcup.build (keep_uor=True: the 5 Dec table the check read) from action_logs.csv
                       (OSF 6zcnf, md5 45337b05f945ef6249c3768770468961) with each row's assignment log and problem kept,
                       joined to assignment_details.csv, sequence_details.csv and problem_details.csv. Asserted equal
                       row for row (learner, component, time, outcome) to the check's cache.
  assist2012           ASSISTments 2012-13 (WPI terms), the check's own filter read again from the zip with
                       problem_id, assignment_id, problem_type and start_time kept; asserted equal to its cache.
  kddcup2010-bridge06  KDD Cup 2010 Bridge to Algebra 2006-07 (DataShop terms): flight1_bridge06.build_rows's main
                       variant rebuilt from the raw file with Problem Hierarchy and the wall-clock first-transaction
                       time kept; asserted equal to the flight-1 cache.
  xes3g5m              XES3G5M (MIT): attempts.tsv with metadata/questions.json (question type) and cid2route.json.
NOT read: Bridge 2008-09 (either half), Algebra 2005-06 (part B sealed, R1183), Algebra 2008-09, anything in sealed.json.

THE STATISTIC. The registered retention statistic of studies/models/e3-gap-decomposition/retention_ref.py (re-encounter,
gap, the seven log-spaced bins, LEARNER FIXED EFFECT, pre-gap state, component difficulty deciles, learner experience),
with the bin indicators split by moderator level: one indicator per readable (bin, level) cell, less a reference cell
(the first readable bin at level 0). c[b, l] is the coefficient of cell (b, l). Rows whose moderator is undefined (-1)
are left out. Readable cell: >= 300 rows and >= 30 learners with rows in it and in another readable cell.
  gap effect within a level      G_l(b; r) = c[b, l] - c[r, l]
  MODERATION                     Delta(b) = G_1(b; r) - G_0(b; r), r = 1d (both models can read it) when the 1d
                                 cell is readable at both levels; otherwise r is the first bin from 3d on readable at
                                 both levels (PROG: a return to a component in a different container within a day
                                 hardly occurs, so its 1d cell at level 0 can be empty by construction)
  LONG-GAP SUMMARY               Delta_long = mean of Delta(b) over the bins after r in {7d, 14d, 30d, 60d} readable at
                                 both levels, the first three of them at most
  level gap at a bin             c[b, 1] - c[b, 0] (conditioned); the share of level 1 per bin beside it
Uncertainty: learner bootstrap, 1,000 resamples (200 on the floor), seed 20261206, exact per-learner cross-products.
Intervals are 95% percentile intervals of the resamples.

THE MODERATORS (level 1 / level 0; defined on every re-encounter from records only; no model codes anything):
  PROG    the component's container is the same as at its previous encounter by this learner: "still being taught"
          (1) against "returned to in a later container" (0). Container: the curriculum unit where the corpus records
          one (Bridge 2006-07: "Unit X" of Problem Hierarchy; EDM Cup: the sequence's folder level 3, the module),
          the assignment otherwise (ASSISTments 2012: assignment_id). XES3G5M records none: UNANSWERABLE (NOT RECORDED).
  FMT     response format: selected response (multiple choice, check all; XES3G5M 单选) (1) against constructed
          response (fill-in, expression, numeric) (0). Bridge 2006-07: every step is constructed: UNANSWERABLE.
  EASY    component easiness: the component's first-encounter accuracy over all learners (the check's cdiff) at or
          above its median over the binned rows (1) against below (0).
  SAME    the learner has seen this item before (1) against a new item on a known component (0).
  INTV    intervening practice: the learner's rows on other components between the two encounters, above that bin's
          median (1) against at or below it (0) (a within-bin split, so the gap is held).
  REL     related intervening practice: as INTV, counting only rows in the re-encountered component's group (Bridge
          2006-07: the same "Unit X, Section Y"; EDM Cup: the same CCSS cluster, e.g. 6.RP.A; XES3G5M: the same
          third-level route node). ASSISTments 2012's skills have no recorded grouping: UNANSWERABLE (NOT RECORDED).
  SCHOOL  the re-encounter falls in school hours, Monday-Friday 07:30-15:00 local (1), against outside them (0).
          Local time: ASSISTments start_time and Bridge's First Transaction Time as recorded (assumed local); EDM Cup's
          UNIX times in America/New_York (an assumption: most ASSISTments schools are in the US Northeast; stated as a
          bound on the reading). XES3G5M is an after-school platform: UNANSWERABLE (NOT A CLASS CONTEXT).
Knowledge type as fact against procedure is NOT coded: none of the four corpora records it and coding it would need a
model or a rule set with no reference; it is deferred as a named rival (CONTEXT-FORGETTING-REVIEW.md). Response format
(FMT) is the recorded knowledge-type proxy, and the component family heterogeneity is reported (FAMILY, below).

POSITIVITY (before any reading; read on the schedule and the moderator only): a reference r as above and at least two
long bins readable at BOTH levels, and at least 30 learners with re-encounters at both levels. EASY's level uses the
components' first-encounter accuracy over all learners, the one outcome aggregate used before reading (it is the
registered check's own conditioning variable, not a gap effect). Otherwise "UNANSWERABLE (POSITIVITY): <m> ON <corpus>".

VERDICTS (registered; MIN_EFFECT = .01, a tenth of the largest corpus difference at 30d):
  "MODERATES: <m> ON <corpus>: LEVEL 1 FORGETS MORE"   Delta_long <= -.01 and its 95% interval below 0
  "MODERATES: <m> ON <corpus>: LEVEL 1 FORGETS LESS"   Delta_long >= +.01 and its 95% interval above 0
  "NO MODERATION AT MIN_EFFECT: <m> ON <corpus>"        the 95% interval inside [-.01, +.01]
  "INCONCLUSIVE: <m> ON <corpus>"                       otherwise
  "NOT READ (FLOOR): <m> ON <corpus>"                   when a floor check below failed for that pair
  "UNANSWERABLE (POSITIVITY | NOT RECORDED | NOT A CLASS CONTEXT): <m> ON <corpus>"
The sign is read from Delta_long's signed value (never from |Delta|): level 1 minus level 0, more negative = more
forgetting at level 1.

TWO-RATE READING (per level, per corpus; registered form, reported with intervals, no verdict string). On the
1h-referenced gap effect G_l(b; 1h) at the readable bins 1d..60d, at each bin's median gap g (days):
  G(g) = -L (1 - exp(-g / TAU_L)) - R (1 - exp(-g / TAU_S)),  TAU_L = 1 d (labile), TAU_S = 365 d (stable)
fitted by least squares weighted by the bootstrap variance of each bin, in each resample. Reported: L (the labile
amplitude, probability scale), s30 = R (1 - exp(-30/365)) (the stable loss over 30 days) and their level differences.
TAU_L 3 d is reported as a sensitivity. Needs the 1h cell readable at the level ("TWO-RATE UNREADABLE (1h)" else).
  "which context moves the labile share": dL = L_1 - L_0 with interval; "which moves the stable rate": ds30.

CORPUS AS RIVAL (registered). For each moderator recorded on at least three corpora: each corpus's 30d drop
G(30d; 1h) re-weighted to a common level mix (the mean over those corpora of the level-1 share in the 30d bin):
D_std = w G_1(30d; 1h) + (1 - w) G_0(30d; 1h), against the corpus's own mix. Spread = max - min over corpora.
  "CORPUS DIFFERENCE EXPLAINED BY <m>"       spread(D_std) <= .5 spread(D_own)
  "CORPUS DIFFERENCE PARTLY EXPLAINED BY <m>" .5 < ratio <= .8
  "CORPUS DIFFERENCE NOT EXPLAINED BY <m>"   ratio > .8
and, per level, the spread of G_l(30d; 1h) over corpora (if the corpora agree within a level, the moderator carries
the difference). A moderator whose levels are identically distributed across corpora cannot explain anything; the
ratio says so.

FAMILY (reported, no verdict): the component family (Bridge: unit; EDM Cup: CCSS domain such as 6.RP; XES3G5M: the
route's second level; ASSISTments: none recorded) as a categorical moderator over families with readable 1d and 30d
cells: each family's G_f(30d; 1d), and the between-family SD less the sampling SD (a method-of-moments tau).

UNLOGGED PRACTICE (a bound, not a reading). Practice outside the platform during a gap is unobserved. If a share u of
gaps held unlogged practice that restored the component to its 1d level, the true forgetting at bin b is at most
D(b) / (1 - u): stated per corpus for u .1 and .3, with SCHOOL's out-of-school share as the only recorded hint.

FLOOR (run first, on drawn outcomes on each corpus's own schedule and its REAL moderator assignment; no real outcome
read). The retention check's floor generator (theta ~ N(logit .7, 1), b_c ~ N(0, .5), +.3 log(1 + nprior), its
selection on late return and on hard components), plus: a level main effect +.3 logit, and selection on the
moderator (theta -= .5 z(the learner's share of level-1 re-encounters)). Worlds:
  MF-NULL    delta .25 at both levels                              (no moderation)
  MF-MORE    delta .30 at level 1, .20 at level 0                  (level 1 forgets more)
  MF-LESS    delta .20 at level 1, .30 at level 0                  (level 1 forgets less)
  MF-LABILE  delta .25 at both levels, plus +.8 exp(-g / 1 d) logit at level 1 (a labile boost, same stable rate)
  MF-STABLE  delta .25 at both levels, plus -.006 g logit per day at level 1 (a faster stable loss, same labile part)
Truth: the statistic on the world's TRUE probabilities over the same rows and design (retention_ref.curve's FL-READ
convention), Delta_true.
Checks (per moderator and corpus; each must pass or that pair is NOT READ (FLOOR)):
  MF-NULL   |Delta_long| <= max(.01, 2.58 se) and the verdict is not MODERATES
  MF-MORE   the verdict is "... LEVEL 1 FORGETS MORE" and |Delta_long - Delta_true_long| <= max(.01, 2.58 se)
  MF-LESS   the verdict is "... LEVEL 1 FORGETS LESS" and |Delta_long - Delta_true_long| <= max(.01, 2.58 se)
  MF-RATE   (two-rate, where both levels' 1h cells are readable) in MF-LABILE the 95% interval of dL lies above 0 and
            |ds30| < dL / 2; in MF-STABLE the interval of ds30 lies above 0 and |dL| < ds30 / 2 (the plant lands mostly
            on its own term; L and s30 are losses, so more forgetting at level 1 is a positive difference). Failing MF-RATE withholds only the
            two-rate reading of that pair.
The plants are the size of the effect read: delta .30 against .20 gives a long-gap Delta of a few points of
correctness, the order of the corpus differences (.01 to .09 at 30d).

PRIORS (written before the real reading). PROG moderates with level 1 forgetting LESS (being taught keeps material
fresh) on ASSISTments and Bridge .6; FMT selected-response forgets less .5; EASY: no moderation at MIN_EFFECT .5
(Slamecka & McElree: rate independent of degree of learning); SAME forgets less (item memory) .6; INTV forgets more
(interference) .4 and less (related practice maintains) .3; REL forgets less .55; SCHOOL no moderation .5. Corpus
difference explained by any one moderator .2.

    python3 ctx_forget.py prep <corpus>|all     # enriched moderator caches in the scratchpad (asserted against the check's rows)
    python3 ctx_forget.py pos <corpus>|all      # out/pos-<corpus>.json: positivity per moderator (no outcome read)
    python3 ctx_forget.py floor <corpus>|all    # out/floor-<corpus>-<m>.json (drawn outcomes); skips what is on disk
    python3 ctx_forget.py feas                  # out/feasibility.json
    python3 ctx_forget.py read <corpus>|all     # out/read-<corpus>-<m>.json (real outcomes; floor must be on disk)
    python3 ctx_forget.py family <corpus>|all   # out/family-<corpus>.json
    python3 ctx_forget.py summary               # out/summary.json: verdicts, two-rate table, corpus-as-rival
Every unit writes its own file and a rerun skips it; no unit runs near 30 minutes.
"""
from __future__ import annotations

import csv
import io
import json
import math
import os
import sys
import time
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = HERE / "out"
sys.path.insert(0, str(REPO / "shared"))
sys.path.insert(0, str(REPO / "studies/models/e3-gap-decomposition"))
import retention_ref as R  # noqa: E402

PUBLIC = R.PUBLIC
BINS, NB, DAY, HOUR = R.BINS, R.NB, R.DAY, R.HOUR
MODS = ["PROG", "FMT", "EASY", "SAME", "INTV", "REL", "SCHOOL"]
NOT_RECORDED = {("PROG", "xes3g5m"): "NOT RECORDED", ("FMT", "kddcup2010-bridge06"): "NOT RECORDED",
                ("REL", "assist2012"): "NOT RECORDED", ("SCHOOL", "xes3g5m"): "NOT A CLASS CONTEXT"}
MIN_EFFECT = 0.01
LONG = ["7d", "14d", "30d"]
TAU_L, TAU_S = 1.0, 365.0
B_READ, B_FLOOR, SEED = 1000, 200, 20261206
MID = {b: v / DAY for b, v in R.NOMINAL}


def scr() -> Path:
    d = R.scratch().parent / "ctxf"
    d.mkdir(parents=True, exist_ok=True)
    return d


# ------------------------------------------------------------------------------------------------ enrichment (prep)
def _codes(a):
    return np.unique(np.asarray(a), return_inverse=True)[1].astype(np.int64)


def _local(epoch_s, tz):
    """Local hour (float) and weekday (0 Monday) of UNIX seconds in an IANA zone."""
    import datetime as dt
    from zoneinfo import ZoneInfo
    z = ZoneInfo(tz)
    hr = np.empty(len(epoch_s)); wd = np.empty(len(epoch_s), np.int8)
    # one conversion per distinct hour bucket keeps this fast
    hb = np.floor(epoch_s / 3600.0).astype(np.int64)
    u, inv = np.unique(hb, return_inverse=True)
    off, wdu = np.empty(len(u)), np.empty(len(u), np.int8)
    for j, h in enumerate(u):
        t = dt.datetime.fromtimestamp(int(h) * 3600, z)
        off[j] = t.utcoffset().total_seconds(); wdu[j] = t.weekday()
    loc = epoch_s + off[inv]
    hr = (loc % 86400.0) / 3600.0
    wd = ((np.floor(loc / 86400.0).astype(np.int64) + 3) % 7).astype(np.int8)   # 1970-01-01 was a Thursday
    return hr, wd


def _naive(strings):
    """Hour and weekday of naive local 'YYYY-MM-DD HH:MM:SS' strings (as recorded)."""
    t = np.array(strings, dtype="datetime64[s]").astype(np.int64).astype(np.float64)
    return (t % 86400.0) / 3600.0, ((np.floor(t / 86400.0).astype(np.int64) + 3) % 7).astype(np.int8), t


def prep_assist(base):
    csv.field_size_limit(10_000_000)
    item, cont, fmt, ts = [], [], [], []
    with zipfile.ZipFile(Path(os.environ.get("ASSIST_DIR", R.scratch())) / "assist2012.zip") as zf:
        (name,) = zf.namelist()
        r = csv.reader(io.TextIOWrapper(zf.open(name), encoding="utf-8"))
        h = next(r)
        iu, isk, it, ic, io_, ipt, ip, ia = (h.index(k) for k in ("user_id", "skill_id", "start_time", "correct",
                                                                    "original", "problem_type", "problem_id",
                                                                    "assignment_id"))
        for row in r:
            if row[io_] != "1" or not row[isk] or row[ipt] == "open_response" or row[ic] not in ("0", "1"):
                continue
            item.append(row[ip]); cont.append(row[ia]); fmt.append(row[ipt] in ("choose_1", "choose_n"))
            ts.append(row[it][:19])
    hr, wd, t = _naive(ts)
    assert len(t) == len(base["t"]) and np.array_equal(t, base["t"]), "assist2012 rows differ from the check's cache"
    return dict(item=_codes(item), cont=_codes(cont), fam=np.full(len(t), -1), rel=np.full(len(t), -1),
                fmt=np.array(fmt, np.int8), hour=hr, wday=wd), {"problem_types_selected_share": float(np.mean(fmt))}


def prep_xes(base):
    s = R.scratch()
    xd = Path(os.environ.get("XES_DIR", s / "xes3g5m"))
    route = json.loads((xd / "cid2route.json").read_text())
    qs = json.loads((xd / "XES3G5M/metadata/questions.json").read_text())
    q_t, c_s, ts = [], [], []
    with open(xd / "attempts.tsv") as f:
        for line in f:
            _u, q, cs, _r, t = line.rstrip("\n").split("\t")
            q_t.append(q); c_s.append(cs); ts.append(float(t) / 1000.0)
    t = np.array(ts)
    assert np.array_equal(t, base["t"]), "xes3g5m rows differ from the check's cache"
    uq, qinv = np.unique(np.array(q_t), return_inverse=True)
    fq = np.array([{"单选": 1, "填空": 0}.get(qs.get(str(q), {}).get("type"), -1) for q in uq], np.int8)
    uc, cinv = np.unique(np.array(c_s), return_inverse=True)
    r1 = [route.get(c.split("_")[0], []) for c in uc]
    fam_s = ["/".join(x[:2]) if len(x) >= 2 else "" for x in r1]
    rel_s = ["/".join(x[:3]) if len(x) >= 3 else "" for x in r1]
    fam_c = _codes(fam_s); rel_c = _codes(rel_s)
    fam_c[np.array([x == "" for x in fam_s])] = -1; rel_c[np.array([x == "" for x in rel_s])] = -1
    hr, wd = _local(t, "Asia/Shanghai")
    return dict(item=qinv.astype(np.int64), cont=np.full(len(t), -1), fam=fam_c[cinv], rel=rel_c[cinv],
                fmt=fq[qinv], hour=hr, wday=wd), {"question_types_unknown_share": float(np.mean(fq[qinv] < 0))}


def prep_kdd(base):
    import pandas as pd
    import subprocess
    sys.path.insert(0, str(REPO / "studies/measurement/flight1-bridge06"))
    import flight1_bridge06 as FB
    path = FB.data_path("KDD_BRIDGE06")
    with open(path, encoding="utf-8") as fh:
        head = fh.readline().rstrip("\n").split("\t")
    cols = FB.RUN_FIELDS + ["Problem Hierarchy"]
    fields = sorted(head.index(c) + 1 for c in cols)
    proc = subprocess.Popen(["cut", "-f", ",".join(map(str, fields)), str(path)], stdout=subprocess.PIPE)
    raw = pd.read_csv(io.TextIOWrapper(proc.stdout, encoding="utf-8"), sep="\t", dtype=str, quoting=3,
                      keep_default_na=False, na_values=[""])
    assert proc.wait() == 0
    cfa = pd.to_numeric(raw["Correct First Attempt"], errors="coerce")
    raw = raw[cfa.isin([0, 1]).values].copy()
    raw = raw[raw["KC(SubSkills)"].notna()]
    ft = pd.to_datetime(raw["First Transaction Time"])
    df = pd.DataFrame({"user": raw["Anon Student Id"].values, "item": (raw["Problem Name"] + ":" + raw["Step Name"]).values,
                       "ts": ((ft - ft.min()).dt.total_seconds()).astype(np.int64).values,
                       "abs": (ft.astype("int64") // 10**9).values.astype(np.int64),
                       "cfa": raw["Correct First Attempt"].astype(int).values,
                       "hier": raw["Problem Hierarchy"].fillna("").values,
                       "file_order": raw.index.values.astype(np.int64)})
    del raw
    df = df.drop_duplicates(["user", "item", "ts"])
    n_u = df.groupby("user")["user"].transform("size").values
    d = df[n_u >= FB.MIN_ROWS].sort_values(["user", "ts", "file_order"], kind="stable").reset_index(drop=True)
    uid = _codes(d.user.values)
    assert np.array_equal(uid, base["learner"]) and np.array_equal(d.ts.values.astype(np.float64), base["t"]) \
        and np.array_equal(d.cfa.values.astype(np.int8), base["y"]), "bridge06 rows differ from the flight-1 cache"
    unit = [h.split(",")[0].strip() for h in d.hier.values]
    sec = list(d.hier.values)
    hr = (d["abs"].values % 86400) / 3600.0
    wd = ((d["abs"].values // 86400 + 3) % 7).astype(np.int8)
    return dict(item=_codes(d.item.values), cont=_codes(unit), fam=_codes(unit), rel=_codes(sec), fmt=np.full(len(d), -1),
                hour=hr, wday=wd), {"units": int(len(set(unit))), "sections": int(len(set(sec)))}


def prep_edm(base):
    import inspect
    sys.path.insert(0, str(REPO / "studies/models/state-estimator-benchmark/code"))
    import bench_edmcup as E
    src = inspect.getsource(E.build)
    src = src.replace('"scorer": np.array([x["scorer"] for x in table], dtype=np.int8)}',
                      '"scorer": np.array([x["scorer"] for x in table], dtype=np.int8),\n'
                      '           "log": np.array([x["log"] for x in table]), "problem": np.array([x["problem"] for x in table]),\n'
                      '           "kcs": np.array(["|".join(x["kc"]) for x in table])}')
    assert '"log": np.array' in src
    ns = dict(vars(E)); exec(src, ns)
    ed = Path(os.environ.get("EDMCUP_DIR", R.scratch().parent / "e3data/edmcup"))
    with open(ed / "assignment_details.csv", newline="") as a, open(ed / "problem_details.csv", newline="") as pr:
        a2s, p2k = E.load_maps(a, pr)
    with open(scr() / "edm/action_logs.csv", newline="") as al:
        arr, rep = ns["build"](al, a2s, p2k, keep_uor=True)
    del a2s
    t = arr["t_ms"].astype(np.float64) / 1000.0
    assert np.array_equal(t, base["t"]) and np.array_equal(arr["y"], base["y"]) \
        and np.array_equal(arr["learner"], base["learner"]) and np.array_equal(arr["combo"], base["comp"]), \
        "edmcup rows differ from the check's cache"
    logs = set(arr["log"].tolist())
    l2seq = {}
    with open(ed / "assignment_details.csv", newline="") as a:
        r = csv.reader(a); h = next(r); ia, isq = h.index("assignment_log_id"), h.index("sequence_id")
        for row in r:
            if row[ia] in logs:
                l2seq[row[ia]] = row[isq]
    seqmod = {}
    with open(ed / "sequence_details.csv", newline="") as f:
        r = csv.reader(f); h = next(r)
        i0, i2, i3 = h.index("sequence_id"), h.index("sequence_folder_path_level_2"), h.index("sequence_folder_path_level_3")
        for row in r:
            seqmod[row[i0]] = row[i2] + "/" + row[i3] if row[i3] else ""
    p2t = E.load_types(open(ed / "problem_details.csv", newline=""))
    mod = [seqmod.get(l2seq.get(lg, ""), "") for lg in arr["log"]]
    cont = _codes(mod); cont[np.array([m == "" for m in mod])] = -1
    sel = {"Multiple Choice": 1, "Check All That Apply": 1, "Ungraded Open Response": -1}
    fmt = np.array([sel.get(p2t.get(p, ""), 0) for p in arr["problem"]], np.int8)
    k0 = [k.split("|")[0] for k in arr["kcs"]]
    dom = [".".join(k.split(".")[:2]) if k != E.NO_SKILL else "" for k in k0]
    clu = [".".join(k.split(".")[:3]) if k != E.NO_SKILL else "" for k in k0]
    fam = _codes(dom); fam[np.array([x == "" for x in dom])] = -1
    rel = _codes(clu); rel[np.array([x == "" for x in clu])] = -1
    hr, wd = _local(t, "America/New_York")
    return dict(item=arr["item"].astype(np.int64), cont=cont, fam=fam, rel=rel, fmt=fmt, hour=hr, wday=wd), \
        {"rows_no_module": int((cont < 0).sum()), "modules": int(cont.max() + 1),
         "selected_share": float(np.mean(fmt == 1)), "ungraded_share": float(np.mean(fmt < 0))}


PREP = {"assist2012": prep_assist, "xes3g5m": prep_xes, "kddcup2010-bridge06": prep_kdd, "edmcup2023": prep_edm}


def ctx(corpus):
    p = scr() / f"{corpus}-ctx.npz"
    if not p.exists():
        base = R.rows(corpus)
        t0 = time.time()
        e, rep = PREP[corpus](base)
        np.savez(p, **e)
        (scr() / f"{corpus}-ctx.json").write_text(json.dumps(dict(rep, rows=len(e["item"]),
                                                                  seconds=round(time.time() - t0))))
    z = np.load(p)
    return {k: z[k] for k in z.files}


# ------------------------------------------------------------------------------------------------ moderators
def moderators(d, e, pr):
    """Per binned re-encounter (pr = retention_ref.prepare): {moderator: level in {-1, 0, 1}}."""
    n = len(d["t"])
    learner, comp, t, row = d["learner"], d["comp"], d["t"], d["row"]
    pos = pr["pos"]
    # previous encounter of the same (learner, component): the row before pos in (learner, comp, t, row) order
    o2 = np.lexsort((row, t, comp, learner))
    prev2 = np.empty(n, np.int64); prev2[o2] = np.r_[-1, o2[:-1]]
    pv = prev2[pos]
    # learner time order position (rows strictly between the two encounters)
    o = np.lexsort((row, t, learner))
    rank = np.empty(n, np.int64); rank[o] = np.arange(n)
    between = rank[pos] - rank[pv] - 1
    m = {}
    cont = e["cont"]
    m["PROG"] = np.where((cont[pos] < 0) | (cont[pv] < 0), -1, (cont[pos] == cont[pv]).astype(np.int64))
    m["FMT"] = e["fmt"][pos].astype(np.int64)
    m["EASY"] = (pr["cdiff"] >= np.median(pr["cdiff"])).astype(np.int64)
    # SAME: item seen earlier by the learner (any earlier row with the same item)
    oi = np.lexsort((row, t, e["item"], learner))
    li, ii = learner[oi], e["item"][oi]
    firsti = np.r_[True, (li[1:] != li[:-1]) | (ii[1:] != ii[:-1])]
    seen = np.empty(n, bool); seen[oi] = ~firsti
    m["SAME"] = seen[pos].astype(np.int64)

    def split(cnt):
        lev = np.full(len(pos), -1, np.int64)
        for b in range(NB):
            mb = pr["bin"] == b
            if mb.any():
                lev[mb] = (cnt[mb] > np.median(cnt[mb])).astype(np.int64)
        return lev
    m["INTV"] = split(between.astype(np.float64))
    rel = e["rel"]
    if (rel >= 0).any():
        # rows of the learner in the same group strictly between the encounters, excluding the component itself:
        # count group rows by prefix sums in learner-time order
        rg = np.where(rel >= 0, rel, rel.max() + 1)
        cnt = np.zeros(len(pos))
        lo_ = rank[pv]; hi_ = rank[pos]
        grp = rg[pos]
        ordrel = rg[o]
        ordcomp = comp[o]
        # per group, a cumulative count over the learner-ordered stream (all learners concatenated; spans stay
        # inside one learner because both ends belong to the same learner)
        for gval in np.unique(grp):
            sel = grp == gval
            ind = (ordrel == gval).astype(np.int64)
            cs = np.r_[0, np.cumsum(ind)]
            cnt[sel] = cs[hi_[sel]] - cs[lo_[sel] + 1]
        # rows of the component itself never fall between its own consecutive encounters
        lev = split(cnt)
        lev[rel[pos] < 0] = -1
        m["REL"] = lev
    else:
        m["REL"] = np.full(len(pos), -1, np.int64)
    hr, wd = e["hour"][pos], e["wday"][pos]
    m["SCHOOL"] = ((wd < 5) & (hr >= 7.5) & (hr < 15.0)).astype(np.int64)
    return m


# ------------------------------------------------------------------------------------------------ the statistic
def fit(pr, v_all, lev_all, B, seed=SEED, keep_draws=False, cells=None, cuts=None):
    """Moderated retention regression. pr: retention_ref.prepare output; v_all: outcome or probability per binned row;
    lev_all: level per binned row (-1 dropped; any number of levels 0..K-1). Returns cells, point and draws."""
    keep = lev_all >= 0
    K = int(lev_all[keep].max()) + 1 if keep.any() else 0
    L_all = np.unique(pr["learner"], return_inverse=True)[1]
    nL = int(L_all.max()) + 1
    cell = pr["bin"] * max(K, 1) + np.where(keep, lev_all, 0)
    if cells is None:
        readable = np.zeros(NB * K, bool)
        for b in range(NB):
            for l in range(K):
                j = b * K + l
                mb = keep & (cell == j)
                if mb.sum() < R.MIN_ROWS:
                    continue
                other = np.zeros(nL, bool)
                if readable.any():
                    other[np.unique(L_all[keep & np.isin(cell, np.flatnonzero(readable))])] = True
                inb = np.zeros(nL, bool); inb[np.unique(L_all[mb])] = True
                if not readable.any() or (inb & other).sum() >= R.MIN_LEARNERS:
                    readable[j] = True
    else:
        readable = np.array(cells, bool)
    m = keep & readable[cell]
    if cuts is None:
        cuts = np.quantile(pr["cdiff"][m], np.arange(1, R.NCD) / R.NCD).tolist() if m.any() else []
    rb = np.flatnonzero(readable)
    ref0 = next((j for j in rb if j % K == 0), None) if K else None
    if ref0 is None or m.sum() == 0:
        return {"readable": readable.tolist(), "K": K, "unreadable": True}
    cols_cells = [j for j in rb if j != ref0]
    cm = cell[m]
    cols = [cm == j for j in cols_cells]
    cols.append(pr["last"][m] == 1)
    cols += [pr["npb"][m] == k for k in range(1, len(R.NPRIOR_EDGES) + 1)]
    cols += [pr["cab"][m] == k for k in range(1, 4)]
    cq = np.searchsorted(np.array(cuts), pr["cdiff"][m], side="right")
    cols += [cq == k for k in range(1, R.NCD)]
    cols += [pr["lexb"][m] == k for k in range(1, len(R.LEXP_EDGES) + 1)]
    X = np.stack(cols, 1).astype(np.float64)
    L, v = L_all[m], v_all[m].astype(np.float64)
    cnt = np.bincount(L, minlength=nL).astype(np.float64)
    dm = lambda a: a - (np.bincount(L, weights=a, minlength=nL) / np.maximum(cnt, 1))[L]
    Xd = np.stack([dm(X[:, j]) for j in range(X.shape[1])], 1)
    vd = dm(v)
    k = X.shape[1]
    nc = len(cols_cells)
    XtX = np.zeros((nL, k, k)); Xtv = np.zeros((nL, k))
    for i in range(k):
        Xtv[:, i] = np.bincount(L, weights=Xd[:, i] * vd, minlength=nL)
        for j in range(i, k):
            XtX[:, i, j] = XtX[:, j, i] = np.bincount(L, weights=Xd[:, i] * Xd[:, j], minlength=nL)
    c0 = R._solve(XtX.sum(0), Xtv.sum(0), nc)
    rng = np.random.default_rng(seed)
    XtX2 = XtX.reshape(nL, k * k)
    bc = np.empty((B, nc))
    for r in range(B):
        w = rng.multinomial(nL, np.full(nL, 1.0 / nL)).astype(np.float64)
        bc[r] = R._solve((w @ XtX2).reshape(k, k), w @ Xtv, nc)
    full = lambda vec: dict(zip([int(j) for j in cols_cells], vec)) | {int(ref0): 0.0}
    rows_cell = np.bincount(cm, minlength=NB * K)
    lrn_cell = [int(len(np.unique(L[cm == j]))) for j in range(NB * K)]
    gap_med = [float(np.median(pr["gap"][m][cm == j]) / DAY) if rows_cell[j] else float("nan") for j in range(NB * K)]
    both = np.zeros(nL, bool)
    if K >= 2:
        has = np.stack([np.bincount(L[(cm % K) == l], minlength=nL) > 0 for l in range(K)], 1)
        both = has.all(1)
    return {"K": K, "readable": readable.tolist(), "ref_cell": int(ref0), "cols_cells": [int(j) for j in cols_cells],
            "point": c0.tolist(), "draws": bc, "rows_cell": rows_cell.tolist(), "learners_cell": lrn_cell,
            "gap_median_days": gap_med, "learners_both_levels": int(both.sum()), "n_learners": int((cnt > 0).sum()),
            "cuts": cuts}


def coef(f, which="point"):
    """c[b, l] as an (NB, K) array (nan where unreadable), for the point (1-D) or every draw (B, NB, K)."""
    K = f["K"]
    if which == "point":
        c = np.full(NB * K, np.nan); c[f["ref_cell"]] = 0.0
        c[f["cols_cells"]] = f["point"]
        return c.reshape(NB, K)
    B = f["draws"].shape[0]
    c = np.full((B, NB * K), np.nan); c[:, f["ref_cell"]] = 0.0
    c[:, f["cols_cells"]] = f["draws"]
    return c.reshape(B, NB, K)


def _ci(x):
    x = np.asarray(x)
    x = x[np.isfinite(x)]
    if not len(x):
        return [float("nan")] * 2
    q = np.percentile(x, [2.5, 97.5])
    return [float(q[0]), float(q[1])]


def two_rate(G, g, w, tau_l=TAU_L):
    """Weighted LS of G(g) = -L (1 - e^(-g/tau_l)) - R (1 - e^(-g/TAU_S)); returns (L, s30)."""
    A = np.stack([-(1 - np.exp(-g / tau_l)), -(1 - np.exp(-g / TAU_S))], 1)
    sw = np.sqrt(w)
    sol = np.linalg.lstsq(A * sw[:, None], G * sw, rcond=None)[0]
    return float(sol[0]), float(sol[1] * (1 - math.exp(-30 / TAU_S)))


def summarise(f, shares=None):
    """Registered readings of a two-level fit: Delta(b; 1d), Delta_long, level gaps, two-rate per level."""
    out = {"K": f.get("K"), "readable": f["readable"]}
    if f.get("unreadable") or f["K"] < 2:
        out["positivity"] = False
        return out
    c, cb = coef(f), coef(f, "draws")
    rd = np.array(f["readable"]).reshape(NB, 2)
    i1d = BINS.index("1d")
    if not rd[i1d].all():
        i1d = next((b for b in range(BINS.index("3d"), NB - 1) if rd[b].all()), i1d)
    longs = [b for b in LONG + ["60d"] if BINS.index(b) > i1d and rd[BINS.index(b)].all()][:3]
    pos_ok = bool(rd[i1d].all()) and len(longs) >= 2 and f["learners_both_levels"] >= R.MIN_LEARNERS
    out.update(positivity=pos_ok, ref_bin=BINS[i1d], long_bins=longs, learners_both_levels=f["learners_both_levels"],
               rows_cell=f["rows_cell"], learners_cell=f["learners_cell"])
    G = {}
    for l in range(2):
        G[l] = {}
        for b in range(NB):
            if rd[b, l] and rd[i1d, l]:
                pt = c[b, l] - c[i1d, l]; dr = cb[:, b, l] - cb[:, i1d, l]
                G[l][BINS[b]] = {"G": float(pt), "ci": _ci(dr), "se": float(np.std(dr))}
    out["G_ref"] = G
    out["level_gap"] = {BINS[b]: {"gap": float(c[b, 1] - c[b, 0]), "ci": _ci(cb[:, b, 1] - cb[:, b, 0])}
                        for b in range(NB) if rd[b].all()}
    if shares is not None:
        out["share_level1"] = shares
        i30 = BINS.index("30d")
        if rd[0].all() and rd[i30].all() and "30d" in shares:
            g1, g0 = float(c[i30, 1] - c[0, 1]), float(c[i30, 0] - c[0, 0])
            out["G_1h_30d"] = {"G1": g1, "G0": g0, "share": shares["30d"],
                               "own": shares["30d"] * g1 + (1 - shares["30d"]) * g0}
    if pos_ok:
        dl = {}
        draws = []
        for b in BINS[i1d + 1:]:
            j = BINS.index(b)
            if rd[j].all():
                pt = (c[j, 1] - c[i1d, 1]) - (c[j, 0] - c[i1d, 0])
                dr = (cb[:, j, 1] - cb[:, i1d, 1]) - (cb[:, j, 0] - cb[:, i1d, 0])
                dl[b] = {"D": float(pt), "ci": _ci(dr), "se": float(np.std(dr))}
                if b in longs:
                    draws.append(dr)
        out["Delta"] = dl
        lp = float(np.mean([dl[b]["D"] for b in longs]))
        ld = np.mean(draws, 0)
        out["Delta_long"] = {"D": lp, "ci": _ci(ld), "se": float(np.std(ld))}
        out["verdict_core"] = verdict_core(lp, _ci(ld))
    # two-rate per level on the 1h-referenced effect
    tr = {}
    i1h = 0
    for l in range(2):
        bins_l = [b for b in range(1, NB) if rd[b, l]]
        if not rd[i1h, l] or len(bins_l) < 3:
            tr[l] = {"readable": False}
            continue
        g = np.array([f["gap_median_days"][b * 2 + l] for b in bins_l])
        Gp = np.array([c[b, l] - c[i1h, l] for b in bins_l])
        Gd = np.stack([cb[:, b, l] - cb[:, i1h, l] for b in bins_l], 1)
        w = 1.0 / np.maximum(Gd.var(0), 1e-8)
        res = {}
        for tau in (TAU_L, 3.0):
            Lp, sp = two_rate(Gp, g, w, tau)
            dd = np.array([two_rate(Gd[r], g, w, tau) for r in range(len(Gd))])
            res[f"tau{tau:g}"] = {"L": Lp, "L_ci": _ci(dd[:, 0]), "s30": sp, "s30_ci": _ci(dd[:, 1]), "_d": dd}
        tr[l] = {"readable": True, "bins": [BINS[b] for b in bins_l], **res}
    if tr[0].get("readable") and tr[1].get("readable"):
        for tk in (f"tau{TAU_L:g}", "tau3"):
            a, b_ = tr[1][tk]["_d"], tr[0][tk]["_d"]
            tr[f"diff_{tk}"] = {"dL": tr[1][tk]["L"] - tr[0][tk]["L"], "dL_ci": _ci(a[:, 0] - b_[:, 0]),
                                "ds30": tr[1][tk]["s30"] - tr[0][tk]["s30"], "ds30_ci": _ci(a[:, 1] - b_[:, 1])}
    for l in (0, 1):
        for tk in (f"tau{TAU_L:g}", "tau3"):
            if tk in tr[l]:
                tr[l][tk].pop("_d")
    out["two_rate"] = {str(k): v for k, v in tr.items()}
    return out


def verdict_core(d, ci):
    if d <= -MIN_EFFECT and ci[1] < 0:
        return "LEVEL 1 FORGETS MORE"
    if d >= MIN_EFFECT and ci[0] > 0:
        return "LEVEL 1 FORGETS LESS"
    if ci[0] >= -MIN_EFFECT and ci[1] <= MIN_EFFECT:
        return "NO MODERATION AT MIN_EFFECT"
    return "INCONCLUSIVE"


def verdict_string(m, corpus, core):
    if core in ("LEVEL 1 FORGETS MORE", "LEVEL 1 FORGETS LESS"):
        return f"MODERATES: {m} ON {corpus}: {core}"
    if core == "NO MODERATION AT MIN_EFFECT":
        return f"NO MODERATION AT MIN_EFFECT: {m} ON {corpus}"
    if core.startswith("UNANSWERABLE") or core.startswith("NOT READ"):
        return f"{core}: {m} ON {corpus}"
    return f"INCONCLUSIVE: {m} ON {corpus}"


def shares_by_bin(pr, lev):
    out = {}
    for b in range(NB):
        mb = (pr["bin"] == b) & (lev >= 0)
        if mb.sum():
            out[BINS[b]] = float((lev[mb] == 1).mean())
    return out


# ------------------------------------------------------------------------------------------------ data per corpus
_CACHE = {}


def corpus_data(corpus):
    if corpus not in _CACHE:
        d = R.rows(corpus)
        e = ctx(corpus)
        pr = R.prepare(d["learner"], d["comp"], d["t"], d["y"], d["row"])
        _CACHE.clear()
        _CACHE[corpus] = (d, e, pr, moderators(d, e, pr))
    return _CACHE[corpus]


def answerable(m, corpus):
    return (m, corpus) not in NOT_RECORDED


def run_pos(corpus, force=False):
    p = OUT / f"pos-{corpus}.json"
    if p.exists() and not force:
        return json.loads(p.read_text())
    d, e, pr, M = corpus_data(corpus)
    res = {"corpus": corpus, "binned_rows": int(len(pr["pos"])), "moderators": {}}
    for m in MODS:
        lev = M[m]
        if not answerable(m, corpus):
            res["moderators"][m] = {"status": f"UNANSWERABLE ({NOT_RECORDED[(m, corpus)]})"}
            continue
        f = fit(pr, np.zeros(len(pr["pos"])), lev, B=2)        # schedule only: outcome all zero, no outcome read
        s = summarise(f) if not f.get("unreadable") else {"positivity": False}
        res["moderators"][m] = {"defined_share": float((lev >= 0).mean()), "share_level1": shares_by_bin(pr, lev),
                                "readable": f["readable"], "rows_cell": f.get("rows_cell"),
                                "learners_both_levels": f.get("learners_both_levels"),
                                "positivity": bool(s.get("positivity")),
                                "two_rate_1h_readable": [bool(np.array(f["readable"]).reshape(NB, -1)[0, l])
                                                          for l in range(f.get("K", 0) or 0)],
                                "status": "OK" if s.get("positivity") else "UNANSWERABLE (POSITIVITY)"}
    OUT.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(res, indent=1) + "\n")
    print(corpus, {m: v["status"] for m, v in res["moderators"].items()}, flush=True)
    return res


# ------------------------------------------------------------------------------------------------ floor
WORLDS = {"MF-NULL": (.25, .25, 0.0, 0.0), "MF-MORE": (.30, .20, 0.0, 0.0), "MF-LESS": (.20, .30, 0.0, 0.0),
          "MF-LABILE": (.25, .25, 0.8, 0.0), "MF-STABLE": (.25, .25, 0.0, 0.006)}


def floor_world(d, pr, lev_rows, world, seed):
    """Drawn outcomes on the corpus schedule with a moderated forgetting plant; lev_rows: level per corpus row."""
    rng = np.random.default_rng(seed)
    learner, comp, t = d["learner"], d["comp"], d["t"]
    n = len(t)
    o2 = np.lexsort((d["row"], t, comp, learner))
    l2, c2 = learner[o2], comp[o2]
    first2 = np.r_[True, (l2[1:] != l2[:-1]) | (c2[1:] != c2[:-1])]
    start2 = np.maximum.accumulate(np.where(first2, np.arange(n), 0))
    npr = np.empty(n); npr[o2] = np.arange(n) - start2
    gd = np.zeros(n); gd[o2] = np.where(first2, 0.0, np.r_[0.0, np.diff(t[o2])]) / DAY
    nL, nC = int(learner.max()) + 1, int(comp.max()) + 1
    theta = rng.normal(math.log(.7 / .3), 1.0, nL)
    bc = rng.normal(0, .5, nC)
    z = lambda x: (x - x.mean()) / (x.std() + 1e-12)
    long_share = np.bincount(pr["learner"], weights=(pr["gap"] > 3 * DAY).astype(float), minlength=nL) / \
        np.maximum(np.bincount(pr["learner"], minlength=nL), 1)
    cm = np.bincount(comp[pr["pos"]], weights=np.log(pr["gap"]), minlength=nC) / \
        np.maximum(np.bincount(comp[pr["pos"]], minlength=nC), 1)
    lv = np.where(lev_rows > 0, 1.0, 0.0)
    sh1 = np.bincount(learner, weights=lv, minlength=nL) / np.maximum(np.bincount(learner, minlength=nL), 1)
    theta = theta - 0.8 * z(long_share) - 0.5 * z(sh1)
    bc = bc + 0.5 * z(cm)
    d1, d0, lab, stab = WORLDS[world]
    delta = np.where(lv > 0, d1, d0)
    eta = theta[learner] - bc[comp] + 0.3 * np.log1p(npr) + 0.3 * lv - delta * np.log1p(gd) \
        + lab * lv * np.exp(-gd / 1.0) - stab * lv * gd
    p = R._sig(eta)
    return (rng.random(n) < p).astype(np.int8), p


def floor_checks(s, s_true, world):
    if not s.get("positivity") or "Delta_long" not in s:
        return {"ok": False, "why": "positivity"}
    D, se = s["Delta_long"]["D"], s["Delta_long"]["se"]
    tol = max(.01, 2.58 * se)
    core = s["verdict_core"]
    Dt = s_true["Delta_long"]["D"] if "Delta_long" in s_true else float("nan")
    if world == "MF-NULL":
        ok = abs(D) <= tol and not core.startswith("LEVEL 1")
    elif world == "MF-MORE":
        ok = core == "LEVEL 1 FORGETS MORE" and abs(D - Dt) <= tol
    elif world == "MF-LESS":
        ok = core == "LEVEL 1 FORGETS LESS" and abs(D - Dt) <= tol
    else:
        ok = True
    return {"ok": bool(ok), "Delta_long": D, "se": se, "tol": tol, "Delta_true_long": Dt, "core": core}


def rate_check(s_lab, s_stab):
    """MF-RATE: the labile plant lands on L (dL > 0), not on s30; the stable plant lands on s30 (ds30 > 0: level 1
    loses more over 30 days), not on L. s30 and L are losses, so more forgetting at level 1 is a POSITIVE difference."""
    k = f"diff_tau{TAU_L:g}"
    a, b = s_lab.get("two_rate", {}).get(k), s_stab.get("two_rate", {}).get(k)
    if not a or not b:
        return {"ok": None, "why": "two-rate unreadable (1h)"}
    ok = a["dL_ci"][0] > 0 and abs(a["ds30"]) < a["dL"] / 2 and b["ds30_ci"][0] > 0 and abs(b["dL"]) < b["ds30"] / 2
    return {"ok": bool(ok), "labile": a, "stable": b}


def strip(s):
    return {k: v for k, v in s.items() if k not in ("rows_cell", "learners_cell")}


def run_floor(corpus, m, force=False):
    p = OUT / f"floor-{corpus}-{m}.json"
    if p.exists() and not force:
        return json.loads(p.read_text())
    if not answerable(m, corpus):
        return None
    pos = json.loads((OUT / f"pos-{corpus}.json").read_text())["moderators"][m]
    if not pos["positivity"]:
        return None
    t0 = time.time()
    d, e, pr0, M = corpus_data(corpus)
    lev_b = M[m]
    lev_rows = np.full(len(d["t"]), -1, np.int64); lev_rows[pr0["pos"]] = lev_b
    res = {"corpus": corpus, "moderator": m, "B": B_FLOOR, "worlds": {}}
    summ = {}
    for wi, w in enumerate(WORLDS):
        y, ptrue = floor_world(d, pr0, lev_rows, w, SEED + 31 * (wi + 1) + MODS.index(m))
        pr = R.prepare(d["learner"], d["comp"], d["t"], y, d["row"])
        assert np.array_equal(pr["pos"], pr0["pos"])
        lev = M[m]
        f = fit(pr, y[pr["pos"]], lev, B=B_FLOOR)
        s = summarise(f)
        ft = fit(pr, ptrue[pr["pos"]], lev, B=2, cells=f["readable"], cuts=f["cuts"])
        st = summarise(ft)
        summ[w] = s
        res["worlds"][w] = {"read": strip(s), "true": {k: st.get(k) for k in ("Delta", "Delta_long", "G_ref")},
                            "check": floor_checks(s, st, w)}
    res["checks"] = {w: res["worlds"][w]["check"]["ok"] for w in ("MF-NULL", "MF-MORE", "MF-LESS")}
    res["rate_check"] = rate_check(summ["MF-LABILE"], summ["MF-STABLE"])
    res["floor_ok"] = all(res["checks"].values())
    res["seconds"] = round(time.time() - t0)
    p.write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(corpus, m, res["checks"], "rate", res["rate_check"].get("ok"), res["seconds"], "s", flush=True)
    return res


# ------------------------------------------------------------------------------------------------ real reading
def run_read(corpus, m, force=False):
    p = OUT / f"read-{corpus}-{m}.json"
    if p.exists() and not force:
        return json.loads(p.read_text())
    if not answerable(m, corpus):
        core = f"UNANSWERABLE ({NOT_RECORDED[(m, corpus)]})"
        res = {"corpus": corpus, "moderator": m, "verdict": verdict_string(m, corpus, core)}
        p.write_text(json.dumps(res, indent=1) + "\n")
        return res
    pos = json.loads((OUT / f"pos-{corpus}.json").read_text())["moderators"][m]
    if not pos["positivity"]:
        res = {"corpus": corpus, "moderator": m, "verdict": verdict_string(m, corpus, "UNANSWERABLE (POSITIVITY)")}
        p.write_text(json.dumps(res, indent=1) + "\n")
        return res
    fl = OUT / f"floor-{corpus}-{m}.json"
    if not fl.exists():
        raise SystemExit(f"floor for {corpus} {m} not on disk")
    flr = json.loads(fl.read_text())
    t0 = time.time()
    d, e, pr, M = corpus_data(corpus)
    lev = M[m]
    f = fit(pr, d["y"][pr["pos"]], lev, B=B_READ)
    s = summarise(f, shares_by_bin(pr, lev))
    core = s.get("verdict_core", "UNANSWERABLE (POSITIVITY)") if s.get("positivity") else "UNANSWERABLE (POSITIVITY)"
    if not flr["floor_ok"]:
        core = "NOT READ (FLOOR)"
    res = {"corpus": corpus, "moderator": m, "B": B_READ, "verdict": verdict_string(m, corpus, core),
           "two_rate_withheld": flr["rate_check"].get("ok") is not True, "read": s,
           "seconds": round(time.time() - t0)}
    if res["two_rate_withheld"]:
        res["read"]["two_rate_note"] = "withheld: MF-RATE " + ("failed" if flr["rate_check"].get("ok") is False
                                                                 else "unreadable (1h)")
    p.write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(res["verdict"], res["seconds"], "s", flush=True)
    return res


def run_family(corpus, force=False):
    p = OUT / f"family-{corpus}.json"
    if p.exists() and not force:
        return json.loads(p.read_text())
    d, e, pr, M = corpus_data(corpus)
    fam = e["fam"][pr["pos"]]
    if (fam < 0).all():
        res = {"corpus": corpus, "status": "UNANSWERABLE (NOT RECORDED)"}
        p.write_text(json.dumps(res, indent=1) + "\n")
        return res
    # families with enough rows at 1d and 30d; others dropped (-1); levels recoded 0..K-1 by size
    i1d, i30 = BINS.index("1d"), BINS.index("30d")
    keepf = []
    for fv in np.unique(fam[fam >= 0]):
        mf = fam == fv
        if (mf & (pr["bin"] == i1d)).sum() >= R.MIN_ROWS and (mf & (pr["bin"] == i30)).sum() >= R.MIN_ROWS \
                and (mf & (pr["bin"] == 0)).sum() >= R.MIN_ROWS:
            keepf.append(int(fv))
    # CTXF_FAMILY_MAX (a memory cap, added after EDM Cup's family fit was killed for lack of memory, 6 Dec): keep only
    # the largest families; disclosed in the README and the output
    cap = int(os.environ.get("CTXF_FAMILY_MAX", "0"))
    if cap and len(keepf) > cap:
        keepf = sorted(keepf, key=lambda fv: -int((fam == fv).sum()))[:cap]
    lev = np.full(len(fam), -1, np.int64)
    for j, fv in enumerate(keepf):
        lev[fam == fv] = j
    if len(keepf) < 2:
        res = {"corpus": corpus, "status": "UNANSWERABLE (POSITIVITY)", "families": len(keepf)}
        p.write_text(json.dumps(res, indent=1) + "\n")
        return res
    f = fit(pr, d["y"][pr["pos"]], lev, B=B_READ)
    K = f["K"]
    c, cb = coef(f), coef(f, "draws")
    rd = np.array(f["readable"]).reshape(NB, K)
    ok = [l for l in range(K) if rd[i1d, l] and rd[i30, l]]
    g = np.array([c[i30, l] - c[i1d, l] for l in ok])
    gd = np.stack([cb[:, i30, l] - cb[:, i1d, l] for l in ok], 1)
    se = gd.std(0)
    sd_obs = float(np.std(g, ddof=1))
    tau2 = max(0.0, float(np.var(g, ddof=1) - np.mean(se ** 2)))
    tau_d = []
    for r in range(len(gd)):
        tau_d.append(max(0.0, float(np.var(gd[r], ddof=1) - np.mean(se ** 2))) ** .5)
    res = {"corpus": corpus, "families": len(ok), "G30_1d": sorted([float(x) for x in g]),
           "G30_se_median": float(np.median(se)), "sd_between": sd_obs, "tau": tau2 ** .5,
           "tau_ci": _ci(tau_d), "rows_families": int((lev >= 0).sum()), "family_cap": cap or None}
    p.write_text(json.dumps(res, indent=1) + "\n")
    print(corpus, "families", len(ok), "tau", round(tau2 ** .5, 4), flush=True)
    return res


# ------------------------------------------------------------------------------------------------ summary
def run_summary():
    out = {"verdicts": {}, "two_rate": {}, "delta_long": {}, "prog": {}, "rival": {}, "unlogged_bound": {}}
    reads = {}
    for c in PUBLIC:
        for m in MODS:
            p = OUT / f"read-{c}-{m}.json"
            if p.exists():
                r = json.loads(p.read_text())
                reads[(c, m)] = r
                out["verdicts"][f"{c}/{m}"] = r["verdict"]
                s = r.get("read", {})
                if "Delta_long" in s:
                    out["delta_long"][f"{c}/{m}"] = s["Delta_long"]
                tr = s.get("two_rate")
                if tr and not r.get("two_rate_withheld"):
                    out["two_rate"][f"{c}/{m}"] = tr
    # corpus as rival: 1h-referenced 30d effect per level, re-weighted to a common mix
    for m in MODS:
        rows = {}
        for c in PUBLIC:
            r = reads.get((c, m))
            if not r or "read" not in r or not r["read"].get("positivity"):
                continue
            s = r["read"]
            rd = np.array(s["readable"]).reshape(NB, 2)
            i30 = BINS.index("30d")
            if not (rd[0].all() and rd[i30].all()):
                continue
            rows[c] = s
        if len(rows) < 3:
            out["rival"][m] = {"status": "FEWER THAN THREE CORPORA", "corpora": list(rows)}
            continue
        g1h = {}
        for c in rows:
            ff = json.loads((OUT / f"read-{c}-{m}.json").read_text())["read"]
            g1h[c] = ff["G_1h_30d"]
        w = float(np.mean([g1h[c]["share"] for c in g1h]))
        own = {c: g1h[c]["own"] for c in g1h}
        std = {c: w * g1h[c]["G1"] + (1 - w) * g1h[c]["G0"] for c in g1h}
        sp_own = max(own.values()) - min(own.values()); sp_std = max(std.values()) - min(std.values())
        ratio = sp_std / sp_own if sp_own > 0 else float("nan")
        v = ("CORPUS DIFFERENCE EXPLAINED BY " if ratio <= .5 else "CORPUS DIFFERENCE PARTLY EXPLAINED BY "
             if ratio <= .8 else "CORPUS DIFFERENCE NOT EXPLAINED BY ") + m
        out["rival"][m] = {"w": w, "own": own, "std": std, "spread_own": sp_own, "spread_std": sp_std, "ratio": ratio,
                           "per_level_spread": {l: max(g1h[c][f"G{l}"] for c in g1h) - min(g1h[c][f"G{l}"] for c in g1h)
                                                for l in (0, 1)}, "verdict": v}
    for c in PUBLIC:
        p = R.HERE / "out" / f"ref1d-{c}.json"
        if p.exists():
            bd = json.loads(p.read_text())["band"]["std"]
            out["unlogged_bound"][c] = {b: {"D1": bd[b]["D"], "u.1": bd[b]["D"] / .9, "u.3": bd[b]["D"] / .7}
                                        for b in bd if b != "1d"}
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    return out


def main(argv):
    if not argv:
        print(__doc__); return
    force = "--force" in argv
    args = [a for a in argv if a != "--force"]
    cmd, which = args[0], (args[1] if len(args) > 1 else "all")
    targets = PUBLIC if which == "all" else [which]
    mods = [args[2]] if len(args) > 2 else MODS
    if cmd == "prep":
        for c in targets:
            e = ctx(c); print(c, len(e["item"]), json.loads((scr() / f"{c}-ctx.json").read_text()), flush=True)
    elif cmd == "pos":
        for c in targets:
            run_pos(c, force)
    elif cmd == "floor":
        for c in targets:
            for m in mods:
                run_floor(c, m, force)
    elif cmd == "read":
        for c in targets:
            for m in mods:
                run_read(c, m, force)
    elif cmd == "family":
        for c in targets:
            run_family(c, force)
    elif cmd == "summary":
        print(json.dumps(run_summary()["verdicts"], indent=1))
    elif cmd == "feas":
        run_feas()
    else:
        raise SystemExit(f"unknown command {cmd}")


def _dl(w):
    """Delta_long and its upper / lower 95% edge from a floor world's reading."""
    r = w["read"]
    if "Delta_long" not in r:
        return {"Delta_long": float("nan"), "Delta_long_hi": float("nan"), "Delta_long_lo": float("nan")}
    return {"Delta_long": r["Delta_long"]["D"], "Delta_long_hi": r["Delta_long"]["ci"][1],
            "Delta_long_lo": r["Delta_long"]["ci"][0]}


def _flip(w):
    """A mutation: the world's reading with every Delta and its interval sign-flipped (a sign error)."""
    w = json.loads(json.dumps(w))
    dl = w["read"].get("Delta_long")
    if dl:
        dl["D"], dl["ci"] = -dl["D"], [-dl["ci"][1], -dl["ci"][0]]
        w["read"]["verdict_core"] = verdict_core(dl["D"], dl["ci"])
    return w


def _recheck(world_name):
    def chk(w):
        st = {"Delta_long": w["true"]["Delta_long"]} if w["true"].get("Delta_long") else {}
        return floor_checks(w["read"], st, world_name)["ok"]
    return chk


def run_feas():
    import feasibility as F
    reg = F.Registration(__file__)
    floors = {}
    for c in PUBLIC:
        for m in MODS:
            p = OUT / f"floor-{c}-{m}.json"
            if p.exists():
                floors[(c, m)] = json.loads(p.read_text())
    vm = reg.verdict("MODERATES-MORE", pass_string="MODERATES: <m> ON <corpus>: LEVEL 1 FORGETS MORE",
                     fail_string="NO MODERATION AT MIN_EFFECT / INCONCLUSIVE: <m> ON <corpus>",
                     conditions=[F.le("Delta_long", -MIN_EFFECT), F.le("Delta_long_hi", 0.0)])
    vl = reg.verdict("MODERATES-LESS", pass_string="MODERATES: <m> ON <corpus>: LEVEL 1 FORGETS LESS",
                     fail_string="NO MODERATION AT MIN_EFFECT / INCONCLUSIVE: <m> ON <corpus>",
                     conditions=[F.ge("Delta_long", MIN_EFFECT), F.ge("Delta_long_lo", 0.0)])
    note = "drawn outcomes on a spent public corpus's schedule and real moderator assignment; no real gap effect read"
    for (c, m), fl in floors.items():
        W = fl["worlds"]
        for v, wname, sett in ((vm, "MF-MORE", "delta .30 at level 1, .20 at level 0"),
                               (vl, "MF-LESS", "delta .20 at level 1, .30 at level 0")):
            vals = _dl(W[wname])
            v.arm(f"{wname}-{c}-{m}", {"Delta_long": (vals["Delta_long"], vals["Delta_long"]),
                                       "Delta_long_hi": (vals["Delta_long_hi"], vals["Delta_long_hi"]),
                                       "Delta_long_lo": (vals["Delta_long_lo"], vals["Delta_long_lo"])},
                  F.plant(seeds=[SEED], setting=f"{wname} on {c}, moderator {m}: {sett}", planted_pass_world=True,
                          note=note))
            v.floor_world("pass", f"{wname}-{c}-{m}", vals, F.plant(seeds=[SEED], setting=f"{wname} on {c} {m}",
                                                                    planted_pass_world=True, note=note))
            v.floor_world("null", f"MF-NULL-{c}-{m}", _dl(W["MF-NULL"]),
                          F.plant(seeds=[SEED], setting=f"MF-NULL (delta .25 at both levels) on {c} {m}", note=note))
    k0 = next(iter(floors))
    W0 = floors[k0]["worlds"]
    reg.floor_check("MF-NULL", _recheck("MF-NULL"), mutations={"MF-MORE's reading as the null world": W0["MF-MORE"],
                                                              "MF-LESS's reading as the null world": W0["MF-LESS"]},
                    what=f"no-moderation world reads |Delta_long| <= max(.01, 2.58 se) and no MODERATES (first: {k0})")
    reg.floor_check("MF-MORE", _recheck("MF-MORE"), mutations={"MF-MORE read with its sign flipped": _flip(W0["MF-MORE"]),
                                                              "MF-NULL's reading as the plant": W0["MF-NULL"]},
                    what="level-1-forgets-more plant returns that verdict and recovers Delta_true_long")
    reg.floor_check("MF-LESS", _recheck("MF-LESS"), mutations={"MF-LESS read with its sign flipped": _flip(W0["MF-LESS"]),
                                                              "MF-NULL's reading as the plant": W0["MF-NULL"]},
                    what="level-1-forgets-less plant returns that verdict and recovers Delta_true_long")
    kr = next((k for k, fl in floors.items() if fl["rate_check"].get("ok")), None)
    if kr:
        fr = floors[kr]

        def rate_ok(pair):
            return bool(rate_check(*pair)["ok"])
        wl, ws = fr["worlds"]["MF-LABILE"]["read"], fr["worlds"]["MF-STABLE"]["read"]
        reg.floor_check("MF-RATE", rate_ok, mutations={"labile and stable plants swapped": (ws, wl),
                                                       "the null world read for both": (fr["worlds"]["MF-NULL"]["read"],
                                                                                        fr["worlds"]["MF-NULL"]["read"])},
                        what=f"two-rate decomposition puts a labile plant on L and a stable plant on s30 (first: {kr})")
        assert rate_ok((wl, ws))
    reg.write(OUT / "feasibility.json")


if __name__ == "__main__":
    main(sys.argv[1:])
