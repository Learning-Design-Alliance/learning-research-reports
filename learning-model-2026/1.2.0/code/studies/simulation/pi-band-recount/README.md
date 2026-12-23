# The 22-of-27 headline under prediction-interval bands


**Asked.** learning-model-2026 says the calibrated release base reproduces 22 of the 27 tuned findings its
calibration scored. Under the inference stance's rule (i), a target that is "a study like these" from a random-effects
pool takes the prediction interval (SE^2 + tau^2) as its band, not the confidence interval of the pooled mean. How many
of the 27 are inside their band then, at tau^2 = 0, at the estimated tau^2 and at twice it, and which findings change?

**Design.** `pi_band_recount.py`'s docstring is the record: the rule, the sources and tau^2 for each pooled row, the
three settings, the pre-registered verdicts, the detection floor and what the registrant had seen. Registered on 4 Dec
2026 before the run (`out/feasibility.json`).

**Result (run 4 Dec 2026, after the registration commit 980692343; `out/recount.json`, floor `out/floor.json`).**

The floor passed. F1: the printed-quantity DerSimonian-Laird estimator recovered planted tau^2 within 1% on equal study
sizes (k 65 and 106; .005, .01, .02; 0 read as below .0003); on unequal sizes (60 to 600) it over-estimated by 7-12%,
which favours "inside" and is why the margins below are given. F2: the count rose by exactly 3 on the planted registry
and returned False for each of the four broken widenings.

| Registry | tau^2 = 0 (registered bands) | estimated tau^2 | twice it | I < 3 at 0 / est. / twice |
|---|---|---|---|---|
| v1.0.0 (LearnerSim 0119d088b9b6; the 1.0.0 paper's bands) | 22 of 27 | **25 of 27** | 25 of 27 | 26 / 27 / 27 |
| 1.1.0 (LearnerSim 90fe484c492e; after D0044-D0049) | 20 of 27 | **24 of 27** | 24 of 27 | 25 / 26 / 26 |

Verdicts, both registries: **PI RECOUNT v1.0.0: THE COUNT RISES UNDER PREDICTION-INTERVAL BANDS**; **PI RECOUNT 1.1.0:
THE COUNT RISES UNDER PREDICTION-INTERVAL BANDS**; **VAN YPEREN: ALL THREE GOAL CORRELATIONS INSIDE THEIR
PREDICTION-INTERVAL BANDS**; **ROBUST v1.0.0** and **ROBUST 1.1.0: THE SAME COUNT AT THE ESTIMATED TAU^2 AND AT TWICE
IT**.

**Amendment 1 result (run 6 Dec 2026, after the amendment commit e058fb332; `out/recount-1.1.0-base.json`).** The 1.1.0
release base's own readings (`studies/simulation/release-1-1-0-reread/out/stage-c-b1-1.1.0.json`), on its registry
(LearnerSim e136119901ab, scored bands identical to 90fe484c492e's; SM_slope newly scored, SINGLE).

| Registry | Readings | tau^2 = 0 (registered bands) | estimated tau^2 | twice it | I < 3 at 0 / est. / twice |
|---|---|---|---|---|---|
| 1.1.0-base (e136119901ab) | 1.1.0 base | 22 of 28 | **26 of 28** | 26 of 28 | 25 / 27 / 27 |

Verdicts: **PI RECOUNT 1.1.0-base: THE COUNT RISES UNDER PREDICTION-INTERVAL BANDS** (gain 4); **VAN YPEREN: ALL THREE
GOAL CORRELATIONS INSIDE THEIR PREDICTION-INTERVAL BANDS**; **ROBUST 1.1.0-base: THE SAME COUNT AT THE ESTIMATED TAU^2
AND AT TWICE IT**. Every change is out to in. The four that come in, each with the tau^2 at which it enters and the
estimate: BF1_context (-.106; Fang et al.'s pool, tau^2 .0233, band [-.522, .102]; enters at .0007), G1R_map (+.286;
.0083, [-.064, .316]; enters at .0051), G1R_pav (-.288; .0073, [-.317, .045]; enters at .0045, 61% of the estimate) and
RE1 (+.110; .0133, [-.062, .402]; enters at .0003). The two left outside are single studies, which take no tau^2 under
the primary rule: BF2_ratio (-.316 against [-.90, -.45], Guo et al. 2018) and V8E_r_effort_pre (+.313 against
[-.02, .22], Putwain et al. 2019). Under secondary S2 (a single study taking its metric family's field default)
V8E_r_effort_pre comes inside at the r-type tau^2 .01 ([-.128, .321]) and BF2_ratio, a ratio (default 0), does not:
27 of 28. S1 (the G1R bands replaced by
the education rows' own prediction intervals): all three inside at the estimate.

**Amendment 2 result (run 16 Dec 2026, after the amendment commit 9391805b6d; `out/recount-1.2.0-base.json`).** The
1.2.0 release base's readings (`studies/simulation/release-1-1-0-reread/out/stage-c-b1-1.2.0.json`, LearnerSim ba917a6:
1.1.0's switch set with V8E_PHI_U .976, D0076), on the same registry as Amendment 1.

| Registry | Readings | tau^2 = 0 (registered bands) | estimated tau^2 | twice it | I < 3 at 0 / est. / twice |
|---|---|---|---|---|---|
| 1.2.0-base (e136119901ab) | 1.2.0 base | 22 of 28 | **25 of 28** | 25 of 28 | 25 / 27 / 27 |

Verdicts: **PI RECOUNT 1.2.0-base: THE COUNT RISES UNDER PREDICTION-INTERVAL BANDS** (gain 3); **VAN YPEREN: ALL THREE
GOAL CORRELATIONS INSIDE THEIR PREDICTION-INTERVAL BANDS**; **ROBUST 1.2.0-base: THE SAME COUNT AT THE ESTIMATED TAU^2
AND AT TWICE IT**. The three that come in are pooled rows: G1R_map (+.282; tau^2 .0083, band [-.064, .316]), G1R_pav
(-.291; .0073, [-.317, .045]) and RE1 (+.118; .0133, [-.062, .402]). BF1_context, which came in under Amendment 1, is
inside at tau^2 = 0 on these readings (-.139 in [-.30, -.12]). Three single-study rows stay outside: BF2_ratio (-.420),
V8E_r_effort_pre (+.326 against [-.02, .22]) and V8E_r_value_pre (+.278 against [.168, .271], inside on the 1.1.0 base at
+.269). Under S2: 26 at the field default, 27 at twice it. Against Amendment 1 the count at tau^2 = 0 is the same (22)
and at the estimate one lower (25 against 26), because V8E_r_value_pre moved outside with D0076.

**Which findings change, and why.** Every change is out to in (+1); none moved the other way (asserted).
- G1R_map, G1R_pap, G1R_pav (both registries): their bands rest on Van Yperen et al.'s (2014) random-effects means for
  education; the pools' Q (394.47, 465.49 and 193.47 on 102, 105 and 64 df) give tau^2 .0083, .0136 and .0073 on Fisher
  z (tau .091, .117, .086), and the prediction-interval bands [-.064, .316], [-.141, .331] and [-.317, .045] hold the
  seed means +.230, +.014 and -.308. Each comes in at a tau^2 of .0010, .0003 and .0064 respectively. **G1R_pav is the
  narrow one**: it lies .0095 inside the lower edge, and comes in only above tau^2 .0064, 87% of the estimate. Under
  secondary S1 (the band replaced by the education row's own prediction interval, with nothing kept from the
  registered band's extra width) it misses by .006 at the estimate and comes in at twice it.
- RE1 (1.1.0 only): the 1.1.0 band [.12, .22] rests on Wu et al.'s (2021) childhood stratum of a random-effects pool
  with Q 874.78 on 60 df; tau^2 .0133 (tau .115) gives [-.062, .402]. The seed mean +.118 missed the registered lower
  edge by .002 (0.42 seed SE) and needs a tau^2 of only .00005.
- Stay out: V8E_r_value_pre (both; one study's band, Garon-Carrier et al. 2016 with Lepper et al. 2005 and TIMSS), H1_bottom
  (v1.0.0; one study), BF2_ratio and V8E_r_effort_pre (1.1.0; each one study since D0046). Rule (i) as registered
  widens only pooled rows. Under S2 (rule (i)'s last clause: a single study takes its literature's tau^2, here the
  field default), V8E_r_value_pre (both) and V8E_r_effort_pre (1.1.0) come in too: 26 of 27 on both registries;
  BF2_ratio (a ratio, default 0) and H1_bottom (a share, default 0) do not.

Per finding (class at each registry; tau^2 on the analysis scale; inside at 0 / estimated / twice; change at the
estimate against the registered band):

| Finding | Class (v1.0.0 / 1.1.0) | Seed mean | tau^2 est. | v1.0.0 band: 0 / est. / twice | change | 1.1.0 band: 0 / est. / twice | change |
|---|---|---|---|---|---|---|---|
| BF1_context | POOLED / POOLED | -0.1830 | 0.0233 | in / in / in | +0 | in / in / in | +0 |
| BF2_ratio | POOLED / SINGLE | -0.4395 | 0.0000 | in / in / in | +0 | out / out / out | +0 |
| DC4_near_minus_far | SINGLE / SINGLE | +0.0261 | 0.0000 | in / in / in | +0 | in / in / in | +0 |
| DV1_r_maths_verbal | POOLED / POOLED | +0.2136 | 0.0100 | in / in / in | +0 | in / in / in | +0 |
| G1R_map | POOLED / POOLED | +0.2299 | 0.0083 | out / in / in | +1 | out / in / in | +1 |
| G1R_pap | POOLED / POOLED | +0.0143 | 0.0136 | out / in / in | +1 | out / in / in | +1 |
| G1R_pav | POOLED / POOLED | -0.3079 | 0.0073 | out / in / in | +1 | out / in / in | +1 |
| G2_share | SINGLE / SINGLE | +0.0526 | 0.0000 | in / in / in | +0 | in / in / in | +0 |
| H1_bottom | SINGLE / SINGLE | +0.2076 | 0.0000 | out / out / out | +0 | in / in / in | +0 |
| H1_top | SINGLE / SINGLE | +0.2808 | 0.0000 | in / in / in | +0 | in / in / in | +0 |
| P13_summer_loss | SINGLE / SINGLE | +0.3021 | 0.0000 | in / in / in | +0 | in / in / in | +0 |
| P2-SC | ALREADY-PI / ALREADY-PI | +0.2428 | 0.0000 | in / in / in | +0 | in / in / in | +0 |
| P2_self_concept | ALREADY-PI / ALREADY-PI | +0.2357 | 0.0000 | in / in / in | +0 | in / in / in | +0 |
| RE1 | POOLED / POOLED | +0.1180 | 0.0133 | in / in / in | +0 | out / in / in | +1 |
| RE2 | POOLED / POOLED | +0.0821 | 0.0054 | in / in / in | +0 | in / in / in | +0 |
| RE4_r | SINGLE / SINGLE | +0.6095 | 0.0000 | in / in / in | +0 | in / in / in | +0 |
| S1_harvesters | SINGLE / SINGLE | +0.0222 | 0.0000 | in / in / in | +0 | in / in / in | +0 |
| V8E4_PF2_value_direct | SINGLE / SINGLE | +0.0372 | 0.0000 | in / in / in | +0 | in / in / in | +0 |
| V8E5_effort_on_value_given_sc | SINGLE / SINGLE | +0.2804 | 0.0000 | in / in / in | +0 | in / in / in | +0 |
| V8E_C2_class_support | SINGLE / SINGLE | +0.4781 | 0.0000 | in / in / in | +0 | in / in / in | +0 |
| V8E_ach_to_value | SINGLE / SINGLE | +0.0970 | 0.0000 | in / in / in | +0 | in / in / in | +0 |
| V8E_r_P_value_within_a70 | SINGLE / SINGLE | +0.2664 | 0.0000 | in / in / in | +0 | in / in / in | +0 |
| V8E_r_effort_pre | POOLED / SINGLE | +0.3018 | 0.0100 / 0.0000 | in / in / in | +0 | out / out / out | +0 |
| V8E_r_value_beta | SINGLE / SINGLE | +0.6567 | 0.0000 | in / in / in | +0 | in / in / in | +0 |
| V8E_r_value_pre | SINGLE / SINGLE | +0.3084 | 0.0000 | out / out / out | +0 | out / out / out | +0 |
| V8E_stab_value | SINGLE / SINGLE | +0.6336 | 0.0000 | in / in / in | +0 | in / in / in | +0 |
| V8F_EY4_within_r | SINGLE / SINGLE | +0.3856 | 0.0000 | in / in / in | +0 | in / in / in | +0 |

**Reading.** The registered bands of pooled findings are confidence intervals of the pooled mean (or a judgement width
around one), and the simulated cohort is one study, so they were too narrow by the between-study variance. Three of
the 1.0.0 paper's five misses, and four of the seven under the 1.1.0 bands, were misses of a mean's interval, not of
what one more study would show. The two that remain on the 1.0.0 registry (H1_bottom, V8E_r_value_pre) and the three
on the 1.1.0 registry (V8E_r_value_pre, V8E_r_effort_pre, BF2_ratio) rest on single studies.

**Limits.** tau^2 for the pooled rows assumes equal within-study variances (F1: 7-12% high when study sizes vary, which
favours inside; only G1R_pav is within that of its edge). Van Yperen's education-row Q are random-effects weighted and
were not used; the whole pool's Q stands in for the education subgroup's heterogeneity. DV1 and (v1.0.0)
V8E_r_effort_pre take the field default, but both are inside at every setting. The seed mean is compared with a band,
as stage C did; implausibility (S3, no model discrepancy) is reported beside it.
