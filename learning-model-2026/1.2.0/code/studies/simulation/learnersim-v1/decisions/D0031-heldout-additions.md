# D0031 Held-out additions for the release fingerprints: a time-sampled gaming statistic, PS1_spin, TK_trap's source

Recorded 26 Nov 2026, in the final calibration pass, before any run of the final base reads the keys below. Proposed in
the audit of the eight ablation arms that had no fingerprint (25 Nov 2026) and decided for this pass by the programme's
decision of 25 Nov 2026. No model setting, no existing band and no fast target changes; the release base is unchanged
(ee7be3200aeb46cd).

**[sealed] A time-sampled gaming statistic, held out (`G2_heavy_ts`).** The model's `G2_heavy` counts every attempt over a
year; its source, Baker, Corbett, Koedinger & Wagner (2004, CHI 2004, pp. 383-390, doi 10.1145/985692.985741), observed
each student about 8 times (563 observations, 8.0 a student; 20-second windows over two class periods; p. 385) and
counted 8 of 70 students (11%) gaming "more than 10% of the time" (p. 387). `patterns.g2_time_sampled` reads the model
as the source sampled it: per learner with maths attempts in year 2, one pair of consecutive days with maths attempts
is drawn and 8 of the learner's attempts on those days are drawn uniformly (with replacement when fewer than 8); a
window is gaming when its attempt is a gaming attempt; `G2_heavy_ts` is the share of learners with gaming in more than
10% of their 8 windows. It draws from its own fixed stream, so no other statistic moves. Band: the Wilson 95% interval on
8 of 70, computed in `targets.py` from the printed counts: [.0591, .2096]. Role held-out (nothing was fitted to it:
GAME_BASE was fitted to `G2_share`), age OFF (the source's students were about 12 to 14). `G2_heavy` stays diagnostic.
Disclosed: one attempt stands for a 20-second window; with exactly 8 windows "more than 10%" and "at least once"
coincide here, unlike the source's 11% and 24%; and the prevalence of the behaviour an arm switches off shows that the
switch took, a weaker fingerprint than a consequence such as `G2_partial`.

**2. PS1 and PS2 are not read jointly; `PS1_spin` is held out.** The earlier doubt was algebra on one population: in
the skill-builder readout every pair ends as quit (q), mastered (m, m10) or wheel-spinning (w), and PS2's bands with
PS1's force a fifth of pairs to master exactly on the tenth attempt. The two bands come from different tutors and
denominators, now both read in full: Zhang et al. (2019, EDM 2019, ERIC ED594575), section 2.1.1 (p. 3), wheel-spinning
6.6%, 0.56% and 10.2% of (student, KC) pairs in two MATHia algebra sections and a geometry tutor, the share moving by a
factor of 2-4 with the operationalisation (section 2.1.2); Kai et al. (2018, JEDM 10(1)), ASSISTments skill-builder
student-problem-set pairs, whose printed 12.3% cannot be its stated definition (the registry's arithmetic). Three shares
of different systems are not constraints on one population, so the joint infeasibility is not evidence against the
model. Settled: `PS1_spin` is read alone against its band [.005, .12] (unchanged: the range of the three-in-a-row
figures), role held-out (nothing was fitted to it; it is the only sourced statistic the no_error_run_quit arm moves
alone), read level FULL; `PS2_quit` and `PS2_share` stay in doubt, now for Kai's printed inconsistency. Both new held-out
keys get their detection floor from the fingerprint run (`model/discrimination_v2.py`'s floor on the base runs).

**[sealed] TK_trap's source raised to the full read.** Sadler, Sonnert, Coyle, Cook-Smith & Miller (2013, AERJ 50(5),
1020-1049), read in full: Table 2 (p. 1034), Table 3 (p. 1037; teacher subject-matter knowledge with knowledge of
misconceptions, main effect .047, SE .051; its interaction with reading and maths score .140, SE .055, p .011), text p.
1038 and Figure 2: the advantage is significant for students with high reading and maths scores only. The sign band
(> 0) is unchanged; the moderation is in the entry's estimand as a disclosure.

**Checks.** `target_uncertainty.py --check`: 152 targets, 0 problems. Fast tier, reference regenerated (this pass's
approval): it gains exactly one statistic (`G2_heavy_ts`) and no other changes; RULE, BASE, IDENTITY (380 of 380 exact),
PLANTS, TARGETS 43 of 43 pass.
