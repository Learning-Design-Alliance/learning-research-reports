"""PRE-REGISTERED: which guessing form reproduces assist17's guessing dynamics when the simulator's logs are read by the
same estimators? G0 (the release) against G1 (a session state with the sourced .21-a-day carry, with and without a slow
component) and G2 (content-placed). The simulator side of the guessing round (round-2 plan item 1 and FL4 of
studies/simulation/whole-model/search/MACHINERY-REVIEW-carry-prereq.md).

Written 2026-12-02, after the data side (studies/learners/guess-carry/, GC1 and GC2) had read and BEFORE any run of this
script beyond a one-seed smoke test on a spent seed (seed 0, N 120, which checks that it runs; none of its statistics
was compared with a target). The registration is this docstring; CHANGES below are dated and only ever added.

WAITS FOR. studies/simulation/carry-prereq/ (another lane) is choosing the carry and prerequisite forms the next base
will carry. The registered reading runs on that base once it reports: set GF_BASE=carry-prereq:<cell> and wire
`base_hook()` below to that study's Hook with the adopted cell (its `Hook(W, cell)` patches world functions in place on
the same read-only archive, so the two hooks compose: carry-prereq's patches the curriculum functions, this one the rapid
line). Until then only GF_BASE=release (LearnerSim v1.0.0, 0119d08) is available, and it is the smoke test's base. This
script never changes LearnerSim, carry-prereq's files, bands, targets or the registry.

WHAT IS READ. No corpus: the assist17 side is read only through the data study's committed aggregates
(studies/learners/guess-carry/out/exposure.json for the practice schedule; out/targets.json for the targets). LearnerSim
v1.0.0 through `git -C $GF_LEARNERSIM archive v1.0.0 model shared` (default /home/user/learnersim) into $GF_SCRATCH/ls
(default shared/paths scratch_root()/guessforms), patched there in one line (below); an unpatched archive beside it in
$GF_SCRATCH/ls-orig for FL0. Nothing under research/.

THE HOOK (one line of world.py's archive copy; v1.0.0 line 2894). The release draws
    rapid = self_help & (w.rng.random(n) < 1 / (1 + np.exp(-(RG0 + RG_K * (0.4 - e_rg)))))
and the patched copy draws
    rapid = self_help & (w.rng.random(n) < (_GF_HOOK(w, idx, d, p0, e_rg) if _GF_HOOK is not None else <the release>))
The uniform is drawn first and the hook draws nothing, so the stream is the release's. With _GF_HOOK None (and with the
G0 form, which returns the release expression) the run is the release byte for byte (FL0). The second guessing route
(the low-value floor, tau < -1.8) is untouched in every form, so a "guess" in the logs is either route, as in the release.

FORMS (the guess probability on an attempt; j0 = the release's judged chance with the learner's standing at the cohort
mean, sigmoid(.65 logit(p0) + .175), i.e. judged() with prior_z = 0: the item's own chance, no person-level colouring).
  G0   the release: sigmoid(RG0 + RG_K (.4 - e)), e = the release's v8e2_expectancy (judged chance with the learner's
       standing; with V8E4 on the self-concept shift is 0, so the person-level part is the standing in the domain).
  G2   content-placed: sigmoid(RG0 + RG_K (.4 - j0)).
  G1F  G2 plus a session state: + b_s (sess_fail + .21^gap S_prev), sess_fail the failure share of earlier non-guessed
       answers in the session, S_prev that share at the end of the learner's previous session, gap in calendar days (a
       same-day second session sits .1 day after the first). b_s = 1.32 (assist17's b_sess, guess-drift; FITTED: b_sess
       is not scored for the G1 forms). The .21 a day is R0687-R0688's day carry (sourced).
  G1E  G1F plus the slow component as the model's own engagement episode: + a_E (-engage / ENGAGE_SD) (ENGAGE_SD .3,
       8-week half-life; it also lowers effort, hence accuracy, through tau). a_E .8 (judgement: the data study's EPI
       floor world); grid G1E[.4], G1E[1.2] reported, never chosen by the verdict.
  G1R  G1F plus the slow component as a state of guessing alone: + a_R R_i, R_i an episode of its own (stream
       [seed, 9304]; Ornstein-Uhlenbeck on school days, stationary SD 1, half-life 40 school days, about 8 calendar
       weeks), entering only the guess logit, so it leaves effort and accuracy as they are. a_R .8 (judgement: the data
       study's EPIr addendum world). Added AFTER the data study's real statistics were read (its guess persistence sat at
       the episode worlds' level while the lead D, the accuracy signature, sat at 0); disclosed.
  G1S  G1F plus the slow component as a stock: + .136 x (non-guessed failures on earlier practice days / 10) (assist17's
       b_stock, guess-drift; FITTED to b_stock, so b_stock is not scored for G1S).
  The session-state and slow terms act only inside the logged practice sessions (below); the school day's own attempts
  use each form's base line (G0's or G2's). That is a choice, stated: the logs the estimators read are the sessions.

THE LOGS (shaped like assist17). One school year (days 0-179) of the base world, N 400 (known_answers N_EVAL). Each
learner gets a practice schedule drawn (own stream [seed, 9301]) from assist17's committed exposure histograms: a number
of sessions, calendar-day gaps between them (converted to school days x 5/7; a 0 gap is a second session the same day),
answers per session (capped at 30); a start day uniform in 1-60; sessions past day 179 dropped. A session is a run of
attempts, before the day's school_day, on taught maths components (taught when 45 q < day): each attempt on the newest
taught component with probability .5, else on one of the earlier ones uniformly (judgement: ASSISTments mixes current
and review work), effort tau = effort() - .05 position (evaluate.practice's slot fatigue), log on. Each logged row: learner,
calendar day, session, position, item, MC, correct, guess. The rows go through the data study's own Frame, covariates
and models (studies/learners/guess-carry/guess_carry.py: models C, S, P; one stratum), so every statistic is computed
exactly as on assist17.

STATISTICS AND TARGETS. From studies/learners/guess-carry/out/targets.json (the proposal; it sets no band in LearnerSim
or the registry). SCORED (decisive): rho_1 (carry at 1-6 days), rho_long (carry at 7-41 days), L (lag failure share at
weeks), D (lead failure share at weeks), O (failure stock older than six weeks), b_stock10 (the first pass's stock),
psi_2 and psi_3 (guess persistence at 7-20 and 21-41 days). psi_2 and psi_3 are scored here although the data study
registered them as report-only: they were added to this list AFTER the data study's real statistics were read, because
that is where assist17 shows its slow component (disclosed; the data study's unregistered addendum calibrates them).
REPORTED: b_sess_fail, rho_0, rho_2-4, A, L_SH, D_SH, b_diff, b_logpos, psi_1, psi_4, the guessed share, the accuracy.
A form's value is the mean over seeds; its interval mean +- t(n-1) SD / sqrt(n) over seeds (seeds are the unit).
A statistic FITS when the seed mean lies inside the target's band (the union of assist17's learner-bootstrap interval and
the range over the four rapid rules). A statistic fitted to assist17 for a form (b_sess for the G1 forms, b_stock10 for
G1S) is reported and not scored for that form. The guessed share is not scored: the release guesses on about .15-.40 of
practice answers against assist17's NT10 .018, a known gap in level (the NT10 flag is conservative, Wise 2017 p. 60)
that logit coefficients are read across.

FLOOR (before any statistic of the registered run is read; if any fails, the verdict is "FLOOR FAILED").
  FL0 the patched archive with GF_FORM G0 reproduces the unpatched archive's logs exactly (learner, day, item, correct,
      guess equal row for row) on seed 0 at N 120 (a spent seed).
  FL1 each switch takes: on every registered seed, each form's guessed share differs from G0's; under the G1 forms the
      state term is non-zero on at least 10% of logged answers; under G1E and G1R the episode term's SD over answers is at
      least .5 of its loading.
  FL4 the estimators read a planted effect on the simulator's exposure (round-2 plan FL4): on each registered seed's G0
      logs, the guess flag is replaced by draws from logit = a_i + .51 diff + 1.32 sess_fail + planted, a_i ~ N(mu, 1),
      mu set to the G0 run's guessed share, history from the draws' own non-guessed answers (fixed point, 6 passes):
        NULL (nothing planted): b_stock10 and rho_long cover 0 in >= 6 of 8 seeds;
        STOCK3 (.312 x stock10, the first pass's G0x3): b_stock10 above 0 and covering .312 in >= 6 of 8;
        CHALF (1.32 x .5 x S_prev at every gap): rho_long covers .5 in >= 6 of 8 and is above 0 in >= 6 of 8.
SEEDS. The registered reading on 178-185 (reserved in holdout.yaml in this commit); development and the smoke test on
spent seed 0 only.

VERDICT (strings decided here).
  Per form: "<form> FITS" if every scored statistic fits; else "<form> MISSES <statistics>".
  Line: "GUESS FORMS (LearnerSim <base>, seeds 178-185): G0 ...; G2 ...; G1F ...; G1E ...; G1R ...; G1S ...; <R>", R:
    "G1 CANDIDATE (<forms>)" if a G1 form fits and G0 does not (the review's rule: G1 is a candidate only where it sits
      inside the data's intervals where G0 does not);
    "G0 KEPT" if G0 fits and no G1 form does; "NOT SEPARATED (<forms>)" if G0 and a G1 form both fit;
    "G2 SUFFICES" appended if G2 fits; "NO FORM FITS" if none fits.
  A candidate becomes a LearnerSim pull request only as a default-off switch, through the main lane; nothing is adopted
  here.

COMPUTE. One process per unit (form x seed), one at a time, one BLAS thread; units checkpointed to
$GF_SCRATCH/units/<key>.json and skipped when present, so a killed run resumes. The smoke test's timing is recorded in
README.md before the registered run is placed (RENTED-COMPUTE-LESSONS section 11 if it exceeds an hour locally).

CHANGES (dated; only ever added)
2026-12-02 (before any registered run). carry-prereq reported (results 281d56646): every carry and prerequisite form
  is NOT A CANDIDATE and out/e6-forms.json adopts none, so the next base carries the release's forms. The registered
  reading therefore runs on GF_BASE=release (LearnerSim v1.0.0, 0119d08); base_hook() is left unwired. Nothing else
  changes: the forms, seeds 178-185, N, the statistics and the verdict strings are as registered above.
2026-12-02 (after the registered reading on 178-185 read FLOOR FAILED; re-registration, before any run on 186-193).
  FL4-INVESTIGATION.md: the floor failed on a code defect. `home` is constant (0) on simulated logs, fe_logit drops it
  with a NaN coefficient, and the ratio statistics' w @ b turned every rho_k and rho_long NaN (in the FL4 worlds and in
  every form's scores), so the coverage checks failed on NaN. Changes: (a) read_logs fits through fit_safe(), which sets
  a dropped column's coefficient and covariance entries to 0 before the statistics (identical wherever no column is
  dropped; guess-carry's ratio carries the same guard since its CHANGES 3); (b) a floor line FLF: every scored statistic
  (b, lo, hi) of every form, and every FL4 statistic, is finite on every registered seed; a NaN fails the floor by name
  instead of reading as "not covered"; (c) the registered reading moves to fresh seeds 186-193 (reserved in
  holdout.yaml in this commit), output out/registered-release-s186.json. Seeds 178-185 stay spent with their FLOOR FAILED
  reading (out/registered-release.json, kept). Seen before this change, disclosed: the 178-185 FL4 numbers and form
  statistics (all non-ratio statistics finite) and the fixed FL4 on spent seeds 0-7 (NULL 8/8, STOCK3 8/8, CHALF 7/8).
  Forms, N, targets, bands, FL0, FL1, FL4 criteria and verdict strings are as registered above.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import resource
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = HERE / "out"
DATA = REPO / "studies" / "learners" / "guess-carry"
sys.path.insert(0, str(DATA))
import guess_carry as GC  # noqa: E402  (the data study's Frame, covariates and models)
sys.path.insert(0, str(REPO / "shared"))
import paths as _paths  # noqa: E402
sys.path.remove(str(REPO / "shared"))

SCR = Path(os.environ.get("GF_SCRATCH") or (_paths.scratch_root() / "guessforms"))
LSREPO = Path(os.environ.get("GF_LEARNERSIM") or "/home/user/learnersim")
TAG = "v1.0.0"
READ_SEEDS = list(range(186, 194))  # 178-185 spent (FLOOR FAILED, CHANGES 2026-12-02)
DEV_SEED = 0
N_REG = 400
B_S, B_STOCK, A_E = 1.32, 0.136, 0.8
FORMS = {"G0": {}, "G2": {}, "G1F": {"state": True}, "G1E": {"state": True, "aE": A_E},
         "G1S": {"state": True, "stock": B_STOCK}, "G1R": {"state": True, "aR": 0.8},
         "G1E[.4]": {"state": True, "aE": 0.4}, "G1E[1.2]": {"state": True, "aE": 1.2}}
REGISTERED_FORMS = ["G0", "G2", "G1F", "G1E", "G1R", "G1S"]
SCORED = ["rho_1", "rho_long", "L", "D", "O", "b_stock10", "psi_2", "psi_3"]
NOT_SCORED = {"G1F": {"b_sess_fail"}, "G1E": {"b_sess_fail"}, "G1R": {"b_sess_fail"}, "G1S": {"b_sess_fail", "b_stock10"},
              "G1E[.4]": {"b_sess_fail"}, "G1E[1.2]": {"b_sess_fail"}}
ORIG = "        rapid = self_help & (w.rng.random(n) < 1 / (1 + np.exp(-(RG0 + RG_K * (0.4 - e_rg)))))\n"
NEW = ("        rapid = self_help & (w.rng.random(n) < (_GF_HOOK(w, idx, d, p0, e_rg) if _GF_HOOK is not None\n"
       "                                                else 1 / (1 + np.exp(-(RG0 + RG_K * (0.4 - e_rg))))))\n")
T975 = {2: 12.706, 3: 4.303, 4: 3.182, 5: 2.776, 6: 2.571, 7: 2.447, 8: 2.365}


# ================================================================================================ archives
def extract(patched: bool) -> str:
    dst = SCR / ("ls" if patched else "ls-orig")
    if not (dst / "model" / "world.py").exists():
        dst.mkdir(parents=True, exist_ok=True)
        tar = subprocess.run(["git", "-C", str(LSREPO), "archive", TAG, "model", "shared"], check=True,
                             capture_output=True).stdout
        subprocess.run(["tar", "-x", "-C", str(dst)], input=tar, check=True)
        if patched:
            p = dst / "model" / "world.py"
            s = p.read_text()
            assert s.count(ORIG) == 1, "the release's rapid line is not where v1.0.0 has it"
            s = s.replace(ORIG, NEW) + "\n\n_GF_HOOK = None  # guess-forms hook (archive copy only)\n"
            p.write_text(s)
    return subprocess.run(["git", "-C", str(LSREPO), "rev-parse", TAG + "^{commit}"], check=True, capture_output=True,
                          text=True).stdout.strip()


def import_model(patched: bool):
    root = SCR / ("ls" if patched else "ls-orig") / "model"
    os.environ["KA_SCRATCH"] = str(SCR / "kascr")
    for p in (str(root / "evaluator"), str(root), str(root / "diag")):
        if p not in sys.path:
            sys.path.insert(0, p)
    import world as W
    assert Path(W.__file__).resolve().parent == root.resolve(), W.__file__
    return W


def base_hook(W, base: str):
    """The base the forms sit on. 'release': LearnerSim v1.0.0 as archived. 'carry-prereq:<cell>': wire here, once
    studies/simulation/carry-prereq/ reports, to its Hook with the adopted cell (import its module by path and call
    Hook(W, cell_dict)); refused until then."""
    if base == "release":
        return None
    raise SystemExit(f"base {base!r} is not wired yet: it waits for studies/simulation/carry-prereq/ to report")


# ================================================================================================ the run
def schedule(seed: int, n: int, expo: dict):
    """Per school day: a list of blocks (learner array, answers array, block number within the day)."""
    rng = np.random.default_rng([seed, 9301])
    spl = np.asarray(expo["sessions_per_learner"], float)
    gp = np.asarray(expo["gap_days"], float)
    ap = np.asarray(expo["answers_per_session"], float)
    spl[0] = 0
    ap[0] = 0
    by_day = {}
    for i in range(n):
        m = rng.choice(len(spl), p=spl / spl.sum())
        gaps = rng.choice(len(gp), size=max(m - 1, 0), p=gp / gp.sum())
        start = rng.integers(1, 61)
        cal = np.r_[0, np.cumsum(gaps)]
        sday = start + np.round(cal * 5 / 7).astype(int)
        nans = np.minimum(rng.choice(len(ap), size=m, p=ap / ap.sum()), 30)
        for k, (d, a) in enumerate(zip(sday, nans)):
            if d >= 180:
                break
            b = 1 if k > 0 and gaps[k - 1] == 0 else 0
            by_day.setdefault(int(d), []).append((i, int(a), b))
    out = {}
    for d, rows in by_day.items():
        out[d] = []
        for b in (0, 1):
            r = [(i, a) for i, a, bb in rows if bb == b]
            if r:
                out[d].append((np.array([x[0] for x in r]), np.array([x[1] for x in r]), b))
    return out


def run_unit(form: str, seed: int, n: int, base: str, patched: bool = True) -> dict:
    t0 = time.time()
    W = import_model(patched)
    bh = base_hook(W, base)
    W.N_LEARNERS = n
    spec = FORMS[form]
    expo = json.loads((DATA / "out" / "exposure.json").read_text())
    sched = schedule(seed, n, expo)
    w = W.build(seed)
    rng = np.random.default_rng([seed, 9302])  # component choice (own stream)
    st = {"extra": np.zeros(n), "on": False}
    S_prev = np.zeros(n)
    last_end = np.full(n, -1e9)
    stock = np.zeros(n)  # non-guessed failures on earlier practice days
    r_rng = np.random.default_rng([seed, 9304])  # G1R's guessing-only episode (own stream; drawn for every form)
    R_ep = r_rng.standard_normal(n)
    phi_r = 0.5 ** (1 / 40.0)
    fl1 = {"state_nonzero": 0, "rows": 0, "episode": []}

    def j0(p0):
        p = np.clip(p0, 1e-4, 1 - 1e-4)
        return 1 / (1 + np.exp(-(0.65 * np.log(p / (1 - p)) + 0.175)))

    def hook(w_, idx, d, p0, e_rg):
        if form == "G0":
            return 1 / (1 + np.exp(-(W.RG0 + W.RG_K * (0.4 - e_rg))))
        eta = W.RG0 + W.RG_K * (0.4 - j0(p0))
        if st["on"]:
            eta = eta + st["extra"][idx]
        return 1 / (1 + np.exp(-eta))

    if patched:
        W._GF_HOOK = hook
    rows = []
    sess_no = np.zeros(n, int)
    for day in range(180):
        cal = W.calendar(day)
        for idx, nans, b in sched.get(day, []):
            now = cal + 0.1 * b
            gap = now - last_end[idx]
            carry = np.where(gap < 1e8, 0.21 ** gap, 0.0) * S_prev[idx]
            nn, ff = np.zeros(len(idx)), np.zeros(len(idx))
            q_hi = max(0, min(W.PER_DOMAIN - 1, (day - 1) // W.DAYS_PER_COMP)) if day > 0 else 0
            for pos in range(int(nans.max())):
                act = nans > pos
                ai = idx[act]
                sf = np.where(nn[act] > 0, ff[act] / np.maximum(nn[act], 1), 0.0)
                extra = np.zeros(len(ai))
                if spec.get("state"):
                    extra += B_S * (sf + carry[act])
                    fl1["state_nonzero"] += int(((sf + carry[act]) != 0).sum())
                if spec.get("aE"):
                    ep = spec["aE"] * (-w.engage[ai] / W.ENGAGE_SD)
                    extra += ep
                    fl1["episode"].append(ep)
                if spec.get("aR"):
                    ep = spec["aR"] * R_ep[ai]
                    extra += ep
                    fl1["episode"].append(ep)
                if spec.get("stock"):
                    extra += spec["stock"] * stock[ai] / 10.0
                st["extra"][:] = 0.0
                st["extra"][ai] = extra
                st["on"] = True
                newest = rng.random(len(ai)) < 0.5
                q = np.where(newest | (q_hi == 0), q_hi, rng.integers(0, max(q_hi, 1), len(ai)))
                ks = np.array([W.comp(W.MATHS, int(x)) for x in q])
                tau = W.effort(w, ai, W.MATHS) - 0.05 * pos
                y = W.attempt(w, ai, W.MATHS, ks, np.full(len(ai), -1), tau=tau, log=True)
                st["on"] = False
                guess = np.asarray(w.log["guess"][-1], bool)
                item = np.asarray(w.log["item"][-1]).astype(int)
                rows.append(np.column_stack([ai, np.full(len(ai), cal), sess_no[ai], np.full(len(ai), pos), item,
                                             w.item_mc[item % len(w.item_mc)], y, guess, np.full(len(ai), b)]))
                fl1["rows"] += len(ai)
                ok = ~guess
                nn[act] += ok
                ff[act] += ok & ~np.asarray(y, bool)
            S_prev[idx] = np.where(nn > 0, ff / np.maximum(nn, 1), 0.0)
            last_end[idx] = now
            stock[idx] += ff
            sess_no[idx] += 1
        W.school_day(w)
        R_ep = phi_r * R_ep + np.sqrt(1 - phi_r ** 2) * r_rng.standard_normal(n)
    if patched:
        W._GF_HOOK = None
    R = np.vstack(rows)
    lg = pd.DataFrame(R, columns=["studentId", "day", "session", "pos", "problemId", "mc", "correct", "rapid", "blk"])
    for c in ("studentId", "day", "session", "pos", "problemId", "blk"):
        lg[c] = lg[c].astype(int)
    out = {"form": form, "seed": seed, "n": n, "base": base, "patched": patched, "rows": int(len(lg)),
           "guess_share": float(lg.rapid.mean()), "accuracy": float(lg.correct.mean()),
           "fl1": {"state_nonzero_share": fl1["state_nonzero"] / max(fl1["rows"], 1),
                   "episode_sd": float(np.concatenate(fl1["episode"]).std()) if fl1["episode"] else 0.0},
           "log_md5": hashlib.md5(np.ascontiguousarray(R[:, [0, 1, 4, 6, 7]]).tobytes()).hexdigest()}
    out["stats"], out["fl4"] = read_logs(lg, seed, fl4=(form == "G0" and patched))
    out["seconds"] = round(time.time() - t0, 1)
    out["maxrss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
    return out


def frame_of(lg: pd.DataFrame) -> GC.Frame:
    g = lg.copy()
    g["startTime"] = g.day * 86400.0 + g.blk * 3 * 3600 + g.pos * 60
    g["endTime"] = g.startTime + 50
    g["home"] = 0.0
    g["stratum"] = "sim"
    return GC.Frame(g)


def _keys(st):
    return {k: {kk: st[k][kk] for kk in ("b", "lo", "hi")} for k in GC.KEYS}


def fit_safe(F, c, y, covs):
    """GC.fit with a dropped (all-zero) column's coefficient and covariance entries set to 0 (CHANGES, re-registration)."""
    r = GC.fit(F, c, y, covs)
    dead = np.isnan(r["b"])
    if dead.any():
        r["b"] = np.where(dead, 0.0, r["b"])
        V = r["V"].copy()
        V[dead, :] = 0.0
        V[:, dead] = 0.0
        r["V"] = V
    return r


def all_stats_safe(F, c, y, with_p=True):
    rC = fit_safe(F, c, y, GC.MODEL_C)
    rS = fit_safe(F, c, y, GC.MODEL_S)
    rP = fit_safe(F, c, y, GC.MODEL_P) if with_p else None
    return GC.stats(F, c, rC, rS, rP)


def read_logs(lg: pd.DataFrame, seed: int, fl4: bool):
    F = frame_of(lg)
    c = GC.covariates(F, F.rapid, F.correct)
    st = _keys(all_stats_safe(F, c, F.rapid))
    if not fl4:
        return st, None
    res = {}
    for wname, plant in (("NULL", {}), ("STOCK3", {"stock": 0.312}), ("CHALF", {"carry": 0.5})):
        flag = plant_draw(F, plant, seed)
        cc = GC.covariates(F, flag, F.correct)
        s = all_stats_safe(F, cc, flag, with_p=False)
        res[wname] = {k: {kk: s[k][kk] for kk in ("b", "lo", "hi")} for k in ("b_stock10", "rho_long", "b_sess_fail")}
    return st, res


def plant_draw(F: GC.Frame, plant: dict, seed: int, passes: int = 6):
    rng = np.random.default_rng([seed, 9303, len(plant)])
    p_real = float(F.rapid.mean())
    nL = F.lid.max() + 1
    a_i = rng.standard_normal(nL)
    u = rng.random(F.n)

    def eta_of(flag):
        c = GC.covariates(F, flag, F.correct)
        e = 0.51 * c["diff"] + 1.32 * c["sess_fail"]
        if "stock" in plant:
            e = e + plant["stock"] * c["stock10"]
        if "carry" in plant:
            pv = sum(c[f"prevS_{k}"] for k in range(5))
            e = e + 1.32 * plant["carry"] * pv
        return e

    e0 = eta_of(np.zeros(F.n))
    lo, hi = -15.0, 5.0
    for _ in range(50):
        m = (lo + hi) / 2
        if (1 / (1 + np.exp(-(m + a_i[F.lid] + e0)))).mean() < p_real:
            lo = m
        else:
            hi = m
    flag = np.zeros(F.n)
    for _ in range(passes):
        new = (u < 1 / (1 + np.exp(-((lo + hi) / 2 + a_i[F.lid] + eta_of(flag))))).astype(float)
        if np.array_equal(new, flag):
            break
        flag = new
    return flag


# ================================================================================================ driver
def unit_path(form, seed, n, base, patched=True):
    tag = "" if patched else "-orig"
    return SCR / "units" / f"{base.replace(':', '_')}-{form}-{seed}-{n}{tag}.json"


def launch(form, seed, n, base, patched=True):
    p = unit_path(form, seed, n, base, patched)
    if p.exists():
        return json.loads(p.read_text())
    p.parent.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
    subprocess.run([sys.executable, __file__, "unit", form, str(seed), str(n), base, "1" if patched else "0"],
                   check=True, env=env)
    return json.loads(p.read_text())


def fl0(base):
    a = launch("G0", DEV_SEED, 120, base, True)
    b = launch("G0", DEV_SEED, 120, base, False)
    return {"patched_md5": a["log_md5"], "orig_md5": b["log_md5"], "pass": a["log_md5"] == b["log_md5"]}


def summarise(units):
    out = {}
    for k in GC.KEYS:
        v = np.array([u["stats"][k]["b"] for u in units])
        m = len(v)
        h = T975.get(m, 1.96) * v.std(ddof=1) / np.sqrt(m) if m > 1 else float("nan")
        out[k] = {"mean": float(v.mean()), "lo": float(v.mean() - h), "hi": float(v.mean() + h)}
    out["guess_share"] = float(np.mean([u["guess_share"] for u in units]))
    out["accuracy"] = float(np.mean([u["accuracy"] for u in units]))
    return out


def score(form, summ, targets):
    miss = []
    for k in SCORED:
        t = targets[k]
        if k in NOT_SCORED.get(form, set()):
            continue
        lo, hi = t["band"]
        if not lo <= summ[k]["mean"] <= hi:
            miss.append(k)
    return miss


def verdict(per_form, fl_ok, base):
    if not fl_ok:
        return "FLOOR FAILED"
    parts, fits = [], []
    for f in REGISTERED_FORMS:
        m = per_form[f]["miss"]
        parts.append(f"{f} FITS" if not m else f"{f} MISSES {', '.join(m)}")
        if not m:
            fits.append(f)
    g1 = [f for f in fits if f.startswith("G1")]
    if g1 and "G0" not in fits:
        r = f"G1 CANDIDATE ({', '.join(g1)})"
    elif "G0" in fits and not g1:
        r = "G0 KEPT"
    elif "G0" in fits and g1:
        r = f"NOT SEPARATED (G0, {', '.join(g1)})"
    else:
        r = "NO FORM FITS" if "G2" not in fits else ""
    if "G2" in fits:
        r = (r + "; " if r else "") + "G2 SUFFICES"
    return f"GUESS FORMS (LearnerSim {base}, seeds {READ_SEEDS[0]}-{READ_SEEDS[-1]}): " + "; ".join(parts) + f"; {r}"


def run(base, seeds, n, forms):
    OUT.mkdir(exist_ok=True)
    commit = extract(True)
    extract(False)
    targets = json.loads((DATA / "out" / "targets.json").read_text())["targets"]
    res = {"base": base, "learnersim": commit, "seeds": seeds, "n": n, "fl0": fl0(base), "forms": {}}
    units = {f: [launch(f, s, n, base) for s in seeds] for f in forms}
    g0 = {u["seed"]: u for u in units["G0"]}
    fl1 = {}
    for f in forms:
        if f == "G0":
            continue
        ok = all(u["guess_share"] != g0[u["seed"]]["guess_share"] for u in units[f])
        if FORMS[f].get("state"):
            ok &= all(u["fl1"]["state_nonzero_share"] >= .10 for u in units[f])
        if FORMS[f].get("aE") or FORMS[f].get("aR"):
            a = FORMS[f].get("aE") or FORMS[f].get("aR")
            ok &= all(u["fl1"]["episode_sd"] >= .5 * a for u in units[f])
        fl1[f] = bool(ok)
    need = max(1, int(round(6 / 8 * len(seeds))))
    fl4u = [u["fl4"] for u in units["G0"]]
    cov = lambda x, v: x["lo"] <= v <= x["hi"]
    fl4 = {"NULL": sum(cov(r["NULL"]["b_stock10"], 0) and cov(r["NULL"]["rho_long"], 0) for r in fl4u) >= need,
           "STOCK3": sum(r["STOCK3"]["b_stock10"]["lo"] > 0 and cov(r["STOCK3"]["b_stock10"], .312)
                         for r in fl4u) >= need,
           "CHALF": sum(cov(r["CHALF"]["rho_long"], .5) and r["CHALF"]["rho_long"]["lo"] > 0 for r in fl4u) >= need}
    fin = lambda x: all(np.isfinite(x[kk]) for kk in ("b", "lo", "hi"))
    flf = {f: [k for k in SCORED for u in units[f] if not fin(u["stats"][k])] for f in forms}
    flf["FL4"] = [f"{w}.{k}" for r in fl4u for w in r for k in r[w] if not fin(r[w][k])]
    res["fl1"], res["fl4"] = fl1, fl4
    res["flf"] = {"pass": not any(flf.values()), "nonfinite": {k: sorted(set(v)) for k, v in flf.items() if v}}
    res["fl4_per_seed"] = {u["seed"]: u["fl4"] for u in units["G0"]}
    fl_ok = res["fl0"]["pass"] and all(fl1.values()) and all(fl4.values()) and res["flf"]["pass"]
    for f in forms:
        s = summarise(units[f])
        res["forms"][f] = {"summary": s, "miss": score(f, s, targets),
                           "seconds": [u["seconds"] for u in units[f]]}
    res["verdict"] = verdict(res["forms"], fl_ok, base) if set(REGISTERED_FORMS) <= set(forms) else None
    return res


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    u = sub.add_parser("unit")
    u.add_argument("form")
    u.add_argument("seed", type=int)
    u.add_argument("n", type=int)
    u.add_argument("base")
    u.add_argument("patched", type=int)
    sm = sub.add_parser("smoke", help="one spent seed, small N: does it run (statistics not compared with targets)")
    sm.add_argument("--n", type=int, default=120)
    rg = sub.add_parser("registered", help="the registered reading (after carry-prereq reports)")
    rg.add_argument("--base", default=os.environ.get("GF_BASE", "release"))
    a = ap.parse_args()
    if a.cmd == "unit":
        r = run_unit(a.form, a.seed, a.n, a.base, bool(a.patched))
        p = unit_path(a.form, a.seed, a.n, a.base, bool(a.patched))
        p.write_text(json.dumps(r, default=float))
        print(a.form, a.seed, r["seconds"], "s", r["maxrss_mb"], "MB", flush=True)
        return
    if a.cmd == "smoke":
        OUT.mkdir(exist_ok=True)
        extract(True)
        extract(False)
        t = time.time()
        res = {"fl0": fl0("release"), "units": {}}
        for f in REGISTERED_FORMS:
            r = launch(f, DEV_SEED, a.n, "release")
            res["units"][f] = {"seconds": r["seconds"], "maxrss_mb": r["maxrss_mb"], "rows": r["rows"],
                               "fl1": r["fl1"], "ran": True}
        res["seconds"] = round(time.time() - t, 1)
        res["note"] = "smoke test on spent seed 0: run times and that every stage runs; no statistic compared"
        (OUT / "smoke.json").write_text(json.dumps(res, indent=1, default=float))
        print(json.dumps(res, indent=1, default=float))
        return
    res = run(a.base, READ_SEEDS, N_REG, list(FORMS))
    (OUT / f"registered-{a.base.replace(':', '_')}-s{READ_SEEDS[0]}.json").write_text(json.dumps(res, indent=1, default=float))
    print(res["verdict"])


if __name__ == "__main__":
    main()
