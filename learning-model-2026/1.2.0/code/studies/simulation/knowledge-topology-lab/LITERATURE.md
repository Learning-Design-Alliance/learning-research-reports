# Knowledge topology lab: literature extraction (M0, step 1)

Written 18 Dec 2026 for the KTL item (`studies/simulation/whole-model/QUEUE.md`), as step 1 of the handover's order of
work (`docs/notes/KNOWLEDGE-TOPOLOGY-LAB-HANDOVER-2026-12-18.md` §6; plan `KNOWLEDGE-TOPOLOGY-LAB-PLAN-2026-12-18.md`
§7). It extracts, from five strands of literature, the definitions, the theorems with their assumptions and the open
problems the lab rests on. It then places each lab result of handover §4 against them and gives a novelty verdict on
each of the plan's six candidate questions. It registers nothing, reads no learner data and changes no setting.

**It extends, and does not repeat, these internal reviews.** Each is cited where its ground is reached.
- `studies/simulation/whole-model/search/GEOMETRIC-METHODS-REVIEW.md`: hyperbolic and graph embeddings.
- `.../search/SHEAF-TOPOLOGY-METHODS-REVIEW.md`: cellular sheaves and the (h7a) grain-sheaf design.
- `.../search/CONTEXTUALITY-METHODS-REVIEW.md`: Abramsky-Brandenburger and Contextuality-by-Default.
- `.../search/RESTRUCTURING-METHODS-REVIEW.md`: DINA/G-DINA and composition laws.
- `.../search/LEAN-METHODS-REVIEW.md`: the formal screen and the same-law pair.
- `docs/literature/child-composition/strand4-identifiability.md`: CDM identifiability, full-text reads of Xu (2017),
  Gu & Xu (2019, 2020). Strand 2 below cites it rather than redoing it.
- `studies/identifiability/layered-knowledge-model/METHODS-REVIEW.md` §1.5 and `studies/identifiability/qmatrix-positivity/`
  (Gu & Xu 2024's Proposition 1, applied).

## 0. Labels and read levels

Every claim carries one status label (handover §7):
- **EXACT-FINITE**, **SYMBOLIC**, **SOLVER-PROVED-BOUNDED** (for n <= k only), **LEAN-PROVED**, **SIMULATION**,
  **EMPIRICAL-UNTESTED**: a lab result and how it was obtained. Every lab result cited here is a toy-world result
  reproduced on 18 Dec (handover §3); none has been kernel-checked, so none is LEAN-PROVED.
- **LITERATURE (key)**: a published result, with its register key in `data/articles.json`.

Read levels, stated because a theorem's exact assumptions are what the lab needs:
- **[F]** full text read for this or an earlier repository review (named);
- **[A]** abstract, publisher record or the source's own summary only;
- **[S]** a standard result stated as textbooks state it; the primary source is cited and was not re-read here.

A result at [A] or [S] is a lead for its exact conditions. Before a Lean statement or a registration rests on a
theorem's exact hypotheses, that source is read in full (CLAUDE.md, wiki-sourced settings rule, applied by analogy).

---

## 1. Strand 1: knowledge space theory and learning spaces

### 1.1 Definitions

- **Knowledge structure** (Q, K): a family K of subsets of a finite domain Q containing the empty set and Q
  (LITERATURE doignon-1985 [S]; doignon-1999 [S]).
- **Knowledge space:** K closed under union. **Quasi-ordinal space:** closed under union and intersection.
- **Learning space** (falmagne-2011 [S]; cosyn-2009 [A]): a knowledge structure that is
  - *learning smooth* (from K ⊂ L in K, L is reached from K by adding one item at a time inside K), and
  - *learning consistent* (K ⊆ L, K + q in K implies L + q in K).

  Cosyn & Uzun (2009) show these two axioms are equivalent to a well-graded knowledge space, and a well-graded
  union-closed family is exactly an **antimatroid** read through its feasible sets (korte-1991 [S], ch. III).
- **Surmise relation:** a quasi-order on Q, "mastering q implies mastering q'". **Surmise system:** for each item, a
  family of minimal clauses (alternative prerequisite sets), the OR-of-ANDs form (doignon-1999 [S]).
- **Inner and outer fringe** of a state K: items removable from K, and items addable to it (the latter is the lab's
  "eligible set"). **Learning path:** a maximal chain from the empty set to Q (doignon-1999 [S]).
- **Basic local independence model (BLIM):** a probability distribution π on K, with item-wise careless error β_q and
  lucky guess η_q, responses locally independent given the state (falmagne-1988 [A]; doignon-1999 [S]).
- **Polytomous knowledge structure:** items with ordered response levels, the state a function from Q to the levels
  (stefanutti-2020 [A]).
- **Competence-based KST:** a skill-level structure mapped to a performance structure by a skill map; learning is
  change in competence observed through performance (stefanutti-2017 [A]; heller-2015 [A]).

### 1.2 Theorems, with their assumptions

1. **Birkhoff (1937).** Quasi-ordinal spaces on Q correspond one-to-one with quasi-orders on Q, a state being a down-set
   (LITERATURE birkhoff-1937 [S]). Assumption: closure under both union and intersection.
2. **Doignon & Falmagne (1985, 1999).** Knowledge spaces correspond one-to-one with surmise systems, in which each item
   has a family of alternative minimal clauses (LITERATURE doignon-1985, doignon-1999 [S]). Assumption: union closure
   only. Consequence: **a single quasi-order holds AND prerequisites; alternatives (OR) need a surmise system.**
3. **Learning spaces are antimatroids** (falmagne-2011 [S]; cosyn-2009 [A]; korte-1991 [S]). Their state graphs (states
   joined when they differ by one item) are **partial cubes**, isometric subgraphs of the hypercube
   (LITERATURE eppstein-2008-media [S]; eppstein-2008-jgaa [A]; doignon-1997 [A] on well-graded families).
4. **Antimatroids by Horn rules.** An antimatroid is represented by Horn rules (equivalently the Korte-Lovász rooted
   sets), with linear-time membership and inference and a unique minimal representation found in quadratic time
   (LITERATURE yoshikawa-2017 [A]). The arity of the rules is the knob the lab's k-ary projections turn.
5. **Projections.** The projection of a learning space onto a subset of items is a learning space, and its fibres
   (the "children") are learning spaces too (LITERATURE falmagne-2008-projections [A]; falmagne-2011 [S]). The lab's
   k-skill projection is a different operation: it keeps every item and asks what survives when only k-wise
   feasibility is known.
6. **Assessment.** Adaptive assessment by a Markovian updating procedure on the states converges under the BLIM
   (LITERATURE falmagne-1988 [A]). The expert-query algorithm QUERY builds a space from "if fails these, fails that"
   questions (LITERATURE koppen-1993, kambouri-1994 [S]).
7. **BLIM identifiability.**
   - **Spoto, Stefanutti & Vidotto (2013)** (LITERATURE spoto-2013 [A]). If K is forward-graded in item q (K + q in K
     for every state K), the BLIM's lucky-guess parameter for q trades off against the state probabilities. If it is
     backward-graded in q (K − q in K for every state), the careless-error parameter trades off the same way. Either way
     the model is not identifiable.
   - **Stefanutti et al. (2012)** give a Jacobian-rank method for local identifiability of any moderate finite
     structure (LITERATURE stefanutti-2012 [A]). **Heller (2017)** characterizes local identifiability through that rank
     (LITERATURE heller-2017 [A, from the index summary; not read]).

   Assumption throughout: a single snapshot of responses with local independence. There are no trajectories and no
   interventions.
8. **CDM ↔ KST.** Heller et al. (2015) show that conjunctive CDMs (DINA) and competence-based KST models are the same
   models written two ways (LITERATURE heller-2015 [A]). So the CDM identifiability theory of strand 2 transfers to KST
   skill maps.
9. **Polytomous KST.** Union closure decomposes into four independent properties. Birkhoff's theorem and the
   Doignon-Falmagne theorem generalize. Two of the four properties are vacuous in the binary case and testable only in
   the polytomous one (LITERATURE stefanutti-2020 [A]).

### 1.3 Counting sequences (OEIS, checked 18 Dec 2026 against the live entries)

| Object | OEIS | Terms (n = 1..7 or from n = 0) | Lab use |
|---|---|---|---|
| Labeled antimatroids | A119770 | 1, 1, 3, 22, 485, 59386, 133059751 (n = 0..6) | pilot 01 atlas; "about 133 million at n = 6" |
| Unlabeled antimatroids | A224913 | 1, 1, 2, 6, 34, 672, 199572 (n = 0..6) | pilot 05's "672 types" |
| Labeled posets | A001035 | 1, 1, 3, 19, 219, 4231 (n = 0..5) | pilot 01 |
| Unlabeled posets | A000112 | 1, 1, 2, 5, 16, 63 (n = 0..5) | pilot 05: 63 poset types rebuilt from pairs |
| Shortest sequence containing every permutation of n symbols as a subsequence | **A062714** | 1, 3, 7, 12, 19, 28, 39 (n = 1..7) | pilot 02's universal blind curriculum, 12 at n = 4 and 19 at n = 5 |
| Total arrangements Σ_k n!/k! | **A000522** | 1, 2, 5, 16, 65, 326, 1957 (n = 0..6) | pilot 04's M(n) is its partial sums |
| Partial sums of A000522 ("logarithmic numbers") | A002104 | 0, 1, 3, 8, 24, 89, 415, 2372 (n = 0..7) | M(n) = A002104(n) |

- **A062714 confirmed.** The entry's definition is exactly the universal blind curriculum's: a minimal-length sequence
  containing each ordering of n symbols as a subsequence. Under persistent mastery and single-skill offers, a fixed
  sequence completes every antimatroid if and only if it contains every linear order. Every permutation is the unique
  learning path of some chain antimatroid. Its terms match pilot 02 at n = 4 and 5 (EXACT-FINITE, pilot 02).

  The problem is open in general. Known lower bounds are of order n² − C n^(7/4+ε) (LITERATURE kleitman-1976 [A]), and
  known upper bounds ⌈n² − 7n/3 + 19/3⌉ (Radomirović, 2012, per the OEIS entry; not registered). The survey is
  LITERATURE engen-2021 [A]. **Verdict: known; cite, do not present as new.**
- **A000522 confirmed, with a correction to the plan's wording.** Σ_{r <= t} t!/(t−r)! = Σ_k t!/k! = A000522(t), so
  M(n) = Σ_{t <= n−2} A000522(t) = 1, 3, 8, 24, 89, 415, 2372, which is A002104 (partial sums of A000522), matching
  pilot 04 (SYMBOLIC, checked here by hand for n <= 8). The counting identity is known. That this number is **the
  minimum fixed design certifying a shortest curriculum** is not found in the literature searched (§7, Q2).
  - **Status:** EXACT-FINITE for n <= 4 by exhaustive search (pilot 04), the general formula by a prose argument. Not
    LEAN-PROVED.
  - **Lean name:** `fixed_design_card_ge`.

### 1.4 Open problems in the strand

- Identifiability of the BLIM beyond local (Jacobian) identifiability, and under trajectories rather than snapshots.
  stefanutti-2017 and the learning-process models in falmagne-2011 model change, but no identifiability theory for
  learning-path data under a gated or learner-chosen channel was found.
- The length of A062714 in general (kleitman-1976; engen-2021).
- Counting antimatroids beyond n = 7 ("seems hopeless without more mathematics", OEIS A119770).

---

## 2. Strand 2: cognitive diagnosis model identifiability

Cited from the internal full-text read (`docs/literature/child-composition/strand4-identifiability.md`, §§1.1-1.6
and "What this strand means"), extended here only where the lab needs more.

### 2.1 Definitions
- **Restricted latent class model (RLCM):** binary attributes α ∈ {0,1}^K, a Q-matrix restricting which attributes
  each item's response probabilities depend on. DINA is conjunctive (AND), DINO disjunctive (OR), G-DINA/LCDM general
  (LITERATURE delatorre-2011 [S]; junker-2001 [S]).
- **Attribute hierarchy:** a partial order on attributes restricting the allowed profiles (LITERATURE leighton-2004
  [S]; gu-2024 [F, via qmatrix-positivity]). An attribute hierarchy is exactly a quasi-ordinal knowledge space on the
  attributes (Birkhoff, §1.2), which is how strands 1 and 2 meet.
- **Strict, generic and partial identifiability** (LITERATURE gu-2020 [F]). Partial means identified up to equivalence
  classes of profiles.

### 2.2 Theorems, with their assumptions
1. **DINA/DINO, necessary and sufficient** (LITERATURE xu-2016 [A]; the condition as restated in Gu & Xu 2019 [F,
   strand4 §1.2]). The Q-matrix is complete (contains an identity), each attribute is measured by at least 3 items,
   and a distinctness condition holds. Assumption: a population model, with profiles random, N → ∞.
2. **General RLCMs, sufficient** (LITERATURE xu-2017 [F, strand4 §1.3]). Two identity blocks in Q, and three make both
   conditions hold. The technique is Kruskal's uniqueness of three-way decompositions (LITERATURE kruskal-1977 [S];
   allman-2009 [S], the general latent-structure route).
3. **Partial identifiability** (LITERATURE gu-2020 [F, strand4 §1.4]). Without single-attribute items, profiles collapse
   into equivalence classes, and **the classes differ between conjunctive and disjunctive readings**. This is the CDM
   form of "a relation type the channel cannot show".
4. **Q itself** (LITERATURE chen-2015-jasa [A]; xu-2018 [A]; gu-2021 [A]): conditions for recovering Q from responses.
   For essentially all DCMs, identifiability of item parameters, the attribute distribution and the Q-induced partial
   information structure (LITERATURE fang-2019 [A]). All assume a correctly specified latent class model.
5. **Hierarchical attribute models** (LITERATURE gu-2024 [F]). The hierarchy is identifiable only when Q has items
   isolating each attribute from those above it. Applied to our corpora in `studies/identifiability/qmatrix-positivity/`.
6. **Per-person limit** (Gu & Xu 2019 Discussion, strand4 §1.2 [F]). With a fixed number of items, individual profiles
   are not consistently estimable however large N is.
7. **Dynamics.** Restricted hidden Markov models (an RLCM at each time, transitions between profiles) are identifiable
   under conditions on Q at each time and on the transitions (LITERATURE liu-2023-hmm [A]; wang-2018 [S] for the model).
   Liu et al. (2025) extend this to heterogeneous HMMs, with time-varying emissions and **absorbing states** (persistent
   mastery is one), and derive **assessment-design** conditions for intervention studies (LITERATURE liu-2025-hmm [A]).
   **This is the nearest published analogue of the lab's trajectory channel**, and it was not in the handover's leads.
8. **Polytomous and ordinal responses with binary attributes** (LITERATURE culpepper-2019 [A]).

### 2.3 Open problems
- Identifiability with learner-chosen or gated item exposure (missing not at random). The theory assumes every learner
  answers every item, or that responses are missing at random (LITERATURE rubin-1976 [S]). Our corpora violate this.
  It is the CDM side of the positivity problem in strand 3.
- Joint identifiability of an attribute hierarchy and its transitions from absorbing-state trajectories under adaptive
  item selection. liu-2025-hmm covers designed assessments, not adaptive or self-selected ones.

---

## 3. Strand 3: causal identification under self-selection, positivity and partial identification

### 3.1 Definitions
- **Positivity (overlap):** every unit has a positive probability of each treatment level given covariates
  (LITERATURE rosenbaum-1983 [S]; petersen-2012 [A]). Our "identifying cell" (learners meeting the dependant without
  the prerequisite) is positivity for prerequisite questions (`studies/identifiability/overlap/positivity.py`).
- **Markov equivalence:** DAGs with the same skeleton and v-structures entail the same conditional independences, so
  observational data cannot separate them (LITERATURE verma-1990 [S]; spirtes-2001 [S]; pearl-2009 [S]).
  **Interventional equivalence classes** shrink as intervention targets are added (LITERATURE hauser-2012 [A]).
- **Partial identification:** the set of parameter values consistent with the observation law and the maintained
  assumptions (LITERATURE manski-2003 [S]; manski-2008 [S]).
- **Sequential (time-varying) treatment:** treatment chosen from the learner's history. This is identified by the
  g-formula under sequential exchangeability and positivity (LITERATURE robins-1986 [S]), and optimized as a dynamic
  treatment regime (LITERATURE murphy-2003 [S]).

### 3.2 Theorems, with their assumptions
1. **Manski worst-case bounds.** For a binary outcome with no assumption on selection, the bound on an average effect
   has width 1. Monotonicity and instrument assumptions narrow it (LITERATURE manski-2003 [S]). Under imperfect
   compliance, exact LP bounds follow from an instrument (LITERATURE balke-1997 [A]).
2. **Contaminated data** (LITERATURE horowitz-1995 [A]). If a share λ of observations comes from an unknown
   distribution of unknown dependence, the target is bounded sharply by mixture (contamination) bounds of width
   governed by λ.
   - **Lab result** (SYMBOLIC, scope follow-on E): at 90% observed correct with a 10% external share, the interval is
     [80%, 100%].
   - **Verdict: known in kind** (Horowitz-Manski type); cite. The bound's exact form depends on how the lab defines
     the external share; KTL-PROV checks it against horowitz-1995's sharp bound, read in full, when it registers.
3. **Joint from marginals** (LITERATURE hailperin-1965 [S]; vorobev-1962 [S]). The Boole-Fréchet bounds are
   max(0, Σp_i − (m − 1)) <= P(all) <= min p_i. Given pairwise marginals, the sharp bounds are a linear program
   (Hailperin).
   - **Lab result** (EXACT-FINITE, mastery 01): four marginals of .90 give [.60, .90]. That is exactly
     1 − 4 × .10 = .60 and min = .90.
   - **Lab result:** all six pairs give [.63, .66], an instance of Hailperin's LP.
   - **Verdict: known; cite.** What is new for us is only the claim type (KTL-CLAIM), not the bound.
4. **Selection.** Self-selection into treatment on a prognostic variable biases, and can reverse, the observed effect
   (LITERATURE heckman-1979 [S]; rosenbaum-1983 [S]).
   - **Lab result** (EXACT-FINITE, mastery 05): +.15 true, −.29 observed.
   - **Verdict: known** (confounding by indication, Simpson's reversal); a calibration row, not a finding.
5. **Minimum experiments for structure.** For N variables, N − 1 single-variable experiments suffice and are in the
   worst case necessary to identify a causal DAG. log2(N) + 1 multi-variable experiments suffice when several variables
   can be intervened on at once (LITERATURE eberhardt-2005 [A]). Optimal adaptive strategies choose targets that most
   shrink the interventional equivalence class (LITERATURE hauser-2014 [A]).
6. **Transport and fusion** across populations and designs (LITERATURE bareinboim-2016 [S]): a do-calculus
   criterion for when a causal quantity carries over between populations and designs.

### 3.3 How this strand maps onto the lab
- A learning space is not a DAG. An antimatroid's AND/OR clauses are not conditional independences, and the
  "intervention" is a practice offer whose effect is gated by the state. **No result in this strand states the
  minimum offers to identify an antimatroid or decide a curriculum** (§7, Q2). The DAG theorems are the nearest
  analogue and give the form of the answer (a count of experiments, worst case and adaptive), not its value.
- The programme's empirical dead ends are positivity failures in this strand's sense:
  - gated logs: the prerequisite is never absent when the dependant is attempted;
  - learner-chosen practice: selection on unobserved state.

  So the separable-cell rule's calibration rows are positivity statements made exact on small worlds.

### 3.4 Open problems
- Partial-identification bounds for structure, not for effects: the set of learning spaces consistent with a gated
  trajectory law, and its decision-relevant projection. No source found states this. Manski's "identification for
  decision" (manski-2008 [S]) gives the framing: choose under the identified set (minimax regret).

---

## 4. Strand 4: optimal experimental design, value of information and decision-region determination

### 4.1 Definitions
- **Expected value of sample information (EVSI):** the expected gain in decision value from observing an experiment
  before acting. **Value of perfect information (EVPI)** is its upper bound (LITERATURE howard-1966 [S]).
- **Expected information gain:** the mutual information between parameter and outcome (LITERATURE lindley-1956 [S];
  chaloner-1995 [S]; rainforth-2024 [A]).
- **Equivalence class determination (ECD):** hypotheses are partitioned into classes, each sharing an optimal
  decision, and tests are chosen until the class is known (LITERATURE golovin-2010 [A]).
- **Decision region determination (DRD):** each decision has a region of hypotheses for which it is acceptable, and
  regions may overlap. Tests are chosen until the surviving hypotheses lie inside one region (LITERATURE
  javdani-2014 [A]; chen-2015-aaai [A]).
- **Blackwell order:** experiment E is more informative than F if F is a garbling (a Markov kernel applied to the
  output) of E (LITERATURE blackwell-1953 [S]). **Le Cam deficiency** quantifies how far one is from the other
  (LITERATURE lecam-1964 [S]; torgersen-1991 [S]).
- **Adaptive submodularity:** the expected marginal benefit of a test shrinks as more is observed (LITERATURE
  golovin-2011 [A]).

### 4.2 Theorems, with their assumptions
1. **Blackwell (1953).** E is at least as informative as F for every decision problem (every prior and loss) if and
   only if F is a garbling of E (LITERATURE blackwell-1953 [S]). Le Cam's deficiency gives the quantitative version:
   the worst-case loss in risk from using F in place of E (lecam-1964 [S]).
   - **Consequence for the lab:** a channel that is a garbling of another can never be worth more on any decision.
     Two channels not ordered by garbling can each win on some decision. This is the theory under §7 Q5 and under
     mastery 07's ceiling.
2. **Information value is non-negative, and bounded above by EVPI** (LITERATURE howard-1966 [S]). Optimal selection
   of observations is NP^PP-hard in general graphical models, but tractable on chains and trees by dynamic programming
   (LITERATURE krause-2009 [A]).
3. **Greedy information gain is not decision-optimal.**
   - With noisy tests, maximizing information gain about the hypothesis can cost arbitrarily more than the optimal
     policy for identifying the decision class (LITERATURE golovin-2010 [A]).
   - Golovin et al. give the EC² objective. It is adaptive submodular, so greedy EC² is within a logarithmic factor
     of the optimal expected cost (golovin-2010; golovin-2011 [A]).
   - Javdani et al. extend this to overlapping regions with the HEC surrogate, again with a near-optimality guarantee
     (javdani-2014 [A]).
   - Chen et al. generalize to correlated and noisy tests (LITERATURE chen-2015-aaai, chen-2017-ejs [A]).
4. **Optimal decision trees are NP-complete** to construct (LITERATURE hyafil-1976 [S]). Hence the interest in
   surrogates with guarantees.
5. **Dual effect.** In stochastic control, an action that changes what will be learned cannot be chosen by certainty
   equivalence. The dual effect is the gap between the two (LITERATURE barshalom-1974 [A]). This is the control-theory
   statement of KTL-DX's "information against regret".

### 4.3 How this strand maps onto the lab
- "Deciding is cheaper than identifying" (EXACT-FINITE, pilot 04 and mastery 07) is the ECD/DRD phenomenon on learning
  spaces. Pilot 04's own literature gate already said its criterion is "an application of this existing framework"
  (`docs/notes/knowledge-topology-lab-pilot04/README.md`, "Literature gate"). **Verdict: known in kind; the numbers
  are specific to the toy.**
  - The numbers: 84.6% of worlds remain edge-ambiguous with the shortest cost always known; 69 of 130 worlds are
    identified at n = 4.
- "Pairwise compatibility is not enough; deciding needs the intersection over the version space" (EXACT-FINITE,
  pilot 04) is the reason DRD allows overlapping regions (javdani-2014 [A]). **Known.**
- EVSI gives 21% less regret than topology entropy at 10% noise (SIMULATION on exact posteriors, labs 05-10
  uncertainty). **Known direction** (golovin-2010; javdani-2014). The size is the toy's. KTL-DX's contribution is where
  the divergence falls on learning-specific channels, as the plan says.
- "The horizon-optimal first probe differs from the greedy one" (EXACT-FINITE, labs 05-10) is expected: greedy
  surrogates are approximately, not exactly, optimal (hyafil-1976; golovin-2011).

### 4.4 Open problems
- The DRD guarantees assume tests whose outcomes do not change the hypothesis. A practice offer **changes the learner**
  (it is a treatment, not a measurement), and a failed probe may also teach (the failed-retrieval gain f, row 56).
  Extending adaptive-submodular guarantees to tests that act on the state is open in the sources read. It is the
  dual-control setting (barshalom-1974), where guarantees are rare. This is the precise gap KTL-DX sits in.

---

## 5. Strand 5: control, POMDP observability and teaching dimension

### 5.1 Definitions
- **Observability** (linear systems): the state is determined by the outputs over a finite window. **Controllability:**
  any state can be reached (LITERATURE kalman-1960-control [S]). **Local weak observability** (nonlinear) uses the
  rank of the Lie-derivative codistribution (LITERATURE hermann-1977 [S]).
- **Structural identifiability:** parameters determined by the input-output map for generic values (LITERATURE
  bellman-1970 [S]). It is observability of the system with the parameters appended as constant states.
  **Indistinguishability** of two model structures means equal input-output maps for all inputs (LITERATURE
  zhang-1991 [A]).
- **POMDP:** an MDP whose state is seen through an observation kernel. The belief state is a sufficient statistic
  (LITERATURE smallwood-1973 [S]; kaelbling-1998 [S]). Teaching as a POMDP: LITERATURE rafferty-2016 [S]; the
  optimal-instruction precursor is LITERATURE atkinson-1972 [S].
- **State abstraction:** a map φ from states to abstract states.
  - **Bisimulation / model-irrelevance:** same rewards and same abstract transition laws (LITERATURE givan-2003 [S]).
  - **Lumpability:** a Markov chain's aggregation remains Markov, for every initial law (strong lumpability) or some
    (weak). Kemeny & Snell (1960, *Finite Markov chains*, Van Nostrand; not registered: no DOI and no open copy) [S]; LITERATURE buchholz-1994 [A], exact against ordinary lumpability.
  - **The Li-Walsh-Littman hierarchy:** model-irrelevance ⊂ Q^π-irrelevance ⊂ Q*-irrelevance ⊂ a*-irrelevance
    (LITERATURE li-2006-abstraction [S]).
- **Teaching dimension:** the size of the smallest set of labelled examples that leaves a concept as the only one
  consistent, maximized over the class (LITERATURE goldman-1995 [S]; shinohara-1991 [S]). **Machine teaching:**
  choosing the optimal training set for a known learner (LITERATURE zhu-2015 [A]; zhu-2018 [A]).

### 5.2 Theorems, with their assumptions
1. **Kalman rank conditions** for linear time-invariant systems (kalman-1960-control [S]).
   - Realizations of one transfer function are unique only up to similarity among minimal realizations. Non-minimal
     structures can share a transfer function.
   - Compartment structures with equal transfer functions are indistinguishable from input-output data
     (zhang-1991 [A]; bellman-1970 [S]).
   - **Lab result** (SYMBOLIC, mastery 02): serial consolidation and parallel stores have identical transfer
     functions. **Known in kind**; the bundle's own literature note cites zhang-1991. A calibration row, not a finding.
2. **Parameters entering only as a product** are structurally non-identifiable. The rank of the output sensitivity
   drops by one (bellman-1970 [S]).
   - **Lab result** (SYMBOLIC, mastery 05): attention × efficiency, Jacobian rank 1. **Known in kind.**
3. **Belief-state value functions are piecewise-linear and convex for finite-horizon POMDPs**
   (LITERATURE smallwood-1973 [S]). Finite-horizon POMDP planning is PSPACE-complete (LITERATURE papadimitriou-1987
   [S]); related problems are harder still (LITERATURE mundhenk-2000 [A]).
   - **Lab relevance:** pilot 02 computes exact minimax adaptive policies only because n <= 5.
4. **Abstraction preserves optimality.** Q*- and a*-irrelevance abstractions preserve an optimal policy;
   model-irrelevance preserves every policy's value (li-2006-abstraction [S]; givan-2003 [S]). Approximate abstractions
   bound the value loss by the abstraction error (LITERATURE abel-2016 [A]).
   - **Lab results** (EXACT-FINITE, labs 05-10 granularity; scope follow-on C):
     - the goal quotient;
     - "an AND merge is never exact for single offers";
     - "macros restore transitions but not costs";
     - "claim-sufficient but transition-ambiguous".
   - These are instances of model-irrelevance failing while weaker abstractions may hold. **Known in kind**; the
     learning-space instances are the lab's.
5. **Teaching dimension.**
   - Computing an optimal teaching set is set cover: NP-hard, with a logarithmic greedy approximation
     (goldman-1995 [S]).
   - Teaching can need far fewer examples than learning.
   - **Adaptivity:** for version-space learners that pick hypotheses at random or by a global preference, adaptivity
     does not speed teaching. For learners with local preferences it does (LITERATURE chen-2018-adaptivity [A]).
   - **Lab result** (EXACT-FINITE, pilot 02): worst-case attempts at n = 5 are oracle 5, adaptive minimax 15 (n(n+1)/2
     in general), cyclic blind 21. The blind bound is A062714 (§1.3).
   - Here adaptivity helps because the teacher **observes state transitions** under an unknown structure; it is not a
     version-space learner. **Verdict:** the general phenomenon is known. The n(n+1)/2 minimax bound for antimatroid
     teaching with acquisition feedback was not found in the sources searched. It is a prose argument (pilot 02 README),
     so it is a Lean candidate, not a claim.
6. **Linear response.** In x_{t+1} = A x_t + u, the steady-state response to a sustained input is (I − A)^(−1) u,
   given spectral radius < 1.
   - Columns of the resolvent are Katz/Leontief "influence". They differ by node even when the spectral radius is fixed
     (LITERATURE katz-1953 [S]).
   - **Lab result** (SYMBOLIC/EXACT-FINITE, labs 05-10 dynamics): spillover differs up to 3.8 times between nodes of one
     graph. **Known in kind**; the instance and its use as an E3 susceptibility test are the lab's.

### 5.3 Open problems
- Observability of a discrete, persistent-mastery state under learner-chosen inputs. The control results assume the
  experimenter chooses the inputs. Self-chosen inputs are a feedback channel from the hidden state, which is the
  positivity problem again (strand 3).
- Teaching dimension for antimatroid "concepts" with state-dependent example availability. No source found.

---

## 6. Each lab result of handover §4, placed

| Lab result (handover §4) | Status | Literature | Verdict |
|---|---|---|---|
| Deciding is cheaper than identifying; 84.6% edge-ambiguous under all 64 goal probes | EXACT-FINITE (pilot 04, mastery 07) | ECD/DRD: golovin-2010, javdani-2014; identification for decision: manski-2008 | **Known in kind.** Cite. The ceiling is a Blackwell statement (blackwell-1953): no representation of the same channel exceeds it. |
| Pairwise map rebuilds exactly the posets (63 of 672 types) | EXACT-FINITE (pilot 05) | birkhoff-1937; doignon-1985/1999 | **Known.** Quasi-ordinal spaces are the quasi-orders. Cite. |
| k-ary map underestimates goal cost by at most n − k, sharp; exact costs from every state iff the family is rebuilt | EXACT-FINITE n <= 5 (pilot 05); prose proof | yoshikawa-2017 (Horn-rule arity); falmagne-2008-projections (a different projection) | **Not found.** Rule arity is known as a representation; a cost bound by arity was not found. Novelty is unverified until the Korte-Lovász rooted-set literature (korte-1991 ch. III) and falmagne-2011's projection chapter are read in full. |
| Universal blind curriculum lengths 12, 19 | EXACT-FINITE (pilot 02) | OEIS A062714; kleitman-1976; engen-2021 | **Known.** Cite. |
| Adaptive minimax n(n+1)/2 | EXACT-FINITE n <= 5 (pilot 02); prose general | goldman-1995; chen-2018-adaptivity (adaptivity in teaching) | **Not found** as stated. Lean candidate. |
| Minimum fixed design M(n) = A002104(n) | EXACT-FINITE n <= 4; formula from prose | OEIS A000522/A002104 (counting); eberhardt-2005 (analogous DAG count) | Counting identity **known**; its role as a design minimum **not found**. Lean target `fixed_design_card_ge`. |
| EVSI beats entropy on regret (21%) | SIMULATION (exact posteriors, toy) | golovin-2010; javdani-2014; chen-2015-aaai | **Known direction.** The size is the toy's. |
| Graphon distance converges while a marked target's cost differs by half the domain | EXACT-FINITE (labs 05-10 geometry) | lovasz-2012 (cut distance is a global, unrooted metric) | **Known in kind.** Cut distance does not control rooted or marked quantities. Cite. |
| Learner-state space is a partial cube with Gromov δ up to ⌊n/2⌋ | EXACT-FINITE n <= 5 | eppstein-2008-media, doignon-1997 (partial cube); δ of the hypercube itself grows linearly in n (standard; not registered) | Partial cube **known**. The δ bound for learning-space state graphs is **not checked**; it is consistent with the hypercube case. |
| Representations tie on decision regret at equal budget | SIMULATION (mastery 06) | blackwell-1953 (a representation is a garbling of the data; it cannot exceed the channel) | **Expected.** The tie is the toy's. |
| AND merge never exact for single offers; macros restore transitions, not costs | EXACT-FINITE (labs 05-10 granularity) | givan-2003; li-2006-abstraction; Kemeny & Snell 1960; buchholz-1994 | **Known in kind.** The instance is the lab's. |
| Locally consistent contexts with no global state (11.4% of tree covers) | EXACT-FINITE (labs 05-10 context) | vorobev-1962; abramsky-2011; freuder-1982 (on a tree of binary constraints, local consistency implies global); dechter-2003 | **Known in kind.** It occurs because the topology is a high-arity (global) constraint, which takes it outside Freuder's tree theorem. It does not reopen h7a (§7, Q4). |
| Resolvent sets spillover (3.8× between nodes) | SYMBOLIC (labs 05-10 dynamics) | katz-1953 | **Known.** |
| Serial vs parallel memory: same transfer function | SYMBOLIC (mastery 02) | zhang-1991; bellman-1970 | **Known in kind.** Calibration row. |
| Attention × efficiency: rank 1 | SYMBOLIC (mastery 05) | bellman-1970 | **Known in kind.** Calibration row. |
| Self-selected help reverses the sign (+.15 true, −.29 observed) | EXACT-FINITE (mastery 05) | heckman-1979; rosenbaum-1983 | **Known.** Calibration row. |
| Joint mastery claim [.60, .90] from marginals, [.63, .66] from pairs | EXACT-FINITE (mastery 01) | hailperin-1965; vorobev-1962 | **Known.** Fréchet and Hailperin LP bounds. The .60 lower bound is also LearnerSim's Lean `MultipleClaims` union bound (`PRIOR-ART.md` in this directory). |
| Expertise reversal: guidance beats retrieval below p* = (g − f)/(s − f) iff f < g < s | SYMBOLIC (mastery 04) | none found as a closed form | **Elementary algebra of the toy model.** No novelty claimed. The screen item KTL-SCREEN stands on it as a model property. |
| Independent success under external routes, [80%, 100%] | SYMBOLIC (scope follow-on E) | horowitz-1995; manski-2003 | **Known.** |

---

## 7. The six candidate questions (plan §7): novelty verdicts

Verdict scale (plan §7): **answered**, **partly answered**, **open**. "Open" means not found in the sources searched,
not a priority claim. No priority claim is made before a full-text search of each verdict's nearest sources.

**Q1. When are two topologies observationally indistinguishable but instructionally distinguishable?**
**PARTLY ANSWERED.**
- *Indistinguishability* is answered in each strand's own model class:
  - Markov equivalence (verma-1990);
  - BLIM forward/backward gradedness and Jacobian rank (spoto-2013, stefanutti-2012, heller-2017);
  - CDM partial identifiability (gu-2020);
  - structural identifiability (bellman-1970).
- *Instructional relevance* of an unresolved distinction is answered abstractly by ECD/DRD (golovin-2010,
  javdani-2014) and by identification for decision (manski-2008).
- Not found: the combination for **learning spaces observed through learning-specific channels** (gated exposure,
  learner choice, persistent mastery, offers that change the state). That combination is the observability map's job.
  It is an application, and its calibration rows are known results restated exactly.

**Q2. What is the minimum intervention that distinguishes them?**
**PARTLY ANSWERED.**
- Known minimum-experiment counts exist for causal DAGs (eberhardt-2005; hauser-2014).
- Known teaching-set sizes exist for concept classes (goldman-1995).
- Assessment-design conditions exist for CDMs (xu-2017) and restricted HMMs (liu-2025-hmm).
- Optimal adaptive designs are NP-hard in general (hyafil-1976), with near-optimal surrogates (golovin-2011).
- Not found: the minimum number of practice-offer experiments to decide a shortest curriculum on an antimatroid
  (pilot 04's M(n)), or to separate two learning spaces, when the experiment changes the learner. That is open, with
  M(n) the lab's candidate. Its counting identity is OEIS A002104; its optimality is EXACT-FINITE for n <= 4 only.

**Q3. When does changing grain preserve optimal instructional decisions?**
**ANSWERED in general, PARTLY for learning spaces.**
- The abstraction hierarchy answers it for MDPs (li-2006-abstraction; givan-2003): a*-irrelevance preserves optimal
  actions, and model-irrelevance preserves everything.
- Lumpability answers it for chains (Kemeny & Snell, 1960; buchholz-1994).
- Approximate abstraction bounds the regret (abel-2016).
- In KST, projections of learning spaces are learning spaces (falmagne-2008-projections).
- In CDMs, merged attributes give equivalence classes (gu-2020).
- What is the lab's: the action-menu-specific test (which merges are exact for single offers, which for macros), which
  is the abstraction hierarchy applied with the action set as a parameter.

**Q4. When can local evidence across contexts be glued into a general competence claim?**
**ANSWERED in general.**
- The marginal problem: a consistent family extends iff its cover is acyclic in Vorob'ev's sense (vorobev-1962).
- Contextuality as sheaf non-extendability (abramsky-2011; abramsky-2017; `CONTEXTUALITY-METHODS-REVIEW.md`).
- Local-to-global consistency in constraint networks (freuder-1982; dechter-2003).
- Sharp bounds when no joint is assumed (hailperin-1965).
- **h7a is not reopened by this.** The lab's obstruction is finite relational gluing under a high-arity constraint (the
  antimatroid), not a cohomology the grain-sheaf design could localize.
  - The (h7a) decision (UNANSWERABLE, `studies/identifiability/grain-sheaf/`) concerned locating a grain inconsistency
    in learner data.
  - L4's requirement checks need SAT consistency, which Z3 already gives (plan §3, WP5).
- Reopen only if an L4 case needs more than SAT consistency, as the plan already says.

**Q5. What are the upper and lower bounds on the value of a new kind of observation?**
**ANSWERED in theory, OPEN in application.**
- Lower bound 0 and upper bound EVPI (howard-1966).
- The Blackwell order decides "better for every decision" (blackwell-1953).
- Le Cam deficiency gives the quantitative gap (lecam-1964; torgersen-1991).
- Computing these for our channels is open, and hard in general (krause-2009). Exact enumeration on n <= 5 worlds can
  compute them. That is KTL-BENCH's "information ceilings first".
- Mastery 07's 84.6% ceiling is an instance: a goal-probe channel garbles the edge set.

**Q6. Which structural properties stay invariant across binary, graded and continuous representations?**
**PARTLY ANSWERED.**
- Binary → polytomous is answered for KST (stefanutti-2020): union closure splits into four properties, two vacuous in
  the binary case; Birkhoff and Doignon-Falmagne generalize.
- Competence → performance maps are answered (heller-2015; stefanutti-2017). CDM ordinal responses are answered
  (culpepper-2019).
- Binary or graded → continuous coupled state (E3, LearnerSim's L = K + Mθ) is **open** in the sources searched.
  - No theorem says which antimatroid properties (accessibility, union closure, the partial-cube geometry) survive
    thresholding a continuous state.
  - This is where the lab can contribute (KTL-DYN; scope follow-on C).

---

## 8. What this changes for the queue

1. **Calibration rows are known theorems, so the map can be built from them.**
   - Gated logs: prerequisite and reversal (positivity; rosenbaum-1983, petersen-2012).
   - 5% noise erasing sparsity (BLIM identifiability; spoto-2013, heller-2017).
   - Paired worlds and serial/parallel memory (structural indistinguishability; zhang-1991, bellman-1970).
   - Attention × efficiency (bellman-1970).
   - Self-selected help (heckman-1979).

   Each cell still has to be computed exactly on the lab's worlds for the separable-cell rule to take effect (David,
   18 Dec). The literature says what the answer should be, which is a check on the map.
2. **New lead for M1/M2:** liu-2025-hmm (identifiability of restricted HMMs with absorbing states, and design conditions
   for intervention studies). Read it in full before the observability map's trajectory column is built.
3. **KTL-DX** sits in the gap of §4.4: DRD guarantees assume tests that do not change the hypothesis, and practice
   offers do. State this in its registration as the reason the toy is not just javdani-2014 re-run.
4. **Lean (M1):** the established theorems worth a library entry first are:
   - Birkhoff (birkhoff-1937);
   - the learning-space ⇔ antimatroid equivalence (cosyn-2009);
   - the Boole-Fréchet bounds (hailperin-1965);
   - the lumpability criterion (Kemeny & Snell, 1960; buchholz-1994).

   These sit beside the lab's own targets (`docs/notes/knowledge-topology-lab-labs-05-10/LEAN_TARGETS.md`). Each is
   stated from the source read in full, not from this extraction.
5. **Reads still owed before any priority claim:**
   - korte-1991 ch. III and falmagne-2011's projection chapter (for the n − k bound);
   - heller-2017 and spoto-2013 in full (for the BLIM calibration row's exact conditions);
   - liu-2025-hmm.

   These are queued in the KTL item; none blocks M1.

## 9. Search record

- Crossref, DataCite and the arXiv API were used to resolve every reference added on 18 Dec, with title, first author
  and year checked.
- `data/find_open_copy.py` (OpenAlex, Semantic Scholar, ERIC) was run on every new DOI, and its results are recorded
  in each register entry.
- One web search was made for an open copy of heller-2017; none was found (a Tübingen repository record returned
  HTTP 503).
- OEIS entries A062714, A000522, A002104, A119770, A224913, A001035 and A000112 were read live on 18 Dec 2026.
- Searches sent only general topic terms and titles. No study text, number or design detail was sent out.
- Not registered (no DOI or not needed): the OEIS entries themselves; Radomirović (2012), cited through A062714; Kemeny & Snell (1960), a 1960 book with no DOI and no open copy, cited for the standard lumpability definition beside buchholz-1994.
