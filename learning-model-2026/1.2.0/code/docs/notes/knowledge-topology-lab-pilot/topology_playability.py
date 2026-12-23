#!/usr/bin/env python3
"""Exact path and expected completion time under uniform random offered practice.
One step offers any KC uniformly (including mastered/blocked KCs); only feasible
new KC additions advance. No measurement error, forgetting, or learning failure.
"""
from fractions import Fraction
from collections import defaultdict
import json
from knowledge_topology_lab import families, types, members, metrics

def hitting(F,n):
    S=list(members(F));full=(1<<n)-1; E={full:Fraction(0)}
    for s in sorted(S,key=int.bit_count,reverse=True):
        if s==full:continue
        successors=[s|1<<i for i in range(n) if not(s>>i&1) and (F>>(s|1<<i))&1]
        assert successors, (F,s)
        E[s]=(n+sum(E[t] for t in successors))/len(successors)
    return E[0]

def run(n):
    marks=types(set(families(n)),n); reps=sorted(set(marks.values()))
    M={F:metrics(F,n) for F in reps}; H={F:hitting(F,n) for F in reps}
    complete=[F for F,m in M.items() if all(p==15 for p in m['pairs'])]
    low=min(complete,key=H.get);high=max(complete,key=H.get)
    # Canonical summaries with named pair projections. Use labeled worlds from
    # the atlas to reproduce the same-signature witness across aligned labels.
    allworlds=json.load(open('knowledge_topology_results.json'))[n-1]
    equal=[]
    for r in allworlds['worst_equal_signature']:
        F=sum(1<<s for s in r['family'])
        equal.append(dict(paths=r['paths'],expected_offers=str(hitting(F,n)),expected_offers_float=float(hitting(F,n))))
    return {'n':n,'types':len(reps),
            'full_pair_types':len(complete),
            'full_pair_expected_offers_min':str(H[low]),
            'full_pair_expected_offers_max':str(H[high]),
            'full_pair_expected_offers_max_family':list(members(high)),
            'full_pair_expected_offers_max_paths':M[high]['paths'],
            'all_expected_offers_min':str(min(H.values())),
            'all_expected_offers_max':str(max(H.values())),
            'equal_signature_witness':equal}

if __name__=='__main__':
    result=[run(n) for n in (4,5)]
    print(json.dumps(result,indent=2))
    with open('topology_playability_results.json','w') as f:json.dump(result,f,indent=2)
