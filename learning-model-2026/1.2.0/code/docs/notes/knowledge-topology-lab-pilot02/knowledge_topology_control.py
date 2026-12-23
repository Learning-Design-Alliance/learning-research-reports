#!/usr/bin/env python3
"""Exact minimax and uniform-design Bayesian teaching under topology uncertainty.

Use the baseline antimatroid atlas with binary persistent mastery and named
single-KC practice actions. After each offer the controller learns whether
the KC was actually added (perfect acquisition feedback). No learner data.
"""
from knowledge_topology_lab import families, members, metrics
from functools import lru_cache
from collections import defaultdict
from fractions import Fraction
import json,time

def build(n):
    F=sorted(families(n));N=1<<n
    universe=(1<<len(F))-1
    # Build masks as bytearrays (avoids quadratic large-int writes).
    raw={(s,i):bytearray((len(F)+7)//8) for s in range(N) for i in range(n) if not s>>i&1}
    poset=bytearray((len(F)+7)//8);pair=bytearray(len(poset))
    for j,f in enumerate(F):
        byte,bit=divmod(j,8);b=1<<bit
        for (s,i),arr in raw.items():
            if f>>(s|1<<i)&1:arr[byte]|=b
        m=metrics(f,n)
        if m['poset']:poset[byte]|=b
        if all(a==15 for a in m['pairs']):pair[byte]|=b
    mask={key:int.from_bytes(val,'little') for key,val in raw.items()}
    return F,mask,{'all':universe,'posets':int.from_bytes(poset,'little'),'all_pair_projections':int.from_bytes(pair,'little')}

def solve(n,mask,initial):
    full=(1<<n)-1
    @lru_cache(None)
    def minimax(s,B):
        if s==full:return 0
        best=n*n+1
        for i in range(n):
            if s>>i&1:continue
            yes=B&mask[s,i]
            if not yes:continue
            no=B^yes
            v=1+max(minimax(s|1<<i,yes),minimax(s,no) if no else 0)
            best=min(best,v)
        return best
    @lru_cache(None)
    def total(s,B):
        if s==full:return 0
        best=None
        for i in range(n):
            if s>>i&1:continue
            yes=B&mask[s,i]
            if not yes:continue
            no=B^yes
            v=B.bit_count()+total(s|1<<i,yes)+(total(s,no) if no else 0)
            if best is None or v<best:best=v
        assert best is not None
        return best
    # The root is permutation invariant: by symmetry any first action gives
    # the same value. This substantially reduces the number of cached states.
    yes=initial&mask[0,0];no=initial^yes
    worst=1+max(minimax(1,yes),minimax(0,no) if no else 0)
    avg=Fraction(initial.bit_count()+total(1,yes)+(total(0,no) if no else 0),initial.bit_count())
    return dict(worlds=initial.bit_count(),optimal_adaptive_worst=worst,adaptive_mean=str(avg),
                adaptive_mean_float=float(avg),minimax_dp_nodes=minimax.cache_info().currsize,
                mean_dp_nodes=total.cache_info().currsize)

def eval_policy(n,F,word=None,adaptive=False):
    full=(1<<n)-1;s=0;cost=0;blocked=set()
    if adaptive:
        while s!=full:
            i=next(i for i in range(n) if not s>>i&1 and i not in blocked)
            cost+=1
            if F>>(s|1<<i)&1:
                s|=1<<i;blocked.clear()
            else:blocked.add(i)
        return cost
    for i in word:
        cost+=1
        if F>>(s|1<<i)&1:s|=1<<i
        if s==full:return cost
    return None

def run(n):
    start=time.time();F,mask,subsets=build(n)
    print('built',n,len(F),round(time.time()-start,2),flush=True)
    out={}
    for name,B in subsets.items():
        r=solve(n,mask,B)
        worlds=[F[i] for i in members(B)]
        for label,kwargs in [('scan_adaptive',{'adaptive':True}),('cyclic_blind',{'word':list(range(n))*n})]:
            vals=[eval_policy(n,f,**kwargs) for f in worlds]
            r[label+'_worst']=max(vals);r[label+'_mean']=sum(vals)/len(vals)
        out[name]=r
        print(n,name,r,flush=True)
    return out

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--max-n',type=int,default=5)
    args=p.parse_args()
    out={n:run(n) for n in range(2,args.max_n+1)}
    with open('knowledge_topology_control_results.json','w') as f:json.dump(out,f,indent=2)
