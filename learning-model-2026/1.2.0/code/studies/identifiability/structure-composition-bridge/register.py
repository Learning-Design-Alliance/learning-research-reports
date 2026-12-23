"""The corpus arm's registration records, written before any fresh floor seed and before any corpus outcome is read:
  --plants   out/plants.json from the spent-seed development runs on the corpus layout (scratch store dev/, seeds
             9001-9005), and out/layout.json (the layout's aggregate profile, no outcome);
  (default)  out/feasibility.json (shared/feasibility.py): the arms, floor worlds, the identifiability screen (version 2,
             worlds replayed on the corpus layout on spent seed 9001) and the floor checks, each with an input on which
             it fails."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "shared"))
sys.path.insert(0, str(HERE))

import feasibility as F  # noqa: E402
import sc_bridge as B  # noqa: E402

LAT = "the population's structure state for the traced-skill family: associative (0), composable (1), or a switch at n*"


def plants():
    dev = B.STORE / "dev"
    out = {"seeds": B.DEV_SEEDS, "note": "spent development seeds on the corpus layout; constants fixed from these",
           "settings": {}}
    for st in B.SETTINGS:
        rows = [json.loads((dev / f"{st}-s{s}.json").read_text()) for s in B.DEV_SEEDS]
        for r in rows:
            r["verdict_at_run"] = r["verdict"]
            r["verdict"] = B.verdict(r)
            r["correct"] = bool(B.correct(st, r))
        out["settings"][st] = {"right": sum(r["correct"] for r in rows), "rows": rows}
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "plants.json").write_text(json.dumps(out, indent=1, default=float))
    lay = B.load_layout()
    der = B.derive(*lay)
    k, keep, L = der["kind"], der["keep"], lay[0]
    pr = k == 1
    per = np.bincount(L[pr])[np.unique(L[pr])]
    import bridge_stream as BS
    meta = json.loads((B.STORE / "stream-layout.json").read_text())
    prof = {"source": "kddcup2010-bridge0809 half A, KC(KTracedSkills), layout only (no outcome column parsed)",
            "stream": meta, "layout_sha256": BS.layout_hash(lay[0], lay[1]),
            "analysis_learners": int(len(np.unique(L[keep]))), "analysis_rows": int(keep.sum()),
            "probes": int(pr.sum()), "probes_per_learner": {q: float(np.percentile(per, q)) for q in (10, 50, 90, 100)},
            "learners_ge_4_probes": int((per >= 4).sum()),
            "d_at_probes_percentiles": {q: float(np.percentile(der["d"][pr], q)) for q in (5, 10, 25, 50, 75, 90, 95)},
            "singles_in_analysis": int((k[keep] == 0).sum()), "R_CAP": B.R_CAP}
    (HERE / "out" / "layout.json").write_text(json.dumps(prof, indent=1))
    return {st: v["right"] for st, v in out["settings"].items()}


def channels(lay, der, y):
    """Per learner (analysis population): seen channel (accuracy on repeats, on singles) and unseen channel (accuracy on
    probes, probes minus repeats)."""
    keep = der["keep"]
    L = lay[0][keep]
    kind = der["kind"][keep]
    u, inv = np.unique(L, return_inverse=True)
    y = y.astype(float)

    def per(m):
        tot = np.bincount(inv[m], weights=y[m], minlength=len(u))
        cnt = np.bincount(inv[m], minlength=len(u))
        return np.where(cnt > 0, tot / np.maximum(cnt, 1), np.nan)
    rep, sing, probe = per(kind == 3), per(kind == 0), per(kind == 1)
    return {"seen": {"repeat_acc": rep, "single_acc": sing}, "unseen": {"probe_acc": probe,
                                                                        "probe_minus_repeat": probe - rep}}


def run():
    pl = json.loads((HERE / "out" / "plants.json").read_text())["settings"]
    reg = F.Registration(HERE / "sc_bridge.py")

    def rng(st, *ks):
        rows = pl[st]["rows"]
        return {k: (min(r[k] for r in rows if r[k] is not None), max(r[k] for r in rows if r[k] is not None))
                for k in ks}

    def first(st, *ks):
        return {k: pl[st]["rows"][0][k] for k in ks}

    def best(st, v, *ks):
        r = next(r for r in pl[st]["rows"] if r["verdict"].startswith(v))
        return {k: r[k] for k in ks}

    def plant(st, passw=False):
        return F.plant(seeds=B.DEV_SEEDS, setting=f"{st} replayed on the Bridge 2008-09 half A traced-skill layout",
                       planted_pass_world=passw)
    C1 = ("S2_LO", "S1")
    v = reg.verdict("COMPOSES", "COMPOSES", "NOT SHOWN TO COMPOSE", [F.ge("S2_LO", -B.GAP_MAX), F.ge("S1", 0.0)],
                    latent=LAT)
    v.arm("W2 compose-only", rng("W2", *C1), plant("W2", True))
    v.arm("W7 associative, inherited difficulty (mimic)", rng("W7", *C1), plant("W7"))
    v.floor_world("pass", "W2", best("W2", "COMPOSES", *C1), plant("W2"))
    v.floor_world("null", "W1t", first("W1t", *C1), plant("W1t"))
    C2 = ("S2_HI", "S1_HI")
    v = reg.verdict("ASSOCIATES", "ASSOCIATES", "NOT SHOWN TO ASSOCIATE",
                    [F.le("S2_HI", -B.GAP_MAX), F.le("S1_HI", B.SLOPE_MAX)], latent=LAT)
    for st in ("W1", "W1t", "W4", "W5", "W6"):
        v.arm(st, rng(st, *C2), plant(st, True))
    v.arm("W8 composer with a first-encounter cost (mimic)", rng("W8", *C2), plant("W8"))
    v.floor_world("pass", "W1t", best("W1t", "ASSOCIATES", *C2), plant("W1t"))
    v.floor_world("null", "W2", first("W2", *C2), plant("W2"))
    C3 = ("LR3", "JUMP", "CONT")
    v = reg.verdict("SWITCHES", "SWITCHES AT n = k", "NO SWITCH SHOWN",
                    [F.ge("LR3", B.LR_CRIT), F.ge("JUMP", 0.0), F.band("CONT", -B.CONT_MAX, B.CONT_MAX)], latent=LAT)
    for st in ("W3-24", "W3-32", "W3-40"):
        v.arm(st, rng(st, *C3), plant(st, True))
    v.floor_world("pass", "W3-32", best("W3-32", "SWITCHES", *C3), plant("W3-32"))
    nul = next(r for r in pl["W4"]["rows"])
    v.floor_world("null", "W4", {"LR3": nul["LR3"], "JUMP": nul["JUMP"], "CONT": nul["CONT"] if nul["CONT"] is not None
                                 else 9.9}, plant("W4"))
    v = reg.verdict("SEEN-ONLY", "STRUCTURE READ FROM SEEN COMBINATIONS",
                    "UNANSWERABLE: seen-item channel ties associative and compositional worlds",
                    [F.ge("SEEN_SEPARATED", 1.0)], latent=LAT)
    v.arm("seen combinations only, W1 vs W2", {"SEEN_SEPARATED": (0, 0)},
          F.formula("W1 answers every practised set at the AND gate's value (LearnerSim W1W2 invariant)"),
          expected="UNANSWERABLE: seen-item channel ties associative and compositional worlds")
    v.floor_world("pass", "formula: a protocol with unseen combinations", {"SEEN_SEPARATED": 1},
                  F.formula("the unseen channel separates W1 and W2 (screen C-ID)"))
    v.floor_world("null", "seen combinations only", {"SEEN_SEPARATED": 0}, F.formula("as the arms"))

    # amendment 1: the primary verdicts on the learner-model state, first attempts only (out/plants-a1.json)
    pa = json.loads((HERE / "out" / "plants-a1.json").read_text())["settings"]

    def rga(st, *ks):
        rows = pa[st]["rows"]
        return {k: (min(r[k] for r in rows if r[k] is not None), max(r[k] for r in rows if r[k] is not None))
                for k in ks}

    def besta(st, vv, *ks):
        r = next(r for r in pa[st]["rows"] if r["verdict_A"].startswith(vv))
        return {k: r[k] for k in ks}

    def planta(st, passw=False):
        return F.plant(seeds=B.DEV_SEEDS, setting=f"{st} on the corpus layout, amendment 1 statistics",
                       planted_pass_world=passw)
    A1 = ("S2A_LO", "S1A")
    v = reg.verdict("COMPOSES-A", "COMPOSES", "NOT SHOWN TO COMPOSE", [F.ge("S2A_LO", -B.GAP_A), F.ge("S1A", 0.0)],
                    latent=LAT)
    v.arm("W2 compose-only", rga("W2", *A1), planta("W2", True))
    v.arm("W8 composer with first-encounter cost", rga("W8", *A1), planta("W8", True))
    v.floor_world("pass", "W2", besta("W2", "COMPOSES", *A1), planta("W2"))
    v.floor_world("null", "W1t", {k: pa["W1t"]["rows"][0][k] for k in A1}, planta("W1t"))
    A2 = ("S2A_HI", "S1A_HI")
    v = reg.verdict("ASSOCIATES-A", "ASSOCIATES", "NOT SHOWN TO ASSOCIATE",
                    [F.le("S2A_HI", -B.GAP_A), F.le("S1A_HI", B.SLOPE_A)], latent=LAT)
    for st in ("W1", "W1t", "W4", "W5", "W6"):
        v.arm(st, rga(st, *A2), planta(st, True))
    v.floor_world("pass", "W1t", besta("W1t", "ASSOCIATES", *A2), planta("W1t"))
    v.floor_world("null", "W2", {k: pa["W2"]["rows"][0][k] for k in A2}, planta("W2"))
    A3 = ("LR3A", "JUMP_A", "CONT_A")
    v = reg.verdict("SWITCHES-A", "SWITCHES AT n = k", "NO SWITCH SHOWN",
                    [F.ge("LR3A", B.LR_A), F.ge("JUMP_A", 0.0), F.band("CONT_A", -B.CONT_MAX, B.CONT_MAX)], latent=LAT)
    for st in ("W3-24", "W3-32", "W3-40"):
        v.arm(st, rga(st, *A3), planta(st, True))
    v.floor_world("pass", "W3-32", besta("W3-32", "SWITCHES", *A3), planta("W3-32"))
    r4 = pa["W4"]["rows"][0]
    v.floor_world("null", "W4", {"LR3A": r4["LR3A"], "JUMP_A": r4["JUMP_A"], "CONT_A": 9.9}, planta("W4"))

    lay = B.load_layout()
    der = B.derive(*lay)
    n = int(len(np.unique(lay[0][der["keep"]])))
    cache = {}

    def chans(st):
        if st not in cache:
            ch = channels(lay, der, B.simulate(lay, der, st, B.DEV_SEEDS[0]))
            cache[st] = {c: {k: v[np.isfinite(v)] for k, v in d.items()} for c, d in ch.items()}
        return cache[st]

    def wd(label, target, st, chs):
        c = chans(st)
        return F.world(label, target, {ch: c[ch] for ch in chs})
    basis = F.plant(seeds=[B.DEV_SEEDS[0]], setting="worlds replayed on the corpus layout (sc_bridge.simulate)")
    for name in ("COMPOSES", "ASSOCIATES", "COMPOSES-A", "ASSOCIATES-A"):
        scr = reg.identifiability(f"C-ID-{name}", verdict=name, target=LAT, channels=["seen", "unseen"], n=n,
                                  margin=.5)
        scr.pair("W1 associative matched vs W2 compose-only", lambda: (wd("W1", 0.0, "W1", ["seen", "unseen"]),
                                                                        wd("W2", 1.0, "W2", ["seen", "unseen"])), basis)
        scr.pair("W8 composer with first-encounter cost vs W1t associative traced",
                 lambda: (wd("W1t", 0.0, "W1t", ["seen", "unseen"]), wd("W8", 1.0, "W8", ["seen", "unseen"])), basis)
    scr = reg.identifiability("C-ID-SEEN-ONLY", verdict="SEEN-ONLY", target=LAT, channels=["seen"], n=n, margin=.5)
    scr.pair("W1 vs W2, seen only", lambda: (wd("W1", 0.0, "W1", ["seen"]), wd("W2", 1.0, "W2", ["seen"])), basis)
    for name in ("SWITCHES", "SWITCHES-A"):
        scr = reg.identifiability(f"C-ID-{name}", verdict=name, target=LAT, channels=["seen", "unseen"], n=n,
                                  margin=.5)
        scr.pair("W3 switch at 32 vs W4 learning-rate change",
                 lambda: (wd("W3-32", 1.0, "W3-32", ["seen", "unseen"]), wd("W4", 0.0, "W4", ["seen", "unseen"])),
                 basis)

    def fake(share_right=1.0, nstar_off=0, drop=None, mimic_bad=False):
        rows = []
        for st in B.SETTINGS:
            if st == drop:
                continue
            for i, seed in enumerate(B.FLOOR_SEEDS):
                ok = i < round(share_right * 40)
                ns = B.SETTINGS[st][1]
                exp = B.EXPECT[st]
                if exp == "SWITCHES":
                    v = f"SWITCHES AT n = {ns + nstar_off}" if ok else "NOT SEPARATED"
                elif st == "W7":
                    v = "COMPOSES" if mimic_bad else "NOT SEPARATED"
                elif st == "W8":
                    v = "ASSOCIATES" if mimic_bad else "COMPOSES"
                else:
                    v = exp if ok else "NOT SEPARATED"
                r = {"setting": st, "seed": seed, "verdict": v, "n_hat": ns + nstar_off}
                r["correct"] = bool(B.correct(st, r))
                rows.append(r)
        return rows

    def fl1(rows):
        """Every core world returns its verdict in at least 36 of 40 seeds (W3 with n_hat within 25% of n*)."""
        by = {}
        for r in rows:
            by.setdefault(r["setting"], []).append(B.correct(r["setting"], r))
        return set(B.CORE) <= set(by) and all(sum(by[s]) >= 36 for s in B.CORE)

    def fl2(rows):
        """Each mimic (W7, W8) avoids the verdict it imitates in at least 36 of 40 seeds."""
        by = {}
        for r in rows:
            by.setdefault(r["setting"], []).append(B.correct(r["setting"], r))
        return all(s in by and sum(by[s]) >= 36 for s in ("W7", "W8"))
    reg.floor_check("FL1_CORE", fl1, {"all right (must be True)": fake(), "35 of 40 right": fake(35 / 40),
                                      "n_hat off by 12": fake(nstar_off=12), "a world missing": fake(drop="W5")},
                    what=fl1.__doc__)
    reg.floor_check("FL2_MIMICS", fl2, {"mimics avoid their verdicts (must be True)": fake(),
                                        "mimics read the imitated verdict": fake(mimic_bad=True)}, what=fl2.__doc__)
    scrf = sorted((HERE / "out").glob("formal-screen-structure-composition-bridge-*.json"))[-1]
    reg.formal_screen("run", file=str(scrf.relative_to(ROOT)))
    return reg.write()


def plants_a1():
    dev = B.STORE / "dev-a1"
    out = {"seeds": B.DEV_SEEDS, "note": "amendment 1: spent development seeds on the corpus layout, primary (A) and "
           "rival (static) statistics on the same runs", "constants_A": {"GAP_A": B.GAP_A, "SLOPE_A": B.SLOPE_A,
                                                                         "LR_A": B.LR_A, "CONT_MAX": B.CONT_MAX},
           "settings": {}}
    for st in B.SETTINGS:
        rows = [json.loads((dev / f"{st}-s{s}.json").read_text()) for s in B.DEV_SEEDS]
        out["settings"][st] = {"right_A": sum(r["correct_A"] for r in rows), "right_static": sum(r["correct"] for r in rows),
                               "rows": rows}
    (HERE / "out" / "plants-a1.json").write_text(json.dumps(out, indent=1, default=float))
    return {st: (v["right_A"], v["right_static"]) for st, v in out["settings"].items()}


if __name__ == "__main__":
    if "--plants-a1" in sys.argv:
        print(json.dumps(plants_a1()))
    elif "--plants" in sys.argv:
        print(json.dumps(plants()))
    else:
        rec = run()
        print(json.dumps({k: rec.get(k) for k in ("status", "problems") if k in rec}, indent=1, default=str)[:3000])
