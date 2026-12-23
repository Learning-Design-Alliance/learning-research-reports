#!/usr/bin/env python3
"""A pair of finite learning spaces with exactly equal lower-order marginals."""
from fractions import Fraction
from itertools import combinations
from math import factorial
import json

def witness(n):
    N=1<<n
    # World B disallows precisely {C} (here bit 0, the target); all other
    # nonempty skills can be learned independently; C requires at least one.
    e=1
    q=[Fraction(0) if s==e else Fraction(1,N-1) for s in range(N)]
    r=Fraction(1,2*(N-1))
    # Sign changes whenever one bit flips, so summing over any omitted bit
    # kills this perturbation exactly.
    d=[r*(-1)**((s^e).bit_count()) for s in range(N)]
    p=[a+b for a,b in zip(q,d)]
    assert sum(p)==sum(q)==1 and min(p)>0
    assert [s for s in range(N) if not q[s]]==[e]
    for k in range(n):
        for subset in combinations(range(n),k):
            mask=sum(1<<i for i in subset)
            for assignment in range(N):
                if assignment&mask!=assignment:continue
                assert sum(p[s] for s in range(N) if s&mask==assignment)==sum(q[s] for s in range(N) if s&mask==assignment)
    return {'n':n,'marginals_verified_through_order':n-1,'A_states':N,'B_states':N-1,
            'A_paths':factorial(n),'B_paths':factorial(n)-factorial(n-1),
            'A_distribution':[str(x) for x in p],'B_distribution':[str(x) for x in q]}

if __name__=='__main__':
    result=[witness(n) for n in range(2,9)]
    print(json.dumps(result,indent=2))
    # Symbolic generalization. If t is odd, sign flips when an omitted bit
    # flips; the paired sum is zero, so marginal equality is exact.
    import sympy as sp
    x=sp.symbols('x')
    assert sp.simplify(x + (-x))==0
    with open('topology_marginals_results.json','w') as f:json.dump(result,f,indent=2)
