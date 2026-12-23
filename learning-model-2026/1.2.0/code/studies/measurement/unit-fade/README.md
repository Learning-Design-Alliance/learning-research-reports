# unit-fade: does a learner's own-unit state fade with time away from the unit?

**Asked** (QUEUE 12f'(4d), rescoped by the coordinator's order of 18 Dec 2026). On XES3G5M TRAIN (spent, so a
development reading), does the predictive weight of a learner's own-unit state, read before a gap, on their first
attempts at new items of that unit after it, fall with the time since the unit was last practised? The question is not
the store architecture: serial and parallel memory tie on outcome-only data (observability map C3, C3-FULL, O1).
The plan, the map cells (Y2, O1) and the triage are in `PLAN.md`. The registration is `fade.py`'s docstring.

**Answer: yes.** The weight is larger on recently practised units. Fitted as an exponential, its half-life is
**21 days** (learner bootstrap 15 to 45 days). This is a delayed probe, which the observability map separates at short
half-lives only. This floor detects fade up to **h = 60 days** at this n.

## Design

- **Targets.** These are transfer-future's distance-0 targets in band G1 (274,811 targets, 7,340 learners). Each is a
  learner's first row on unit B after a gap of 24 h or more, on a new item, with B answered before the gap.
  - Age is the number of days from B's last answer to the target. Quartiles: 6.1, 9.7 and 46.1 days.
- **State.** X0L is B's deviation from the learner's level at the time, built from answers before the gap.
- **Model.** A logistic fit on transfer-future's distance-0 base plus g50 (the learner's recent level). The terms are:
  - X0L, with weight beta;
  - X0L × 2^(−age/30 d), with weight delta (fade when positive);
  - X0L × the learner's mean of that term (so delta is read within learner);
  - X0L × log answers on B.
  - Intervals are learner-clustered.
- **Pass rule.** FADE passes when the lower ends of both beta and delta are above zero.
- **Floor.** Synthetic answers on the real exposure. This is not LearnerSim, so decay_to's clock bug does not apply.
  - Arms: NULL-G, NODECAY, HET (no fade; learners who take long gaps carry less unit state), and DECAY-h for h = 7,
    15, 30, 60 and 120 days.
  - Each arm's unit-state size is calibrated on spent seeds to the real short-gap weight, .675
    (`out/calibration.json`).
  - H* is the largest half-life whose arm, and every shorter one, passes in at least 8 of 10 worlds.
- **Development changes,** made on spent seeds before registration and recorded in the docstring:
  1. X0L replaces transfer-future's X0. X0 measures an old unit against the learner's current level, so learner growth
     makes it noisy and imitates fade.
  2. The fade-shaped term replaces a straight line in age or log age, which missed the planted fading worlds.

## Floor (`out/floor.json`; 90 worlds on fresh seeds; local; about 12 minutes)

| arm | FADE passes | h_hat median [25th, 75th percentile], nearest rank, as `out/floor.json` |
|---|---|---|
| NULL-G | 0 of 10 | (no unit state) |
| NODECAY | 1 of 10 | inf (8 of 10 inf) |
| HET | 0 of 10 | inf (5 of 10 inf) |
| DECAY-7 | 10 of 10 | 7 [7, 7] |
| DECAY-15 | 10 of 10 | 15 [10, 21] |
| DECAY-30 | 10 of 10 | 45 [30, 90] |
| DECAY-60 | 10 of 10 | 60 [45, 90] |
| DECAY-120 | 7 of 10; precommitted rerun 4 of 10 (11 of 20, under 16) | 270 [120, 270] (all 20 worlds) |

The floor passes, with **H\* = 60 days**. This matches the map's Y2 row (separable at h 60, not at h ≥ 195).

h_hat recovers 7 and 15 days. At 30 and 60 days it reads high.

The formal screen passed H1-H7 and the Z3 regions. Its calls were right on 7 of the 7 decided arms (score log).

## Reading (`out/result.json`; read once)

**FADE: THE WEIGHT OF A LEARNER'S OWN-UNIT STATE ON FIRST ATTEMPTS AT NEW ITEMS FALLS WITH THE TIME SINCE THE UNIT WAS
LAST PRACTISED (A DELAYED PROBE: SEPARABLE AT SHORT HALF-LIVES ONLY; THE FLOOR DETECTS h <= 60 DAYS)**

| statistic | value |
|---|---|
| beta (weight of X0L at the mean fade term) | .393 [.298, .488] |
| delta (fade, within learner) | +.739 [+.451, +1.027] |
| h_hat (exponential, profiled) | 21 days; bootstrap 2.5-97.5%: 15 to 45 days (B 200) |
| cross-fitted gain of the delta term | +.000029 nats per target |

The weight of X0L by age band comes from one model, with the same nuisance terms:

| days since B was last practised | weight | targets |
|---|---|---|
| 1-3 | .54 [.25, .83] | 31,104 |
| 3-7 | .57 [.41, .74] | 84,935 |
| 7-14 | .65 [.41, .88] | 42,736 |
| 14-30 | .42 [.13, .70] | 32,530 |
| 30-90 | −.03 [−.28, .21] | 41,618 |
| ≥ 90 | .05 [−.19, .29] | 41,888 |

**What it says.**
- A learner's standing on a unit, relative to their own level, keeps its predictive value for about two weeks.
- It is mostly gone a month after the unit was last practised.
- An exponential summarises this with a half-life of about three weeks.
- The bands look more like a plateau that then drops than like a decline from day one. The shape is queued
  (12f'(4f)).
- The between-learner term runs the other way (−1.16). Learners whose units are usually fresh carry less weight per
  unit. This study reads only within-learner variation, so that term does not enter the verdict.

**What it does not say.**
- The channel reads how fast a pre-gap snapshot loses its information. It cannot separate a unit state that fades
  toward the learner's level from one that is refreshed or replaced. Both lower the weight in the same way (PLAN.md,
  triage a.3).
- It says nothing about the learner's absolute level after absence. forgetting-timescales found no slow decline of the
  level with absence on XES3G5M.
- It makes no store-architecture claim.

## What it informs, and the band

The parameter is the **half-life of unit-specific evidence**: how long a unit's deviation from the learner's level
stays informative after practice on it stops.

- **Band:** 21 days, 15 to 45 days (learner bootstrap). The floor's estimator reads high at 30 days (median 45) and is centred at 60 days (median 60, middle half 45 to 90), so the
  lower half of the band is the more likely part.
- **Evidence about a unit.** Its half-life is about two to three weeks. After about a month the learner's old standing
  on the unit should carry little weight.
- **E3.** The decay of a unit's evidence toward the learner's level.
- **LearnerSim.** The fade of unit-specific durable state relative to the learner's level, not of the level itself.

**Decision relevance** (reported, not a verdict; `fadecore.decisions`, at h = 21 days). The data cover 160,154
return episodes, and on each the learner has met several units.
- The weakest unit chosen for review changes in **104,671 episodes (65%)** once fade is applied.
- Of 5,508,353 (episode, unit) review flags (lowest quartile of standing), **1,117,008 (20%) flip**.

## Limits

- XES3G5M is spent, so this is a development reading. It covers one corpus and one curriculum. A second
  development reading, on Junyi 2015, whose learners are spent too, found the same direction: the weight falls with the
  time since practice. It did not confirm the 21-day half-life (12f'(4b)).
- **A drifting general level was not ruled out.** The floor holds no world in which it drifts, and such a drift can make a
  closely related model report a fade.
- Age is clock time, not time off task.
- **Units left for long may differ.** Units last practised more than a month ago may be units whose state varies less
  (earlier modules, easier content). The floor keeps the real exposure but not that kind of unit-level difference in
  spread. So the drop beyond 30 days could partly be a unit difference rather than fade. A unit-level check is queued
  (12f'(4e)).
- **Model-based numbers.** The verdict rests on a regression weight. The numbers above are model-based
  counts, not outcomes of a changed schedule.
- **The gain is small.** The fade term's own predictive gain is +.000029 nats per target, against +.00028 for the unit
  state itself (transfer-future). Fade changes which unit looks weakest far more than it changes forecast accuracy.

Follow-ups: QUEUE 12f'(4e) and 12f'(4f), and 12f'(4b) for the second corpus.

## Files

- `PLAN.md`: the plan and triage.
- `fade.py`: the registration and the runner.
- `fadecore.py`: the machinery.
- `formal_checks.py`: the formal screen.
- `out/`: aggregates only:
  - `calibration*.json`, `pilot*`;
  - `feasibility.json`, `formal-screen-*.json`;
  - `floor/`, `floor.json`;
  - `result.json`.
