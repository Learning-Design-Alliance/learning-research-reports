"""KTL map row R5: E3's covariance as a susceptibility (what is identifiable from a covariance, a lagged log, or an
assigned practice design).

Reads no corpus. SymPy, exact rationals (SYMBOLIC). Linear-Gaussian worlds, so a law is equal iff its means and
covariances are equal, and every statement below is an exact equality or inequality of those moments.

Handover section 4: "In a coupled linear model, the resolvent, not the spectral radius, sets where practice spills
over ... For E3, the question is whether its covariance gives a usable susceptibility." E3 carries a static population
prior covariance over (g, module) states (k16-real: N(0, I) prior plus the adopted LLM / LEX covariance priors), so
its covariance is of the SNAPSHOT kind below.

Worlds (two skills; x_{t+1} = A x_t + u_t + eps_t, eps ~ N(0, Q), stationary):
  INFLUENCE   A = [[1/2, 0], [1/4, 1/2]] (practice on skill 1 spills into skill 2), Q = I.
  COMMON      A = 0, Q = Sigma_INFLUENCE (no spillover; the same stationary covariance from correlated shocks).
  FACTOR      a dynamic common factor: x = lambda g + e, g_{t+1} = rho g_t + eta, lambda = (1, 1), rho = 1/2,
              var(eta) = 1, e ~ N(0, D) white, D = diag(1/2, 1/2). No spillover at all.
  VAR-TWIN    the VAR(1) with A* = Sigma_1 Sigma_0^-1 and Q* = Sigma_0 - A* Sigma_0 A*^T, matching FACTOR's lag-0 and
              lag-1 moments (Q* checked positive definite).
Susceptibility: the steady-state response to sustained practice u on skill j is R e_j, R = (I - A)^-1 (Katz/Leontief
resolvent). Channels: SNAPSHOT (Sigma_0: one cross-section of states, E3's prior covariance), LAG-1 (Sigma_0, Sigma_1:
repeated measures without intervention), LAG-2 (adds Sigma_2), ASSIGNED (a randomised sustained practice input on
skill 1: the mean shift R e_1). The forecast of a never-met skill from a met one, Sigma_21 / Sigma_11 (what COVAR-NEAR
and the transfer battery read), is computed in every world.
Output: out/map/r5_susceptibility.json. Run from the lab folder: python3 map/r5_susceptibility.py.
"""
import json, os
import sympy as sp

Rt = sp.Rational
I2 = sp.eye(2)


def stationary(A, Q):
    """Solve Sigma = A Sigma A^T + Q (discrete Lyapunov), exactly."""
    s = sp.symbols('s11 s12 s22')
    S = sp.Matrix([[s[0], s[1]], [s[1], s[2]]])
    eqs = list(S - A * S * A.T - Q)
    sol = sp.solve([eqs[0], eqs[1], eqs[3]], s, dict=True)[0]
    return S.subs(sol)


def lag(A, S, k):
    return (A ** k) * S


def summary(name, A, S0, R):
    return {'A': str(A.tolist()), 'Sigma0': str(S0.tolist()), 'resolvent': str(R.tolist()),
            'spillover_1_to_2': str(R[1, 0]), 'forecast_coef_2_on_1': str(S0[1, 0] / S0[0, 0])}


def main():
    A_inf = sp.Matrix([[Rt(1, 2), 0], [Rt(1, 4), Rt(1, 2)]])
    S_inf = stationary(A_inf, I2)
    A_com, S_com = sp.zeros(2), S_inf
    R_inf, R_com = (I2 - A_inf).inv(), I2
    # factor world
    lam, rho, D = sp.Matrix([1, 1]), Rt(1, 2), sp.diag(Rt(1, 2), Rt(1, 2))
    vg = 1 / (1 - rho ** 2)
    F0 = lam * lam.T * vg + D
    F = [F0] + [lam * lam.T * vg * rho ** k for k in (1, 2, 3)]
    A_tw = F[1] * F0.inv()
    Q_tw = sp.simplify(F0 - A_tw * F0 * A_tw.T)
    T = [F0] + [lag(A_tw, F0, k) for k in (1, 2, 3)]
    R_fac, R_tw = I2, (I2 - A_tw).inv()
    res = {
        'row': 'R5 E3 covariance as susceptibility',
        'worlds': {'INFLUENCE': summary('INFLUENCE', A_inf, S_inf, R_inf),
                   'COMMON': summary('COMMON', A_com, S_com, R_com),
                   'FACTOR': {'Sigma0': str(F0.tolist()), 'Sigma1': str(F[1].tolist()), 'Sigma2': str(F[2].tolist()),
                              'resolvent': 'I (no spillover)', 'forecast_coef_2_on_1': str(F0[1, 0] / F0[0, 0])},
                   'VAR-TWIN': {**summary('VAR-TWIN', A_tw, T[0], R_tw), 'Q': str(Q_tw.tolist()),
                                'Q_positive_definite': bool(Q_tw.is_positive_definite),
                                'Sigma2': str(T[2].tolist())}},
        'cells': [
            {'worlds': ['INFLUENCE', 'COMMON'], 'channel': 'SNAPSHOT', 'verdict':
             'not separable' if S_inf == S_com else 'separable',
             'note': 'equal Sigma0 by construction (any Sigma0 has the A = 0 twin); spillover 1->2 '
                     f'{R_inf[1, 0]} vs 0; forecast coefficient equal ({S_inf[1, 0] / S_inf[0, 0]})'},
            {'worlds': ['INFLUENCE', 'COMMON'], 'channel': 'LAG-1', 'verdict':
             'separable' if lag(A_inf, S_inf, 1) != lag(A_com, S_com, 1) else 'not separable',
             'note': 'Sigma1 = A Sigma0 identifies A = Sigma1 Sigma0^-1 within the VAR(1) class'},
            {'worlds': ['INFLUENCE', 'COMMON'], 'channel': 'ASSIGNED', 'verdict':
             'separable' if R_inf[:, 0] != R_com[:, 0] else 'not separable',
             'note': f'mean shift of skill 2 per unit sustained practice on skill 1: {R_inf[1, 0]} vs 0'},
            {'worlds': ['FACTOR', 'VAR-TWIN'], 'channel': 'SNAPSHOT + LAG-1', 'verdict':
             'not separable' if (T[0] == F0 and T[1] == F[1]) else 'separable',
             'note': f'VAR-TWIN reads a spillover 1->2 of {R_tw[1, 0]} where FACTOR has none'},
            {'worlds': ['FACTOR', 'VAR-TWIN'], 'channel': 'LAG-2', 'verdict':
             'separable' if T[2] != F[2] else 'not separable',
             'note': 'A*^2 Sigma0 = rho^2 lambda lambda^T v only if v lambda^T Sigma0^-1 lambda = 1, false when D > 0'},
            {'worlds': ['FACTOR', 'VAR-TWIN'], 'channel': 'ASSIGNED',
             'verdict': 'separable' if R_tw[:, 0] != R_fac[:, 0] else 'not separable',
             'note': f'FACTOR: no mean shift on skill 2; VAR-TWIN: {R_tw[1, 0]}'},
        ],
        'what_is_identified': {
            'SNAPSHOT (E3 prior covariance)': 'the forecast of a never-met skill from met ones (Sigma_cw Sigma_ww^-1, '
                                             'equal in every world sharing Sigma0); NOT the susceptibility',
            'LAG-1': 'A within the VAR(1) class; confounded by a dynamic common factor (FACTOR vs VAR-TWIN tie)',
            'LAG-2 and more': 'separates a dynamic common factor with unique variance from a VAR(1)',
            'ASSIGNED': 'the resolvent column R e_j directly',
        },
        'label': 'SYMBOLIC (exact rational moments; linear-Gaussian, so equal moments are equal laws)',
        'literature': 'katz-1953 (resolvent influence); LITERATURE.md 5.2 item 6; LearnerSim RivalPairs influence '
                      'vs common cause on second moments (LEAN-PROVED)',
    }
    assert S_inf == S_com and T[0] == F0 and T[1] == F[1] and T[2] != F[2] and Q_tw.is_positive_definite
    os.makedirs('out/map', exist_ok=True)
    with open('out/map/r5_susceptibility.json', 'w') as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write('\n')
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
