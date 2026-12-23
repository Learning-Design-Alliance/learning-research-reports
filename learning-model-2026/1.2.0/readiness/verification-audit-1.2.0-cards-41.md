# Verification audit 1.2.0, cards 41: the recheck of audit 40

Audited commit: 673b45f587a0fa514710777d95b573e878b43f0a, compared with dd723b42ecef2295b412e8af27d33e964ec82886. Date: 2026-12-23. Auditor: the agent that wrote audits 33 to 40, with no part in the work. Nothing was fixed here.

**Result: scope 0 open, claims 0 open. P2 of audit 40 is closed.**

## What was checked

1. **P2 is closed.** Section 7.5's list names F-attribution, and describes it rightly.
2. **The sentence about the list is true as worded.** It now says that the analyses found in a search are listed and that the list may not be complete. "Their code will follow" is a promise for a later version. It fits F-intervention-effects and F-attribution too: the terms of both sets of experiments say that code may be shared, and the program's queue holds the task for all fourteen, those two by name. No other sentence in the article, the release file, `REPRODUCE.md`, the manifest or the claims says or implies that the list is complete.
3. **"No result, setting or default of this release rests on these data" is right.** No claim, card audit, release-file entry or observation record names these experiments, and `model/findings.yaml` ties neither entry to a mechanism, a target or the estimator. `mechanisms.yaml` mentions one reading of them, in a note on a rival form. That is why the new wording is more exact than "not used".
4. **The corrections file.** It says fourteen, and its table has fourteen rows. The approval note now says "other analyses", in agreement with the article.
5. **Nothing else moved.** In the release's files only these two passages of the article, and the same passages of the report, differ. The release file, `REPRODUCE.md`, the manifest, the package's checksums, the claims, the protocols and the observation records are unchanged. `readiness.yaml` records audit 40.
6. **The checks.** The code package and the report are current, and the stamps and the patent gate pass. The readiness gate fails on one item, audit 40's finding as recorded, which this audit replaces.

No further unnamed analysis was found. The notes of audits 38 to 40 for the next version stand.
