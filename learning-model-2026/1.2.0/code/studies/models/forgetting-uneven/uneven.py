"""
forgetting-uneven: what makes forgetting uneven (memory item 1b; QUEUE.md "WHAT MAKES FORGETTING UNEVEN").

REGISTRATION (written 12 Dec 2026, before any real outcome of this study was opened)

QUESTION. Which properties of an item, of its practice history and of its encoding change how fast a learner forgets
it (the RATE: the gap between the two sides of the property widens with the delay), and which only move how well it is
known at every delay (the LEVEL)? Read on the logit scale, within learner and gap band, and within item.

BUILDS ON forgetting-timescales (memory item 1a; studies/models/forgetting-timescales/): its row sets (re-attempts in
twelve log-gap bins, 60 s to 6e7 s), corpus loaders, learner groups (200, by hash of learner id), bootstrap and its
two-component planted trace (2 h and 20 d) are reused unchanged. 1a found the slow part of forgetting on the item and
component trace, not on a learner state; this study asks what makes that trace forget faster on some rows than others.

DATA (raw exports stay in the session scratchpad; aggregates only are committed; every corpus is registered in
data/data-sources.json):
  duolingo  Duolingo half-life regression traces (settles-2016; learning_traces.13m.csv.gz), first 2.5M rows as 1a.
            Outcome p_recall (a share: fractional logit). Lexeme surface length and part of speech from lexeme_string.
  xes3g5m   XES3G5M (2.5M rows as 1a); question type from questions.json (single choice = selected, fill-in =
            constructed).
  bridge06  KDD Cup 2010 Bridge to Algebra 2006-07 (1.82M rows as 1a); Step Duration (sec) as encoding time.
  assist17  ASSISTments 2017 (249k rows as 1a); problemType (radio, checkbox, popup = selected; textfield, algebra =
            constructed); timeTaken as encoding time.
Designs are built by extract.py into $FU_SCRATCH (outside the repo).

DRIVERS (Z = 1 / 0 per row; every split is fixed before the outcome is read, except DIFF, which is cross-fitted):
  DIFF    harder items: the item's mean outcome on UNDELAYED rows (first attempts, rows outside the bins, band 0) of
          the other half of learner groups, below its median over the read rows; items with fewer than 20 such rows
          are missing. Undelayed only, because an item met mostly after long gaps would otherwise look hard through
          forgetting (the plant RATE:PRAC read DIFF at +.13 on xes3g5m before this rule).
  PRAC    less practised: prior attempts on the component (npri) below its median over the read rows. The degree of
          original learning; confounded with spacing history (named, not removed).
  TYPE    selected-response items (against constructed).                                    xes3g5m, assist17
  EFFORT  slower encoding: the previous attempt's log time above its item's median.          bridge06, assist17
  LEXLEN  longer words: surface length above its median within language.                     duolingo
  POSV    verbs, against nouns (other parts of speech missing).                              duolingo
All drivers of a corpus enter one model together.

INSTRUMENT (instrument_u.run). Rows: re-attempts in a gap bin. A logit with fixed effects for learner x gap band (five
bands: B0 60-200 s, B1 200 s-0.7 d, B2 0.7-7 d, B3 7-69 d, B4 69-694 d, not read) and item, by IRLS with weighted
alternating projections (Stammann 2017; Gaure 2013). Columns: bin dummies within band; within-band log-gap slope and
curvature per band; per driver Z, Z x band (B1-B4) and, where Z is missing, missing x band; previous outcome; log prior
count (capped at 50). The driver's divergences delta_b (Z x band b, b = 1..3) are combined into
  R = w . delta,  w = S^-1 t / (t' S^-1 t),
t the planted rate world's divergence pattern over B1-B3 (from the planted trace and K_RATE = 4 on the read rows' own
gaps, scaled so t_3 = 1; no outcome), S the bootstrap covariance of delta. R is in band-3 units (7-69 d against
60-200 s); a level-only driver gives R = 0 for any t (formal.py U1). Negative R: the Z = 1 side forgets faster.
Interval: learner-group cluster bootstrap (200 groups, B = 200, one-step from the per-group normal equations),
percentile 95%. The band-3 coefficient alone is reported beside it (diagnostic).

VERDICTS, per driver d and corpus c, two registered verdicts and one combined string:
  RATE-d-c   pass "<D> CHANGES THE RATE OF FORGETTING: <Z1 SIDE> FORGET FASTER|SLOWER (c)" when R's 95% interval
             excludes 0 (absR_lo >= .001); fail "<D>: NO CHANGE IN THE RATE OF FORGETTING SHOWN (c)".
  LEVEL-d-c  pass "<D> MOVES LEVEL, NOT RATE: A RATE CHANGE OF .15 LOGIT EXCLUDED (c)" when both ends of R's interval
             lie within M = .15 (absR_hi <= M); fail "<D>: A RATE CHANGE OF .15 LOGIT NOT EXCLUDED (c)".
  Combined: RATE pass and LEVEL fail -> the RATE string; RATE pass and LEVEL pass -> "<D> CHANGES THE RATE OF
  FORGETTING, BY LESS THAN .15 LOGIT: ... (c)"; LEVEL pass alone -> the LEVEL string; neither -> "<D>: LEVEL VERSUS
  RATE NOT SEPARATED (c)".
  M = .15 logit. Basis: the divergence a fourfold change in forgetting time constants produces on these designs
  (expected R at K = 4: assist17 -.09, duolingo -.13, xes3g5m -.15, bridge06 -.17; formal.py U4), close to LearnerSim's
  familiarity carrier (selected-response half-life x3, FAM_HALF_X). A driver whose rate change is excluded at this
  margin cannot carry a rate term of the size LearnerSim's carriers posit. forgetting-timescales' .01-probability
  margin (.06 logit) was not reachable: the band-3 read's half-width alone was .055-.09 on the seed-0 plants (12 Dec,
  before registration), so an equivalence verdict there could never pass.
  Positivity: each side of d needs >= 300 rows from >= 30 learners in B0 and in B3, else "<D>: UNANSWERABLE ON
  POSITIVITY (c)". A verdict whose floor fails reads "<D>: UNANSWERABLE ON THE FLOOR (c)" for that verdict. A verdict
  declared at registration (out/feasibility.json, declared_unanswerable: its seed-0 plant cannot return the pass, its
  rate plant also returns the level pass, or its identifiability screen ties) reads its declared string and is not
  read on the floor.

PLANTED WORLDS (instrument_u.plant; base as 1a: learner N(1, .8), item N(0, .7), .25 log1p(min(npri, 50)), trace
.8 f_TWO(g) on re-attempts, -.3 after an error):
  LEVEL    every driver adds -.3 on its Z = 1 side (item drivers: absorbed by the item effect).
  RATE:d   driver d's Z = 1 side forgets with its gap x 4 (time constants a quarter), no level for d.
  LRH:d    no driver rate; learners whose share of d's Z = 1 rows is above the median forget with gap x 4 (a learner
           rate correlated with the driver: the same-law pair of the identifiability screen).
  AMP:d    driver d's Z = 1 side has trace amplitude x (1 + alpha), alpha matched to RATE:d's expected R (seed 0 only;
           reported: formal.py U3).
DIFF's planted side is the planted item effect below its median; every other driver's is its observed split.

FLOOR (seeds 101-106; seed 0 is spent on the feasibility plants, seeds 1-3 on the instrument's development):
  RATE-d-c   pass world RATE:d gives the RATE pass with R < 0 in >= 5 of 6; null worlds LEVEL and LRH:d each give the
             RATE pass in <= 1 of 6.
  LEVEL-d-c  pass world LEVEL gives the LEVEL pass in >= 5 of 6; null world RATE:d gives it in <= 1 of 6.
  Precommitted rerun (10 Dec rule): a check that misses by exactly one runs once more on seeds 107-112, and passes over
  both draws with >= 10 of 12 (pass world) and <= 2 of 12 (each null world). No other rerun.
  Cross-talk (reported, not a floor rule): how often driver d' returns the RATE pass in driver d's rate world. Where
  it exceeds 1 of 6, d''s verdict on that corpus names the driver it may borrow from (development, 12 Dec: DIFF read
  +.06 to +.07 in RATE:PRAC on xes3g5m).

IDENTIFIABILITY (LATENT TARGET: a driver-specific logit-scale rate of forgetting, within learner). Screen per
RATE-d-c: RATE:d (target 1) against LRH:d (target 0) on channel R (20 units of 10 learner groups, unit R from the
group normal equations), n = 20, margin .5. AMP:d against RATE:d is recorded as a pair whose targets agree on this
target (both diverge on the logit scale); which of amplitude and time constant moves (the decay-law reading) is NOT a
registered verdict here.

ADOPTION RULE for a LearnerSim rate term on driver d (11 Dec rule): the RATE pass with the same sign on every corpus
where RATE-d-c is answerable (overall interval excludes 0 in that direction); and in each pre-declared stratum,
learner terciles of accuracy on undelayed rows, R's interval end in that direction beyond -m, m = .10 logit (basis:
tercile intervals are about sqrt(3) wider than the full read, .055-.065 x 1.7). Shown better overall and no worse in
any stratum adopts; anything else leaves LearnerSim's memory law as it is for that driver.

FORMAL SCREEN. formal.py (U1-U4, SymPy) and priors per RATE verdict, written by `register` before the read
(out/formal-screen-forgetting-uneven-*.json, out/prior.json).

DEVIATIONS PLANNED: none. A Duolingo learner subsample, if run time forces one, is applied identically to the floor and
the read and declared before the floor (here, in RUN NOTES, with its commit).

RUN NOTES (appended below this line only before the floor; after it, in the README):
"""
from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "shared"))
import instrument_u as U  # noqa: E402
import feasibility as F  # noqa: E402
import formal_screen as FS  # noqa: E402

I = U.I
FU = Path(os.environ.get("FU_SCRATCH", ""))
CORPORA = ["duolingo", "xes3g5m", "bridge06", "assist17"]
FLOOR_SEEDS = [101, 102, 103, 104, 105, 106]
RERUN_SEEDS = [107, 108, 109, 110, 111, 112]
READ_SEED = 20261215
EPS = 0.001
MSTRAT = 0.10
LBL = {d: d for d in U.Z1_SIDE}


def worlds(c, seed0=False):
    w = ["LEVEL"] + [f"RATE:{d}" for d in U.DRIVERS[c]] + [f"LRH:{d}" for d in U.DRIVERS[c]]
    if seed0:
        w += [f"AMP:{d}" for d in U.DRIVERS[c]]
    return w


def stem(w):
    return w.replace(":", "-")


def corpus(c):
    D = dict(np.load(FU / f"{c}-design.npz"))
    D["duo"] = c == "duolingo"
    return I.Corpus(D)


def path(kind, c, w, s):
    return OUT / kind / f"{c}-{stem(w)}-s{s}.json"


def load(kind, c, w, s):
    p = path(kind, c, w, s)
    return json.loads(p.read_text()) if p.exists() else None


def stats(r):
    """Per driver: the statistics the verdicts read."""
    out = {}
    for d, v in r["drivers"].items():
        if not v.get("positivity"):
            out[d] = None
            continue
        out[d] = {"absR_lo": v["absR_lo"], "absR_hi": v["absR_hi"], "R": v["R"], "ci": v["ci"]}
    return out


def rate_pass(st):
    return st is not None and st["absR_lo"] >= EPS


def level_pass(st):
    return st is not None and st["absR_hi"] <= U.M


def git_head():
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()


# ------------------------------------------------------------------------------------------------ steps
def cmd_positivity():
    out = {}
    for c in CORPORA:
        C = corpus(c)
        out[c] = U.positivity(C, U.DRIVERS[c])
        print(c, json.dumps(out[c]))
    (OUT / "positivity.json").write_text(json.dumps(out, indent=1) + "\n")


def cmd_plant(c, seeds, which=None):
    """Planted runs, resumable (an existing file is skipped). Seed 0 -> out/plants (with units), else out/floor."""
    C = corpus(c)
    for s in seeds:
        kind = "plants" if s == 0 else "floor"
        for w in (which or worlds(c, seed0=(s == 0))):
            p = path(kind, c, w, s)
            if p.exists():
                continue
            # a claim lets two lanes share one queue; a claim older than 30 min is from a killed run and is retaken
            cl = p.with_suffix(".claim")
            p.parent.mkdir(parents=True, exist_ok=True)
            if cl.exists() and dt.datetime.now().timestamp() - cl.stat().st_mtime < 1800:
                continue
            cl.write_text(str(os.getpid()))
            t = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
            y = U.plant(C, w, s, U.DRIVERS[c])
            r = U.run(C, y, U.DRIVERS[c], seed=s, units=(s == 0))
            r.update(world=w, seed=s, corpus=c, secs=(dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) - t).total_seconds())
            p.parent.mkdir(parents=True, exist_ok=True)
            tmp = p.with_suffix(".tmp")
            tmp.write_text(json.dumps(r, indent=1) + "\n")
            tmp.replace(p)                      # atomic: a killed run leaves no partial result
            cl.unlink(missing_ok=True)
            print(c, w, s, round(r["secs"]), {d: (round(v["R"], 3) if v.get("R") is not None else None)
                                               for d, v in r["drivers"].items()}, flush=True)


PRIORS = {  # (call on RATE-d-c: True pass / False not / None unanswerable, probability the call is right)
    "duolingo": {"DIFF": (True, .5), "PRAC": (True, .65), "LEXLEN": (False, .6), "POSV": (False, .6)},
    "xes3g5m": {"DIFF": (True, .5), "PRAC": (True, .65), "TYPE": (False, .55)},
    "bridge06": {"DIFF": (True, .5), "PRAC": (True, .65), "EFFORT": (False, .6)},
    "assist17": {"DIFF": (None, .6), "PRAC": (None, .6), "TYPE": (None, .6), "EFFORT": (None, .6)},
}
PRIOR_NOTE = ("Calls on the RATE verdicts. PRAC: degree of learning slows forgetting in HLR, ACT-R and LearnerSim's "
              "item stability (rate); Slamecka-McElree say level, so .65. DIFF: context-forgetting's EASY changed sign "
              "by corpus, so a coin. TYPE: LearnerSim's familiarity carrier says selected forgets slower; recognition's "
              "advantage is mostly level in the literature (.55 against). EFFORT, LEXLEN, POSV: no rate mechanism "
              "expected. assist17: the seed-1 and seed-2 plants missed a planted rate (RATE:PRAC .012 at seed 2), so "
              "its floors are expected to fail.")


def screen_obs(c, w):
    r = load("plants", c, w, 0)
    return r


def cmd_register():
    plants = {(c, w): load("plants", c, w, 0) for c in CORPORA for w in worlds(c, seed0=True)}
    miss = [k for k, v in plants.items() if not v]
    assert not miss, miss
    Sc = FS.Screen("forgetting-uneven",
                   "Which item, practice and encoding properties change the rate of forgetting, and which only its "
                   "level?", "studies/models/forgetting-uneven/uneven.py")
    for c in CORPORA:
        for d, (call, pr) in PRIORS[c].items():
            cond = F.ge("absR_lo", EPS)
            predicted = {"absR_lo": 0.05 if call else 0.0}
            Sc.candidate(f"RATE-{d}-{c}", {}, FS.call(predicted, [cond], {"absR_lo": 0.03}), predicted,
                         "ILLUSTRATIVE", err={"absR_lo": 0.03},
                         note=f"call {'PASS' if call else ('UNANSWERABLE' if call is None else 'NOT PASS')} p {pr}")
    Sc.tier("sympy", "formal.py U1-U4", {"holds": True, "file": "studies/models/forgetting-uneven/out/formal.json"})
    Sc.note(PRIOR_NOTE)
    Sc.note("Read before these calls: out/formal.json, out/positivity.json (counts), seed-0 to seed-3 plants and the development smokes (planted "
            "outcomes only). No real outcome of any corpus had been opened.")
    scr = Sc.write(OUT, lean={"run": False, "reason": "four short SymPy facts; no long chain"}, results_read="none")
    (OUT / "prior.json").write_text(json.dumps({"written": dt.datetime.now(dt.timezone.utc).replace(tzinfo=None).isoformat() + "Z", "calls": PRIORS,
                                                "note": PRIOR_NOTE}, indent=1) + "\n")
    reg = F.Registration(str(HERE / "uneven.py"))
    declared = []
    for c in CORPORA:
        for d in U.DRIVERS[c]:
            S = {w: stats(plants[(c, w)]["drivers"] and plants[(c, w)]).get(d) for w in
                 ("LEVEL", f"RATE:{d}", f"LRH:{d}", f"AMP:{d}")}
            if any(v is None for v in S.values()):
                declared.append({"verdict": f"RATE/LEVEL-{d}", "corpus": c,
                                 "expected": f"{d}: UNANSWERABLE ON POSITIVITY ({c})"})
            side = U.Z1_SIDE[d].upper()
            # RATE verdict
            vr = reg.verdict(f"RATE-{d}-{c}", f"{d} CHANGES THE RATE OF FORGETTING: {side} FORGET FASTER|SLOWER ({c})",
                             f"{d}: NO CHANGE IN THE RATE OF FORGETTING SHOWN ({c})", [F.ge("absR_lo", EPS)],
                             latent=f"a {d}-specific logit-scale rate of forgetting, within learner ({c})")
            sr, sl, sh = S[f"RATE:{d}"], S["LEVEL"], S[f"LRH:{d}"]
            scrn = reg.identifiability(f"RATE-{d}-ID-{c}", f"RATE-{d}-{c}", f"a {d}-specific logit-scale rate ({c})",
                                       ["R"], n=U.UNITS, margin=0.5)
            ur = lambda w: plants[(c, w)]["drivers"][d].get("unit_R") or [0.0, 0.0]  # noqa: E731
            scrn.pair(f"RATE:{d} against LRH:{d} (learner rate correlated with {d})", lambda: (
                F.world(f"RATE:{d}", 1.0, {"R": {"R": ur(f"RATE:{d}")}}),
                F.world(f"LRH:{d}", 0.0, {"R": {"R": ur(f"LRH:{d}")}})),
                F.plant(seeds=[0], setting=f"RATE:{d} and LRH:{d} on {c}'s design"))
            scrn.pair(f"AMP:{d} against RATE:{d} (amplitude against time constant; same target here)", lambda: (
                F.world(f"RATE:{d}", 1.0, {"R": {"R": ur(f"RATE:{d}")}}),
                F.world(f"AMP:{d}", 1.0, {"R": {"R": ur(f"AMP:{d}")}})),
                F.plant(seeds=[0], setting=f"AMP:{d} (alpha matched) and RATE:{d} on {c}'s design"))
            exp_r = None
            if F.judge_screen(json.loads(json.dumps(scrn.d)))["status"] == "NOT IDENTIFIABLE":
                exp_r = (f"UNANSWERABLE ON IDENTIFIABILITY ({c}): {d}: a learner rate correlated with {d} ties with "
                         f"{d}'s own rate on R at 20 units")
                declared.append({"verdict": f"RATE-{d}", "corpus": c, "expected": exp_r})
            if exp_r is None and (sr is None or not rate_pass(sr) or (sr["R"] >= 0)):
                exp_r = f"UNANSWERABLE ON FEASIBILITY ({c}): {d}: the seed-0 rate plant did not return the pass"
                declared.append({"verdict": f"RATE-{d}", "corpus": c, "expected": exp_r, "plant": sr})
            vr.arm(f"RATE:{d}", {"absR_lo": ((sr or {}).get("absR_lo", 0),) * 2},
                   F.plant(seeds=[0], setting=f"RATE:{d} on {c}'s design (gap x 4 on the Z = 1 side)",
                           planted_pass_world=True), expected=exp_r)
            if sr:
                vr.floor_world("pass", f"RATE:{d}", {"absR_lo": sr["absR_lo"]}, F.plant(seeds=[0], setting=f"RATE:{d}"))
            if sl:
                vr.floor_world("null", "LEVEL", {"absR_lo": sl["absR_lo"]}, F.plant(seeds=[0], setting="LEVEL"))
            if sh:
                vr.floor_world("null", f"LRH:{d}", {"absR_lo": sh["absR_lo"]}, F.plant(seeds=[0], setting=f"LRH:{d}"))
            exp_l = None
            if sl is None or not level_pass(sl):
                exp_l = f"UNANSWERABLE ON FEASIBILITY ({c}): {d}: the seed-0 level plant did not return the pass"
                declared.append({"verdict": f"LEVEL-{d}", "corpus": c, "expected": exp_l, "plant": sl})
            elif sr is None or level_pass(sr):
                exp_l = (f"UNANSWERABLE ON FEASIBILITY ({c}): {d}: the seed-0 rate plant also returns the level pass, "
                         f"so the level verdict cannot fail")
                declared.append({"verdict": f"LEVEL-{d}", "corpus": c, "expected": exp_l, "plant": sl,
                                 "rate_plant": sr, "registered": False})
                continue                        # not registered: its floor could hold no null world
            # LEVEL verdict
            vl = reg.verdict(f"LEVEL-{d}-{c}", f"{d} MOVES LEVEL, NOT RATE: A RATE CHANGE OF .15 LOGIT EXCLUDED ({c})",
                             f"{d}: A RATE CHANGE OF .15 LOGIT NOT EXCLUDED ({c})", [F.le("absR_hi", U.M)])
            vl.arm("LEVEL", {"absR_hi": ((sl or {}).get("absR_hi", 9),) * 2},
                   F.plant(seeds=[0], setting=f"LEVEL on {c}'s design", planted_pass_world=True), expected=exp_l)
            if sl:
                vl.floor_world("pass", "LEVEL", {"absR_hi": sl["absR_hi"]}, F.plant(seeds=[0], setting="LEVEL"))
            if sr:
                vl.floor_world("null", f"RATE:{d}", {"absR_hi": sr["absR_hi"]}, F.plant(seeds=[0], setting=f"RATE:{d}"))

    def floor_rule(cnt):
        return cnt["pass"] >= 5 and all(n <= 1 for n in cnt["null"])
    reg.floor_check("FLOOR-RULE", floor_rule, what="pass world >= 5 of 6, each null world <= 1 of 6",
                    mutations={"6/6, nulls 0 and 1": {"pass": 6, "null": [0, 1]}, "4/6": {"pass": 4, "null": [0, 0]},
                               "a null at 2/6": {"pass": 6, "null": [0, 2]}})

    def signed(st):
        return rate_pass(st) and st["R"] < 0
    reg.floor_check("SIGN", signed, what="a rate-world hit counts only when R < 0 (the Z = 1 side forgets faster)",
                    mutations={"R -.15 [-.2, -.1]": {"absR_lo": .1, "absR_hi": .2, "R": -.15},
                               "R +.15 [+.1, +.2]": {"absR_lo": .1, "absR_hi": .2, "R": .15}})

    def rerun_rule(x):
        return x["pass"] >= 10 and all(n <= 2 for n in x["null"])
    reg.floor_check("RERUN-RULE", rerun_rule, what="over both draws: pass >= 10 of 12, each null <= 2 of 12",
                    mutations={"10/12": {"pass": 10, "null": [2]}, "9/12": {"pass": 9, "null": [0]},
                               "null 3/12": {"pass": 12, "null": [3]}})
    reg.formal_screen("run", file=str(scr.relative_to(ROOT)))
    rec = reg.write(OUT / "feasibility.json")
    rec["declared_unanswerable"] = declared
    (OUT / "feasibility.json").write_text(json.dumps(rec, indent=1, default=float) + "\n")
    probs, warn = F.judge(rec)
    print("judge problems:", probs)
    print("warnings:", warn)
    print("declared:", [(x["verdict"], x["corpus"]) for x in declared])


# ------------------------------------------------------------------------------------------------ floor summary
def floor_counts(seeds):
    out = {}
    for c in CORPORA:
        for d in U.DRIVERS[c]:
            def get(w):
                return [(stats(r).get(d) if r else "missing") for r in (load("floor", c, w, s) for s in seeds)]
            rr, ll, hh = get(f"RATE:{d}"), get("LEVEL"), get(f"LRH:{d}")
            ok = lambda xs: [x for x in xs if x != "missing"]  # noqa: E731
            out[f"RATE-{d}-{c}"] = {"pass": sum(1 for x in ok(rr) if x and rate_pass(x) and x["R"] < 0),
                                    "null": [sum(1 for x in ok(ll) if rate_pass(x)), sum(1 for x in ok(hh) if rate_pass(x))],
                                    "n": [len(ok(rr)), len(ok(ll)), len(ok(hh))]}
            out[f"LEVEL-{d}-{c}"] = {"pass": sum(1 for x in ok(ll) if level_pass(x)),
                                     "null": [sum(1 for x in ok(rr) if level_pass(x))], "n": [len(ok(ll)), len(ok(rr))]}
    return out


def cmd_floor_summary():
    t1 = floor_counts(FLOOR_SEEDS)
    res, rerun = {}, []
    for k, cnt in t1.items():
        miss = max(0, 5 - cnt["pass"]) + sum(max(0, n - 1) for n in cnt["null"])
        res[k] = {"draw1": cnt, "passes": miss == 0 and min(cnt["n"]) == 6, "miss_by": miss}
        if miss == 1:
            rerun.append(k)
    t2 = floor_counts(RERUN_SEEDS)
    for k in rerun:
        c2 = t2[k]
        if min(c2["n"]) == len(RERUN_SEEDS):
            both = {"pass": t1[k]["pass"] + c2["pass"], "null": [a + b for a, b in zip(t1[k]["null"], c2["null"])]}
            res[k].update(draw2=c2, both=both, passes_over_both=both["pass"] >= 10 and all(n <= 2 for n in both["null"]))
    xt = {}
    for c in CORPORA:
        for d in U.DRIVERS[c]:
            rs = [load("floor", c, f"RATE:{d}", s) for s in FLOOR_SEEDS]
            for d2 in U.DRIVERS[c]:
                if d2 != d:
                    xt[f"{d2} in RATE:{d} ({c})"] = sum(1 for r in rs if r and rate_pass(stats(r).get(d2)))
    out = {"seeds": FLOOR_SEEDS, "rerun_seeds": RERUN_SEEDS, "rerun_needed": rerun, "checks": res, "cross_talk": xt}
    (OUT / "floor-summary.json").write_text(json.dumps(out, indent=1) + "\n")
    for k, r in res.items():
        print(k, r["passes"], r.get("passes_over_both"), r["draw1"])
    print("rerun needed:", rerun)


def floor_ok(key):
    r = json.loads((OUT / "floor-summary.json").read_text())["checks"].get(key)
    return bool(r) and (r["passes"] or r.get("passes_over_both", False))


# ------------------------------------------------------------------------------------------------ read
def strata(C, y):
    """Learner terciles of accuracy on undelayed rows (first attempts, outside the bins, band 0)."""
    D = C.D
    und = (C.gb < 0) | (U.BAND_OF_BIN[np.maximum(C.gb, 0)] == 0)
    nu = int(D["user"].max()) + 1
    s = np.bincount(D["user"][und], weights=y[und], minlength=nu)
    n = np.bincount(D["user"][und], minlength=nu)
    acc = np.where(n > 0, s / np.maximum(n, 1), np.nan)
    q = np.nanquantile(acc[n > 0], [1 / 3, 2 / 3])
    t = np.where(np.isnan(acc), -1, np.digitize(acc, q))
    return t[D["user"]]


def combined(d, c, st, rok, lok):
    side = U.Z1_SIDE[d].upper()
    if st is None:
        return f"{d}: UNANSWERABLE ON POSITIVITY ({c})"
    rp = rok and rate_pass(st)
    lp = lok and level_pass(st)
    sp_ = "FASTER" if st["R"] < 0 else "SLOWER"
    if rp and lp:
        return f"{d} CHANGES THE RATE OF FORGETTING, BY LESS THAN .15 LOGIT: {side} FORGET {sp_} ({c})"
    if rp:
        return f"{d} CHANGES THE RATE OF FORGETTING: {side} FORGET {sp_} ({c})"
    if lp:
        return f"{d} MOVES LEVEL, NOT RATE: A RATE CHANGE OF .15 LOGIT EXCLUDED ({c})"
    if not rok and not lok:
        return f"{d}: UNANSWERABLE ON THE FLOOR ({c})"
    return f"{d}: LEVEL VERSUS RATE NOT SEPARATED ({c})"


def separation_free(C, y, mask):
    """Deviation (13 Dec, after the read): a stratum fit drops the rows of any gap bin whose outcome does not vary
    inside that stratum. On bridge06 the top tercile held 6 rows in bin 11 (band 4, never read), all correct; the
    bin dummy separated and the stratum's R ran to 1e4-1e5. The full read keeps every row, as registered. When the
    separated bin is the reference (bin 0, band 0), the stratum has nothing to read against and is unanswerable: on
    Duolingo 34% of learners are perfect on undelayed rows, so the top tercile is those learners and its bin-0 rows
    are all correct by construction. Returns (mask, rows dropped, reference separated)."""
    m = C.P & mask
    gb = np.where(m, C.gb, -1)
    drop = np.zeros(len(mask), bool)
    ref = False
    for j in range(I.NB):
        mj = gb == j
        if mj.any() and (y[mj].min() == y[mj].max()):
            drop |= mj
            ref |= j == 0
    return mask & ~drop, int(drop.sum()), ref


def strata_reads(C, y, c):
    tt = strata(C, y)
    strat = {}
    for k in (0, 1, 2):
        mk, nd, ref = separation_free(C, y, tt == k)
        if ref:
            strat[f"T{k + 1}"] = {d: None for d in U.DRIVERS[c]}
            strat[f"T{k + 1}"]["_unanswerable"] = "the reference bin has no errors in this tercile"
            strat[f"T{k + 1}"]["_dropped_separated_rows"] = nd
            continue
        rs = U.run(C, y, U.DRIVERS[c], seed=READ_SEED + k + 1, rows_mask=mk)
        strat[f"T{k + 1}"] = {d: (None if not v.get("positivity") else {"R": v["R"], "ci": v["ci"]})
                              for d, v in rs["drivers"].items()}
        strat[f"T{k + 1}"]["_dropped_separated_rows"] = nd
    return strat


def cmd_restrata(c):
    """Recompute only the strata of a corpus already read (the separation deviation); the full read is untouched."""
    p = OUT / "read" / f"{c}.json"
    rec = json.loads(p.read_text())
    C = corpus(c)
    y = np.load(FU / f"{c}-y.npy").astype(np.float32)
    rec.setdefault("strata_first", rec["strata"])
    rec["strata"] = strata_reads(C, y, c)
    rec["strata_redone_at"] = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None).isoformat() + "Z"
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec, indent=1) + "\n")
    tmp.replace(p)
    print(c, {k: {d: v if not isinstance(v, dict) else round(v["R"], 3) for d, v in s.items()} for k, s in rec["strata"].items()})


def cmd_read(cs=None):
    """The one real read (per corpus, resumable)."""
    fe = json.loads((OUT / "feasibility.json").read_text())
    for c in (cs or CORPORA):
        p = OUT / "read" / f"{c}.json"
        if p.exists():
            continue
        C = corpus(c)
        y = np.load(FU / f"{c}-y.npy").astype(np.float32)
        R = U.run(C, y, U.DRIVERS[c], seed=READ_SEED, units=False)
        strat = strata_reads(C, y, c)
        rec = {"corpus": c, "read_at": dt.datetime.now(dt.timezone.utc).replace(tzinfo=None).isoformat() + "Z", "registration_head": git_head(),
               "feasibility_written": fe["written_at"], "result": R, "strata": strat}
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(rec, indent=1) + "\n")
        print(c, {d: (round(v["R"], 3), [round(x, 3) for x in v["ci"]]) if v.get("R") is not None else None
                  for d, v in R["drivers"].items()}, flush=True)


def cmd_reading():
    fe = json.loads((OUT / "feasibility.json").read_text())
    dec = {(x["verdict"], x["corpus"]) for x in fe["declared_unanswerable"]}
    dstr = {(x["verdict"], x["corpus"]): x["expected"] for x in fe["declared_unanswerable"]}
    vrec = {v["name"]: v for v in fe["verdicts"]}
    out = {"study": "models/forgetting-uneven", "corpora": {}, "adoption": {}}
    for c in CORPORA:
        rd = json.loads((OUT / "read" / f"{c}.json").read_text())
        # a read whose IRLS stopped at its cap did not converge (Duolingo, 13 Dec: refitted with a cap of 60 it
        # diverged, R about 1e5; every planted world had converged in 10-12), so none of its arms is read
        unconv = rd["result"]["glm_iters"] >= U.GLM_ITERS
        res = {}
        for d in U.DRIVERS[c]:
            v = rd["result"]["drivers"][d]
            st = stats({"drivers": {d: v}})[d]
            rok = floor_ok(f"RATE-{d}-{c}") and (f"RATE-{d}", c) not in dec and not unconv
            lok = floor_ok(f"LEVEL-{d}-{c}") and (f"LEVEL-{d}", c) not in dec and not unconv
            xt = json.loads((OUT / "floor-summary.json").read_text()).get("cross_talk", {})
            borrow = [d0 for d0 in U.DRIVERS[c] if xt.get(f"{d} in RATE:{d0} ({c})", 0) > 1]
            cs_ = combined(d, c, st, rok, lok)
            if unconv:
                cs_ = f"{d}: UNANSWERABLE ON CONVERGENCE ({c})"
            elif not rok and not lok and any((f"{k}-{d}", c) in dstr for k in ("RATE", "LEVEL")):
                cs_ = f"{d}: DECLARED UNANSWERABLE AT REGISTRATION ({c})"
            cs_ += (f" [MAY BORROW FROM {', '.join(borrow)}]" if borrow else "")
            # each registered arm's own string: its declared string, the floor's failure, or pass / fail
            arms = {}
            for k, ok_, pf in (("RATE", rok, rate_pass), ("LEVEL", lok, level_pass)):
                key = f"{k}-{d}-{c}"
                if (f"{k}-{d}", c) in dstr:
                    arms[key] = dstr[(f"{k}-{d}", c)]
                elif key not in vrec:
                    continue
                elif st is None:
                    arms[key] = f"{d}: UNANSWERABLE ON POSITIVITY ({c})"
                elif unconv:
                    arms[key] = f"{d}: UNANSWERABLE ON CONVERGENCE ({c}): the read stopped at the IRLS cap and diverges past it"
                elif not ok_:
                    arms[key] = f"{d}: UNANSWERABLE ON THE FLOOR ({c})"
                elif pf(st):
                    side = "FASTER" if st["R"] < 0 else "SLOWER"
                    arms[key] = vrec[key]["pass"].replace("FASTER|SLOWER", side)
                else:
                    arms[key] = vrec[key]["fail"]
            res[d] = {"combined": cs_, "arms": arms, "rate_floor": rok, "rate_pass": bool(rok and rate_pass(st)),
                      "level_pass": bool(lok and level_pass(st)),
                      "declared": {k: dstr[(f"{k}-{d}", c)] for k in ("RATE", "LEVEL") if (f"{k}-{d}", c) in dstr},
                      "floor": {k: json.loads((OUT / "floor-summary.json").read_text())["checks"].get(f"{k}-{d}-{c}")
                                for k in ("RATE", "LEVEL")}, "level_floor": lok,
                      "R": v.get("R"), "ci": v.get("ci"), "R_band3": v.get("R_band3"), "ci_band3": v.get("ci_band3"),
                      "delta_by_band": v.get("delta_by_band"), "level_B0_logit": v.get("level_B0_logit"),
                      "weights": v.get("weights"), "strata": {k: rd["strata"][k].get(d) for k in rd["strata"]}}
        out["corpora"][c] = res
        out.setdefault("converged", {})[c] = {"glm_iters": rd["result"]["glm_iters"], "cap": U.GLM_ITERS,
                                              "read": not unconv}
    for d in U.Z1_SIDE:
        rows = [(c, out["corpora"][c][d]) for c in CORPORA if d in out["corpora"][c]
                and out["corpora"][c][d]["rate_floor"]]
        if not rows:
            out["adoption"][d] = "NO ANSWERABLE CORPUS"
            continue
        # the registered RATE pass (absR_lo >= EPS), not "the interval excludes 0" (fixed 13 Dec before the write-up:
        # EFFORT on bridge06, lower end .00095, read ADOPT under the looser test)
        sg = [np.sign(r["R"]) if r["rate_pass"] else 0 for _, r in rows]
        if 0 in sg or len(set(sg)) > 1:
            out["adoption"][d] = f"NOT ADOPTED: overall rate not shown with one sign on {[c for c, _ in rows]}"
            continue
        s = sg[0]
        worst = []
        for c, r in rows:
            for k, v in r["strata"].items():
                if v is None:
                    worst.append((c, k, None))
                    continue
                end = v["ci"][0] if s > 0 else -v["ci"][1]
                worst.append((c, k, end))
        ok = all(e is not None and e > -MSTRAT for _, _, e in worst)
        out["adoption"][d] = (f"ADOPT A RATE TERM ({'SLOWER' if s > 0 else 'FASTER'} ON THE Z = 1 SIDE)" if ok else
                              "NOT ADOPTED: a stratum's interval end lies beyond the margin -.10") + f" {worst}"
    (OUT / "reading.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    for c in CORPORA:
        for d, r in out["corpora"][c].items():
            print(r["combined"], r["R"] and round(r["R"], 3), r["ci"] and [round(x, 3) for x in r["ci"]])
    print(json.dumps(out["adoption"], indent=1))


def cmd_score():
    rd = json.loads((OUT / "reading.json").read_text())
    cf = sorted(OUT.glob("formal-screen-forgetting-uneven-*.json"))[-1]
    calls = json.loads(cf.read_text())
    rows = []
    for c in CORPORA:
        for d, (call, pr) in PRIORS[c].items():
            r = rd["corpora"][c][d]
            if not r["rate_floor"]:
                ok = call is None
            else:
                ok = (call is True) == r["rate_pass"]
            rows.append({"verdict": f"RATE-{d}", "corpus": c, "call": call, "p": pr, "got": r["combined"], "right": ok})
    right = sum(r["right"] for r in rows)
    brier = float(np.mean([((r["p"] if r["right"] else 1 - r["p"]) - 1) ** 2 for r in rows]))
    (OUT / "score-log.json").write_text(json.dumps({"calls_file": str(cf.relative_to(ROOT)),
                                                    "calls_written_at": calls["written_at"], "rows": rows,
                                                    "right": right, "wrong": len(rows) - right, "brier": brier},
                                                   indent=1) + "\n")
    FS.log_score({"search_id": "forgetting-uneven (studies/models/forgetting-uneven)",
                  "calls_file": str(cf.relative_to(ROOT)), "calls_written_at": calls["written_at"], "posthoc": False,
                  "inputs_matched": True, "verdict_calls": len(rows), "verdict_right": right,
                  "verdict_wrong": len(rows) - right, "verdict_input_changed": 0, "windows": 0, "windows_held": 0,
                  "flags": 0, "flags_confirmed": 0,
                  "tiers": {"grid": {"run": False, "caught": []}, "hypothesis": {"run": False, "caught": []},
                            "sympy": {"run": True, "caught": []}, "z3": {"run": False, "caught": []},
                            "lean": {"run": False, "caught": []}},
                  "scored_against": "studies/models/forgetting-uneven/out/reading.json",
                  "note": f"priors on the RATE verdicts scored against the reading; Brier {brier:.3f}"})
    print("right", right, "of", len(rows), "brier", round(brier, 3))


if __name__ == "__main__":
    a = sys.argv[1:]
    OUT.mkdir(exist_ok=True)
    if a[0] == "positivity":
        cmd_positivity()
    elif a[0] == "plant":          # plant <corpus> <seeds comma> [worlds comma]
        cmd_plant(a[1], [int(x) for x in a[2].split(",")], a[3].split(",") if len(a) > 3 and a[3] != "-" else None)
    elif a[0] == "plant-rev":      # plant-rev <corpus> <seeds comma>: worlds in reverse order (second lane)
        for sd in [int(x) for x in a[2].split(",")]:
            cmd_plant(a[1], [sd], worlds(a[1], seed0=(sd == 0))[::-1])
    elif a[0] == "register":
        cmd_register()
    elif a[0] == "floor-summary":
        cmd_floor_summary()
    elif a[0] == "read":
        cmd_read(a[1].split(",") if len(a) > 1 else None)
    elif a[0] == "restrata":       # restrata <corpus>: the separation deviation, strata only
        cmd_restrata(a[1])
    elif a[0] == "reading":
        cmd_reading()
    elif a[0] == "score":
        cmd_score()
