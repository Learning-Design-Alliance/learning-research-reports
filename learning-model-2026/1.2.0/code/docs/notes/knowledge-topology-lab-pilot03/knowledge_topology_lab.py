#!/usr/bin/env python3
"""Exact finite-state laboratory. Python 3.10+, no external packages.

Model: binary, persistent mastery; a learning space contains empty and full,
is union-closed and accessible. Action i attempts to add KC i; if infeasible
(or already mastered), it is a no-op. This is not a model fitted to human data.
"""
from collections import Counter, defaultdict
from itertools import combinations, permutations
from math import prod
import argparse, json

def members(mask):
    while mask:
        lsb = mask & -mask
        yield lsb.bit_length()-1
        mask ^= lsb

def families(n):
    """Enumerate by increasing state size. Union of proper states forces its
    inclusion; accessibility forbids states without one-step predecessors.
    At time of visiting s every proper subset has been decided."""
    full=(1<<n)-1
    order=sorted(range(1,full+1),key=lambda s:(s.bit_count(),s))
    parents={s:tuple(1<<(s^(1<<i)) for i in members(s)) for s in order}
    pairs={}
    for s in order:
        sub=[t for t in range(1,s) if t&s==t]
        pairs[s]=tuple((1<<a)|(1<<b) for a,b in combinations(sub,2) if a|b==s)
    def visit(k,F):
        if k==len(order):
            yield F
            return
        s=order[k]
        forced=s==full or any(F&pair==pair for pair in pairs[s])
        accessible=any(F&p for p in parents[s])
        if not forced:
            yield from visit(k+1,F)
        if accessible:
            yield from visit(k+1,F|(1<<s))
    yield from visit(0,1)

def metrics(F,n):
    S=list(members(F)); full=(1<<n)-1
    R=[0]*(n+1); paths={0:1}; edges=0
    for s in sorted(S,key=int.bit_count):
        R[s.bit_count()]+=1
        if s: paths[s]=sum(paths.get(s^(1<<i),0) for i in members(s))
        edges+=sum(bool(F&(1<<(s|1<<i))) for i in range(n) if not s>>i&1)
    pairs=[]
    for i,j in combinations(range(n),2):
        pairs.append(sum(1<<k for k in {((s>>i&1)<<1)|(s>>j&1) for s in S}))
    orderlike=all((F>>(a&b))&1 for a in S for b in S)
    return dict(states=len(S),ranks=tuple(R),paths=paths[full],edges=edges,pairs=tuple(pairs),poset=orderlike)

def types(families_set,n):
    """Orbit representatives and labeled family -> representative."""
    p_maps=[]
    for p in permutations(range(n)):
        p_maps.append([1<<sum(1<<p[i] for i in members(s)) for s in range(1<<n)])
    marks={}
    for F in sorted(families_set):
        if F in marks: continue
        for m in p_maps:
            G=sum(m[s] for s in members(F))
            assert G in families_set
            marks[G]=F
    return marks

def transition(F,s,i):
    t=s|1<<i
    return t if F>>t&1 else s

def quotient(F,n,goal,partition=None):
    """Minimum deterministic goal-preserving quotient by partition refinement.
    States in a block must agree on goal attainment and on the successor block
    under every individually selectable practice action. If initial partition
    supplied, refine it too (e.g. specific proposed representation)."""
    S=list(members(F))
    labels={s:int(s&goal==goal) for s in S}
    if partition is not None:
        labels={s:(labels[s],partition(s)) for s in S}
        ids={v:i for i,v in enumerate(dict.fromkeys(labels.values()))}
        labels={s:ids[v] for s,v in labels.items()}
    while True:
        sig={s:(labels[s],*(labels[transition(F,s,i)] for i in range(n))) for s in S}
        ids={v:i for i,v in enumerate(dict.fromkeys(sig.values()))}
        new={s:ids[v] for s,v in sig.items()}
        if len(set(new.values()))==len(set(labels.values())):
            return new
        labels=new

def summarize(n):
    Fset=set(families(n)); marks=types(Fset,n)
    M={F:metrics(F,n) for F in Fset}
    reps=sorted(set(marks.values()))
    fullpair=[F for F,m in M.items() if all(a==15 for a in m['pairs'])]
    def bounds(vals):return [min(vals),max(vals)]
    groups=defaultdict(list)
    for F,m in M.items():groups[(m['pairs'],m['ranks'],m['edges'])].append(F)
    ambiguous=[rows for rows in groups.values() if len({marks[F] for F in rows})>1]
    worst=max(groups.values(),key=lambda rows:max(M[F]['paths'] for F in rows)-min(M[F]['paths'] for F in rows))
    low=min(worst,key=lambda F:M[F]['paths']); high=max(worst,key=lambda F:M[F]['paths'])
    # Every labeled topology and every single-component goal. Goal distributions
    # are uniform over these enumerated mathematical objects, NOT people.
    goal_results=[]; countfails=0; counttotal=0; witnesses=[]
    for F in sorted(Fset):
        S=list(members(F))
        fullgoal=quotient(F,n,(1<<n)-1)
        assert len(set(fullgoal.values()))==len(S)
        for i in range(n):
            goal=1<<i
            q=quotient(F,n,goal)
            k=len(set(q.values()))
            goal_results.append((len(S),k))
            # candidate coarse representation: total mastered + target status
            coarse=lambda s:(s.bit_count(),bool(s&goal))
            counttotal+=1
            # Exact commutation criterion, independently check transitions.
            buckets=defaultdict(set)
            for s in S:
                buckets[coarse(s)].add(tuple(coarse(transition(F,s,j)) for j in range(n)))
            if any(len(v)>1 for v in buckets.values()):
                countfails+=1
                if len(witnesses)<1:
                    witnesses.append({'family':S,'goal':i,'coarse_partition':{str(s):coarse(s) for s in S}})
    grouped=Counter((a,b) for a,b in goal_results)
    return {'n':n,'labeled':len(Fset),'unlabeled':len(reps),
        'poset_labeled':sum(m['poset'] for m in M.values()),
        'poset_unlabeled':sum(M[F]['poset'] for F in reps),
        'unrestricted_pair_labeled':len(fullpair),
        'unrestricted_pair_unlabeled':len({marks[F] for F in fullpair}),
        'unrestricted_pair_state_bounds':bounds([M[F]['states'] for F in fullpair]),
        'unrestricted_pair_path_bounds':bounds([M[F]['paths'] for F in fullpair]),
        'all_path_bounds':bounds([m['paths'] for m in M.values()]),
        'signature_groups':len(groups),'signature_ambiguous_groups':len(ambiguous),
        'worst_equal_signature':[
            dict(family=list(members(F)), **M[F]) for F in (low,high)],
        'singleton_goal_cases':len(goal_results),
        'singleton_goal_mean_states':sum(a for a,b in goal_results)/len(goal_results),
        'singleton_goal_mean_blocks':sum(b for a,b in goal_results)/len(goal_results),
        'singleton_goal_mean_percent_reduction':100*sum(1-b/a for a,b in goal_results)/len(goal_results),
        'singleton_goal_minimum_blocks':min(b for a,b in goal_results),
        'singleton_goal_full_size':sum(a==b for a,b in goal_results),
        'full_goal_all_distinct_verified':True,
        'count_plus_goal_invalid':countfails,'count_plus_goal_total':counttotal,
        'quotient_histogram':[[a,b,c] for (a,b),c in sorted(grouped.items())],
        'first_count_witness':witnesses}

def unit_tests():
    # Crosscheck recursive enumeration with independent exhaustive search at n<=4.
    for n in range(1,5):
        N=1<<n; full=N-1
        reference=set()
        for mask in range(1<<(N-2)):
            F=1|(mask<<1)|(1<<full); S=list(members(F))
            if all(F>>(a|b)&1 for a in S for b in S) and all(not s or any(F>>(s^(1<<i))&1 for i in members(s)) for s in S):
                reference.add(F)
        assert set(families(n))==reference
    assert [len(set(families(n))) for n in range(1,5)]==[1,3,22,485]

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--max-n',type=int,default=5,choices=range(1,6))
    p.add_argument('--output',default='knowledge_topology_results.json')
    args=p.parse_args()
    unit_tests()
    report=[]
    for n in range(1,args.max_n+1):
        r=summarize(n)
        report.append(r)
        print(json.dumps({k:v for k,v in r.items() if k not in ('quotient_histogram','worst_equal_signature','first_count_witness')}),flush=True)
    with open(args.output,'w') as f:json.dump(report,f,indent=2)
