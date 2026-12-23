"""Registration, screens, floor summary, reading and score for forgetting-timescales (the design is timescales.py's
docstring; this module only carries out its steps)."""
from __future__ import annotations

import datetime as dt
import json
import subprocess

import numpy as np
from scipy.optimize import least_squares

import instrument as I
import timescales as T
import feasibility as F
import formal_screen as FS

OUT, ROOT, FTS = T.OUT, T.ROOT, T.FTS
SCRIPT = T.HERE / "timescales.py"
STRINGS = {  # verdict -> (pass, fail) with the corpus filled in
    "MULTI": ("FORGETTING IS NOT ONE TIMESCALE ({c})", "ONE TIMESCALE IS NOT REJECTED ({c})"),
    "FORM2T": ("TWO TIMESCALES OVER A SCALE-FREE CASCADE ({c})", "TWO TIMESCALES NOT SHOWN OVER A CASCADE ({c})"),
    "FORM2C": ("SCALE-FREE (CASCADE-LIKE) OVER TWO TIMESCALES ({c})", "A CASCADE NOT SHOWN OVER TWO TIMESCALES ({c})"),
    "SLOWTRACE": ("ITEM TRACES FORGET ON A SLOW SCALE WITHIN A SESSION ({c})",
                  "NO SLOW FORGETTING OF THE ITEM TRACE WITHIN A SESSION ({c})"),
    "SLOWSTATE": ("A LEARNER STATE DECLINES WITH ABSENCE ON A SLOW SCALE ({c})", "NO SLOW DECLINE WITH ABSENCE ({c})"),
    "LR": ("A PRIOR ERROR MOVES LEVEL, NOT RATE ({c})", "A PRIOR ERROR ALSO CHANGES THE RATE ({c})"),
}
CONDS = {
    "MULTI": [F.ge("dQ1", I.DECISIVE), F.ge("dQ1_share", 0.9)],
    "FORM2T": [F.ge("dQ1", I.DECISIVE), F.ge("dQ1_share", 0.9), F.ge("dQ2", I.DECISIVE), F.ge("dQ2_share", 0.9)],
    "FORM2C": [F.ge("dQ1", I.DECISIVE), F.ge("dQ1_share", 0.9), F.ge("negdQ2", I.DECISIVE),
               F.ge("one_minus_dQ2_share", 0.9)],
    "SLOWTRACE": [F.ge("D_W_lo", I.MARGIN)],
    "SLOWSTATE": [F.ge("D_A_lo", I.MARGIN)],
    "LR": [F.le("lr_ci_absmax", I.LR_MARGIN)],
}
LATENT = {"FORM2T": "the number of timescales in the forgetting law (two against scale-free)",
          "FORM2C": "the number of timescales in the forgetting law (scale-free against two)",
          "SLOWTRACE": "the carrier of the slow forgetting component (item trace against learner state)",
          "SLOWSTATE": "the carrier of the slow forgetting component (learner state against item trace)"}


def passes(v, st):
    for c in CONDS[v]:
        x = st[c["statistic"]]
        if c["op"] == "ge" and not x >= c["threshold"]:
            return False
        if c["op"] == "le" and not x <= c["threshold"]:
            return False
    return True


def load(kind, c, w, s):
    p = OUT / kind / f"{c}-{T.stem(w)}-s{s}.json"
    return json.loads(p.read_text()) if p.exists() else None


# ------------------------------------------------------------------------------------------------ screens
def _gmid_used(c):
    r = load("plants", c, "TWO", 0)
    P = r["result"]["P"]
    return np.array(P["gmid_s"]), P["bins_used"]


def screen_worlds():
    """The two matched worlds per corpus: the power law closest to TWO's planted law on the corpus's used bins, and the
    trace-only two-exponential world fitted to STATE's P curve."""
    jobs = {}
    for c in T.CORPORA:
        gm, use = _gmid_used(c)
        g, g0 = gm[use], gm[0]
        tgt = I.AMP * (I.f_world("TWO", g) - I.f_world("TWO", g0))
        best = None
        for s0 in ([0.8, np.log(t), np.log(b)] for t in (60, 600, 3600, 86400) for b in (0.2, 0.5, 1.0)):
            r = least_squares(lambda p: p[0] * ((1 + g / np.exp(p[1])) ** -np.exp(p[2]) -
                                                (1 + g0 / np.exp(p[1])) ** -np.exp(p[2])) - tgt, s0, max_nfev=4000)
            if best is None or r.cost < best.cost:
                best = r
        a, lt, lb = best.x
        jobs[c] = {"MATCHPL": f"MATCHPL:{a:.6g},{np.exp(lt):.6g},{np.exp(lb):.6g}",
                   "MATCHPL_rms_misfit_logit": float(np.sqrt(2 * best.cost / len(g)))}
        st = load("plants", c, "STATE", 0)["result"]["P"]["forms"]["E2"]["params"]
        t1 = float(np.exp(np.clip(st[1], -30, 30)))
        t2 = t1 * (1 + float(np.exp(np.clip(st[3], -30, 30))))
        jobs[c]["MATCH"] = f"MATCH:{st[0]:.6g},{t1:.6g},{st[2]:.6g},{t2:.6g}"
    return jobs


def cmd_screens():
    jobs = screen_worlds()
    (OUT / "screen-worlds.json").write_text(json.dumps(jobs, indent=1) + "\n")
    T.run_jobs([(c, jobs[c][w], 0, "plants") for c in T.CORPORA for w in ("MATCHPL", "MATCH")])


def per_group(c, world, ch):
    z = np.load(FTS / f"pg-{c}-{T.stem(world)}-s0.npz", allow_pickle=True)
    return z[ch]


def obs_of(c, world, chans, bins):
    out = {}
    for ch in chans:
        pg = per_group(c, world, ch)
        ok = np.isfinite(pg).all(1)
        out[ch] = {f"b{j}": pg[ok, j] for j in bins}
    return out


# ------------------------------------------------------------------------------------------------ register
PRIORS = {  # the formal screen's calls for the real reading, with probabilities, written before any outcome was read
    "duolingo": {"MULTI": (True, .85), "FORM2T": (False, .6), "FORM2C": (False, .7), "SLOWTRACE": (True, .7),
                 "SLOWSTATE": (None, 1.0), "LR": (True, .6)},
    "xes3g5m": {"MULTI": (True, .75), "FORM2T": (False, .65), "FORM2C": (False, .7), "SLOWTRACE": (True, .55),
                "SLOWSTATE": (False, .55), "LR": (False, .55)},
    "bridge06": {"MULTI": (True, .65), "FORM2T": (False, .7), "FORM2C": (False, .75), "SLOWTRACE": (False, .5),
                 "SLOWSTATE": (False, .55), "LR": (False, .55)},
    "assist17": {"MULTI": (False, .55), "FORM2T": (False, .75), "FORM2C": (False, .75), "SLOWTRACE": (False, .5),
                 "SLOWSTATE": (False, .55), "LR": (False, .55)},
}
PRIOR_NOTE = ("Calls from formal.py (T7: two exponentials imitate t^-1/2 within .004-.012 over 1.5-2 decades, so a "
              "cascade is rarely shown over two timescales and the converse needs the shoulder, T4), the positivity "
              "counts (Duolingo has no absence over 14 days; bridge06 233 and assist17 398 sessions holding both slow "
              "windows), and the repo's record (e3-decay-rivals' TWO arm fast weight .5-.75; HLR's level effect). "
              "Probabilities are this session's. A None call is an expected UNANSWERABLE.")


# Pairs the identifiability screen found tied on every registered channel (first register run, 12 Dec: on assist17
# STATE and its trace-only match on P give lambda -2.9 on P and -4.5 on W against a critical 16.2). Their arms are
# declared UNANSWERABLE here, as CLAUDE.md requires; the screen itself is rerun and kept in feasibility.json.
NOT_IDENTIFIABLE = {("SLOWTRACE", "assist17"), ("SLOWSTATE", "assist17")}


def git_head():
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def cmd_register():
    plants = {(c, w): load("plants", c, w, 0) for c in T.CORPORA for w in T.WORLDS}
    assert all(plants.values()), [k for k, v in plants.items() if not v]
    sw = json.loads((OUT / "screen-worlds.json").read_text())
    Sc = FS.Screen("forgetting-timescales",
                   "Is forgetting one timescale, two (fast recall on a slow state's manifold) or a scale-free cascade, "
                   "and is the slow part carried by the item trace or a learner state?",
                   "studies/models/forgetting-timescales/timescales.py")
    for c in T.CORPORA:
        for v, (call, pr) in PRIORS[c].items():
            cond = CONDS[v][-1]
            stat, thr = cond["statistic"], cond["threshold"]
            step = max(abs(thr), 0.1)
            if cond["op"] == "ge":
                predicted = {stat: thr + step if call else thr - step}
            else:
                predicted = {stat: thr / 2 if call else thr * 2}
            Sc.candidate(f"{v}-{c}", {}, FS.call(predicted, [CONDS[v][-1]], {stat: abs(thr) * 0.5}), predicted,
                         "ILLUSTRATIVE", err={stat: abs(thr) * 0.5},
                         note=f"call {'PASS' if call else ('UNANSWERABLE' if call is None else 'NOT PASS')} with p {pr}")
    Sc.tier("sympy", "formal.py T1-T5", {"holds": True, "file": "studies/models/forgetting-timescales/out/formal.json"})
    Sc.note(PRIOR_NOTE)
    Sc.note("Read before these calls: out/formal.json, out/positivity.json (counts), the seed-0 plants (planted outcomes "
            "only). No real outcome of any corpus had been opened.")
    scr = Sc.write(OUT, lean={"run": False, "reason": "the reduction is linear and exact in SymPy; no long chain"},
                   results_read="none")
    (OUT / "prior.json").write_text(json.dumps({"written": dt.datetime.utcnow().isoformat() + "Z", "calls": PRIORS,
                                                "note": PRIOR_NOTE}, indent=1) + "\n")

    reg = F.Registration(str(SCRIPT))
    declared = []
    for c in T.CORPORA:
        for v in STRINGS:
            ps, fs = (s.format(c=c) for s in STRINGS[v])
            pw, nw = T.FLOOR[v]
            pst = [plants[(c, w)]["stats"] for w in pw]
            nst = plants[(c, nw)]["stats"]
            reach = [passes(v, s) for s in pst]
            null_ok = not passes(v, nst)
            if not all(reach) or not null_ok:
                declared.append({"verdict": v, "corpus": c, "expected": f"UNANSWERABLE ON FEASIBILITY ({c})",
                                 "pass_worlds_reach": dict(zip(pw, reach)), "null_world_fails": null_ok,
                                 "pass_stats": dict(zip(pw, pst)), "null_stats": nst})
                continue
            vv = reg.verdict(f"{v}-{c}", ps, fs, CONDS[v], latent=LATENT.get(v))
            keys = [x["statistic"] for x in CONDS[v]]
            exp = (f"UNANSWERABLE ON IDENTIFIABILITY ({c}): the carrier pair ties on P and W at n {I.G}"
                   if (v, c) in NOT_IDENTIFIABLE else None)
            if exp:
                declared.append({"verdict": v, "corpus": c, "expected": exp, "reason": "identifiability screen"})
            for w, s in zip(pw, pst):
                vv.arm(w, {k: (s[k], s[k]) for k in keys},
                       F.plant(seeds=[0], setting=f"world {w} planted on {c}'s design (instrument.plant)",
                               planted_pass_world=True), expected=exp)
                vv.floor_world("pass", w, {k: s[k] for k in keys}, F.plant(seeds=[0], setting=f"world {w}"))
            vv.floor_world("null", nw, {k: nst[k] for k in keys}, F.plant(seeds=[0], setting=f"world {nw}"))
            # identifiability screens
            if v in ("FORM2T", "FORM2C"):
                bins = plants[(c, "TWO")]["result"]["P"]["bins_used"]
                S = reg.identifiability(f"{v}-ID-{c}", f"{v}-{c}", LATENT[v], ["P"], n=I.G, margin=0.5)
                S.pair("TWO against the closest power law", lambda: (
                    F.world("TWO", 1.0, obs_of(c, "TWO", ["P"], bins)),
                    F.world("MATCHPL", 0.0, obs_of(c, sw[c]["MATCHPL"], ["P"], bins))),
                    F.plant(seeds=[0], setting=f"TWO and {sw[c]['MATCHPL']} on {c}'s design"))
            if v in ("SLOWTRACE", "SLOWSTATE"):
                bins = plants[(c, "STATE")]["result"]["P"]["bins_used"]
                S = reg.identifiability(f"{v}-ID-{c}", f"{v}-{c}", LATENT[v], ["P", "W"], n=I.G, margin=0.5)
                S.pair("STATE against the trace-only world matched on P", lambda: (
                    F.world("STATE", 0.0, obs_of(c, "STATE", ["P", "W"], bins)),
                    F.world("MATCH", 1.0, obs_of(c, sw[c]["MATCH"], ["P", "W"], bins))),
                    F.plant(seeds=[0], setting=f"STATE and {sw[c]['MATCH']} on {c}'s design"))

    # floor checks with mutations (each must fail on some input)
    def floor_rule(counts):
        return counts["pass"] >= 5 and counts["null"] <= 1
    reg.floor_check("FLOOR-RULE", floor_rule, what="pass world >= 5 of 6, null <= 1 of 6",
                    mutations={"6/6 and 0/6": {"pass": 6, "null": 0}, "4/6 pass": {"pass": 4, "null": 0},
                               "null 2/6": {"pass": 6, "null": 2}})

    def direction(D):
        return D["D_lo"] > I.MARGIN
    reg.floor_check("SIGN", direction, what="a slow drop passes only when signed positive (forgetting)",
                    mutations={"drop +.03 [+.02, +.04]": {"D_lo": .02}, "rise -.03 [-.04, -.02]": {"D_lo": -.04}})
    reg.formal_screen("run", file=str(scr.relative_to(ROOT)))
    rec = reg.write(OUT / "feasibility.json")
    rec["declared_unanswerable"] = declared
    rec["screen_worlds"] = sw
    (OUT / "feasibility.json").write_text(json.dumps(rec, indent=1, default=float) + "\n")
    probs, warn = F.judge(rec)
    print("judge problems:", probs)
    print("warnings:", warn)
    print("declared unanswerable:", [(d["verdict"], d["corpus"]) for d in declared])
    for s in rec.get("screens", []):
        print(s["name"], s.get("status"), s.get("same_law_pairs"))


# ------------------------------------------------------------------------------------------------ floor summary
def floor_table(seeds):
    out = {}
    for c in T.CORPORA:
        for v in STRINGS:
            pw, nw = T.FLOOR[v]
            cnt = {"pass": {}, "null": 0, "n_null": 0}
            for w in pw:
                rs = [load("floor", c, w, s) for s in seeds]
                cnt["pass"][w] = [sum(passes(v, r["stats"]) for r in rs if r), sum(r is not None for r in rs)]
            rs = [load("floor", c, nw, s) for s in seeds]
            cnt["null"] = sum(passes(v, r["stats"]) for r in rs if r)
            cnt["n_null"] = sum(r is not None for r in rs)
            out[f"{v}-{c}"] = cnt
    return out


def cmd_floor_summary():
    t1 = floor_table(T.FLOOR_SEEDS)
    res = {}
    rerun_needed = []
    for k, cnt in t1.items():
        need_p = all(n >= 5 for n, _ in cnt["pass"].values())
        need_n = cnt["null"] <= 1
        miss = sum(max(0, 5 - n) for n, _ in cnt["pass"].values()) + max(0, cnt["null"] - 1)
        res[k] = {"draw1": cnt, "passes": need_p and need_n, "miss_by": miss}
        if not res[k]["passes"] and miss == 1:
            rerun_needed.append(k)
    t2 = floor_table(T.RERUN_SEEDS)
    for k in rerun_needed:
        cnt2 = t2[k]
        if all(n == len(T.RERUN_SEEDS) for _, n in cnt2["pass"].values()) and cnt2["n_null"] == len(T.RERUN_SEEDS):
            cnt2 = t2[k]
            p_ok = all(t1[k]["pass"][w][0] + cnt2["pass"][w][0] >= 10 for w in cnt2["pass"])
            n_ok = t1[k]["null"] + cnt2["null"] <= 2
            res[k].update({"draw2": cnt2, "passes_over_both": p_ok and n_ok})
    ls = {c: load("floor", c, "LS", T.FLOOR_SEEDS[0]) for c in T.CORPORA}
    out = {"seeds": T.FLOOR_SEEDS, "rerun_seeds": T.RERUN_SEEDS, "rerun_needed": rerun_needed,
           "rerun_run": [k for k in rerun_needed if "draw2" in res[k]], "checks": res,
           "LS_world": {c: (ls[c]["verdicts"] if ls[c] else None) for c in ls}}
    (OUT / "floor-summary.json").write_text(json.dumps(out, indent=1) + "\n")
    for k, r in res.items():
        print(k, r["passes"], r.get("passes_over_both"), r["draw1"])
    print("rerun needed:", rerun_needed, "rerun run:", out["rerun_run"])


def floor_ok(key):
    fs = json.loads((OUT / "floor-summary.json").read_text())["checks"].get(key)
    if fs is None:
        return False
    return fs["passes"] or fs.get("passes_over_both", False)


# ------------------------------------------------------------------------------------------------ read
def cmd_read():
    fe = json.loads((OUT / "feasibility.json").read_text())
    declared = {(d["verdict"], d["corpus"]): d["expected"] for d in fe["declared_unanswerable"]}
    out = {"study": "models/forgetting-timescales", "read_at": dt.datetime.utcnow().isoformat() + "Z",
           "registration_head": git_head(), "corpora": {}}
    for c in T.CORPORA:
        C = T.corpus(c)
        C.D.pop("hist_planted", None)
        y = np.load(FTS / f"{c}-y.npy").astype(np.float32)
        R = C.run(y, seed=20261214)
        raw = I.verdicts(c, R)
        st = T.stats_of(R)
        final = {}
        for v in STRINGS:
            if (v, c) in declared:
                final[v] = declared[(v, c)].split(":")[0]
            elif not floor_ok(f"{v}-{c}"):
                final[v] = f"UNANSWERABLE ON THE FLOOR ({c})"
            else:
                ps, fs = (s.format(c=c) for s in STRINGS[v])
                if v in ("MULTI", "FORM2T", "FORM2C"):
                    final[v] = ps if passes(v, st) else fs
                else:
                    final[v] = raw[v]     # three-way strings (pass, fail by the upper bound, not separated)
        # FORM2's combined string
        if "UNANSWERABLE" in final["MULTI"] or not final["MULTI"].startswith("FORGETTING IS NOT"):
            form2 = final["MULTI"] if "UNANSWERABLE" in final["MULTI"] else f"NO MULTI-TIMESCALE FORGETTING TO CLASSIFY ({c})"
        elif final["FORM2T"].startswith("TWO TIMESCALES OVER"):
            form2 = final["FORM2T"]
        elif final["FORM2C"].startswith("SCALE-FREE"):
            form2 = final["FORM2C"]
        else:
            form2 = f"TWO TIMESCALES AND A CASCADE NOT SEPARATED ({c})" + (
                " [one side unanswerable]" if "UNANSWERABLE" in final["FORM2T"] + final["FORM2C"] else "")
        out["corpora"][c] = {"verdicts": final, "form2": form2, "instrument_strings": raw, "stats": st,
                             "result": T.slim(R)}
        print(c, json.dumps(final, indent=1), form2)
    (OUT / "reading.json").write_text(json.dumps(out, indent=1, default=float) + "\n")


def cmd_score():
    rd = json.loads((OUT / "reading.json").read_text())
    cf = sorted(OUT.glob("formal-screen-forgetting-timescales-*.json"))[-1]
    calls = json.loads(cf.read_text())
    right = wrong = changed = 0
    rows = []
    for c in T.CORPORA:
        for v, (call, pr) in PRIORS[c].items():
            got = rd["corpora"][c]["verdicts"][v]
            if "UNANSWERABLE" in got:
                ok = call is None
            else:
                ok = (call is True) == got.startswith(STRINGS[v][0].split(" ({c})")[0])
            rows.append({"verdict": v, "corpus": c, "call": call, "p": pr, "got": got, "right": ok})
            right += ok
            wrong += not ok
    brier = float(np.mean([((r["p"] if r["right"] else 1 - r["p"]) - 1) ** 2 for r in rows]))
    (OUT / "score-log.json").write_text(json.dumps({"calls_file": str(cf.relative_to(ROOT)),
                                                    "calls_written_at": calls["written_at"], "rows": rows,
                                                    "right": right, "wrong": wrong, "brier": brier}, indent=1) + "\n")
    FS.log_score({"search_id": "forgetting-timescales (studies/models/forgetting-timescales)",
                  "calls_file": str(cf.relative_to(ROOT)), "calls_written_at": calls["written_at"], "posthoc": False,
                  "inputs_matched": True, "verdict_calls": len(rows), "verdict_right": right, "verdict_wrong": wrong,
                  "verdict_input_changed": changed, "windows": 0, "windows_held": 0, "flags": 0, "flags_confirmed": 0,
                  "tiers": {"grid": {"run": True, "caught": []}, "hypothesis": {"run": False, "caught": []},
                            "sympy": {"run": True, "caught": []}, "z3": {"run": False, "caught": []},
                            "lean": {"run": False, "caught": []}},
                  "scored_against": "studies/models/forgetting-timescales/out/reading.json",
                  "note": f"priors scored against the reading; Brier {brier:.3f}"})
    print("right", right, "wrong", wrong, "brier", round(brier, 3))
