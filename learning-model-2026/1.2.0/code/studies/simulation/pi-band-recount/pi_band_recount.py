"""
The 22-of-27 headline recounted under prediction-interval bands (registered 4 Dec 2026, before the run).

QUESTION. learning-model-2026's abstract says the calibrated release base reproduces 22 of the 27 tuned findings its
calibration scored: 22 seed means lie inside their registered bands. The programme's inference stance (rule (i),
docs/notes/INFERENCE-STANCE.md; a release copy ships with 1.1.0) says that where the simulator's target is "a study
like these" from a random-effects pool, the band is the prediction interval, whose variance is SE^2 + tau^2, not the
confidence interval of the pooled mean (Higgins, Thompson & Spiegelhalter, 2009). The inference audit (item 1.8) found
that three of the five tuned misses, the achievement-goal correlations G1R_map, G1R_pap and G1R_pav, have bands built
on random-effects means (Van Yperen, Blaga & Postmes, 2014). The maintainer decided the count is redone for 1.1.0 and
the paper reports what it gives. For each of the 27 scored findings: is the calibrated model's value inside its band
when the band follows rule (i)? Counted at tau^2 = 0, at the estimated tau^2, and at twice it, per finding, with the
sign of every change.

INPUTS (aggregates only; no corpus is read).
- Readings: studies/simulation/learnersim-v1/model/diag/out/final-calibration/stage-c.json, direct.B1 (the version 1
  release base, four spent seeds of 1,500 learners: seed mean and seed standard error), read through
  shared/sealed.py redact(). No tuned row is sealed.
- Bands, scoring and the inside rule: the re-score of Tables 3b and 3c
  (studies/simulation/whole-model/out/release-next/rescore_3b3c.py), imported, not copied, so the scoring rule (stage
  C's: role tuned, form interval or direction, computed by the readout; inside = lo <= mean <= hi, inclusive) lives in
  one place. Two registries:
    REF v1.0.0  LearnerSim 0119d088b9b6, byte-identical to the release's pinned copy; the paper's 22 of 27 (primary:
                the count the 1.0.0 paper prints);
    REF 1.1.0   LearnerSim 90fe484c492e (after D0044-D0049), where the registered rule gives 20 of 27
                (rescore-3b3c-2026-12-04.md); the count the 1.1.0 paper will print once its tables take the new bands.
  The run asserts that the registered rule reproduces 22 of 27 and 20 of 27 before anything else is computed.

THE RULE (stance (i), as applied to a registered band).
- A band's variance is read from its half-width: SD = half-width / 1.96, on the estimate's analysis scale (Fisher z
  for a correlation, the raw scale for a standardised path or beta). Rule (i) adds tau^2 to it and removes nothing: a
  registered band that is wider than its source's confidence interval keeps its other components (transport,
  judgement), so the rule-(i) band is the registered band's midpoint plus or minus 1.96 * sqrt(SD^2 + tau^2), back
  -transformed. At tau^2 = 0 it is the registered band, so the count at 0 is the registered count.
- Which rows take tau^2 (CLASS): POOLED, the band rests on a random-effects pooled estimate (a meta-analysis) and the
  simulated cohort is one more study; ALREADY-PI, the registered band is itself a DerSimonian-Laird prediction interval
  (nothing is added twice); SINGLE, the band rests on one study, or on a span of single studies' estimates, or on a
  derived quantity, and is not a pooled mean (rule (i)'s last clause, a single study taking its literature's tau^2, is
  outside this question and is reported only as secondary S2).
- tau^2 for a POOLED row: where the source prints Q and df with the pooled random-effects confidence interval and k,
  the DerSimonian-Laird estimate under equal within-study variances, which needs only those printed numbers:
      tau^2 = k * SE^2 * (Q - df) / Q,   SE = (CI half-width on the analysis scale) / 1.96.
  (Equal variances v: tau^2_DL = (Q - df) v / df and SE^2 = (v + tau^2) / k, so v + tau^2 = v Q / df.) Where no Q is
  printed, the programme's pre-stated field default for the metric family (CALIBRATION-UNCERTAINTY-DESIGN.md, "Single
  study"): r-type tau^2 = 0.01 (tau .10), d-type 0.04 (tau .20), shares and ratios 0.
- Settings: ZERO (tau^2 = 0 for every row), ESTIMATED (as above), TWICE (twice each POOLED row's ESTIMATED tau^2).
- Sources registered for the POOLED rows (each from the registry's source locator, Van Yperen et al. read in full):
    G1R_map: k 103, CI [0.12, 0.16], Q 394.47 on 102 df (Van Yperen et al. 2014, Table 2, mastery-approach, all domains)
    G1R_pap: k 106, CI [0.07, 0.12], Q 465.49 on 105 df (Table 2, performance-approach)
    G1R_pav: k 65, CI [-0.16, -0.11], Q 193.47 on 64 df (Table 2, performance-avoidance)
      The bands are built on the education-domain rows (Tables 3-5: .13 [.10, .15] k 72; .10 [.08, .13] k 75;
      -.14 [-.17, -.11] k 55). Their within-class Q (77.21, 73.65, 58.26) are not used: under the paper's random-effects
      analysis (Wilson's macros, method of moments) they are weighted by the random-effects weights, so they sit near
      their df by construction. The Table 2 Q values are the homogeneity statistics of the whole pool.
    BF1_context: k 56, CI [-0.32, -0.24], Q 25478.88 on 55 df (Fang et al. 2018, overall random-effects beta; raw scale)
    RE1: k 61, CI [0.12, 0.18], Q 874.78 on 60 df (Wu et al. 2021, robust-variance analysis, all ages; raw scale)
    RE2: k 62, CI [0.07, 0.11], Q 372.51 on 61 df (Wu et al. 2021, robust-variance analysis, all ages; raw scale)
    DV1_r_maths_verbal: no Q in the record (Wan et al. 2021, preprint): r-type default
    V8E_r_effort_pre at REF v1.0.0: no Q in the record (Lei, Cui & Zhou 2018): r-type default; at REF 1.1.0 SINGLE
      (the band is Putwain et al. 2019, one study, D0046)
    BF2_ratio at REF v1.0.0: a ratio derived from two meta-analyses: ratio default 0; at REF 1.1.0 SINGLE (Guo et al.
      2018, grade 4, D0046)
  ALREADY-PI: P2-SC, P2_self_concept (the band is the DL 95% prediction interval [.16, .59], rounded to [.15, .60]).
  SINGLE: every other scored row (DC4_near_minus_far, G2_share, H1_bottom, H1_top, P13_summer_loss, RE4_r,
  S1_harvesters, V8E4_PF2_value_direct, V8E5_effort_on_value_given_sc, V8E_C2_class_support, V8E_ach_to_value,
  V8E_r_P_value_within_a70, V8E_r_value_beta, V8E_r_value_pre, V8E_stab_value, V8F_EY4_within_r).

PRE-REGISTERED VERDICTS (thresholds and strings written before the run; one set per REF).
  V1 headline (statistic gain_est = count inside at ESTIMATED minus count at ZERO):
     pass  "PI RECOUNT <REF>: THE COUNT RISES UNDER PREDICTION-INTERVAL BANDS"   when gain_est >= 1
     fail  "PI RECOUNT <REF>: THE COUNT IS UNCHANGED UNDER PREDICTION-INTERVAL BANDS"
  V2 the known cases (statistic g1r_inside_est = G1R_map, G1R_pap, G1R_pav inside at ESTIMATED; same bands at both REFs):
     pass  "VAN YPEREN: ALL THREE GOAL CORRELATIONS INSIDE THEIR PREDICTION-INTERVAL BANDS"   when g1r_inside_est >= 3
     fail  "VAN YPEREN: AT LEAST ONE GOAL CORRELATION OUTSIDE ITS PREDICTION-INTERVAL BAND"
  V3 robustness (statistic twice_minus_est = count at TWICE minus count at ESTIMATED):
     pass  "ROBUST <REF>: THE SAME COUNT AT THE ESTIMATED TAU^2 AND AT TWICE IT"   when twice_minus_est = 0
     fail  "SENSITIVE <REF>: THE COUNT MOVES BETWEEN THE ESTIMATED TAU^2 AND TWICE IT"
  Headline rule: the paper prints the ESTIMATED count on the registry it prints, with the ZERO count (the registered
  bands) beside it, and the TWICE count where V3 fails. Every row whose verdict changes is listed with the side it
  missed on and the sign of the change (+1 out -> in, -1 in -> out; widening can only give +1 or 0, and the run asserts
  that no row changes by -1, so a sign error in the transform shows as a failure, not a finding).

SECONDARY (reported, not verdicts).
  S1 Known cases with the band REPLACED by the source's prediction interval (centred on the education-row estimate,
     its own CI as SE, the pool's tau^2): the rule-(i) band for a row whose registered band adds nothing beyond the
     source. It shows how much of the result rests on the registered bands' extra width.
  S2 Every SINGLE row also takes its metric family's field default (stance (i), last clause), at the default and twice.
  S3 Implausibility, I = |mean - midpoint| / sqrt(SD_band^2 + seed SE^2) on the analysis scale, no model discrepancy
     term, counted at I < 3 for each setting: the stance's reachability rule beside the inclusion count.

DETECTION FLOOR (before reading the real rows; run with --floor, written to out/floor.json).
  F1 The estimator recovers a planted tau^2. Synthetic meta-analyses shaped like Van Yperen's (k 65 and 106 Fisher-z
     effects, n per study 60 to 600), tau^2 planted at 0, .005, .01 and .02, 2,000 replicates each: each is analysed
     by DerSimonian-Laird (fixed-effect Q, random-effects CI) and the printed-quantity estimator above is applied to
     (k, CI, Q, df). Equal n: the mean estimate must lie within 15% of each planted tau^2 > 0, and below .001 at 0.
     Unequal n (log-uniform 60-600): the bias is reported (the equal-variance form is approximate there).
  F2 The count finds a planted change, in both directions of miss. A planted registry of seven rows: two outside above
     and two outside below by known margins, two inside, and one high correlation (band [.70, .80], value .86) that
     comes inside at tau^2 .01 only if the Fisher-z step is skipped; tau^2 .01 brings exactly three of the five outside
     rows inside. The count must rise by exactly 3 (pass world), and by 0 at tau^2 = 0 (null world). F2 is a mutation-tested
     check: it must return False for a widening that ignores tau^2, one that moves the midpoint, and one that widens
     on the raw scale where the row is on Fisher z, and one applied to a sign-flipped band.

FEASIBILITY. gain_est can range from 0 to the number of POOLED rows outside at ZERO (formula: widening can bring in
only an outside row that takes tau^2 > 0): REF v1.0.0 three (the G1R rows; H1_bottom and V8E_r_value_pre are SINGLE),
REF 1.1.0 four (the G1R rows and RE1). Both pass verdicts are reachable; out/feasibility.json records it.

WHAT THE REGISTRANT HAD SEEN. Not blind: the re-score note (rescore-3b3c-2026-12-04.md) prints every outside row's
reading and band, and the inference audit names the Van Yperen rows. This registration fixes the rule, the sources,
the settings and the strings, not the registrant's ignorance of the rows.

AMENDMENT 1 (6 Dec 2026, committed alone before the run it governs). The 1.1.0 paper scores the 1.1.0 release base's own
readings (studies/simulation/release-1-1-0-reread/out/stage-c-b1-1.1.0.json, stage C's B1 readouts at LearnerSim
e136119901ab, which is 2131b4a plus #428), not the version 1 base's. With --stage-c <file> the run reads that file
through the re-score's own --stage-c path and counts one further REF:
    REF 1.1.0-base  LearnerSim e136119901ab; the registered rule gives 22 of 28 on these readings
                    (studies/simulation/release-1-1-0-reread/out/rescore-3b3c-1.1.0.json), asserted as for the others.
The classes are REF 1.1.0's unchanged: every scored row's band and source are identical at 90fe484c492e and e136119901ab
(checked row by row from the registry files). One row is new to the scored set, SM_slope (TIMSS 2019 Technical Report,
Exhibit 10.7 and Appendix 10D: a band spanning the middle 90% of countries' block-position slopes, not a random-effects
pooled mean): SINGLE, raw scale, family "share" (a difference of proportions correct; field default 0) for S2. The
verdict strings, thresholds, settings and floor are unchanged. Feasibility at this REF: gain_est can range from 0 to
four (the POOLED rows outside at ZERO: G1R_map, G1R_pav, BF1_context, RE1; BF2_ratio and V8E_r_effort_pre are outside
and SINGLE). Not blind: the registrant has seen the six outside rows and their misses in the re-score. Written to
out/recount-1.1.0-base.json; out/recount.json (the version 1 readings) is not touched.

AMENDMENT 2 (16 Dec 2026, learning-model-2026 1.2.0). Version 1.2.0 ships on LearnerSim ba917a6, whose release base
keeps 1.1.0's switch set (digest c6e49e9e1f3fa037) with one corrected value, V8E_PHI_U .976 (the source's .41^(1/36)
rounded once; LearnerSim D0076), which changes the base's outputs. The release re-read was rerun at ba917a6
(studies/simulation/release-1-1-0-reread/out/stage-c-b1-1.2.0.json). With --stage-c and --ref 1.2.0-base the run reads
those readings and counts one further REF, on the same registry as Amendment 1:
    REF 1.2.0-base  LearnerSim e136119901ab; the registered rule gives 22 of 28 on these readings
                    (studies/simulation/release-1-1-0-reread/out/rescore-3b3c-1.2.0.json), asserted as for the others.
Classes, sources, settings, verdict strings and floor are Amendment 1's (POOLED_DEFAULT as for 1.1.0-base). Feasibility
at this REF: gain_est can range from 0 to three (the POOLED rows outside at ZERO: G1R_map, G1R_pav, RE1; BF2_ratio,
V8E_r_effort_pre and V8E_r_value_pre are outside and SINGLE); both V1 verdicts are reachable. Not blind: the
registrant has seen the re-score's six outside rows and their misses before writing this amendment. Written to
out/recount-1.2.0-base.json; out/recount-1.1.0-base.json and out/recount.json are not touched.

    python3 studies/simulation/pi-band-recount/pi_band_recount.py --register   # out/feasibility.json
    python3 studies/simulation/pi-band-recount/pi_band_recount.py --floor      # out/floor.json
    python3 studies/simulation/pi-band-recount/pi_band_recount.py              # out/recount.json, verdicts printed
        [--learnersim /home/user/learnersim]   (a LearnerSim clone with the tag v1.0.0 and commit 90fe484c492e)

Runs in under a minute (the registries are read with git archive; the floor is about 20 s). Standard library, numpy,
PyYAML (LearnerSim's own modules, through the re-score script).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
sys.path.insert(0, str(ROOT / "shared"))
import feasibility as F  # noqa: E402

REFS = {"v1.0.0": "0119d088b9b604b673006324bdaa7539025006d8", "1.1.0": "90fe484c492ef5228feb9fe6c229b5a47f91d97b"}
REGISTERED = {"v1.0.0": (22, 27), "1.1.0": (20, 27)}
# Amendment 1: the 1.1.0 release base's own readings (--stage-c), one REF.
REFS_BASE11 = {"1.1.0-base": "e136119901ab2b0780ded1c8fc1901f5fc07f480"}
REGISTERED_BASE11 = {"1.1.0-base": (22, 28)}
# Amendment 2: the 1.2.0 release base's readings (LearnerSim ba917a6, D0076), the same registry.
REFS_BASE12 = {"1.2.0-base": "e136119901ab2b0780ded1c8fc1901f5fc07f480"}
REGISTERED_BASE12 = {"1.2.0-base": (22, 28)}
Z95 = 1.959963984540054
DEFAULT_TAU2 = {"r": 0.01, "d": 0.04, "share": 0.0, "ratio": 0.0}
G1R = ("G1R_map", "G1R_pap", "G1R_pav")

# POOLED rows with printed Q: scale "z" (correlation, Fisher z) or "raw" (beta / path).
POOLED_Q = {
    "G1R_map": dict(scale="z", k=103, ci=(0.12, 0.16), Q=394.47, df=102),
    "G1R_pap": dict(scale="z", k=106, ci=(0.07, 0.12), Q=465.49, df=105),
    "G1R_pav": dict(scale="z", k=65, ci=(-0.16, -0.11), Q=193.47, df=64),
    "BF1_context": dict(scale="raw", k=56, ci=(-0.32, -0.24), Q=25478.88, df=55),
    "RE1": dict(scale="raw", k=61, ci=(0.12, 0.18), Q=874.78, df=60),
    "RE2": dict(scale="raw", k=62, ci=(0.07, 0.11), Q=372.51, df=61),
}
# The education-domain rows the G1R bands rest on (secondary S1).
G1R_EDU = {"G1R_map": (0.13, (0.10, 0.15)), "G1R_pap": (0.10, (0.08, 0.13)), "G1R_pav": (-0.14, (-0.17, -0.11))}
# POOLED rows with no printed Q: field default by metric family, per REF.
POOLED_DEFAULT = {
    "v1.0.0": {"DV1_r_maths_verbal": ("z", "r"), "V8E_r_effort_pre": ("z", "r"), "BF2_ratio": ("raw", "ratio")},
    "1.1.0": {"DV1_r_maths_verbal": ("z", "r")},
    "1.1.0-base": {"DV1_r_maths_verbal": ("z", "r")},
    "1.2.0-base": {"DV1_r_maths_verbal": ("z", "r")},
}
ALREADY_PI = {"P2-SC", "P2_self_concept"}
# Every SINGLE row's analysis scale and metric family (secondary S2 and S3).
SINGLE_FAMILY = {
    "DC4_near_minus_far": ("raw", "r"), "G2_share": ("raw", "share"), "H1_bottom": ("raw", "share"),
    "H1_top": ("raw", "share"), "P13_summer_loss": ("raw", "d"), "RE4_r": ("z", "r"), "S1_harvesters": ("raw", "share"),
    "V8E4_PF2_value_direct": ("raw", "r"), "V8E5_effort_on_value_given_sc": ("raw", "r"),
    "V8E_C2_class_support": ("raw", "r"), "V8E_ach_to_value": ("raw", "r"), "V8E_r_P_value_within_a70": ("z", "r"),
    "V8E_r_value_beta": ("z", "r"), "V8E_r_value_pre": ("z", "r"), "V8E_stab_value": ("z", "r"),
    "V8F_EY4_within_r": ("z", "r"), "V8E_r_effort_pre": ("z", "r"), "BF2_ratio": ("raw", "ratio"),
    "P2-SC": ("z", "r"), "P2_self_concept": ("z", "r"), "SM_slope": ("raw", "share"),
}


# ------------------------------------------------------------------------------------------------ the rule
def fwd(x, scale):
    return math.atanh(x) if scale == "z" else x


def back(x, scale):
    return math.tanh(x) if scale == "z" else x


def tau2_dl(k, ci, Q, df, scale) -> float:
    """DerSimonian-Laird tau^2 under equal within-study variances, from printed k, RE CI, Q and df."""
    se = (fwd(ci[1], scale) - fwd(ci[0], scale)) / 2 / Z95
    return k * se * se * max(0.0, (Q - df) / Q)


def widen(band, tau2, scale):
    """Rule (i) on a registered band: midpoint +/- 1.96 sqrt(SD^2 + tau^2) on the analysis scale, back-transformed."""
    a, b = fwd(float(band[0]), scale), fwd(float(band[1]), scale)
    c, sd = (a + b) / 2, (b - a) / 2 / Z95
    h = Z95 * math.sqrt(sd * sd + tau2)
    return [back(c - h, scale), back(c + h, scale)], c, math.sqrt(sd * sd + tau2)


def implausibility(mean, se, centre, sd, scale):
    m = fwd(mean, scale)
    s = se / (1 - mean * mean) if scale == "z" else se          # delta method onto Fisher z
    return abs(m - centre) / math.sqrt(sd * sd + s * s)


def row_class(key, ref):
    if key in POOLED_Q:
        return "POOLED", "printed Q (DerSimonian-Laird, equal variances)"
    if key in POOLED_DEFAULT[ref]:
        return "POOLED", f"no Q printed: {POOLED_DEFAULT[ref][key][1]}-type field default"
    if key in ALREADY_PI:
        return "ALREADY-PI", "registered band is a DL prediction interval"
    return "SINGLE", "one study, a span of studies, or a derived quantity"


def tau2_for(key, ref, setting):
    if setting == "zero":
        return 0.0, None
    if key in POOLED_Q:
        p = POOLED_Q[key]
        t = tau2_dl(p["k"], p["ci"], p["Q"], p["df"], p["scale"])
        return (2 * t if setting == "twice" else t), p["scale"]
    if key in POOLED_DEFAULT[ref]:
        scale, fam = POOLED_DEFAULT[ref][key]
        t = DEFAULT_TAU2[fam]
        return (2 * t if setting == "twice" else t), scale
    return 0.0, None


def scale_of(key, ref):
    if key in POOLED_Q:
        return POOLED_Q[key]["scale"]
    if key in POOLED_DEFAULT[ref]:
        return POOLED_DEFAULT[ref][key][0]
    return SINGLE_FAMILY[key][0]


def recount(rows: dict, ref: str, widen_fn=widen) -> dict:
    """Per-row verdicts at each setting, the counts, the secondaries. rows: the re-score's scored rows of one REF."""
    out = {"rows": {}, "counts": {}, "implausible_lt3": {}, "s2_counts": {}}
    settings = ("zero", "estimated", "twice")
    for k, r in sorted(rows.items()):
        if not r["scored"]:
            continue
        cls, why = row_class(k, ref)
        scale = scale_of(k, ref)
        rec = {"class": cls, "basis": why, "scale": scale, "registered_band": r["band"], "mean": r["mean"],
               "seed_se": r["se"], "age": r["age"], "settings": {}}
        for s in settings:
            t2, _ = tau2_for(k, ref, s)
            band, c, sd = widen_fn(r["band"], t2, scale)
            lo, hi = band
            inside = lo <= r["mean"] <= hi
            miss = None if inside else (["above", r["mean"] - hi] if r["mean"] > hi else ["below", lo - r["mean"]])
            rec["settings"][s] = {"tau2": t2, "band": band, "inside": inside, "miss": miss,
                                  "I": implausibility(r["mean"], r["se"], c, sd, scale)}
        if cls == "SINGLE":                                     # S2: the family default for one study
            fam = SINGLE_FAMILY[k][1]
            rec["s2"] = {}
            for s, mult in (("default", 1), ("twice", 2)):
                t2 = mult * DEFAULT_TAU2[fam]
                band, _c, _sd = widen_fn(r["band"], t2, scale)
                rec["s2"][s] = {"family": fam, "tau2": t2, "band": band, "inside": band[0] <= r["mean"] <= band[1]}
        if cls == "POOLED" and not rec["settings"]["zero"]["inside"]:
            rec["tau2_needed"] = tau2_needed(r["band"], r["mean"], scale, widen_fn)
        z0 = rec["settings"]["zero"]["inside"]
        for s in ("estimated", "twice"):
            rec["settings"][s]["change"] = int(rec["settings"][s]["inside"]) - int(z0)
        out["rows"][k] = rec
    R = out["rows"]
    for s in settings:
        out["counts"][s] = sum(v["settings"][s]["inside"] for v in R.values())
        out["implausible_lt3"][s] = sum(v["settings"][s]["I"] < 3 for v in R.values())
    out["scored"] = len(R)
    for s in ("default", "twice"):
        out["s2_counts"][s] = sum((v["s2"][s]["inside"] if "s2" in v else v["settings"]["estimated" if s == "default"
                                   else "twice"]["inside"]) for v in R.values())
    return out


def tau2_needed(band, mean, scale, widen_fn=widen):
    """The smallest tau^2 (to 1e-6) at which the widened band holds the mean: how far the verdict is from its edge."""
    lo, hi = 0.0, 1.0
    if not (lambda b: b[0] <= mean <= b[1])(widen_fn(band, hi, scale)[0]):
        return None
    for _ in range(60):
        mid = (lo + hi) / 2
        b = widen_fn(band, mid, scale)[0]
        lo, hi = (lo, mid) if b[0] <= mean <= b[1] else (mid, hi)
    return hi


def s1_known_cases(rows):
    """Secondary S1: the G1R bands replaced by the source's prediction interval."""
    out = {}
    for k in G1R:
        est, ci = G1R_EDU[k]
        p = POOLED_Q[k]
        se = (math.atanh(ci[1]) - math.atanh(ci[0])) / 2 / Z95
        res = {}
        for s, mult in (("estimated", 1), ("twice", 2)):
            t2 = mult * tau2_dl(p["k"], p["ci"], p["Q"], p["df"], "z")
            h = Z95 * math.sqrt(se * se + t2)
            band = [math.tanh(math.atanh(est) - h), math.tanh(math.atanh(est) + h)]
            m = rows[k]["mean"]
            res[s] = {"tau2": t2, "band": band, "inside": band[0] <= m <= band[1],
                      "miss": None if band[0] <= m <= band[1] else
                      (["above", m - band[1]] if m > band[1] else ["below", band[0] - m])}
        out[k] = {"estimate": est, "ci": list(ci), "mean": rows[k]["mean"], **res}
    return out


# ------------------------------------------------------------------------------------------------ verdicts
def verdict_strings(ref, res):
    c = res["counts"]
    gain = c["estimated"] - c["zero"]
    g1r = sum(res["rows"][k]["settings"]["estimated"]["inside"] for k in G1R)
    twice = c["twice"] - c["estimated"]
    v = {"V1": (f"PI RECOUNT {ref}: THE COUNT RISES UNDER PREDICTION-INTERVAL BANDS" if gain >= 1 else
                f"PI RECOUNT {ref}: THE COUNT IS UNCHANGED UNDER PREDICTION-INTERVAL BANDS"),
         "V2": ("VAN YPEREN: ALL THREE GOAL CORRELATIONS INSIDE THEIR PREDICTION-INTERVAL BANDS" if g1r >= 3 else
                "VAN YPEREN: AT LEAST ONE GOAL CORRELATION OUTSIDE ITS PREDICTION-INTERVAL BAND"),
         "V3": (f"ROBUST {ref}: THE SAME COUNT AT THE ESTIMATED TAU^2 AND AT TWICE IT" if twice == 0 else
                f"SENSITIVE {ref}: THE COUNT MOVES BETWEEN THE ESTIMATED TAU^2 AND TWICE IT")}
    return v, {"gain_est": gain, "g1r_inside_est": g1r, "twice_minus_est": twice}


# ------------------------------------------------------------------------------------------------ floor
def _simulate(k, tau2, equal, reps, rng):
    est = np.empty(reps)
    for i in range(reps):
        n = np.full(k, 300.0) if equal else np.exp(rng.uniform(np.log(60), np.log(600), k))
        v = 1 / (n - 3)
        y = rng.normal(0.15, np.sqrt(v + tau2))
        w = 1 / v
        mu = (w * y).sum() / w.sum()
        Q = float((w * (y - mu) ** 2).sum())
        df = k - 1
        t_dl = max(0.0, (Q - df) / (w.sum() - (w * w).sum() / w.sum()))
        ws = 1 / (v + t_dl)
        mu_re = (ws * y).sum() / ws.sum()
        se_re = math.sqrt(1 / ws.sum())
        ci = (math.tanh(mu_re - Z95 * se_re), math.tanh(mu_re + Z95 * se_re))
        est[i] = tau2_dl(k, ci, Q, df, "z")
    return est


def floor_f1(reps=2000, seed=20261204):
    rng = np.random.default_rng(seed)
    out = []
    for k in (65, 106):
        for equal in (True, False):
            for t in (0.0, 0.005, 0.01, 0.02):
                e = _simulate(k, t, equal, reps, rng)
                out.append({"k": k, "n": "equal 300" if equal else "log-uniform 60-600", "planted": t,
                            "mean_estimate": float(e.mean()), "sd_estimate": float(e.std())})
    ok = all((r["mean_estimate"] < 0.001) if r["planted"] == 0 else abs(r["mean_estimate"] / r["planted"] - 1) <= 0.15
             for r in out if r["n"].startswith("equal"))
    return {"cells": out, "pass": ok}


F2_ROWS = {   # planted: (band, mean); scale z for the first three, raw for the rest
    "A_above": ([0.05, 0.21], 0.24), "B_below": ([0.02, 0.18], -0.01), "C_in": ([0.10, 0.30], 0.20),
    "D_above_far": ([0.05, 0.15], 0.60), "E_below": ([-0.22, -0.06], -0.27), "F_in": ([-0.3, -0.1], -0.2),
    "G_high": ([0.70, 0.80], 0.86),
}
F2_SCALE = {"A_above": "z", "B_below": "z", "C_in": "z", "D_above_far": "raw", "E_below": "raw", "F_in": "raw",
            "G_high": "z"}
F2_TAU2 = 0.01   # brings in A (needs about .0016 on z), B (.0015 on z), E (.0027 raw); D needs .064, G .022 on z
                 # (but only .0025 if read on the raw scale)


def f2_check(widen_fn) -> bool:
    gains = {}
    for t2 in (0.0, F2_TAU2):
        n = 0
        for k, (band, m) in F2_ROWS.items():
            b, _c, _sd = widen_fn(band, t2, F2_SCALE[k])
            n += b[0] <= m <= b[1]
        gains[t2] = n
    return gains[0.0] == 2 and gains[F2_TAU2] - gains[0.0] == 3


def _ignore_tau(band, tau2, scale):
    return widen(band, 0.0, scale)


def _move_centre(band, tau2, scale):
    b, c, sd = widen(band, tau2, scale)
    return [b[0] + 0.2, b[1] + 0.2], c, sd


def _raw_everywhere(band, tau2, scale):
    return widen(band, tau2, "raw")


def _flipped_transform(band, tau2, scale):
    b, c, sd = widen([-band[1], -band[0]], tau2, scale)
    return [b[0], b[1]], c, sd


def floor():
    f1 = floor_f1()
    f2 = {"true_rule": f2_check(widen), "ignores_tau": f2_check(_ignore_tau), "moves_centre": f2_check(_move_centre),
          "raw_everywhere": f2_check(_raw_everywhere), "flipped_transform": f2_check(_flipped_transform)}
    return {"F1": f1, "F2": f2, "pass": f1["pass"] and f2["true_rule"]}


# ------------------------------------------------------------------------------------------------ registration
def register():
    reg = F.Registration(__file__)
    rows_out = {"v1.0.0": "G1R_map, G1R_pap, G1R_pav", "1.1.0": "G1R_map, G1R_pap, G1R_pav, RE1",
                "1.1.0-base": "G1R_map, G1R_pav, BF1_context, RE1",          # Amendment 1 adds the third
                "1.2.0-base": "G1R_map, G1R_pav, RE1"}                       # Amendment 2 adds the fourth
    for ref, top in (("v1.0.0", 3), ("1.1.0", 4), ("1.1.0-base", 4), ("1.2.0-base", 3)):
        v = reg.verdict(f"V1 {ref}", f"PI RECOUNT {ref}: THE COUNT RISES UNDER PREDICTION-INTERVAL BANDS",
                        f"PI RECOUNT {ref}: THE COUNT IS UNCHANGED UNDER PREDICTION-INTERVAL BANDS",
                        [F.ge("gain_est", 1)])
        v.arm("ESTIMATED", {"gain_est": (0, top)}, F.formula(
            f"gain_est counts POOLED rows outside at tau^2 = 0 that the widening brings in: at most {top} at {ref} "
            f"({rows_out[ref]}); at least 0, since widening only adds rows", pooled_outside=top))
        v.floor_world("pass", "F2 planted registry at tau^2 .01", {"gain_est": 3},
                      F.formula("F2: three of four outside rows come inside at tau^2 = .01", tau2=F2_TAU2))
        v.floor_world("null", "F2 planted registry at tau^2 0", {"gain_est": 0},
                      F.formula("F2 at tau^2 = 0: the registered band, no row moves", tau2=0.0))
        w = reg.verdict(f"V3 {ref}", f"ROBUST {ref}: THE SAME COUNT AT THE ESTIMATED TAU^2 AND AT TWICE IT",
                        f"SENSITIVE {ref}: THE COUNT MOVES BETWEEN THE ESTIMATED TAU^2 AND TWICE IT",
                        [F.band("twice_minus_est", 0, 0)])
        w.arm("TWICE", {"twice_minus_est": (0, top)}, F.formula(
            "doubling tau^2 only widens further, so the count at twice is the count at the estimate plus 0 to the "
            f"POOLED rows still outside ({top} at most)", pooled_outside=top))
        w.floor_world("pass", "F2 at .01 and .02", {"twice_minus_est": 0},
                      F.formula("F2: D needs tau^2 near .064 and G .022 on z, so .01 and .02 give the same count", tau2=F2_TAU2))
        w.floor_world("null", "F2 at .01 and .04", {"twice_minus_est": 1},
                      F.formula("F2: tau^2 .04 brings G in as well (D needs .064)", tau2=0.04))
    v2 = reg.verdict("V2", "VAN YPEREN: ALL THREE GOAL CORRELATIONS INSIDE THEIR PREDICTION-INTERVAL BANDS",
                     "VAN YPEREN: AT LEAST ONE GOAL CORRELATION OUTSIDE ITS PREDICTION-INTERVAL BAND",
                     [F.ge("g1r_inside_est", 3)])
    v2.arm("ESTIMATED", {"g1r_inside_est": (0, 3)}, F.formula(
        "three rows, each inside or outside: 0 to 3", rows=3))
    v2.floor_world("pass", "F2 planted A, B, E at .01", {"g1r_inside_est": 3},
                   F.formula("F2: the three planted near misses come in", tau2=F2_TAU2))
    v2.floor_world("null", "F2 at tau^2 0", {"g1r_inside_est": 0},
                   F.formula("F2: none comes in at tau^2 = 0", tau2=0.0))
    reg.floor_check("F2", f2_check, mutations={
        "widening that ignores tau^2": _ignore_tau, "widening that moves the midpoint by .2": _move_centre,
        "raw-scale widening on Fisher-z rows": _raw_everywhere, "sign-flipped band before widening": _flipped_transform},
        what="the count rises by exactly 3 on the planted registry at tau^2 .01, and is 2 at tau^2 0")
    reg.floor_check("F1", observed=[{"input": "planted tau^2 .01 read as 0 (estimator returning 0)", "returned": False,
                                     "basis": "mean estimate 0 against planted .01 fails the 15% rule by construction"}],
                    what="the printed-quantity DL estimator recovers planted tau^2 within 15% (equal n)")
    reg.formal_screen("not applicable", reason="a recount of committed readings against registry bands under a "
                      "widening rule: no simulator candidate, state, box or band is fitted or screened (Amendment 2, "
                      "16 Dec 2026, the first registration of this file after the formal-screen rule)")
    reg.write(OUT / "feasibility.json")


# ------------------------------------------------------------------------------------------------ run
def load_rescore():
    p = ROOT / "studies/simulation/whole-model/out/release-next/rescore_3b3c.py"
    spec = importlib.util.spec_from_file_location("rescore_3b3c", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--learnersim", default=os.environ.get("LS_DIR", "learnersim"),
                    help="a LearnerSim clone (default: $LS_DIR, else ./learnersim)")
    ap.add_argument("--register", action="store_true")
    ap.add_argument("--floor", action="store_true")
    ap.add_argument("--stage-c", help="Amendment 1: a stage-C readings file (the 1.1.0 release base's)")
    ap.add_argument("--ref", default="1.1.0-base", choices=["1.1.0-base", "1.2.0-base"],
                    help="with --stage-c: the REF the readings are (Amendment 2 adds 1.2.0-base)")
    a = ap.parse_args(argv)
    OUT.mkdir(exist_ok=True)
    if a.register:
        register()
        return 0
    if a.floor:
        fl = floor()
        (OUT / "floor.json").write_text(json.dumps(fl, indent=1) + "\n")
        print(json.dumps({"F1 pass": fl["F1"]["pass"], "F2": fl["F2"]}, indent=1))
        return 0 if fl["pass"] else 1
    fl = json.loads((OUT / "floor.json").read_text())
    assert fl["pass"], "the detection floor has not passed: run --floor first"
    RS = load_rescore()
    refs, registered, outfile = REFS, REGISTERED, OUT / "recount.json"
    if a.stage_c:
        RS.STAGE_C = Path(a.stage_c).resolve()
        refs, registered, outfile = REFS_BASE11, REGISTERED_BASE11, OUT / "recount-1.1.0-base.json"
        if a.ref == "1.2.0-base":
            refs, registered, outfile = REFS_BASE12, REGISTERED_BASE12, OUT / "recount-1.2.0-base.json"
    B1 = RS.readings()
    repo = Path(a.learnersim)
    result = {"refs": {}, "floor": {"F1_pass": fl["F1"]["pass"], "F2": fl["F2"]}}
    for ref, sha in refs.items():
        rows = RS.score(RS.read_registry(repo, sha), B1)
        scored = {k: r for k, r in rows.items() if r["scored"]}
        n_in = sum(r["inside"] for r in scored.values())
        assert (n_in, len(scored)) == registered[ref], (ref, n_in, len(scored))
        res = recount(rows, ref)
        assert res["counts"]["zero"] == n_in, "tau^2 = 0 must reproduce the registered count"
        assert all(v["settings"][s]["change"] >= 0 for v in res["rows"].values() for s in ("estimated", "twice")), \
            "a row moved out under widening: a sign or transform error"
        verdicts, stats = verdict_strings(ref, res)
        res.update(ref_sha=sha, verdicts=verdicts, statistics=stats)
        res["s1_known_cases"] = s1_known_cases(scored)
        result["refs"][ref] = res
        c = res["counts"]
        print(f"{ref} ({sha[:12]}): inside of {res['scored']}: zero {c['zero']}, estimated {c['estimated']}, "
              f"twice {c['twice']}; I < 3: {res['implausible_lt3']}; S2 {res['s2_counts']}")
        for k, v in res["rows"].items():
            ch = [(s, v["settings"][s]["change"]) for s in ("estimated", "twice") if v["settings"][s]["change"]]
            if ch or not v["settings"]["zero"]["inside"]:
                print(f"   {k:32s} {v['class']:10s} tau2 est {v['settings']['estimated']['tau2']:.4f} "
                      f"zero {'in ' if v['settings']['zero']['inside'] else 'OUT'} "
                      f"est {'in ' if v['settings']['estimated']['inside'] else 'OUT'} "
                      f"twice {'in ' if v['settings']['twice']['inside'] else 'OUT'} changes {ch}")
        for name, s in verdicts.items():
            print("   ", name, s)
    if a.stage_c:
        result["stage_c"] = str(RS.STAGE_C.relative_to(ROOT))
    outfile.write_text(json.dumps(result, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
