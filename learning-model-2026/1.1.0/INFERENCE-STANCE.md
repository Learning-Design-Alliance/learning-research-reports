# Inference stance: Bayes-linear inference, frequentist calibration

*The inference stance of the programme behind LearnerSim, adopted on 4 December 2026 and shipped with release
learning-model-2026 1.1.0, whose article it governs. The last section says where the article and the release apply
it.*

## The stance

The whole-learner simulator is fitted by Bayes-linear history matching: what is believed about a target and about the
model's error is stated as means and variances, and a setting is ruled out when its implausibility exceeds 3 (Craig,
Goldstein, Seheult & Smith, 1997; Goldstein & Wooff, 2007; Vernon, Goldstein & Bower, 2010). The cut of 3 rests on the
three-sigma rule for unimodal distributions (Pukelsheim, 1994). The machinery that does this is then checked by
frequentist calibration: planted effects must be found by detection floors, emulators must reach a held-out R² of at
least .70 and a coverage of at least .85, and held-out targets that no fitting choice could have depended on are scored
once, at the end. This is calibrated Bayes: state uncertainty as belief, then check that the procedure built on that
belief behaves as claimed over repetitions (Box, 1980; Rubin, 1984). The two vocabularies have separate jobs, and the
rules below keep each to its own.

The implausibility of target *k* at setting *x* is
*I*ₖ(*x*) = |*z*ₖ − E[*f*ₖ(*x*)]| / √(*V*band,k + *V*disc,k + *V*em,k(*x*) + *V*seed,k/*n*), where *z*ₖ is the
target's value, E[*f*ₖ(*x*)] the model's expected output, *V*band,k the variance the band states, *V*disc,k the
allowance for the model's structural error, *V*em,k(*x*) the emulator's variance and *V*seed,k/*n* the variance of a
mean over *n* simulation seeds. It is read as the second-largest over groups of tied targets and cut at 3.0.

## Rules

**(i) From a source's interval to a band.** A band states the uncertainty about the value the simulator should
reproduce. Which interval that is depends on what the target is.
- *The target is the population mean the source estimates* (a pooled effect, a well-sampled correlation): the
  printed 95% confidence interval is the band, and *V*band = (half-width / 1.96)². This is an implicit flat prior
  on that mean, acceptable only when the source is the best estimate of the same quantity.
- *The target is "a study like these"* (the simulator runs one cohort under one design, as one more study would):
  the band is the prediction interval, which carries the between-study variance τ²: *V*band = SE² + τ²
  (Higgins, Thompson & Spiegelhalter, 2009). A random-effects confidence interval does **not** hold heterogeneity;
  it is about the mean. Where τ² is printed, it is used. Where only Q and df are printed, τ² is derived by the
  DerSimonian-Laird moment estimator, and the record says so (Guskey & Pigott, 1988: Q 759.50 on 77 df means a
  prediction interval far wider than the confidence interval). Where neither is printed, the pre-stated field
  default for the metric family is added, and the verdict is reported at 0 and at twice the default. A single study
  inside a heterogeneous literature takes the literature's τ² too.
- *Asymmetric interval* (a back-transformed correlation, a ratio, a share): the two half-widths are carried as two
  variances, one on each side of the center, and the band is centered on the printed estimate, not the interval's
  midpoint.
- *Inconsistent interval* (a printed bracket that excludes its own estimate, as Sinha & Kapur, 2021, print for
  grades 2-5): it is not a confidence interval and gives no variance. The target is a sign, or is rebuilt from the
  source's own standard error, and the record says which.
- Every band record states which case it is (confidence interval of the mean, prediction interval, asymmetric, sign
  only) and what its variance already holds (sampling, heterogeneity, measurement, transport), so that nothing is
  added twice or left out.

**(ii) One reachability rule.** Every verdict that a model, setting, configuration or contrast can or cannot reproduce
a band, in any study, uses the implausibility above with the same variance components and the same cut. Interval
overlap (a 4-seed *t*(3) interval touching a band), a point inside a band, and an interval lying inside a band are
different rules and are not used for reachability. Where seeds rather than an emulator give the model side, *V*em is
0 and *V*seed/*n* is the seed term. A target can only rule out what its band excludes at the cut: if a zero effect has
an implausibility below 3, the target cannot tell "no effect" from the source, and it says so beside its verdict
("uninformative about the effect at the cut"). Whether a point mean lies inside a band may still be reported, as a
description.

**(iii) Region and rival shares are descriptions.** The share of candidate settings not ruled out, and the share of
that region with a rival switched on, depend on the candidate design (the ranges, how often the design switches the
rival on, the grid). They describe the non-implausible set under that design. They are never written as support,
probability, credence, "near-exclusion" or "favored", and a decision rule that sets a threshold on one is labeled as
relative to the design. The statements that carry evidential weight are existence statements: a rival is reachable
(some non-implausible setting has it on) or it is not. The rival scorer's normalized average likelihood over each
family's chosen grid is a relative fit score under stated assumptions (no structural error, independent findings, a
chosen grid), not the probability that a form is true. Wording that implies otherwise is corrected.

**(iv) Held-out targets protect against selection.** A held-out target can test the model only if no choice that
shaped the model could have depended on it. So an exposure is judged by the choices it could have influenced, not by
whether a value was seen: a value never seen by anyone that gated every change to the model is a fitted statistic; a
band seen by someone who made no fitting, band or selection choice afterwards is a disclosure. Every recorded exposure
lists the choices the exposed party made or could have made after it, and the verdict on each (could not steer, could
steer, did steer). Reading held-out values stays forbidden, as the mechanism that makes this checkable.

**(v) Where frequentist tools stay.** Empirical studies of real data keep permutation tests, deranged controls,
bootstrap intervals and equivalence bounds: there the question is about a sampling process, and those controls are
frequentist by design. Detection floors, emulator coverage and held-out R², the rates at which planted truths are
recovered, and the final scoring of held-out targets stay frequentist: they check how the Bayes-linear procedure
performs over repetitions, which is what calibrated Bayes asks of it. A seed-based interval may describe a simulated
contrast; it does not decide reachability.

**(vi) Proxy targets.** A proxy, a source outcome that stands in for the one the simulator reads out, may be fitted
only when the source's outcome is measured the same way as the simulator's readout and the only gap is the contrast or
the construct. Its record names the construct, what it stands in for, why it is the closest available, how the
simulator produces it, how it was transported, and the measurement that is wanted instead, and its band carries a
transport variance: a variance component for "measured something nearby". A proxy never supports a finding alone, and
every reading is rerun without proxies. A proxy whose threshold had to be invented does not qualify and is reported
only.

**The end point.** Where no deeper review or calculation can narrow a target, the programme says so and names the
experiment that would. Those named experiments, with the targets that are reported but not scored, form the list of
wanted experiments.

## In this release

The article of learning-model-2026 1.1.0 applies the stance in three places.

- **Rule (i).** The tuned findings scored on the version 1 base are read against prediction intervals as well as
  against their registered bands, in a recount registered before it was run (`code/studies/simulation/pi-band-recount/`).
  τ² is derived by DerSimonian-Laird from the printed Q and df where the source prints them, and set to the field
  default (.01 for correlations, .04 for standardized mean differences, 0 for shares and ratios) and to twice it where
  neither is printed. The article reports the count at each setting and names every finding that changes.
- **Rule (iii).** The share of the settings kept by the calibration's screen and the rival scorer's output are
  described as a share of a design and as a relative fit score, not as probabilities, and the article says which
  verdicts each way of turning a band into a variance decides.
- **Rules (ii) and (iv).** Beside the count of scored targets inside their bands, the article reports whether each is
  within the implausibility cutoff on the base, and it states the use of held-out targets in version 1 by the choices
  each could have influenced.

Version 1's calibration (Section 4 of the article) used the registered bands and is reported as it ran. The article
does not refit the model under the stance; it reports what the stance changes in the reading.

## References

- Box, G. E. P. (1980). Sampling and Bayes' inference in scientific modelling and robustness. *Journal of the Royal
  Statistical Society. Series A (General), 143*(4), 383-430. <https://doi.org/10.2307/2982063>
- Craig, P. S., Goldstein, M., Seheult, A. H., & Smith, J. A. (1997). Pressure matching for hydrocarbon reservoirs: A
  case study in the use of Bayes linear strategies for large computer experiments. In C. Gatsonis, J. S. Hodges,
  R. E. Kass, R. McCulloch, P. Rossi, & N. D. Singpurwalla (Eds.), *Case studies in Bayesian statistics* (Vol. 3,
  pp. 37-93). Springer. <https://doi.org/10.1007/978-1-4612-2290-3_2>
- DerSimonian, R., & Laird, N. (1986). Meta-analysis in clinical trials. *Controlled Clinical Trials, 7*(3),
  177-188. <https://doi.org/10.1016/0197-2456(86)90046-2>
- Goldstein, M., & Wooff, D. (2007). *Bayes linear statistics: Theory and methods*. Wiley.
  <https://doi.org/10.1002/9780470065662>
- Guskey, T. R., & Pigott, T. D. (1988). Research on group-based mastery learning programs: A meta-analysis.
  *The Journal of Educational Research, 81*(4), 197-216. <https://doi.org/10.1080/00220671.1988.10885824>
- Higgins, J. P. T., Thompson, S. G., & Spiegelhalter, D. J. (2009). A re-evaluation of random-effects meta-analysis.
  *Journal of the Royal Statistical Society Series A: Statistics in Society, 172*(1), 137-159.
  <https://doi.org/10.1111/j.1467-985X.2008.00552.x>
- Pukelsheim, F. (1994). The three sigma rule. *The American Statistician, 48*(2), 88-91.
  <https://doi.org/10.1080/00031305.1994.10476030>
- Rubin, D. B. (1984). Bayesianly justifiable and relevant frequency calculations for the applied statistician.
  *The Annals of Statistics, 12*(4), 1151-1172. <https://doi.org/10.1214/aos/1176346785>
- Sinha, T., & Kapur, M. (2021). When problem solving followed by instruction works: Evidence for productive failure.
  *Review of Educational Research, 91*(5), 761-798. <https://doi.org/10.3102/00346543211019105>
- Vernon, I., Goldstein, M., & Bower, R. G. (2010). Galaxy formation: A Bayesian uncertainty analysis. *Bayesian
  Analysis, 5*(4), 619-669. <https://doi.org/10.1214/10-BA524>
