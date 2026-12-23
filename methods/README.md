# Methods library (draft)

Standard procedures the programme's studies use, each written once and cited as `id@version`. A study card names the
methods it used and records only its **deviations** from them: `{method, what, why}`. Specified in
`docs/specs/RELEASE-REPORT-FORMAT.md`, section 3. This is a draft for the maintainer's decision: no study cites these
ids yet, and no release carries them.

**Versioning.** A method is a file `research/methods/<id>/<version>.md`. A version is never edited once a release
that cites it is published; a change to what the method does is a new version file, and the old one stays citable.
Until its first citing release is published, a version is corrected in place, as release files are. Whether a
method is a default is its page's `status` field, never its version number: `status: under-test` (cite it as a pilot,
not a default) or `status: adopted`. A version number says only which text is cited; a method can be adopted at any
version, and a new version of an adopted method can be under test.

**What a method page holds.** Front matter (`id`, `version`, `status` (under-test | adopted), optional
`status_note` and `superseded_by`, `adopted`, `implementation`, `origin`), then:
what it does, when it applies, the procedure, what it must report, its failure modes (the lessons it encodes), and
what counts as a deviation.

| id@version | status | what it is | implementation |
| --- | --- | --- | --- |
| [M-floor-plant@1](M-floor-plant/1.md) | adopted | detection floor: plant a known effect in data shaped like the real data before reading any real number | per study; `studies/identifiability/latent-shape/power.py` is the model |
| [M-positivity@1](M-positivity/1.md) | adopted | check that the data hold the comparison before fitting; else UNANSWERABLE | `studies/identifiability/overlap/positivity.py` |
| [M-feasibility@2](M-feasibility/2.md) | adopted | registration-time feasibility screen: producibility, a floor that can pass, checks that can fail, identifiability | `shared/feasibility.py`, `board/feasibility_gate.py` |
| [M-identifiability-screen@1](M-identifiability-screen/1.md) | adopted | a latent target with a same-law pair under the protocol is UNANSWERABLE unless an observation separates the pair | check 4 of `shared/feasibility.py` |
| [M-identifiability-screen@2](M-identifiability-screen/2.md) | adopted | version 2 of the screen: a directed discriminant tie rule (k = 1) with a guard on the screen's own simulation noise; default for registrations from 15 Dec 2026 (`studies/identifiability/screen-v2/`) | check 4 of `shared/feasibility.py`, `version=2` |
| [M-family-matched-derangement@1](M-family-matched-derangement/1.md) | adopted | null control: derange the learner link inside each family stratum, never a plain permutation | `shared/direction_contrast.py` `derange()` |
| [M-paired-unit-bootstrap@1](M-paired-unit-bootstrap/1.md) | adopted | intervals by resampling the unit the treatment was assigned to, paired across arms, with containment enforced | `shared/stats.py` `bootstrap`, `paired_bootstrap`, `grouped_folds` |
| [M-per-stratum-slope@1](M-per-stratum-slope/1.md) | adopted | when the statistic is a slope, each stratum gets its own slope | `studies/learners/context-shift/` |
| [M-control-size@1](M-control-size/1.md) | adopted | a control perturbs as much as the treatment it controls for | `shared/controls.py` |
| [M-direction-check@1](M-direction-check/1.md) | adopted | signed verdicts and a reversed-arrow control for anything that depends on direction | `shared/direction.py`, `board/direction_audit.py` |
| [M-encompassing@1](M-encompassing/1.md) | under-test | compare two non-nested models by the weight of one over the other in an artificially nesting regression with free intercept and slope (Davidson and MacKinnon 1981), with a bias allowance set on spent worlds | `studies/identifiability/composition-law-bridge/cl_bridge.py` `encompass`, `verdict` |
| [M-formal-screen@1](M-formal-screen/1.md) | under-test | a pre-registration screen of closed-form candidates, Python first: predicts which candidate rules can meet the targets before any run (supersedes [@0](M-formal-screen/0.md), the Lean pilot) | `shared/formal_screen.py`, `studies/simulation/formal-screen/tiers.py`; Lean optional (`studies/simulation/consolidation-formal/`) |

The rules these encode are CLAUDE.md's "How a study is expected to behave"; each page names the rule it came from.
Not yet written as methods, though they are standard practice here: the sealed-value discipline (`shared/sealed.py`),
the held-out seed budget (`shared/holdout.py`), seeds that survive a restart (`shared/seeds.py`) and the methods review
before a new kind of design. They are governance or infrastructure rather than analysis methods; whether they belong
in the library is an open question in the spec.
