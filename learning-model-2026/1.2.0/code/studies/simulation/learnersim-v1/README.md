# LearnerSim version 1: the cited files, at their commits

**Asked.** The version 1 release of the learning model (release `learning-model-2026`, article
`research/article/an-open-learning-model-specification.md`) prints numbers read from the public simulator repository,
LearnerSim (<https://github.com/Learning-Design-Alliance/LearnerSim>). Which files are they, at which
commits, and can the release's code package, provenance files and notebooks read them?

**Done.** `snapshot.py build` copies 86 files, byte for byte, from LearnerSim at one commit, 320fc29 since version 1.2.0 (7741750 on 19 Dec, cd94c79 on 18 Dec, and 254685d, ba917a6 and fbd6e02 earlier on 16 Dec 2026) and 0119d08 before it (David, 28 Nov
2026: everything pinned at one commit; repinned on 29 Nov 2026 from c79d80f, the v1.0.0 tag of the development
repository, which is not public, to f95eea9, the commit that first published LearnerSim; repinned on 30 Nov 2026 to
0119d08). Between f95eea9 and 0119d08 one copied file changed, `model/emulator/emulator_v6.py`: the world ensemble's
`freeze` stage now copies its 22 files from LearnerSim's own working tree instead of `git show` at a development
commit LearnerSim does not hold, so the ensemble runs from LearnerSim alone. The rest of that range changes only
LearnerSim's site, its explorer's styling and navigation, and README prose, which V1 does not pin (David, 30 Nov 2026);
the explorer's data block is identical at both commits. `snapshot.py verify` checks every copy against it (it needs a
clone of LearnerSim; `LS_DIR`, default `../LearnerSim`). Nothing is edited. Eleven of the copies differ between c79d80f
and f95eea9, where numbers and pointers of studies not yet published were removed: nine in prose only (the registries'
source notes in `model/mechanisms.yaml` and `model/targets*.yaml`, the appendix's checksum of `model/mechanisms.yaml`
and its two rows quoting that prose, the disclosures draft, `checks/EQUIVALENCE.md`, the flights' README and
`model/flights/compare_aggregate.py`'s comments), `model/reflight_split.py`, whose self-test's golden set has a
synthetic id in place of one corpus id, and `model/flights/flight2_secondaries.py`, which no longer carries the two
rivals the release leaves out; no count or value the article prints changed.

**Repinned for version 1.2.0 (15 Dec 2026).** Every file is now copied at 8bef95a, the LearnerSim commit at which the
code for 1.2.0 was frozen (the merge of LearnerSim #522; the `v1.2.0` tag carries this code with its changelog and the
Lean specification's cut-over). 27 of the 86 copies change between 0119d08 and 8bef95a: the registries
(`model/mechanisms.yaml`, `constants.yaml`, `targets*.yaml` and their checkers), `model/world.py`, `model/estimator.py`,
`model/release_base.py`, `model/flight.yaml`, `model/code_anchors.yaml`, three decision records, `checks/EQUIVALENCE.md`,
the disclosures draft, the process-model appendix and its generator, `model/diag/final_calibration.py` and
`stage-c.md`, and the discrimination audit's script and outputs (`model/discrimination_v2.py`, `result-v4.json`,
`heldout-v4.*`), which LearnerSim re-ran on the 1.1.0 release base with held-out values sealed at write time
(Amendment 5). The other outputs (the final calibration's stage files, the rival sort, the design advice, the world
ensemble) are unchanged. At 8bef95a the registries hold 31 process-model records, 624 settings (judgement 310,
structural 201, fitted 69, sourced 44) and 161 targets; the release base is 1.1.0's (digest c6e49e9e1f3fa037). Version
1.2.0's article prints no number from the copies that changed apart from the settings counts; the readings made on
version 1's base that versions 1.0.0 and 1.1.0 print from these outputs are reproduced from those versions' code
packages, which hold the copies at 0119d08.

**Repinned to LearnerSim's release branch (15 Dec 2026, corrections-24).** Reproduction 9 (F1) found that
`model/release/component_appendix.py --check` fails at 8bef95a: the appendix was last built at 5c03edf, before
ANX_DEMAND (4fc3791) and ATL_GROWTH (4a32eeb) changed `world.py`, `mechanisms.yaml` and `constants.yaml`. It was
rebuilt on LearnerSim's release branch `release-1.2.0` (PR #530, based on 8bef95a), and every file is now copied at
that branch's head, fbd6e02: the code freeze plus the release notes, the Lean specification's cut-over and the rebuilt
appendix. Of the 86 copies only `model/out/release/component-appendix.md` changes (its three input hashes, the `Code`
rows' line ranges of 26 records and ATL_GROWTH's rival row); no count or value the article prints changes. The code is
8bef95a's: nothing in `model/` other than the appendix differs between the two commits.

**Repinned to the release branch with `dev` merged (16 Dec 2026, corrections-1.2.0-cards-12).** The maintainer asked
that 1.2.0 take every correction found before its release, so LearnerSim's `dev` (8c8c713) was merged into the release
branch at ba917a6, and every file is now copied there. Eight of the 86 copies change between fbd6e02 and ba917a6:
`model/world.py` and `model/constants.yaml` (decision D0076: `V8E_PHI_U` .975 -> .976, the source's .41^(1/36) = .97554
rounded once, where .975 had been rounded twice; and `G9_T1`'s role, sourced -> fitted), `model/estimator.py` (four
options off by default; at the settings of every E3 card the default path gives the same calibration and forecasts
bit for bit at a928930, fbd6e02 and ba917a6), the three target files and `model/mechanisms.yaml` (sources and wiki
references; no band, value or role of a target changes), and the component appendix (rebuilt for the new registry
hashes). At ba917a6 the registries hold 31 process-model records, 624 settings (judgement 310, structural 201, fitted
70, sourced 43) and 161 targets. The release base's switch set and digest (c6e49e9e1f3fa037) are unchanged, but D0076
moves its outputs: the fast tier's reference was regenerated (496 of 739 seed-0 scalars moved).

**Repinned to 320fc29 (22 Dec 2026, corrections-1.2.0-cards-36).** 320fc29 merges LearnerSim #587 into the release branch: comments reworded in `model/world.py` and one Lean file, with the model explorer page and the component appendix rebuilt. No line of code changes. Of the copies only `model/world.py` (one docstring) and `model/out/release/component-appendix.md` (its record of world.py's hash) change.

**Repinned to 7741750 (19 Dec 2026, corrections-1.2.0-cards-31).** 3ee7025 merges LearnerSim #556 (D0079) into the release branch: the evaluator and the IL pattern now end the day of the last practice before a delayed check (`world.end_of_day`); 7741750 merges #558, which regenerates the component appendix, whose Code rows cite world.py's lines. Of the copies `model/world.py` (the new function) and `model/out/release/component-appendix.md` change; the fast tier's reference moves in five IL statistics.

**Repinned to cd94c79 (18 Dec 2026, corrections-1.2.0-cards-24).** cd94c79 merges LearnerSim #551 into the release branch: Lean files under `formal/` and one changelog line; no file copied here changes, so only FILES.tsv's commit column changes.

**Repinned to the release branch's head (16 Dec 2026, corrections-1.2.0-cards-13).** 254685d follows ba917a6 with one
commit that corrects the text of decision record D0076 (it ships in 1.2.0, not 1.3.0), a file not copied here, so no
copy changes; only FILES.tsv's commit column moves.

The paragraphs below record the pin of versions 1.0.0 and 1.1.0 (0119d08).

**Came back.** Every result copied here is unchanged from the commit that wrote it to 0119d08, except the per-component appendix, regenerated at 28edae2 after two prose lines of the registry were reworded (4aab367), again at 83ad851 for the new checksum of `model/constants.yaml` (one setting's match reason corrected; the tables are unchanged), and at c79d80f for its wording ("Process-model appendix", "process models" and "entry" where it said "component" and "record"; no value changed), and at f95eea9 for the registry's prose (above; no value changed; unchanged from f95eea9 to 0119d08); 28edae2 to c79d80f otherwise adds a fix to the flights' H0 loader call and, at 83ad851, the flights' E0 restored as it flew (E3's prior-only arm; two further arms back on flight 2's secondary roster, which this release leaves out, R0720) and the CC BY 4.0 licence for text; 83ad851 to c79d80f changes only the model explorer (`site/index.html`, `tools/build_explorer.py`) and the appendix's wording. Five registry and record
files changed after 852f612, where the article's counts were first read: `model/mechanisms.yaml` and
`model/constants.yaml` (two components behind switches that are off by default, D0036 and D0037, with four structural
settings, and source flags), `model/targets.yaml` and `model/targets-2.yaml` (source flags only; the target counts are
unchanged), and `model/out/release/disclosures-draft.md` (Disclosures 46-49). The article counts at 0119d08 (unchanged from f95eea9): 31
component records (Table 2's 29 and the two switches), 583 settings (structural 177), 153 targets.
`model/diag/final_calibration.py` and `model/diag/row425_split_half.py` carry later additions at f95eea9, unchanged at 0119d08 (the post hoc
stage R; an amendment to one floor check); their outputs are unchanged. 0119d08 also holds the scripts that ran and
scored the three test flights (`model/flights/`, ported with two arms of flight 2's secondary roster removed, and flight 2's
driver and scorer with the modules they call), copied here for the flights' section.

| what the article prints | file here | written at |
| --- | --- | --- |
| Table 2, settings and target counts (Sections 4.2-4.3, 5.1) | `model/mechanisms.yaml`, `constants.yaml`, `targets*.yaml` and their checkers | f95eea9 (unchanged at 0119d08) |
| the release base B1 (Section 4.4) | `model/release_base.py`, `decisions/D0029`-`D0034` | 852f612 |
| final calibration, tuned rows, Table 3 (Sections 4.4, 5.2) | `model/diag/out/final-calibration/` | 89f9cfc (S), f156f90 (J), 1bc0d35 (C) |
| fingerprints and the held-out read (Section 5.2) | `model/out/discrimination-v2/` | 4b56870 |
| the rival sort (Section 5.3) | `model/diag/out/row417/`, `row425/`, `row426/` | 81cee9d, 968ce0d, e703f4f |
| the design advice on B1, Table 4 (Section 5.3) | `model/diag/out/row26-b1/` | f87097c |
| the world ensemble on B1, Table 5 (Sections 4.5, 5.3) | `model/emulator/out/v6/` | 25a8216 |
| the per-component appendix, and the code it cites by line | `model/release/component_appendix.py`, `model/out/release/component-appendix.md`, `model/world.py`, `model/code_anchors.yaml` | da58edc (appendix regenerated at 28edae2 for two registry wordings, at c79d80f for a settings checksum, and at f95eea9 for the registry's prose) |
| the flights' scripts (Section 5.4, Table 6) | `model/flights/`, `model/flight2.py`, `model/score_flight2.py` and the modules they import | f95eea9 (unchanged at 0119d08) |

Every file is copied at 0119d08; the last column says where each output was first written. The world ensemble's
`emulator_v6.py` is copied as it stands at 0119d08, with the rewritten `freeze`; its outputs are the run's, and
`out/v6/freeze.json` is the run's record of the copy it took at the development commit.

**Not a runnable tree.** The scripts here are the ones that wrote each output, kept beside it for reading. To rerun an
analysis, clone LearnerSim, check out the commit and run it there (the release's `REPRODUCE.md`).

**Reads no corpus.** The simulator reads no data file.

Memory read: MEMORY.md
