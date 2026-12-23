# KTL fiber lab: which grains of LearnerSim's state keep the claims and evolve on their own (M2 step 3, 18 Dec 2026)

**Asked** (handover §6 step 3; plan §12 C and the granularity row of §10). For a coarse map phi from fine learner state
to coarse state (KC levels, skill averages, average plus schema, the module grain, a symmetry orbit, the claim reader's
own view), check (a) claim sufficiency, C = g∘phi, exactly; (b) transition commutation, phi∘T = T'∘phi, as strong
(Kemeny-Snell) lumpability per action, with exact (Buchholz) lumpability and "Markov from the programme's start state"
beside it; (c) the fibers where either fails, with a witness pair; (d) per claim and action menu, the coarsest valid
grain, using LearnerSim's composability flag. LearnerSim pinned at dev ba027c4. No corpus read.

| file | does |
|---|---|
| `fiber_core.py` | the engine: claim sufficiency, strong and exact lumpability, Markov from the start law (breadth-first over conditioned laws, to a stated horizon), the coarsest valid partition (probabilistic bisimulation of the claim partition), and a self-test that every check passes and fails on planted inputs |
| `ls_models.py` | the scope follow-on's 18-state toy, and LS-fiber: a module of KCs in skills with LearnerSim's gain `a (1 - theta/L)` and limit `L = K + M theta` (coupling `c_in` inside a skill, `c_out` across), combination practice, the composability state z (flag off, rule count, rule instruction) and the decay floor `max(theta0, .5 peak)`. Every kept and dropped term is in its docstring, with the pinned code lines |
| `fiber_lab.py` | 16 model variants x 5-6 action menus x 16 grains x 6-14 claims -> `out/fiber_lab.json` (20 s) |
| `fiber_symbolic.py` | the parametric conditions S1-S5 (SymPy) -> `out/fiber_symbolic.json` (1 s) |
| LearnerSim `formal/supports/LearnerSimSupports/Lumpability.lean` | the general criterion and the toy, LEAN-PROVED (PR #550 to dev) |

Claims (on the true state, the claim's target): `KC_k` (component mastery, claim_reader CUT .80), `SKILL_CONJ` and
`SKILL_COMP` (conjunctive and compensatory parents), `MODULE_CONJ`/`MODULE_COMP`, `INT` (the integrated task by
composition: both KCs at target and z = 1), `COMPOSITE` (the worked route's level .5 min + .5 mean >= 1, world.py:3012).
Action menus: NAMED (practise KC k, a skill's combination, instruction), ANON_SKILL (a random KC of a named skill),
ANON_MODULE (a random KC of the module), WEAKEST_IN_SKILL (a macro run below the grain), and the single-practice menus
ANON_SKILL_SINGLE and ANON_MODULE_SINGLE (no combination).

## Results (each labelled)

**P0. The plan's 10 of 18 is reproduced, and the grain is not Markov even from the start** (EXACT-FINITE; LEAN-PROVED
`toy_claim_sufficient`, `toy_not_commuting`, `toy_ambiguous_card`). Every map of the toy matches the committed
`results.json` (fibers, claim-ambiguous and transition-ambiguous fractions). Average plus schema keeps the integrated
claim; (0, 2, 0) and (2, 0, 0) share its fiber and practising A sends them to different fibers. The plan's
"transition-ambiguous" is exactly Kemeny-Snell strong lumpability on a deterministic chain (`det_lumpable_iff`). New:
it fails weak lumpability from the start state too (after A then A, and after A then B, the learner is in fiber (2, 0)
and A moves the fiber with probability 1 and 0). The coarsest valid partition for the toy's claim is the full 18-state
space: no coarse grain is exact for it.

**G1. Every average fails, on every menu, at LearnerSim's default coupling, and is not Markov from the start state**
(EXACT-FINITE). Skill mean, skill mean plus schema (the plan's grain on LearnerSim's own state), module mean and module
mean plus schema are strongly lumpable on no menu in any variant with coupling on or forgetting on. In all 1,104
(model, menu, grain) cells, every grain that fails strong lumpability also fails "Markov from the start state" within
three steps: the programme's start law never rescues a grain here. Witnesses (two-skill module, composability count):

| grain | menu | fiber pair | action | P into one coarse state (x against y) |
|---|---|---|---|---|
| skill mean + z | NAMED | (0,1,0,0) and (1,0,0,0) | practise KC 0 | 1/2 against 1/4 (whether KC 0 is the one at 1) |
| skill mean + z | ANON_SKILL | (0,2,0,0) and (1,1,0,0) | a random KC of skill 0 | 1/4 against 3/10 (coupling: KC 1's limit sees KC 0) |
| module mean + z | ANON_SKILL | (0,0,0,1) and (0,1,0,0) | a random KC of skill 0 | 1/2 against 3/8 |
| mastered bits + z (the claim reader's view) | NAMED | (0,0,0,0) and (1,0,0,0) | practise KC 0 | stays unmastered 1 against 3/4 |
| claims only | NAMED | (0,0,0,0) and (0,1,0,0) | practise KC 0 | 0 against 1/2 |

**S1-S5. Why: the gain is linear in the level, and coupling, joint practice and the decay floor each break that**
(SYMBOLIC, SymPy over a, c_in, c_out, f; LEAN-PROVED `uncoupled_rise`, `coupled_rise_eq_iff`).
- S1: the skill average is lumpable for single practice of a random KC of the skill iff c_in = 0. With no coupling the
  chance a random KC of n rises is a (1 - S/(n T)), a function of the total S (residual 0 for n = 2-8); coupling makes
  each limit depend on the other levels one by one.
- S2: with combination practice, average plus schema is lumpable only at a = 0, whatever the coupling ((1, 1) can rise
  by 2, (2, 0) cannot).
- S3: under forgetting, the skill orbit without the peak is lumpable iff f = 0: the floor max(theta0, .5 peak) makes the
  peak part of the state.
- S4, S5: the module average under single practice is lumpable iff c_in = c_out = 0; uniform coupling (c_in = c_out = c)
  does not rescue it (iff c = 0).
LearnerSim's default has coupling on (C_COUPLING .80), so at its defaults no average of KC levels is an exact grain;
coupling off is its ablation (ABL_GROWTH_COUP), the one setting where the skill average is exact, and only for single
practice.

**G2. The grains that are valid: KC levels, and symmetry orbits on menus that do not name a KC** (EXACT-FINITE).

| claim | NAMED menu | skill-anonymous menus (ANON_SKILL, WEAKEST_IN_SKILL, ANON_MODULE) | module-anonymous menu (ANON_MODULE) |
|---|---|---|---|
| KC_k | KC levels (81 of 81 states; with forgetting, levels and peaks) | the same: a KC claim needs the KC's identity | the same |
| SKILL_CONJ, SKILL_COMP, COMPOSITE | KC levels | **skill orbit** (sorted levels per skill, = min and mean for two KCs; 36 fibers; with forgetting, sorted (level, peak) pairs) | skill orbit |
| INT (composability on) | KC levels + z | skill orbit + z (144 of 324) | skill orbit + z |
| MODULE_CONJ, MODULE_COMP | KC levels | skill orbit | **module orbit** (21 fibers) |

- Composability flag off (LearnerSim's default): z is constant, INT equals SKILL_CONJ, and "+z" adds nothing. Flag on: a
  grain that drops z loses INT and keeps every other claim (z acts on responses, not levels), so KC levels without z
  stay lumpable: the plan's "levels without structure preserve transitions but lose some claims", on LearnerSim's own
  composability rule.
- The orbit grains are lumpable because a menu that does not name a KC commutes with swapping KCs inside a skill (and
  ANON_MODULE with swapping the two skills, which have the same structure). A NAMED menu breaks every orbit.
- Never valid anywhere: any average, mastered bits, mastered counts, claims only. A reader of only the issued
  claims, or of an average, is not reading a Markov state.

**G3. For conjunctive claims a programme grain is the coarsest valid one; for the rest the coarsest is claim-specific**
(EXACT-FINITE). Per claim and menu the bisimulation quotient of the claim partition is the coarsest valid grain.
- Conjunctive claims (SKILL_CONJ, MODULE_CONJ, and INT in the pair): the coarsest is attained exactly by a named grain:
  KC levels under NAMED, the skill orbit under skill-anonymous menus, the module orbit under ANON_MODULE (and the skill
  or module mean under single practice with coupling off). So for "all parts mastered" the orbit is the right grain,
  with nothing to spare.
- KC, compensatory and composite claims: the quotient is smaller than any named grain (two-skill module, composability
  on: 37 blocks for KC_0 under anonymous menus and 55 under NAMED, against 81 for KC levels; 3-4 for COMPOSITE_0
  against the orbit's 36). It merges states whose differences cannot reach that claim, so it is not a reusable state.
  A programme grain's excess over the per-claim quotient is the price of serving every claim with one state.

## What it means for the programme

- A study that reads at a coarse grain names (i) the claims it issues from that grain and (ii) the action
  menu it considers; the grain is exact only if it is in the G2 table for both. Averages (skill or module) and
  thresholded mastery are descriptions, never a state to act on, under LearnerSim's coupled dynamics.
- h7a's grain arm stays abandoned: even with the fine state known exactly, the module grain is not a Markov state of
  LearnerSim's dynamics and keeps only module claims, so "the module reading disagrees with its units" has no exact
  coarse model to disagree with unless the module grain is an orbit under a module-anonymous menu.

## Limits

- LS-fiber is a discretisation: three levels per KC, one or two skills of two KCs, one step per action, claims on the
  true state (not E3's posterior), and none of lessons, daily state, item memory, chunks' discovery route, beliefs or
  the calendar. Every verdict is exact for these models and says nothing beyond them; the parametric statements S1-S5
  are exact in (a, c, f) for these state spaces.
- "Markov from the start state" is checked to horizon 6; every failure found has a witness (definitive), and every
  success is a strong lumpability (all horizons). Weak lumpability from other initial laws is not checked.
- The coarsest partition is per claim and per menu; a joint quotient for a claim set is the bisimulation of the joint
  claim partition (the CLAIMS_ONLY start), which is no coarser than any named valid grain for that set.

## Reproduce

    python3 fiber/fiber_lab.py        # about 20 s
    python3 fiber/fiber_symbolic.py   # about 1 s
    python3 regress.py --only fiber
