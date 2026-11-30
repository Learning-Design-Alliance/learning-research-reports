# D0034 The cross-family grades of two clauses are re-read on the full text

Recorded 27 Nov 2026, at the maintainer's request (David, 27 Nov: fix the grader issue). Replaces D0033's statement
that the cross-family grader's grades of G2_heavy_ts.size and P8_pre_post_dis.size rest on partial text. No grade in
force, role, band or setting changes.

**The fault.** The cross-family grading tool cuts a long text to its budget. It kept the passages around every
locator in text order until the budget ran out, so the NWEA report's list of tables used it all and Table 7.10 (the
fall-spring correlations) and Table 7.7 (the reliabilities) never reached the judge; and a paper with no "p. N"
markers in its text kept only its first 12,000 characters, so Baker et al. (2004) lost its Results.

**The fix** (in the programme's grading tool): a locator's passages are ranked by how numeric they are, so a table
beats its line in a list of tables, and a contents entry scores nothing; Method, Results and Discussion headings are
found as section names; any budget left is filled with the text in order; a cut text says so in its first line; and a
saved open copy answers for a DOI no other route serves, so the paper counts as read.

**The re-read** (`reviews/2026-11-27-cross-family-grader-v1-freeze-rerun.yaml`, the same model, read FULL): G2_heavy_ts.size
hazy (N, AGE: 8 of 70 students aged about 12 to 14, no printed interval), P8_pre_post_dis.size hazy (N: the
corrected correlation is computed, about .890-.922 for grades 3-5, with no interval and one school year). The same
grades as before, now on the evidence. The rows are grader C2 in each clause; the partial-text rows stay, superseded.
