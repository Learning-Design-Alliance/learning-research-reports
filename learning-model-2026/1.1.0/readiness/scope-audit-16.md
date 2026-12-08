# Scope audit 16: learning-model-2026 1.1.0

An independent agent with no part in the analyses, the draft, the release, any correction pass or the earlier audits
wrote this audit on 2026-12-07. It was run at cbfb4485fc27eab58b18c78de6f1c84a33a2d380 (`origin/main`) on the branch
`audit-16-learning-model-2026`. `git merge-base --is-ancestor` holds for c40854a8f8 (the last headline correction,
named in `readiness.yaml` `cooling_off`), for 044a6eab5d and 53ed9b2223 (corrections 20), and for f543788052 (scope
audit 15's commit).

**Scope.** A narrow verification audit of `corrections-20.md` against `scope-audit-15.md` (F1, N1-N6): the diff
`f543788052..HEAD` restricted to the release folder, `research/readiness/learning-model-2026/`,
`board/package-sources/consolidation-first-registration.py` (and its README row) and the report; and a check that the
article's headline text did not change. An OPEN finding is text or a file that is wrong, unsupported or misleading. A
wording issue is a note.

## What was checked, and how

| Check | Result |
|---|---|
| Diff in scope | In the release folder: `code-manifest.txt` (the consolidation comment and the `<-` mapping), `code/SHA256SUMS` (one line), the packaged `consolidation.py`, `REPRODUCE.md` (one paragraph). Readiness folder: `corrections-20.md`, `scope-audit-15.md`, `readiness.yaml` (scope audit 15 recorded, corrections 20 listed, `cooling_off` untouched), and `literature.md` (cbfb4485fc: Walton et al. 2023 now cited by its article DOI 10.1126/science.ade4420, the erratum 10.1126/science.ads9718 separately; both checked against Crossref, title, first author and year agree, both registered in `data/articles.json`). Report: `research/reports/learning-model-2026/index.html`, two lines (the inputs digest and the embedded reproduce bundle). |
| Headline text | `git diff --quiet f543788052..HEAD -- research/article/` holds: no article changed, so the Abstract, the answers to the research questions and the Conclusion are as scope audit 15 read them. `1.1.0.yaml` and `1.0.0.yaml` are also unchanged in the range. Corrections 20's "not a headline correction" is accurate. |
| (1) Packaged script = f1e20e17e9 | `cmp` of `code/studies/simulation/consolidation/consolidation.py` with `git show f1e20e17e9:studies/simulation/consolidation/consolidation.py`: identical; `board/package-sources/consolidation-first-registration.py` is identical too. SHA-256 13411c4650b19130908857da0d7df2779f61ba04ac4eae40f372adf790e35dfd, which is corrections 20's 13411c46...5dfd and the new `SHA256SUMS` line. No occurrence of AMENDMENT/Amendment, 53161439a2, 0925a6d313, formal-screen, 531a473, seeds 470-481 or `consolidation-a1`. |
| The script wrote the shipped JSON | The script is unchanged from f1e20e17e9 through 3dee0cb2e8 (the commit that wrote `out/consolidation.json`; it touched README, JSON and `targets_check.py`, not the script) and through 05bf84027b; the amendment arrived in 01446aadd4, f0939e2589 and 755863a510. The packaged script's `READ_SEEDS` (456-465), `BAND_SEEDS` (`READ_SEEDS[:8]`), `EXPECT_SIM = "e412139"` and `report` writing `out/consolidation.json` match the JSON's `seeds` (456-465), `band_seeds` (456-463) and `tree` (e41213932d...). The packaged JSON is byte-identical to the repository's. |
| (2) Release file's `consolidation` analysis | `code.commit` f1e20e17e9682738d150621d587b8c2f2a89adc1; `environment.detail`: registered before seeds 456-465, LearnerSim branch `consolidation` at e412139 for arm BASE, "`python3 consolidation.py report` wrote out/consolidation.json". All match the packaged script and the JSON. See N1. |
| Packaged README, manifest, Table 9 | The README's notice (the new reading is "not part of learning-model-2026 1.1.0, and it is not in this record") and "Registered at f1e20e17e9 and read on fresh seeds 456-465" are now true of what ships. The manifest comment names #445 and #446 and says the script ships as first registered. The article's Table 9 row names `code/studies/simulation/consolidation/consolidation.py`, arm BASE: consistent. |
| (3) `package_code.py --check` | "code package for learning-model-2026 is current (199 files)". |
| (4) `patent_gate.py --stamps` | Exit 0, "577 of 577 research/ files stamped" before this file was added; the "changed after lift" lines all concern learning-graph-budget-2026 records, which the check reports and allows. Re-run after stamping this file: see the end. |
| (5) Report current | `render_report.py --release learning-model-2026 --check`: "report ... is current". `readiness.py --release learning-model-2026`: `report_current` and every other build check pass; it lists two open items: `scope_audit: 1 open findings` (scope audit 15's, which this audit replaces once recorded) and `cooling_off: reproduction (2026-12-04) predates the last headline correction (2026-12-07); re-run it`. Two specialist reviews are listed as post-publication. READINESS FAILS (2 open) at this commit. |
| (6) N1 | "Not changed": accurate. The Abstract is unchanged, and the sentence is true as written; Section 5.2 gives all fourteen unscored tuned targets. |
| N2 | Accurate: the manifest comment now reads "before LearnerSim #445 and #446 fixed the switch's rules". |
| N3 | Accurate: `limitations` is unchanged and still gives "falls by 0.051 after a gap of 60 days or more against 0.109" without "on spent seeds"; the article and `change_note` carry it, as scope audit 15 found. |
| N4 | Accurate: nothing changed, as stated. |
| N5 | Accurate. The new `REPRODUCE.md` sentence is true: matching each table row's cost (seconds mapped to `quick`) against `reproduce.py --list` for all 18 steps gives no difference (8 quick, 3 minutes, 7 hours). |
| N6 | Accurate: resolved with F1, by the identity check in (1). |
| Sealed values, private paths, embargo wording | `sealed.py scan`: 0 hits on the packaged script, `corrections-20.md`, `code-manifest.txt`, `REPRODUCE.md` and `board/package-sources/README.md`. No local paths or credentials in the packaged script. `patent_gate.NOTICE` matches none of the packaged script, the manifest or `REPRODUCE.md`. |

## Findings

None open. Scope audit 15's F1 is resolved: the package ships the script that wrote the shipped
`out/consolidation.json`, byte for byte, and the release file, README, manifest and Table 9 all describe that version.

## Notes (not counted)

- N1. The release file's `consolidation` `environment.detail` still says the other arms "were read before LearnerSim
  #445 fixed the switch's rules", where the manifest, README, article and `change_note` now name #445 and #446. It is
  true as written (the arms were read before both), so it is a note; it could name #446 at the next edit of the release
  file.
- N2. `readiness.py` still fails on `cooling_off`: the last reproduction (2026-12-04) predates the headline
  correction c40854a8f8. A reproduction on a commit containing it is still needed before the gate can pass. This is the
  gate's state, not a defect in corrections 20.

## Exposure during this audit

None. The release file was read with `shared/sealed.py redact --key-lines-only`; of `out/consolidation.json` only the
keys `tree`, `seeds` and `band_seeds` were printed. No sealed key, value or band was seen.

Open findings: 0.

scope_audit: {date: 2026-12-07, by: agent, report: scope-audit-16.md, open_findings: 0, audited_commit: cbfb4485fc27eab58b18c78de6f1c84a33a2d380}
