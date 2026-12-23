# D0033 The V1 registries are made whole: the pinned-file fixes, the wiki-reference field, four clauses graded

Its cross-family grades of G2_heavy_ts.size and P8_pre_post_dis.size are replaced by [D0034](D0034-cross-family-grades-on-full-text.md) (the same grades, read on the full text).

Recorded 27 Nov 2026. Decided by the maintainer (David) on 26 Nov 2026, as one decision for every edit to a pinned
file the V1 freeze needed once the release fingerprints had run. No setting, default, switch or band changes; the release
base is unchanged.

**Why.** On a clean checkout of this repository three registry checks failed or could not run: the mechanism registry
(34 problems), the target registry (a crash: a scorer rebuilt its harm reference at import from per-seed runs this
repository does not hold) and the generated subsystem table (2 MB, over the name check's size limit). Each hid what it
checks.

**Decision.**
- `model/mechanisms.yaml`: the isolation fields are rewritten by `subsystems.py --write-yaml`; five records'
  performance and focus are recomputed (`mechanisms_registry.py --compute`); the within-day change records that D0012
  put `WD_CLOCK` in the base and cites D0012. The C1 drafts and the design note its records cite are published, with
  product passages, ledger ids and private paths replaced.
- One place, `score.ensure_harm_reference_file`, rebuilds a harm reference from the per-seed base runs when they are
  present and otherwise reads the committed reference they built; the four registered scorers call it. The four
  references, and flight 1's frozen gated-row registration, are committed.
- CI regenerates `out/ledger/subsystems.json` (ignored) and runs `mechanisms_registry.py --check`.
- Targets: `P8_pre_post_dis` gets its registry entry and `P8_pre_post` is retired to diagnostic (D0030); `G2_heavy_ts`
  gets its missing fields and age record (D0031). Both are band-review edits by `tools/check_band_review.py`'s rule; the
  bands themselves are unchanged.
- **The reference field.** Every sourced entry carries `wiki:`, as the field's check (`tools/check_wiki_refs.py`) reads
  it: `{pending: ingest}` (223), `{pending: unpublished}` (31) or `{simulator_doc: model/SOURCE-MODEL-PARAMETERS.md#...}`
  (19), each keeping its own citation beside it as a redundancy. Decision records keep their citations. The check stays
  report-only until the learning-wiki records exist; it then runs `--strict` (a one-line change, recorded then).
- **Four clauses graded blind** (`reviews/2026-11-27-blind-grades-{A,B}.yaml`, two Claude graders;
  `reviews/2026-11-27-cross-family-grader-v1-freeze.yaml`, an OpenAI grader), reconciled by PLAYBOOK 4.4 as written:

  | clause | grades | in force | role |
  |---|---|---|---|
  | G2_heavy_ts.size | hazy, hazy, hazy | hazy | report-only |
  | P8_pre_post_dis.size | soft, soft (both naming haze codes, so hazy), hazy | hazy | report-only |
  | IAFM_delta_positive.dir | firm, firm, soft | soft (one step apart: the weaker) | fit-band |
  | IAFM_theta_below_mastery.dir | firm, firm, soft naming AGE (so hazy) | contested | carry-both |

  The IAFM grades of 5 Nov are superseded: they rested on a registration exception that only the earlier history
  could show. The cross-family grader's text of the Baker paper and of the NWEA report stopped before their results
  tables (the grading tool trims long texts), so its two size grades rest on partial text. Both clauses are hazy on the
  other graders' grades alone, so the outcome does not depend on them.

**What follows.** None of the four now counts as an acceptance test. The held-out read on the final base
(`out/discrimination-v2/heldout-v4.md`) is unchanged as a reading; G2_heavy_ts's pass and the IAFM keys are read as
report-only or fit-band evidence, and the disclosures say so (section 42).

**Checks.** `mechanisms_registry --check` 0 problems (and its mutation tests); `target_registry --check` 0;
`constants_registry --check` 0; `check_wiki_refs` 0 broken; `issue_list --check` current; name check clean.
