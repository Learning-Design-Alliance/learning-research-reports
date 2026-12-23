"""KTL fiber lab (handover §6 step 3; plan §12 C and the granularity row §10): which grains of LearnerSim's own state
keep every claim the programme issues, and which evolve as a Markov chain of their own?

Reads no corpus and no sealed or held-out value. LearnerSim pinned at dev ba027c4. Exact rationals throughout.

QUESTION. For a coarse map phi from fine learner state to coarse state (KC levels, skill averages, average plus
schema, the module grain, the orbit of a symmetry, the claim reader's own view), check
  (a) claim sufficiency: C = g o phi exactly, for each claim the programme issues (fiber_core.claim_sufficiency);
  (b) transition commutation: phi o T_a = T'_a o phi, i.e. Kemeny-Snell strong lumpability per action
      (fiber_core.strong), plus Buchholz exact lumpability and the weaker "Markov from the programme's start state"
      (fiber_core.weak_from_start, to a stated horizon);
  (c) the fibers where (a) or (b) fail, with a witness pair each;
  (d) per claim and action menu, the coarsest valid grain (the probabilistic-bisimulation quotient of the claim
      partition, fiber_core.coarsest), and which named grain, if any, attains it.

MODELS (fiber/ls_models.py, every kept and dropped term listed there)
  P0  the scope follow-on's 18-state toy, reproduced against its committed results.json (regression).
  P1  LS-pair: one skill of two KCs (one hyperedge), composability off / count / instruction, forgetting off / on,
      coupling at the default and off (c = 0, LearnerSim's growth-coupling ablation).
  P2  LS-module: two skills of two KCs, composability off / count, coupling default / off.
  Action menus: NAMED (practise KC k, a skill's combination, instruction), ANON_SKILL (a random KC of a named skill),
  ANON_MODULE (a random KC of the module), WEAKEST_IN_SKILL (the lowest KC of a named skill: a macro executed below
  the coarse grain), ANON_SKILL_SINGLE (ANON_SKILL without combinations or instruction: single-KC practice only), ANON_MODULE_SINGLE
  (a random KC of the module, single practice only; the two-skill module).
  A grain's verdict holds for the menu it is checked on and no other (labs 05-10: a merged map
  states the action menu it is exact for).

LABELS. Every verdict EXACT-FINITE on the stated model; weak_from_start says the horizon it reached. The parametric
statements (which couplings make a grain lumpable) are in fiber_symbolic.py (SYMBOLIC) and the general lemmas in
LearnerSim formal/supports (LEAN-PROVED). Nothing here is SIMULATION, so no registration, floor or feasibility record
applies (lab README).

Run from the lab folder: python3 fiber/fiber_lab.py   (about a minute; CHECKPOINT=short)
Output: fiber/out/fiber_lab.json
"""
from __future__ import annotations

import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
LAB = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(LAB, '..', '..', '..'))

from fiber_core import assess, claim_sufficiency, coarsest, refines, self_test, strong, weak_from_start  # noqa: E402
from ls_models import Module, PILOT_CLAIM, PILOT_MAPS, pilot_chain  # noqa: E402

PIN = 'LearnerSim dev ba027c4 (Merge PR #549, 2026-12-18)'


def p0_pilot():
    ch = pilot_chain()
    ref = json.load(open(os.path.join(REPO, 'docs/notes/knowledge-topology-lab-scope-followon/results.json')))
    ref = ref['abstraction']['models']
    rows, match = {}, True
    for name, phi in PILOT_MAPS.items():
        cs = claim_sufficiency(ch, phi, PILOT_CLAIM)
        st = strong(ch, phi)
        rows[name] = {'n_fibers': cs['n_fibers'], 'claim_sufficient': cs['sufficient'],
                      'fraction_states_claim_ambiguous': cs['fraction_states'],
                      'fraction_states_transition_ambiguous': st['fraction_states_ambiguous'],
                      'per_action': st['per_action'],
                      'claim_witness': cs['witness'], 'transition_witness': st['witness'],
                      'weak_from_start': weak_from_start(ch, phi, horizon=8) if not st['lumpable'] else 'strong'}
        r = ref[name]
        same = (r['n_groups'] == cs['n_fibers']
                and Fr(r['fraction_states_claim_ambiguous']).limit_denominator(100) == Fr(cs['fraction_states'])
                and Fr(r['fraction_states_transition_ambiguous']).limit_denominator(100) == Fr(st['fraction_states_ambiguous']))
        rows[name]['matches_committed'] = same
        match &= same
    q = coarsest(ch, PILOT_CLAIM)
    return {'label': 'EXACT-FINITE', 'states': len(ch.states), 'maps': rows, 'all_match_committed': match,
            'coarsest_valid_blocks': len(set(q.values())),
            'note': 'The committed pilot counts a state "transition ambiguous" when its fiber holds two states whose '
                    'images under some action fall in different fibers: Kemeny-Snell strong lumpability on a '
                    'deterministic chain. 10/18 for mean_plus_structure is reproduced.'}


def run_model(mod: Module, menus=None, horizon=6):
    out = {'states': None, 'menus': {}}
    claims = mod.claims()
    grains = mod.grains()
    for menu in (menus or list(mod.menus())):
        ch = mod.chain(menu)
        out['states'] = len(ch.states)
        g_res = {}
        for g, phi in grains.items():
            r = assess(ch, phi, claims, horizon=horizon)
            g_res[g] = {
                'n_fibers': r['n_fibers'],
                'claims_kept': sorted(c for c, v in r['claims'].items() if v['sufficient']),
                'claims_lost': {c: v['witness'] for c, v in r['claims'].items() if not v['sufficient']},
                'strong_lumpable': r['strong']['lumpable'],
                'strong_per_action': r['strong']['per_action'],
                'fraction_states_transition_ambiguous': r['strong']['fraction_states_ambiguous'],
                'transition_witness': r['strong']['witness'],
                'exactly_lumpable': r['exact']['exactly_lumpable'],
                'weak_from_start': r['weak_from_start'],
            }
        coarse = {}
        for c, f in claims.items():
            q = coarsest(ch, f)
            qf = lambda s, q=q: q[s]
            valid = [g for g in grains if c in g_res[g]['claims_kept'] and g_res[g]['strong_lumpable']]
            attains = [g for g in valid if refines(ch, qf, grains[g])]
            nmin = min((g_res[g]['n_fibers'] for g in valid), default=None)
            best = [g for g in valid if g_res[g]['n_fibers'] == nmin]
            coarse[c] = {'coarsest_blocks': len(set(q.values())), 'valid_named_grains': valid,
                         'coarsest_named': best, 'named_attaining_coarsest': attains,
                         'gap_blocks': (nmin - len(set(q.values()))) if best else None}
        out['menus'][menu] = {'grains': g_res, 'coarsest_per_claim': coarse}
    return out


def variants():
    V = {}
    for comp in ('off', 'count', 'instruction'):
        for forget in (False, True):
            for coup in ('default', 'off'):
                kw = {} if coup == 'default' else {'c_in': 0, 'c_out': 0}
                name = f'pair/comp={comp}/forget={int(forget)}/coupling={coup}'
                V[name] = Module([[0, 1]], composability=comp, forgetting=forget, name=name, **kw)
    for comp in ('off', 'count'):
        for coup in ('default', 'off'):
            kw = {} if coup == 'default' else {'c_in': 0, 'c_out': 0}
            name = f'module/comp={comp}/forget=0/coupling={coup}'
            V[name] = Module([[0, 1], [2, 3]], composability=comp, name=name, **kw)
    return V


def summarise(models):
    """Per claim and menu, at LearnerSim's defaults (coupling on, forgetting off/on, flag off and on)."""
    S = {}
    for name, m in models.items():
        for menu, r in m['menus'].items():
            for c, v in r['coarsest_per_claim'].items():
                S.setdefault(name, {}).setdefault(menu, {})[c] = (
                    v['coarsest_named'], v['coarsest_blocks'], v['gap_blocks'])
    return S


def main():
    st = self_test()
    if not st['all_pass']:
        raise SystemExit(f'self-test failed: {st}')
    out = {'pin': PIN, 'label': 'EXACT-FINITE (exact rationals; weak_from_start to its stated horizon)',
           'self_test': st, 'P0_pilot': p0_pilot(), 'models': {}}
    for name, mod in variants().items():
        out['models'][name] = run_model(mod)
    out['summary_coarsest_named'] = summarise(out['models'])
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    with open(os.path.join(HERE, 'out', 'fiber_lab.json'), 'w') as f:
        json.dump(out, f, indent=1, sort_keys=True, default=str)
    print('P0 reproduces committed toy:', out['P0_pilot']['all_match_committed'])


if __name__ == '__main__':
    main()
