"""
forgetting-timescales: is forgetting one timescale, two (a fast recall on a slow state's manifold), or a scale-free
cascade, and is the slow part carried by the item trace or by a learner state? (memory item 1a; registered 12 Dec 2026)

QUESTION (QUEUE.md, main-session order item 1(a); "knowledge as an atlas, and forgetting on two timescales" item 2).
Recall is a fast variable and motivation a slow one; under timescale separation (Tikhonov 1952; Fenichel 1979) one
mechanism gives different effective forgetting laws at minute and at year scale (formal.py, T1-T5). Rivals: a single
timescale (one exponential, HLR's form) and a cascade (Benna & Fusi 2016, eq. 5: u_1 ~ t^-1/2 over many decades).
Memory read: MEMORY.md. Methods review: METHODS-REVIEW.md.

DATA. Reads, through extract.py (raw files in the scratchpad only, aggregates committed): duolingo-hlr (CC BY-NC 4.0),
kddcup2010-bridge06 (DataShop terms), assist-longitudinal ("assist17"; ASSISTments terms), xes3g5m (MIT). Each capped at
2,500,000 rows by a stable hash of the learner id. Eedi is not read (not on this machine, 3 GB of scratch disk left;
its gaps are school-scale like assist17's). pisa2012 and ECLS-K half B are held out and not read. No sealed value is
read. The real outcome file ($FTS_SCRATCH/<corpus>-y.npy) is opened only by `read`, after this registration is committed.

INSTRUMENT (instrument.py). Rows: re-attempts of a component after a gap g in 12 log bins from 60 s to 694 days (bin 0,
60-200 s, the reference); a linear probability model with two-way fixed effects (learner and item; Gaure 2013's
alternating projections), the previous outcome on the component and log prior count as covariates; learner groups
(200, a stable hash) are the bootstrap unit (B 300). Channels:
  P   gap curve with learner + item effects (the E3-style pooled curve);
  W   the same with SESSION + item effects: items answered in one session at different gaps, so the learner's state
      that day cancels (formal.py T5: under a state carrier no slow term survives in W);
  J   learner + item effects with absence bins (time since the learner's previous session) beside the gap bins, all
      answers including first answers on a component (school corpora): the state channel.
Bins with fewer than 300 rows or 30 learners are not used.

VERDICTS (per corpus c; thresholds written before any outcome was read):
  MULTI   pass "FORGETTING IS NOT ONE TIMESCALE (c)" when dQ1 >= 10 and dQ1_share >= .9; else "ONE TIMESCALE IS NOT
          REJECTED (c)". dQ1 = mean over 10 learner-group halvings of [Q_out(E1) - min(Q_out(E2), Q_out(PL))], Q_out the
          out-of-half GLS chi-square of the P channel's logit-scale curve, lgt(p0 + b_j) - lgt(p0), under each form fitted
          on the other half; E1 one exponential, E2 two exponentials, PL (1 + g/t0)^-beta (the cascade's effective law,
          LearnerSim's hyperbolic component law at beta 1). dQ1_share = share of halvings with the difference > 0.
  FORM2T  pass "TWO TIMESCALES OVER A SCALE-FREE CASCADE (c)" when MULTI passes, dQ2 = mean[Q_out(PL) - Q_out(E2)] >= 10
          and dQ2_share >= .9; fail "TWO TIMESCALES NOT SHOWN OVER A CASCADE (c)".
  FORM2C  pass "SCALE-FREE (CASCADE-LIKE) OVER TWO TIMESCALES (c)" when MULTI passes, dQ2 <= -10 and dQ2_share <= .1;
          fail "A CASCADE NOT SHOWN OVER TWO TIMESCALES (c)". Neither FORM2T nor FORM2C: "TWO TIMESCALES AND A CASCADE NOT
          SEPARATED (c)".
  SLOWTRACE pass "ITEM TRACES FORGET ON A SLOW SCALE WITHIN A SESSION (c)" when the W channel's slow drop D_W
          (mean of bins 6-7, 0.7-7 days, minus bin 9, 23-69 days; probability points, positive = forgetting) has its
          95% lower bound > .01; "NO SLOW FORGETTING OF THE ITEM TRACE WITHIN A SESSION (c)" when the upper bound < .01;
          else "SLOW TRACE FORGETTING NOT SEPARATED FROM THE MARGIN (c)".
  SLOWSTATE pass "A LEARNER STATE DECLINES WITH ABSENCE ON A SLOW SCALE (c)" when the J channel's absence drop D_A (same
          windows over absence) has lower bound > .01; "NO SLOW DECLINE WITH ABSENCE (c)" when its upper bound < .01;
          else "... NOT SEPARATED FROM THE MARGIN (c)".
  LR      (the level-versus-rate read of a prior error, HLR's finding, on each corpus) pass "A PRIOR ERROR MOVES LEVEL,
          NOT RATE (c)" when the slope over log10 delay of the error arm's logit gap (per decade) has its 95% interval
          inside [-.03, +.03]; "A PRIOR ERROR ALSO CHANGES THE RATE (c)" when the interval lies outside it; else "LEVEL
          VERSUS RATE NOT SEPARATED (c)".
  The FAST-SLOW reading (the queued model) is the conjunction, per corpus: MULTI passes, SLOWSTATE passes and SLOWTRACE
  returns NO SLOW FORGETTING; the trace-two-timescale reading is MULTI with SLOWTRACE passing and SLOWSTATE failing.
  DIRECTION: every drop is signed (forgetting positive); a negative D is reported as its sign, never through abs().
  LATENT TARGETS: FORM2T/FORM2C (the number of timescales in the law: a latent shape), SLOWTRACE/SLOWSTATE (the carrier
  of the slow component). Identifiability screens in the feasibility record: TWO against the closest power law on
  channel P; STATE against the closest trace-only two-exponential world on channels P and W.

FLOOR (planted outcomes on each corpus's own design, instrument.py plant(): logit = a_u + e_item + .25 log1p(prior
count) + 0.8 f(g) on re-attempts + level -0.3 after an error + state). Worlds:
  ONE    f = e^(-g/2 d)                                  CASC   f = (1 + g/300 s)^(-1/2) (Benna-Fusi's law)
  TWO    f = .5 e^(-g/2 h) + .5 e^(-g/20 d)              RATE   TWO, but after an error the gap counts 4x, no level
  STATE  trace .4 e^(-g/2 h); every answer -.4 (1 - e^(-absence/20 d)) (the queued fast-slow model's state carrier)
  LS     LearnerSim's release memory at day grain (item boost 1.2 d, M1 labile 33.6 d x component hyperbola 195 d):
         read and reported, decides nothing.
  Floor rule per verdict and corpus, seeds 1-6: the pass world returns the pass string in >= 5 of 6 and the null world
  in <= 1 of 6. Pass and null worlds: MULTI TWO and CASC / ONE; FORM2T TWO / CASC; FORM2C CASC / TWO; SLOWTRACE TWO /
  STATE; SLOWSTATE STATE / TWO; LR TWO / RATE. PRECOMMITTED RERUN (10 Dec rule): a check that misses by exactly one
  world-seed is rerun once on seeds 7-12 and judged over both draws (pass world >= 10 of 12, null <= 2 of 12). A
  verdict whose floor fails on a corpus is "UNANSWERABLE ON THE FLOOR (c)" there. Feasibility plants: seed 0 (spent
  for nothing else). A (verdict, corpus) whose pass world does not reach at seed 0 is declared UNANSWERABLE in the
  feasibility record (out/feasibility.json, `declared_unanswerable`) and not read. At registration (12 Dec) that is:
  FORM2C on every corpus (CASC never clears dQ2 <= -10: T7, two exponentials imitate t^-1/2 within the windows); LR on
  duolingo and xes3g5m (RATE also passes); SLOWSTATE on duolingo (no absence beyond 14 days); FORM2T on bridge06 and
  assist17; MULTI on assist17. The identifiability screen found STATE and its trace-only match tied on P and W on
  assist17 (lambda -2.9 and -4.5 against 16.2), so SLOWTRACE and SLOWSTATE there are declared "UNANSWERABLE ON
  IDENTIFIABILITY (assist17)". Answerable: MULTI x3, FORM2T duolingo and xes3g5m, SLOWTRACE x3, SLOWSTATE xes3g5m and
  bridge06, LR bridge06 and assist17 (13 of 24).

REAL READING: once, after the floor, on every corpus at once. Score log: out/score-log.json (the formal screen's calls
and the priors, scored).

DEVIATIONS from the brief, declared now: (1) the floor plants outcomes on each corpus's own design rather than running
LearnerSim worlds (LearnerSim resolves time in school days and has no minute-scale clock on in the release, so it cannot
make the minute-to-year gap structure); LearnerSim's own memory law enters as world LS. (2) The repo-memory agent and
the data-expert were not separate agents here: this session did the memory read and the corpus ranking itself
(MEMORY.md). (3) Z3 is not used: no box or joint-band question arises whose terms are polynomial (the forms are
exponentials and powers); the formal screen is SymPy and numeric (formal.py), recorded as run.

    python3 extract.py                 # designs and outcomes to $FTS_SCRATCH
    python3 formal.py                  # SymPy reduction, out/formal.json
    python3 timescales.py positivity   # counts only, out/positivity.json
    python3 timescales.py plant0       # seed-0 plants and screen worlds, out/plants/
    python3 timescales.py screens      # the identifiability screen's matched worlds (MATCHPL, MATCH), seed 0
    python3 timescales.py register     # formal-screen calls, out/feasibility.json
    python3 timescales.py floor        # seeds 1-6 (+ the precommitted rerun), out/floor/
    python3 timescales.py read         # the real reading, out/reading.json
"""
from __future__ import annotations

import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "shared"))
import instrument as I  # noqa: E402

from paths import scratch_root  # noqa: E402

FTS = Path(os.environ.get("FTS_SCRATCH", str(scratch_root() / "fts")))
CORPORA = ["duolingo", "xes3g5m", "bridge06", "assist17"]
WORLDS = ["ONE", "TWO", "CASC", "STATE", "RATE", "LS"]
FLOOR_SEEDS, RERUN_SEEDS = list(range(1, 7)), list(range(7, 13))
FLOOR = {"MULTI": (["TWO", "CASC"], "ONE"), "FORM2T": (["TWO"], "CASC"), "FORM2C": (["CASC"], "TWO"),
         "SLOWTRACE": (["TWO"], "STATE"), "SLOWSTATE": (["STATE"], "TWO"), "LR": (["TWO"], "RATE")}
PASS_KEY = {"MULTI": ("MULTI", "FORGETTING IS NOT ONE TIMESCALE"),
            "FORM2T": ("FORM2", "TWO TIMESCALES OVER A SCALE-FREE CASCADE"),
            "FORM2C": ("FORM2", "SCALE-FREE (CASCADE-LIKE) OVER TWO TIMESCALES"),
            "SLOWTRACE": ("SLOWTRACE", "ITEM TRACES FORGET ON A SLOW SCALE WITHIN A SESSION"),
            "SLOWSTATE": ("SLOWSTATE", "A LEARNER STATE DECLINES WITH ABSENCE ON A SLOW SCALE"),
            "LR": ("LR", "A PRIOR ERROR MOVES LEVEL, NOT RATE")}
_CACHE = {}


def corpus(c):
    if c not in _CACHE:
        D = dict(np.load(FTS / f"{c}-design.npz"))
        D["duo"] = c == "duolingo"
        _CACHE.clear()
        _CACHE[c] = I.Corpus(D)
    return _CACHE[c]


def slim(R):
    """Drop per-group arrays (kept in scratch for the screens)."""
    out = {}
    for k, v in R.items():
        if isinstance(v, dict):
            out[k] = {kk: vv for kk, vv in v.items() if kk != "per_group"}
        else:
            out[k] = v
    return out


def stats_of(R):
    P, W, J, LR = R.get("P", {}), R.get("W", {}), R.get("J", {}), R.get("LR", {})
    f = lambda x, d: d if x is None else x
    return {"dQ1": f(P.get("dQ1"), -1e9), "dQ1_share": f(P.get("dQ1_share"), 0.0),
            "dQ2": f(P.get("dQ2"), 0.0), "dQ2_share": f(P.get("dQ2_share"), 0.5),
            "negdQ2": -f(P.get("dQ2"), 0.0), "one_minus_dQ2_share": 1 - f(P.get("dQ2_share"), 0.5),
            "D_W_lo": f(W.get("D_lo"), -1e9) if W.get("positivity") else -1e9,
            "D_A_lo": f(J.get("D_A_lo"), -1e9) if J.get("positivity") else -1e9,
            "lr_ci_absmax": f(LR.get("lr_ci_absmax"), 1e9)}


def stem(world):
    """A world label as a portable filename part: screen worlds carry their parameters (MATCH:a,t,...)."""
    if ":" not in world:
        return world
    name, pars = world.split(":", 1)
    return name + "-" + "_".join(f"{float(x):.4g}" for x in pars.split(","))


def job(args):
    c, world, seed, kind = args
    path = OUT / kind / f"{c}-{stem(world)}-s{seed}.json"
    if path.exists():
        return str(path)
    C = corpus(c)
    y = I.plant(C.D, world, seed, C.order)
    R = C.run(y, seed=seed, group_unit=(kind == "plants"))
    if kind == "plants":
        np.savez(FTS / f"pg-{c}-{stem(world)}-s{seed}.npz", P=R["P"].get("per_group"), W=R["W"].get("per_group"))
    rec = {"corpus": c, "world": world, "seed": seed, "verdicts": I.verdicts(c, R), "stats": stats_of(R),
           "result": slim(R)}
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec, default=float) + "\n")
    tmp.rename(path)
    return str(path)


def run_jobs(jobs, workers=3):
    jobs = sorted(jobs, key=lambda j: CORPORA.index(j[0]))
    with Pool(workers, maxtasksperchild=6) as pool:
        for p in pool.imap_unordered(job, jobs):
            print(p, flush=True)


def cmd_positivity():
    out = {c: corpus(c).positivity() for c in CORPORA}
    (OUT / "positivity.json").write_text(json.dumps(out, indent=1) + "\n")
    for c in out:
        print(c, out[c]["reattempt_rows_in_bins"], out[c]["sessions_with_S1_and_S2"],
              [b["rows"] for b in out[c]["bins"]])


def cmd_plant0():
    run_jobs([(c, w, 0, "plants") for c in CORPORA for w in WORLDS])


def cmd_floor(seeds=None):
    seeds = seeds or FLOOR_SEEDS
    run_jobs([(c, w, s, "floor") for c in CORPORA for s in seeds for w in WORLDS if w != "LS" or s == seeds[0]])


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "positivity":
        cmd_positivity()
    elif cmd == "plant0":
        cmd_plant0()
    elif cmd == "floor":
        cmd_floor()
    elif cmd == "rerun":   # the precommitted rerun, only for the checks floor-summary lists (answerable ones)
        fs = json.loads((OUT / "floor-summary.json").read_text())
        dec = {(d["verdict"], d["corpus"]) for d in json.loads((OUT / "feasibility.json").read_text())
               ["declared_unanswerable"]}
        need = set()
        for k in fs["rerun_needed"]:
            v, c = k.split("-")
            if (v, c) not in dec:
                pw, nw = FLOOR[v]
                need |= {(c, w) for w in list(pw) + [nw]}
        run_jobs([(c, w, s, "floor") for (c, w) in sorted(need) for s in RERUN_SEEDS])
    elif cmd in ("register", "read", "screens", "floor-summary", "score"):
        import timescales_steps as S
        getattr(S, "cmd_" + cmd.replace("-", "_"))()
    else:
        raise SystemExit(cmd)
