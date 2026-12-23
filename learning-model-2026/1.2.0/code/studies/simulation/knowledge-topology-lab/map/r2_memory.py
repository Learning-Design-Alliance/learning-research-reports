"""KTL map row R2: serial vs parallel memory stores (identical transfer functions; which design separates them).

Reads no corpus. SymPy (SYMBOLIC) for the identities, Z3 (nonlinear real arithmetic) for the physical-twin question.

Worlds (linear compartments, ktl.kernel.LinearStores; mastery series 02's toy, here in general form):
  SERIAL    fast store F (loaded by practice, decays at lf, consolidates into S at c); slow store S decays at ls;
            readout y = F + S.
  PARALLEL  two independent stores loaded by the same practice with weights 1 - w and w, decaying at a and b;
            readout y = sum.
  Twin map: a = c + lf, b = ls, w = c / (a - b).
Claims checked:
  1. Transfer functions equal under the twin map (SYMBOLIC). So for every input schedule u(t) (any practice
     timing, any spacing, any number of sessions), y = h * u is equal: every outcome-only channel ties (log, snapshot,
     delayed probe, any readout noise applied to y), because the observation law is a function of y.
  2. A delayed probe does not separate them (a special case of 1, stated because the paired-worlds rule, delayed
     answers on new items, separates a different pair; C3's pair is not this one).
  3. A selective disruption of the fast store (a fraction q removed at time tau) separates them: the difference at
     tau + d is -q w exp(-a tau - b d), never 0 for q, w > 0 (SYMBOLIC).
  4. The tie needs the twin to be physical: a parallel twin with weights in [0, 1] exists iff lf >= ls. Z3 checks
     (a) no c, lf, ls > 0 with lf < ls has a twin with w in [0, 1] (unsat), and (b) lf >= ls always has one (the
     negation is unsat). When lf < ls the serial world's impulse response is not a nonnegative mixture of two
     exponentials (exponential sums are unique), so a dense readout separates it from every parallel world.
  5. A store-specific readout (one that reads S alone, e.g. a measure that the fast store cannot reach) separates
     them: C = (0, 1) gives different transfer functions (SYMBOLIC).
Output: out/map/r2_memory.json. Run from the lab folder: python3 map/r2_memory.py (a few seconds).
"""
import json, os, sys
import sympy as sp
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ktl.kernel import LinearStores, symbolic_tie

c, lf, ls, z, t, tau, d, q = sp.symbols('c lf ls z t tau d q', positive=True)
a, b = c + lf, ls
w = c / (a - b)

serial = LinearStores(sp.Matrix([[-(c + lf), 0], [c, -ls]]), sp.Matrix([1, 0]), sp.Matrix([[1, 1]]), 'SERIAL')
parallel = LinearStores(sp.Matrix([[-a, 0], [0, -b]]), sp.Matrix([1 - w, w]), sp.Matrix([[1, 1]]), 'PARALLEL')


def main():
    Hs, Hp = serial.transfer(z), parallel.transfer(z)
    tie = symbolic_tie(Hs, Hp)
    hs = sp.exp(-a * t) + w * (sp.exp(-b * t) - sp.exp(-a * t))   # serial impulse response (closed form)
    hp = (1 - w) * sp.exp(-a * t) + w * sp.exp(-b * t)
    imp_tie = symbolic_tie(hs, hp)
    # 3. selective disruption: remove q of the fast store at tau, read at tau + d
    #    serial: the removed fast mass would have produced exp(-a d) + w(exp(-b d) - exp(-a d)) more output
    #    parallel: the removed fast-store mass decays alone: (1 - w) exp(-a tau) exp(-a d)
    fast_s = sp.exp(-a * tau)                 # serial fast store at tau after a unit impulse
    fast_p = (1 - w) * sp.exp(-a * tau)       # parallel fast store at tau
    loss_s = q * fast_s * (sp.exp(-a * d) + w * (sp.exp(-b * d) - sp.exp(-a * d)))
    loss_p = q * fast_p * sp.exp(-a * d)
    diff = sp.simplify(-(loss_s) + loss_p)
    disruption_formula_ok = symbolic_tie(diff, -q * w * sp.exp(-a * tau - b * d))
    # 5. store-specific readout
    Cs = LinearStores(serial.A, serial.B, sp.Matrix([[0, 1]])).transfer(z)
    Cp = LinearStores(parallel.A, parallel.B, sp.Matrix([[0, 1]])).transfer(z)
    slow_readout_tie = symbolic_tie(Cs, Cp)
    # 4. physical twin (Z3)
    import z3
    C, LF, LS, W = z3.Reals('c lf ls w')
    pos = [C > 0, LF > 0, LS > 0]
    s1 = z3.Solver()
    s1.add(*pos, LF < LS, W >= 0, W <= 1, W * (C + LF - LS) == C)
    r_a = str(s1.check())
    s2 = z3.Solver()
    s2.add(*pos, LF >= LS, z3.Not(z3.Exists([W], z3.And(W >= 0, W <= 1, W * (C + LF - LS) == C))))
    r_b = str(s2.check())
    out = {
        'row': 'R2 serial vs parallel memory',
        'transfer_serial': str(sp.factor(Hs)), 'transfer_parallel': str(sp.factor(Hp)),
        'transfer_functions_equal': tie, 'impulse_responses_equal': imp_tie,
        'outcome_only_channels': 'not separable (every log, snapshot or delayed probe is a function of y = h * u)',
        'selective_fast_store_disruption': {'difference_at_tau_plus_d': str(diff), 'equals_-q*w*exp(-a*tau-b*d)':
                                            disruption_formula_ok, 'verdict': 'separable (nonzero for q, w > 0)'},
        'slow_store_specific_readout': {'transfer_serial': str(sp.factor(Cs)), 'transfer_parallel': str(sp.factor(Cp)),
                                        'equal': slow_readout_tie},
        'physical_twin_z3': {'lf_lt_ls_has_twin_with_w_in_0_1': r_a, 'lf_ge_ls_lacks_twin': r_b,
                             'reading': 'unsat/unsat: a nonnegative parallel twin exists iff lf >= ls',
                             'z3': z3.get_version_string()},
        'labels': {'1-2,3,5': 'SYMBOLIC', '4': 'SOLVER-PROVED (nonlinear real arithmetic, no bound on values)'},
        'literature': 'zhang-1991, bellman-1970 (compartmental indistinguishability); LITERATURE.md 5.2 item 1',
    }
    assert tie and imp_tie and disruption_formula_ok and not slow_readout_tie and r_a == 'unsat' and r_b == 'unsat'
    os.makedirs('out/map', exist_ok=True)
    with open('out/map/r2_memory.json', 'w') as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write('\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
