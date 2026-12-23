# e3-decay-read: decay E3's evidence to the answer's time before forecasting

**Status: read, 9 Dec 2026.** The design, the verdicts, the floor and amendment A1 are in `decay_read.py`'s docstring
(the primary record). The results are in `out/report.json`, built from the per-job aggregates in `out/agg/`.

## Question

LearnerSim's spec (`E3.predictive_ignores_gap`, PR #462) showed that with the library defaults (`decay_read` False),
E3 forecasts an answer from the evidence the component's previous answer left. The forgetting law reaches the evidence
only after the answer. Does decaying the evidence to the answer's time first (READ) predict held-out answers better
than the lazy read (LAZY)? It is scored by log loss and calibration, overall and by gap length.

Prior knowledge: every flown or adopted E3 configuration since R0125 already passes `decay_read=True` (`CAL_KW` in
`preflight2.py` and `pool_dev.py`). So the question concerns the library's default. It also asks whether the read that
flown E3 uses beats the other one on held-out answers.

## Verdicts

| verdict | result |
| --- | --- |
| ADOPT | **DECAY BEFORE PREDICTING NOT ADOPTED: NO DECISION: held-out answers do not separate the two reads** |
| OVERSTATE | **LAZY OVERSTATES AFTER A LONG GAP** |

### D = LL(LAZY) - LL(READ), nats per answer (positive: decaying first is better)

Both arms use the ACT-R law, item pool eb 1, and no gap term. Learner-cluster bootstrap, 2,000 draws, five learner
folds pooled.

| stratum (gap since the component's last answer) | assist17 | n | bridge06 | n |
| --- | --- | --- | --- | --- |
| G0 first answer on the component | -0.0031 [-0.0041, -0.0021] | 71,189 | +0.0020 [+0.0014, +0.0026] | 90,914 |
| G1 under 1 hour | -0.0002 [-0.0005, +0.0001] | 797,019 | +0.0009 [+0.0007, +0.0010] | 1,607,152 |
| G2 1 hour to 1 day | +0.0069 [+0.0018, +0.0121] | 1,451 | +0.0004 [-0.0004, +0.0013] | 30,753 |
| G3 1 to 7 days | -0.0020 [-0.0063, +0.0027] | 3,377 | +0.0005 [-0.0007, +0.0015] | 63,863 |
| **G4 7 days or more** | **-0.0058 [-0.0076, -0.0041]** | 61,602 | **+0.0063 [+0.0037, +0.0088]** | 24,711 |
| **all** | **-0.0008 [-0.0012, -0.0004]** | 934,638 | **+0.0010 [+0.0008, +0.0011]** | 1,817,393 |

- **bridge06:** decaying first meets all three adopt clauses: D overall and in G4 above 0, and no stratum harmed.
- **assist17:** decaying first is worse overall and after long gaps, and it harms G0 and G4.
- The registered rule needed a win on every corpus for ADOPT, and a loss on every corpus for KEEP, so it returns NO DECISION.

The forecast-only contrasts swap the read but keep one calibration. They agree in sign, so the difference comes from
the read itself rather than from the item parameters each read fits:
- **assist17 G4:** -0.0070 [-0.0089, -0.0053] on LAZY's calibration, -0.0060 [-0.0078, -0.0042] on READ's.
- **bridge06 G4:** +0.0068 [+0.0040, +0.0095] and +0.0090 [+0.0061, +0.0117].

### Calibration after long gaps

CITL is mean(P) - mean(y) in G4; positive means the forecast overstates.

| corpus | LAZY | READ | dCITL = CITL(LAZY) - CITL(READ) |
| --- | --- | --- | --- |
| assist17 | +0.0244 [+0.0193, +0.0294] | +0.0219 [+0.0164, +0.0274] | +0.0025 [+0.0003, +0.0047] |
| bridge06 | +0.0760 [+0.0688, +0.0829] | +0.0656 [+0.0579, +0.0730] | +0.0104 [+0.0090, +0.0119] |

The lazy forecast overstates after gaps of a week or more, as the spec finding predicted. Decaying first lowers the
overstatement but leaves most of it. The size of the overstatement does not track the log-loss result: on assist17,
decaying first lowers the overstatement and still loses log loss in G4. ECE in G4 is:
- **LAZY:** .030 on assist17 and .077 on bridge06;
- **READ:** .036 on assist17 and .066 on bridge06.

The OVERSTATE verdict has no planted pass world of its own (FD-high was illustrative). Its null side holds: in FN and
FD2, LAZY's CITL in G4 is below 0. It rests on a direct measurement of the data, not on a contrast the instrument has to
detect.

## Detection floor and amendment A1

Two floors were run:
- **Registered floor:** this failed.
- **Amended floor (A1):** this passed. It was committed (17a2a0020b) before any real-corpus job had run.

| world | D G4 | D all | adopt clauses |
| --- | --- | --- | --- |
| FD: half the learner variance decays, OU tau 14 d (registered pass world) | -0.0005 [-0.0027, +0.0019] | -0.0006 [-0.0009, -0.0002] | not met (harms G0, G3) |
| FN: no decay (null) | -0.0287 [-0.0314, -0.0261] | -0.0028 [-0.0032, -0.0025] | not met |
| FD2: the whole learner state decays, OU tau 1 d (pass world since A1) | +0.0359 [+0.0325, +0.0392] | +0.0034 [+0.0032, +0.0037] | met |

Floor rule (A1): FD2 adopts and FN does not, and D_G4(FD2) - D_G4(FN) = +0.0646 [+0.0604, +0.0689]. **PASS.**

The registered contrast D_G4(FD) - D_G4(FN) was +0.0283 [+0.0248, +0.0318], so the comparison could already see the
direction of decay. FD was not a world where decaying first should win, for two reasons:
- **The law decays fast:** after one trace, E3's ACT-R law keeps r = 0.10 of a component's evidence after 1 day, 0.028
  after 7 days and 0.010 after 30.
- **FD decays slowly and only in part:** it decays only half the learner variance, with correlation .93, .61 and .12
  at the same gaps.

This is also the likely reading of assist17. Decaying at the law's rate throws away evidence that is still good,
especially about the learner's general level, which the decay discards with the rest. bridge06 behaves more like FD2.

## Formal screen

The calls (`out/formal-screen-e3-decay-read-2026-12-09T194834Z.json`) were written before any run. They are scored in
`studies/simulation/formal-screen/out/formal-screen-scores.ndjson`.

| check | method | result |
| --- | --- | --- |
| S1 | Hypothesis | Zero gap gives bit-for-bit equality, as called. |
| S2 | SymPy | The K = 1 closed form holds: dm/dr has the sign of e = s - mu q. |
| S3 | Hypothesis | The sign condition holds as called. |
| S4 | Hypothesis | P without the b condition is refuted, as called. |
| S5 | Hypothesis | Three components passed 400 examples, against a call of REFUTED: **wrong**. |

- **Floor-world calls:** FD FEASIBLE was **wrong** (READ tied) and FN INFEASIBLE was right.
- **Lean:** the screen record says not run, because there was no toolchain at screen time. The lemmas were then built
  and pass the axiom audit.

The sign condition, stated precisely:
- For r in (0, 1] and e >= 0, m_read <= m_lazy.
- If also m_read + beta x >= b (with a >= 0, d >= c), then P_read <= P_lazy.
- At zero gap, m_read = m_lazy.

## Decision

- **Library default:** the default stays lazy. This is the registered outcome: the held-out answers do not separate
  the two reads, so no default change is adopted.
- **Rival disclosed:** decaying first. Flown E3 configurations already pass it, and it wins on bridge06.
- **Lemmas and test:** the Lean lemmas and the Hypothesis property test hold for both settings. They went to
  LearnerSim as PR #467 (`mk_one`, `predictive_mean_decay_one`, `predictive_mean_decay_le`,
  `test_e3_decay_read_forecast`), with no change to any default.
- **Ledger:** item `e3-decay-read` (DATA-TESTED).

Two things are worth a follow-up, which the queue's owner can schedule:
- **Flown E3 on assist17:** decay_read=True is the worse read on held-out assist17 answers, by -0.0058 nats per answer
  after long gaps. A slower decay of the evidence, or one that spares the general factor, is the obvious rival to test.
- **The flown gap term:** the overstatement after long gaps remains under both reads. The flown gap term, which is off
  here, is the existing mechanism for it.

## Compute (docs/notes/RENTED-COMPUTE-LESSONS.md section 11)

| job | unit | measured time, peak memory | device | limit |
| --- | --- | --- | --- | --- |
| assist17 floor job (calibrate + 2 filter runs) | 12 jobs | about 37-50 min wall at a fifth of a core (2,068 s calibration + 139 s filters for FN f0 LAZY), 0.75 GB | local | cgroup 14.3 GB shared with another agent's floor |
| bridge06 real job, local | 2 jobs (fold 0) | about 2 h wall at about a quarter of a core, 1.6 GB | local | same |
| assist17 real job, rented | 10 jobs | all 10 done in about 12 min on 8 vCPU | s-8vcpu-32gb-amd | per-job push |
| bridge06 real job, rented | 8 jobs | 2,328 s for all 8 on 8 vCPU | s-8vcpu-32gb-amd | per-job push |

Placement started local because the README wrongly said a droplet could not clone LearnerSim. LearnerSim is public, so
the real jobs went to two rented machines (`rent_decay.py`). A third machine was started to race the local fold-0
bridge06 jobs and was ended unused. It ran with the local library versions (numpy 2.5.3, scipy 1.18.1, pandas 3.0.5,
scikit-learn 1.10.0) and the same LearnerSim commit. The row-cache fingerprints were checked on each machine.

Cost: about $1 rented, as recorded on the ledger.

Incidents:
- **Out-of-memory kill:** one local bridge06 job was killed for lack of memory at 22:17 UTC. It was recorded as failed
  and rerun on the rented machine, never counted.
- **Concurrency cap:** local concurrency was then capped at two. Two more local jobs were stopped and rerun rented.
- **Job length:** jobs under the shared local load ran 37 minutes to 2 hours, over the 30-minute ceiling. Each
  aggregate is written atomically and pushed by `shared/checkpoint_push.py`, so a replacement loses only jobs in
  flight.

Per-row predictions stay in the session scratchpad and on the rented machines, which have been deleted.

Corpora: `assist-longitudinal` and `kddcup2010-bridge06` (`data/data-sources.json`). Both are spent.
