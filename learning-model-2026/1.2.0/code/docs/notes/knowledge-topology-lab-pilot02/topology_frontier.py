#!/usr/bin/env python3
"""Exact frontier theorem validation and goal cost under k-wise support."""
from itertools import combinations, permutations
from fractions import Fraction
import json
from knowledge_topology_lab import members, families
from knowledge_topology_control import build,solve

def test(n):
    full=(1<<n)-1
    F,mask,_=build(n)
    raw=[bytearray((len(F)+7)//8) for _ in range(n+1)]
    floor_counts=[0]*(n+1)
    for j,f in enumerate(F):
        S=list(members(f))
        # highest r such that all projections onto r named KCs have full support
        # cross-check with co-rank condition & min frontier.
        K=0
        for k in range(1,n+1):
            if all(len({s&subset for s in S})==1<<k for subset in (sum(1<<i for i in inds) for inds in combinations(range(n),k))):
                K=k
            else:break
        co=min((full^s).bit_count() for s in range(full+1) if not f>>s&1) if len(S)<full+1 else n
        assert co==K,(f,co,K)
        for s in S:
            if s==full:continue
            r=n-s.bit_count()
            enabled=sum(bool(f>>(s|1<<i)&1) for i in range(n) if not s>>i&1)
            assert enabled>=min(K,r),(f,K,s,enabled)
        for k in range(1,K+1):
            raw[k][j//8]|=1<<(j%8)
            floor_counts[k]+=1
    ans=[]
    for k in range(1,n+1):
        B=int.from_bytes(raw[k],'little')
        if not B:continue
        r=solve(n,mask,B)
        guarantee=sum(range(n,0,-k))
        row=dict(n=n,k=k,worlds=floor_counts[k],sweep_upper_bound=guarantee,**{x:y for x,y in r.items() if x!='worlds'})
        assert row['optimal_adaptive_worst']<=guarantee
        assert row['optimal_adaptive_worst']==guarantee  # conjecture checked for n<=5
        ans.append(row)
        print(row,flush=True)
    return ans

if __name__=='__main__':
    out=[x for n in range(2,6) for x in test(n)]
    with open('topology_frontier_results.json','w') as f:json.dump(out,f,indent=2)
