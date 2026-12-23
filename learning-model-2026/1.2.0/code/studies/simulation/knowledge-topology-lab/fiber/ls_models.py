"""KTL fiber lab, the models: the scope follow-on's toy (reproduced) and finite LearnerSim modules (LS-fiber).

Reads no corpus. LearnerSim is pinned at dev ba027c4 (Merge PR #549, 18 Dec 2026). Each term of LS-fiber is the
pinned code's, discretised; what is kept and what is left out is listed here and nowhere else.

LS-FIBER (a module of KCs grouped into skills; exact rationals)
  Level      each KC k has an ordinal level l_k in {0, ..., m-1} (m = 3), the share theta/L of its limit, binned.
             l_k = m-1 is the claim target: f_k(theta) >= CUT .80 (model/claim_reader.py:99, CUT, TAU = 0.80, 0.95).
             Claims are read on the true state (the claim's target, claim_reader's CLAIM_TARGET), not on E3's posterior.
  Growth     practising k raises l_k by one with probability a (1 - l_k / L_k), L_k = (m-1) + sum_j c_kj l_j: the
             practice gain G_PRACTICE ... max(0, 1 - theta/L) (world.py:3506) with the effective limit L = K + M theta
             (World.limit, world.py:1585-1588), so a KC's gain depends on the levels of the KCs it is coupled to.
             c_kj = c_in inside a skill, c_out across skills (Omega's overlap: components share a domain or not).
             Default a = 1/2, c_in = 1/2, c_out = 1/4; coupling is on in LearnerSim by default (C_COUPLING .80,
             world.py:372), and c = 0 is its ablation (ABL_GROWTH_COUP, world.py:1586).
  Combination  practising a skill's combination trains each of its KCs (independently, each by its own growth law):
             "practising a combination trains its parts in every world" (model/composability.py, docstring).
  Composability  one structure state z_s in {0, 1} per skill family (model/composability.py). Flag OFF
             (COMPOSABILITY_ENABLED False, the default): z = 1 from the start and never changes. Flag ON, rule "count"
             with n_star 1 (the family of a two-KC skill has one combination): z_s becomes 1 when the combination is
             first met. Rule "instruction": an instruction action flips z_s with probability p_instruction 1/2. z never
             returns to 0 (MONO). z changes no level (composability acts on responses only).
  Forgetting (optional, the pair model) a KC not used by the action falls one level with probability f = 1/4, never
             below its floor: floor = max(theta0, FLOOR_FRAC peak) (world.py:2554, FLOOR_FRAC .5, world.py:379), binned
             as floor(peak / 2), so the state carries each KC's peak level.
  Left out   lessons and attachment, the daily state, effort and engagement, item memory, chunks' discovery route,
             beliefs, the calendar (one action is one step), and E3's posterior (claims read the true state).

CLAIMS (functions of the fine state; each names its source)
  KC_k          l_k = m-1: the component mastery claim's target (claim_reader).
  SKILL_CONJ_s  every KC of skill s at target: a conjunctive parent (formal ParentClaims, conj_le_each).
  SKILL_COMP_s  mean level of skill s >= (m-1) - 1/2: a compensatory parent (ParentClaims, compensatory_variance_floor).
  MODULE_CONJ / MODULE_COMP  the same over the module.
  INT_s         the integrated task answered by composition: every KC of s at target and z_s = 1 (composability.py,
                the AND gate under z = 1; the scope follow-on's target (2, 2, 1)).
  COMPOSITE_s   a composite item's level C = .5 min + .5 mean over its components (world.py:3012) at least 1: the
                worked route's level, as the response reads it.
"""
from __future__ import annotations

from fractions import Fraction as Fr
from itertools import product

from fiber_core import Chain

M_LEVELS = 3
TOP = M_LEVELS - 1


# ------------------------------------------------------------------------------------------- the scope follow-on toy
def pilot_chain():
    """docs/notes/knowledge-topology-lab-scope-followon/pilot.py, its abstraction block, as a deterministic chain."""
    states = list(product(range(3), range(3), range(2)))

    def tA(x):
        q, b, z = x
        return {(min(2, q + 1), b, z): 1}

    def tB(x):
        q, b, z = x
        return {(q, min(2, b + 1), z): 1}

    def tI(x):
        q, b, z = x
        return {(q, b, 1 if q >= 1 and b >= 1 else z): 1}

    return Chain(states, {'A': tA, 'B': tB, 'integration': tI}, start=(0, 0, 0), name='pilot')


PILOT_MAPS = {
    'mean_level': lambda x: x[0] + x[1],
    'thresholded_component_mastery': lambda x: (x[0] == 2, x[1] == 2),
    'levels_without_structure': lambda x: x[:2],
    'mean_plus_structure': lambda x: (x[0] + x[1], x[2]),
    'assisted_score': lambda x: int(x[0] >= 1 and x[1] >= 1),
    'target_only': lambda x: int(x == (2, 2, 1)),
    'full': lambda x: x,
}
PILOT_CLAIM = lambda x: int(x == (2, 2, 1))


# ------------------------------------------------------------------------------------------------------ LS-fiber
class Module:
    """A module: KCs 0..n-1 in skills (lists of KC ids), each skill one composability family."""

    def __init__(self, skills, *, a=Fr(1, 2), c_in=Fr(1, 2), c_out=Fr(1, 4), composability='off',
                 forgetting=False, f=Fr(1, 4), p_ins=Fr(1, 2), name=''):
        self.skills = [tuple(s) for s in skills]
        self.n = sum(len(s) for s in skills)
        self.skill_of = {k: i for i, s in enumerate(self.skills) for k in s}
        self.a, self.f, self.p_ins = _num(a), _num(f), _num(p_ins)
        self.c = [[Fr(0) if j == k else (_num(c_in) if self.skill_of[j] == self.skill_of[k] else _num(c_out))
                   for j in range(self.n)] for k in range(self.n)]
        self.comp = composability          # 'off' | 'count' | 'instruction'
        self.forgetting = forgetting
        self.name = name

    # a state is (levels, peaks, z): peaks () without forgetting, z all 1 with the flag off
    def states(self):
        S = len(self.skills)
        lv = list(product(range(M_LEVELS), repeat=self.n))
        zs = [tuple([1] * S)] if self.comp == 'off' else list(product((0, 1), repeat=S))
        out = []
        for l in lv:
            pks = [()] if not self.forgetting else [p for p in product(range(M_LEVELS), repeat=self.n)
                                                     if all(p[k] >= l[k] for k in range(self.n))]
            for p in pks:
                for z in zs:
                    out.append((l, p, z))
        return out

    def start(self):
        S = len(self.skills)
        return (tuple([0] * self.n), tuple([0] * self.n) if self.forgetting else (),
                tuple([1] * S) if self.comp == 'off' else tuple([0] * S))

    def up(self, k, l):
        if l[k] >= TOP:
            return Fr(0)
        L = TOP + sum(self.c[k][j] * l[j] for j in range(self.n))
        return self.a * (1 - l[k] / L)

    def _train(self, s, ks, z_after=None):
        """Train KCs ks (each up independently by its own law, read off the pre-state); forget the rest."""
        l, p, z = s
        dist = {}
        choices = []
        for k in range(self.n):
            if k in ks:
                u = self.up(k, l)
                choices.append([(l[k] + 1, u), (l[k], 1 - u)] if u else [(l[k], Fr(1))])
            elif self.forgetting and l[k] > p[k] // 2:
                choices.append([(l[k] - 1, self.f), (l[k], 1 - self.f)])
            else:
                choices.append([(l[k], Fr(1))])
        for combo in product(*choices):
            pr = Fr(1)
            for _, q in combo:
                pr *= q
            if not pr:
                continue
            nl = tuple(v for v, _ in combo)
            np_ = tuple(max(p[k], nl[k]) for k in range(self.n)) if self.forgetting else ()
            nz = z if z_after is None else z_after
            key = (nl, np_, nz)
            dist[key] = dist.get(key, 0) + pr
        return dist

    def kernels(self):
        K = {}
        for k in range(self.n):
            K[f'p{k}'] = (lambda s, k=k: self._train(s, {k}))
        for i, sk in enumerate(self.skills):
            if len(sk) < 2:
                continue
            def combo(s, i=i, sk=sk):
                z = s[2]
                nz = z
                if self.comp == 'count':        # n_star 1: met on first practice
                    nz = tuple(1 if j == i else v for j, v in enumerate(z))
                return self._train(s, set(sk), z_after=nz)
            K[f'combo{i}'] = combo
            if self.comp == 'instruction':
                def ins(s, i=i):
                    out = {}
                    for t, q in self._train(s, set()).items():   # time passes: forgetting acts on every KC
                        if t[2][i]:
                            out[t] = out.get(t, 0) + q
                            continue
                        tz = (t[0], t[1], tuple(1 if j == i else v for j, v in enumerate(t[2])))
                        out[tz] = out.get(tz, 0) + q * self.p_ins
                        out[t] = out.get(t, 0) + q * (1 - self.p_ins)
                    return out
                K[f'instruct{i}'] = ins
        return K

    def menus(self):
        """Action menus that name only a coarse state. Mixtures are uniform."""
        base = self.kernels()
        mix = lambda names: (lambda s: _mix([base[n](s) for n in names]))
        named = dict(base)
        skill = {}
        for i, sk in enumerate(self.skills):
            skill[f'skill{i}'] = mix([f'p{k}' for k in sk])
            for extra in (f'combo{i}', f'instruct{i}'):
                if extra in base:
                    skill[extra] = base[extra]
        module = {'any_kc': mix([f'p{k}' for k in range(self.n)])}
        combos = [n for n in base if n.startswith('combo')]
        if combos:
            module['any_combo'] = mix(combos)
        ins = [n for n in base if n.startswith('instruct')]
        if ins:
            module['any_instruct'] = mix(ins)
        weakest = {}
        for i, sk in enumerate(self.skills):
            def wk(s, sk=sk):
                lo = min(s[0][k] for k in sk)
                return _mix([base[f'p{k}'](s) for k in sk if s[0][k] == lo])
            weakest[f'weakest{i}'] = wk
            if f'combo{i}' in base:
                weakest[f'combo{i}'] = base[f'combo{i}']
        single = {f'skill{i}': skill[f'skill{i}'] for i in range(len(self.skills))}
        menus = {'NAMED': named, 'ANON_SKILL': skill, 'ANON_MODULE': module, 'WEAKEST_IN_SKILL': weakest,
                 'ANON_SKILL_SINGLE': single}
        if len(self.skills) > 1:
            menus['ANON_MODULE_SINGLE'] = {'any_kc': module['any_kc']}
        return menus

    def chain(self, menu):
        return Chain(self.states(), self.menus()[menu], start=self.start(), name=f'{self.name}/{menu}')

    # ------------------------------------------------------------------------------------------- claims and grains
    def claims(self):
        C = {}
        for k in range(self.n):
            C[f'KC_{k}'] = (lambda s, k=k: int(s[0][k] == TOP))
        for i, sk in enumerate(self.skills):
            C[f'SKILL_CONJ_{i}'] = (lambda s, sk=sk: int(all(s[0][k] == TOP for k in sk)))
            C[f'SKILL_COMP_{i}'] = (lambda s, sk=sk: int(Fr(sum(s[0][k] for k in sk), len(sk)) >= Fr(2 * TOP - 1, 2)))
            if len(sk) >= 2:
                C[f'INT_{i}'] = (lambda s, i=i, sk=sk: int(all(s[0][k] == TOP for k in sk) and s[2][i] == 1))
                C[f'COMPOSITE_{i}'] = (lambda s, sk=sk: int(Fr(min(s[0][k] for k in sk), 2)
                                                             + Fr(sum(s[0][k] for k in sk), 2 * len(sk)) >= 1))
        if len(self.skills) > 1:
            C['MODULE_CONJ'] = lambda s: int(all(v == TOP for v in s[0]))
            C['MODULE_COMP'] = lambda s: int(Fr(sum(s[0]), self.n) >= Fr(2 * TOP - 1, 2))
        return C

    def grains(self):
        sk = self.skills

        def orbit(s):
            l, p, z = s
            per = []
            for i, ks in enumerate(sk):
                kc = sorted(((l[k], p[k]) if p else (l[k],)) for k in ks)
                per.append((tuple(kc), z[i]))
            return tuple(sorted(per))

        def orbit_skill(s):     # symmetry inside each skill only (skills keep their names)
            l, p, z = s
            return tuple((tuple(sorted(((l[k], p[k]) if p else (l[k],)) for k in ks)), z[i]) for i, ks in enumerate(sk))

        G = {
            'FULL': lambda s: s,
            'KC_LEVELS+Z': lambda s: (s[0], s[2]),
            'KC_LEVELS': lambda s: s[0],
            'KC_MASTERED+Z': lambda s: (tuple(v == TOP for v in s[0]), s[2]),
            'KC_MASTERED': lambda s: tuple(v == TOP for v in s[0]),
            'SKILL_ORBIT+Z': orbit_skill,
            'SKILL_ORBIT': lambda s: tuple(x for x, _ in orbit_skill(s)),
            'SKILL_MINMEAN+Z': lambda s: (tuple((min(s[0][k] for k in ks), sum(s[0][k] for k in ks)) for ks in sk), s[2]),
            'SKILL_MEAN+Z': lambda s: (tuple(sum(s[0][k] for k in ks) for ks in sk), s[2]),
            'SKILL_MEAN': lambda s: tuple(sum(s[0][k] for k in ks) for ks in sk),
            'SKILL_COUNT+Z': lambda s: (tuple(sum(s[0][k] == TOP for k in ks) for ks in sk), s[2]),
            'MODULE_ORBIT+Z': orbit,
            'MODULE_ORBIT': lambda s: tuple(sorted(x for x, _ in orbit_skill(s))),
            'MODULE_MEAN+Z': lambda s: (sum(s[0]), s[2]),
            'MODULE_MEAN': lambda s: sum(s[0]),
            'CLAIMS_ONLY': (lambda s, C=tuple(self.claims().values()): tuple(f(s) for f in C)),
        }
        if len(sk) == 1:   # one skill: the skill and module grains are one map; keep the skill names
            for g in ('MODULE_ORBIT+Z', 'MODULE_ORBIT', 'MODULE_MEAN+Z', 'MODULE_MEAN'):
                G.pop(g)
        return G


def _num(x):
    """Exact rationals stay Fractions; a SymPy expression (fiber_symbolic.py) passes through."""
    return Fr(x) if isinstance(x, (int, Fr)) else x


def _mix(dists):
    out = {}
    w = Fr(1, len(dists))
    for d in dists:
        for t, p in d.items():
            out[t] = out.get(t, 0) + w * p
    return out
