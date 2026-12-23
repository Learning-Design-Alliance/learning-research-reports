"""unit-fade (QUEUE 12f'(4d), rescoped by the coordinator's order of 18 Dec 2026). Registration of 18 Dec 2026. Reads
XES3G5M (data/data-sources.json `xes3g5m`, MIT; raw data stays outside the repo): TRAIN learners only (sha256(uid)[:8]
mod 5 != 0), TEST never parsed. XES3G5M is spent (holdout.yaml: R0534), so this is a development reading, read once.
Plan and triage: PLAN.md (cells Y2 and O1 of the observability map; same-law pairs; decision relevance; prior art).

QUESTION. Does the predictive weight of a learner's own-unit state, read before a gap, on their first attempts at NEW
items of that unit after it, fall with the time since the unit was last practised? Delayed answers on new items separate
durable state from an item trace (observability map O1; studies/identifiability/paired-worlds/). This is a delayed
probe, which observability-map row Y2 calls separable at short half-lives (h 60 days) and not at h >= 195. The verdict
wording carries that limit, and the floor states the half-life it detects at this n.

TARGETS (fadecore.prepared; transfer-future's distance-0 targets in band G1, counted there from timestamps and ids):
an EVAL learner's first row on unit B in the session after a gap of >= 24 h, on a single-unit item, B answered before
the gap, >= 20 answers before the gap. 274,811 targets, 7,340 learners. XES3G5M holds no repeated items, so each is a
first attempt on a new item. AGE = days from B's last answer before the gap to the target (the gap plus the pre-gap
recency; quartiles 6.0, 9.4, 44.9 days, timestamps only). A wider set (any return to a unit after >= 24 h) was counted
on 18 Dec from timestamps: 301,673 targets, of which 274,810 are these, so it was not adopted (the gain in n is 10%).

FEATURES (fadecore.features; every one from answers strictly before the gap). transfer-future's distance-0 base: g, the
target item's MAP logit, log(1 + answers before the gap), log gap hours, log(1 + position in the returning session),
log(1 + answers on B), log(1 + hours from B's last answer to the gap); plus g50, the learner's mean residual over the
last 50 rows before the gap. X0L: B's deviation from the learner's level AT THE TIME: each residual minus the learner's
mean residual over the previous 50 rows (shrunk by 3 pseudo-rows), summed over B's answers before the gap and divided by
(their number + 3). DEVELOPMENT CHANGE 1 (spent seeds 9700-9703): transfer-future's X0 (B's residual mean minus the
learner's overall g) lets learner growth into an old unit's deviation, which lowers the weight of old units with no fade
at all; X0L centres each residual on the running level instead.

MODEL (fadecore.fit). Logistic: base + beta X0L + delta X0L (f - mean f) + X0L (learner's mean f - mean f) + X0L (log
answers on B - mean), with f = 2^(-AGE / 30 days). delta > 0: the weight is larger on recently practised units (fade).
The learner-mean term (Mundlak) puts delta on the variation within learner, so learners who take long gaps and carry
less unit-specific state cannot make a slope (the HET floor world). Learner-clustered sandwich covariance (G/(G-1)), 95%
normal intervals. DEVELOPMENT CHANGE 2 (spent seeds 9700-9703): a slope on age (days, capped at 45) and then on log age
missed fading worlds (a straight line cannot follow an exponential across ages of 2-250 days); the fade-shaped term
2^(-AGE/h_ref) detected them better. h_ref 10, 30 and 90 days read alike on the dev seeds; 30 was taken (mid-ladder).
REPORTED (no verdict): the exponential fade fitted directly (X0L 2^(-AGE/h) in X0L's place, h profiled over
fadecore.GRID, 1 day to 730 days and infinity) gives h_hat, with a learner bootstrap (B 200, seed 67999) at the reading;
the weight of X0L per age band (1-3, 3-7, 7-14, 14-30, 30-90, >= 90 days); the cross-fitted log-likelihood gain of the
delta term; the floor's recovery of h_hat per planted h (its bias, for the band the README gives).

VERDICTS (signed; nothing on abs()). Precondition: beta's lower end > 0 (there is an own-unit weight to fade), else
    "FADE: UNANSWERABLE: NO OWN-UNIT WEIGHT AT THE MEAN AGE".
    FADE passes when beta_lo > 0 AND delta_lo > 0:
      "FADE: THE WEIGHT OF A LEARNER'S OWN-UNIT STATE ON FIRST ATTEMPTS AT NEW ITEMS FALLS WITH THE TIME SINCE THE UNIT
       WAS LAST PRACTISED (A DELAYED PROBE: SEPARABLE AT SHORT HALF-LIVES ONLY; THE FLOOR DETECTS h <= H* DAYS)"
    else, when delta_hi < 0:
      "FADE NOT DETECTED: THE OWN-UNIT WEIGHT RISES WITH THE TIME SINCE PRACTICE (AGAINST FADE)"
    else:
      "FADE NOT DETECTED: NO FALL IN THE OWN-UNIT WEIGHT WITH THE TIME SINCE PRACTICE; A HALF-LIFE ABOVE H* DAYS IS NOT
       EXCLUDED (THE FLOOR DETECTS h <= H* DAYS AT THIS n)"
  H* is filled from the floor: the largest h on the ladder (7, 15, 30, 60, 120 days) such that every DECAY arm with
  h' <= h passes FADE in >= 8 of 10 worlds. If DECAY-7 passes in fewer than 8 (H* undefined) or a null clause fails, the
  verdict reads "FADE: UNANSWERABLE: FLOOR" and a data-request issue asks for long gaps on new items (12f'(4b)).
  The wording says what the slope can and cannot carry: it reads the fading of the information in a pre-gap snapshot.
  Fade toward the learner's level and a mean-reverting refresh of unit state tie on this
  channel (PLAN.md, triage a.3); serial versus parallel stores tie on outcome-only data (map C3, C3-FULL, O1). No verdict
  is registered on either. No rival is adopted, so no non-inferiority margin applies (11 Dec rule).

NOT A LATENT TARGET. FADE is a statement about a regression weight on observed answers; no latent= verdict, no
identifiability screen (shared/feasibility.py check 4). The paired-worlds rule enters through the targets (new items
after >= 24 h, where transfer-future's TRACE arm read null).

FLOOR (fadecore.simulate on the real exposure; not LearnerSim, so decay_to's clock bug, QUEUE item 2c, does not apply).
eta = g + growth log(1 + prior) - item difficulty + the row's mean over units of (durable unit state x 2^(-age/h) +
session-transient unit state), age the time since the learner's previous answer on that unit (expression 1 on a first
answer), the transient iid per learner, local day and unit with sd 1.5 x the durable sd. Arms: NULL-G (g only); NODECAY
(h infinite); HET (no fade; durable sd x exp(-.5 z), z the learner's standardised log median gap, normalised to mean
square 1); DECAY-h for h 7, 15, 30, 60, 120 days. Each arm's durable sd is CALIBRATED on spent seeds 9710-9713 so that
transfer-future's short-gap weight (the B17-D0 coefficient, gap 24-168 h) averages .675, its real value (transfer-future
out/result.json, read 17 Dec): a fading world must fit the real data's short-gap weight to be a plausible world
(out/calibration.json). 8 arms x 10 worlds, seeds 67000 + 100 a + i (a the arm's index in ARMS). RULES (floor_rule):
    null worlds (<= 1 of 10 pass FADE): NULL-G, NODECAY, HET;
    pass world (>= 8 of 10): DECAY-7 (without it the verdict is UNANSWERABLE: FLOOR); H* as above.
  PRECOMMITTED RERUN (10 Dec rule): a null clause at exactly 2 of 10 reruns that arm once on fresh seeds 68000 + 100 a +
  i and passes at <= 2 of 20 in all. A ladder arm at exactly 7 of 10 reruns once the same way and counts as passing at
  >= 16 of 20.

PILOT (spent seeds 9720-9721, two per arm, out/pilot.json): sets the feasibility ranges.

READING. `python3 fade.py read`, once. Outputs out/result.json: the verdict, beta, delta, their intervals, h_hat with
its bootstrap quantiles, the age bands, the gain, and the decision count (fadecore.decisions; reported, not a verdict):
with h = h_hat if FADE passes, else the bootstrap's 2.5% quantile of h_hat (the shortest half-life the data allow).

SEEDS. Dev 9700-9703, calibration 9710-9713, pilot 9720-9721 (spent here); floor 67000-67709; rerun 68000-68709;
reading bootstrap 67999.

    python3 fade.py calibrate | pilot | register | floor [workers] | floor ARM... (rerun) | floor-summary | read
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
FLOOR_DIR = OUT / "floor"
sys.path.insert(0, str(ROOT / "shared"))
sys.path.insert(0, str(HERE))
import fadecore as K  # noqa: E402

ARMS = ("NULL-G", "NODECAY", "HET") + tuple(f"DECAY-{h}" for h in K.LADDER)
NULLS = ("NULL-G", "NODECAY", "HET")
REAL_EARLY = 0.6749530158243453            # transfer-future out/result.json B17-D0 coef
CAL_SEEDS = (9710, 9711, 9712, 9713)
CAL_GRID = (.25, .30, .35, .40, .45, .50, .55, .65, .75, .85)
PILOT_SEEDS = (9720, 9721)
FLOOR_BASE, RERUN_BASE, READ_SEED = 67000, 68000, 67999
REPS = 10
BOOT_READ = 200

PASS = ("FADE: THE WEIGHT OF A LEARNER'S OWN-UNIT STATE ON FIRST ATTEMPTS AT NEW ITEMS FALLS WITH THE TIME SINCE THE "
        "UNIT WAS LAST PRACTISED (A DELAYED PROBE: SEPARABLE AT SHORT HALF-LIVES ONLY; THE FLOOR DETECTS h <= {H} DAYS)")
RISE = "FADE NOT DETECTED: THE OWN-UNIT WEIGHT RISES WITH THE TIME SINCE PRACTICE (AGAINST FADE)"
FAIL = ("FADE NOT DETECTED: NO FALL IN THE OWN-UNIT WEIGHT WITH THE TIME SINCE PRACTICE; A HALF-LIFE ABOVE {H} DAYS IS "
        "NOT EXCLUDED (THE FLOOR DETECTS h <= {H} DAYS AT THIS n)")
NOWEIGHT = "FADE: UNANSWERABLE: NO OWN-UNIT WEIGHT AT THE MEAN AGE"
NOFLOOR = "FADE: UNANSWERABLE: FLOOR"


def call(st) -> bool:
    """Signed FADE pass call on fit()['stats']."""
    return bool(st["beta_lo"] > 0 and st["delta_lo"] > 0)


def verdict(st, hstar) -> str:
    if hstar is None:
        return NOFLOOR
    if not st["beta_lo"] > 0:
        return NOWEIGHT
    if call(st):
        return PASS.format(H=hstar)
    if st["delta_hi"] < 0:
        return RISE
    return FAIL.format(H=hstar)


# ------------------------------------------------------------------------------------------------ calibration
def _cal_one(arm, s, seed):
    e, ep = K.prepared()
    y = K.simulate(e, K.world_spec(arm, s), seed + 1)
    F = K.FC.features(e, y, K._nomap(e), ep, n_sub=0)
    F["gap"] = ep["gap"]
    return K.early_weight(F)


def _warm():
    e, ep = K.prepared()
    K._cached(e, "age", K.unit_age)
    K._cached(e, "gapz", K.learner_gap_z)
    return e, ep


def calibrate(workers=4):
    """Mean short-gap weight per arm and durable sd over CAL_GRID x CAL_SEEDS (each point cached in
    out/calibration-raw.json, so a rerun skips it); the durable sd that gives REAL_EARLY, by linear interpolation."""
    from concurrent.futures import ProcessPoolExecutor
    _warm()
    rawp = OUT / "calibration-raw.json"
    raw = json.loads(rawp.read_text()) if rawp.exists() else {}
    arms = [a for a in ARMS if a != "NULL-G"]
    jobs = [(a, s, sd) for a in arms for s in CAL_GRID for sd in CAL_SEEDS if f"{a}|{s}|{sd}" not in raw]
    with ProcessPoolExecutor(workers) as ex:
        for (a, s, sd), w in zip(jobs, ex.map(_cal_one, *zip(*jobs)) if jobs else []):
            raw[f"{a}|{s}|{sd}"] = w
            rawp.write_text(json.dumps(raw, indent=1))
    res = {}
    for a in arms:
        means = [float(np.mean([raw[f"{a}|{ss}|{sd}"] for sd in CAL_SEEDS])) for ss in CAL_GRID]
        s_star = float(np.interp(REAL_EARLY, means, CAL_GRID)) if means[-1] >= REAL_EARLY >= means[0] else None
        res[a] = {"grid": list(CAL_GRID), "mean_early_weight": means, "s_dur": s_star}
        print(a, [round(m, 3) for m in means], s_star, flush=True)
    (OUT / "calibration.json").write_text(json.dumps({"target": REAL_EARLY, "seeds": list(CAL_SEEDS), "arms": res},
                                                     indent=1))


def s_dur(arm) -> float:
    if arm == "NULL-G":
        return 0.0
    return json.loads((OUT / "calibration.json").read_text())["arms"][arm]["s_dur"]


# ------------------------------------------------------------------------------------------------ worlds
def _world(arm, seed, path):
    if path.exists():
        return
    e, ep = K.prepared()
    t = time.time()
    r = K.run_world(e, ep, arm, seed, s_dur(arm))
    r["seconds"] = time.time() - t
    r["call"] = call(r["stats"])
    r["rise"] = bool(r["stats"]["delta_hi"] < 0)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(r, indent=1))
    os.replace(tmp, path)
    print(arm, seed, round(r["seconds"]), r["call"], round(r["delta"], 3), r["h_hat"], flush=True)


def _pool(jobs, workers):
    from concurrent.futures import ProcessPoolExecutor
    _warm()
    with ProcessPoolExecutor(workers) as ex:
        for f in [ex.submit(_world, *j) for j in jobs]:
            f.result()


def pilot(workers=4):
    d = OUT / "pilot"
    d.mkdir(parents=True, exist_ok=True)
    _pool([(a, s, d / f"{a}-{s}.json") for a in ARMS for s in PILOT_SEEDS], workers)
    out = {f"{a}|{s}": json.loads((d / f"{a}-{s}.json").read_text()) for a in ARMS for s in PILOT_SEEDS}
    (OUT / "pilot.json").write_text(json.dumps(out, indent=1))


def floor_jobs(rerun=()):
    FLOOR_DIR.mkdir(parents=True, exist_ok=True)
    jobs = []
    for ai, a in enumerate(ARMS):
        if rerun and a not in rerun:
            continue
        base = RERUN_BASE if a in rerun else FLOOR_BASE
        jobs += [(a, base + 100 * ai + i, FLOOR_DIR / f"{a}-{base + 100 * ai + i}.json") for i in range(REPS)]
    return jobs


def floor(workers=4, rerun=()):
    _pool(floor_jobs(rerun), workers)


def floor_rule(s: dict) -> dict:
    """s: {arm: {"worlds", "called", "rerun_worlds", "rerun_called"}}. Null clauses (<= 1 of 10, or exactly 2 then <= 2
    of 20 with the rerun); DECAY-7 >= 8 of 10 (or exactly 7 then >= 16 of 20); H* the largest ladder h whose arm and
    every shorter one pass."""
    fails = []

    def ok_arm(a, kind):
        x = s.get(a)
        if not x or x["worlds"] < REPS:
            return False
        c = x["called"]
        rr = x.get("rerun_worlds", 0) >= REPS
        if kind == "null":
            return c <= 1 or (c == 2 and rr and c + x["rerun_called"] <= 2)
        return c >= 8 or (c == 7 and rr and c + x["rerun_called"] >= 16)
    for a in NULLS:
        if not ok_arm(a, "null"):
            fails.append(f"{a} null clause: {s.get(a, {}).get('called')} of {s.get(a, {}).get('worlds', 0)}")
    hstar = None
    for h in K.LADDER:
        if ok_arm(f"DECAY-{h}", "pass"):
            hstar = h
        else:
            break
    if hstar is None:
        fails.append("DECAY-7 pass clause")
    return {"passes": not fails, "fails": fails, "hstar": hstar if not fails else None}


def floor_summary():
    recs = [json.loads(f.read_text()) for f in sorted(FLOOR_DIR.glob("*.json"))]
    s = {}
    for r in recs:
        rr = r["seed"] >= RERUN_BASE
        a = s.setdefault(r["arm"], {"worlds": 0, "called": 0, "rerun_worlds": 0, "rerun_called": 0, "rise": 0,
                                    "delta": [], "h_hat": [], "early": []})
        a["rerun_worlds" if rr else "worlds"] += 1
        a["rerun_called" if rr else "called"] += int(r["call"])
        a["rise"] += int(r["rise"])
        a["delta"].append(r["delta"])
        a["h_hat"].append(r["h_hat"])
        a["early"].append(r["early_weight"])
    rule = floor_rule(s)
    for a in s.values():
        a["delta"] = {"mean": float(np.mean(a["delta"])), "min": float(np.min(a["delta"])),
                      "max": float(np.max(a["delta"]))}
        hh = np.array(a["h_hat"])
        a["h_hat"] = {"median": float(np.quantile(hh, .5, method="nearest")), "q25": float(np.quantile(hh, .25, method="nearest")),
                      "q75": float(np.quantile(hh, .75, method="nearest")), "share_inf": float(np.isinf(hh).mean())}
        a["early"] = float(np.mean(a["early"]))
    out = {"rule": rule, "arms": s, "worlds": len(recs),
           "seconds_median": float(np.median([r["seconds"] for r in recs])) if recs else None}
    (OUT / "floor.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(rule, indent=1))
    return out


# ------------------------------------------------------------------------------------------------ registration
def register():
    import feasibility as F
    pl = json.loads((OUT / "pilot.json").read_text())
    screens = sorted(OUT.glob("formal-screen-unit-fade-*.json"))
    assert screens, "run formal_checks.py first"
    reg = F.Registration(__file__)
    reg.formal_screen("run", file=os.path.relpath(screens[-1], ROOT))

    def G(arm):
        return F.plant(seeds=list(PILOT_SEEDS), setting=f"{arm} (pilot, two spent seeds; durable sd {s_dur(arm):.3f})",
                       spent=True, note="synthetic answers on XES3G5M TRAIN's real exposure")

    def vals(arm):
        return [pl[f"{arm}|{s}"]["stats"] for s in PILOT_SEEDS]

    def rng_(arm):
        x = vals(arm)
        return {k: (min(v[k] for v in x), max(v[k] for v in x)) for k in ("beta_lo", "delta_lo")}

    def mean_(arm):
        x = vals(arm)
        return {k: float(np.mean([v[k] for v in x])) for k in ("beta_lo", "delta_lo")}
    conds = [F.ge("beta_lo", 1e-12), F.ge("delta_lo", 1e-12)]
    v = reg.verdict("FADE", PASS, FAIL, conds)
    for arm in ARMS:
        v.arm(arm, rng_(arm), G(arm))
    v.floor_world("pass", "DECAY-7", mean_("DECAY-7"), G("DECAY-7"))
    v.floor_world("null", "NODECAY", mean_("NODECAY"), G("NODECAY"))

    def good():
        return {a: {"worlds": REPS, "called": (0 if a in NULLS else 9), "rerun_worlds": 0, "rerun_called": 0}
                for a in ARMS}
    bad_null = good()
    bad_null["HET"]["called"] = 3
    bad_pass = good()
    bad_pass["DECAY-7"]["called"] = 6
    rerun_ok = good()
    rerun_ok["NODECAY"].update(called=2, rerun_worlds=REPS, rerun_called=0)
    rerun_bad = good()
    rerun_bad["NODECAY"].update(called=2, rerun_worlds=REPS, rerun_called=1)
    reg.floor_check("FADE-FLOOR", lambda s: floor_rule(s)["passes"],
                    what="NULL-G, NODECAY and HET pass FADE in <= 1 of 10 (or 2, then <= 2 of 20 on the precommitted "
                         "rerun); DECAY-7 passes in >= 8 of 10 (or 7, then >= 16 of 20)",
                    mutations={"all good": good(), "HET passes 3 of 10": bad_null, "DECAY-7 passes 6 of 10": bad_pass,
                               "NODECAY 2 then 0 on rerun": rerun_ok, "NODECAY 2 then 1 on rerun": rerun_bad,
                               "too few worlds": {}})
    hs_short = good()
    hs_short["DECAY-15"]["called"] = 5
    reg.floor_check("FADE-HSTAR", lambda s: floor_rule(s)["hstar"] == 120,
                    what="H* is the largest ladder h whose arm and every shorter arm pass (all pass: 120)",
                    mutations={"all good": good(), "DECAY-15 fails, H* 7": hs_short, "nulls fail": bad_null})
    return reg.write()


# ------------------------------------------------------------------------------------------------ reading
def read():
    path = OUT / "result.json"
    assert not path.exists(), "the reading is done; it is read once"
    fl = json.loads((OUT / "floor.json").read_text())
    hstar = fl["rule"]["hstar"]
    e, ep = _warm()
    y = K.C.responses(e)
    t = time.time()
    F = K.features(e, y, ep)
    F["gap"] = ep["gap"]
    r = K.fit(F)
    r["verdict"] = verdict(r["stats"], hstar)
    r["hstar"] = hstar
    r["early_weight"] = K.early_weight(F)
    r["profile"] = K.profile(F)
    r["binned"] = K.binned(F)
    r["gain"] = K.gain_ll(F)
    r["profile_boot"] = K.profile_boot(F, BOOT_READ, READ_SEED)
    h_dec = r["profile"]["h_hat"] if call(r["stats"]) else r["profile_boot"]["h_hat_draws_quantiles"][.025]
    r["decisions"] = K.decisions(e, y, ep, h_dec)
    r["decisions_basis"] = "h_hat" if call(r["stats"]) else "bootstrap 2.5% quantile of h_hat"
    r["seconds"] = time.time() - t
    path.write_text(json.dumps(r, indent=1, default=str))
    print(r["verdict"])
    print({k: r[k] for k in ("beta", "beta_ci", "delta", "delta_ci")}, r["profile"]["h_hat"], r["profile_boot"])
    print(r["decisions"])


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "calibrate":
        calibrate()
    elif cmd == "pilot":
        pilot()
    elif cmd == "register":
        print(json.dumps(register(), indent=1, default=str)[:3000])
    elif cmd == "floor":
        args = sys.argv[2:]
        if args and args[0].isdigit():
            floor(int(args[0]))
        elif args:
            floor(rerun=tuple(args))
        else:
            floor()
    elif cmd == "floor-summary":
        floor_summary()
    elif cmd == "read":
        read()
