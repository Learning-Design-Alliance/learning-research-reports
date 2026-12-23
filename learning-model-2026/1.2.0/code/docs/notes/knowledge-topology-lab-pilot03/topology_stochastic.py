#!/usr/bin/env python3
"""Finite-horizon stochastic playability lab, idealized hypotheses, no learner data.

Actions attempt single KC (Bernoulli p if enabled), then one forgetting event
with probability d. legal: choose uniformly a legal deletion; cascade: select
any mastered KC uniformly then restrict to largest feasible subset. Full not
absorbing, goal measured at end of horizon. All probabilities float64 unless
otherwise noted; finite sums, no sampling.
"""
from itertools import combinations
from collections import defaultdict
from knowledge_topology_lab import families,types,members,metrics
from math import comb
import numpy as np,json,time

def make_world(f,n,p,d,kind,compound=False):
    S=list(members(f));N=1<<n; full=N-1
    present=set(S)
    interior=[0]*N
    for t in range(N):
        for s in S:
            if s&t==s: interior[t]|=s
        assert interior[t] in present
    # Independent forgetting kernel, at most one trigger per unit exposure.
    D=np.zeros((N,N))
    for s in S:
        if kind=='legal':
            losses=[s^(1<<i) for i in members(s) if s^(1<<i) in present]
        elif kind=='cascade':
            losses=[interior[s^(1<<i)] for i in members(s)]
        else:raise ValueError(kind)
        assert not s or losses
        D[s,s]+=1-d if losses else 1
        for t in losses:D[s,t]+=d/len(losses)
    # unreachable rows are identity to simplify validation
    for s in set(range(N))-present:D[s,s]=1
    actions=[(i,) for i in range(n)]
    if compound:actions+=list(combinations(range(n),2))
    K=[]
    for a in actions:
        M=np.zeros((N,N))
        for s in S:
            eligible=[i for i in a if not s>>i&1 and s|1<<i in present]
            if len(a)==1:
                assert len(eligible)<=1
            # Joint positive control: both new and jointly enabled. The
            # "joint" arm requires both individually eligible at start;
            # "bridge" also allows a feasible joint jump across a strict gate.
            # Otherwise fallback to independent initially eligible uptake.
            if len(a)==2 and compound in ('joint','bridge') and all(not s>>i&1 for i in a):
                t=s|sum(1<<i for i in a)
                if len(eligible)==2 or (compound=='bridge' and t in present):
                    assert t in present
                    M[s,t]+=p;M[s,s]+=1-p
                    continue
            # Pair rule: eligible as of start; independent uptake; no joint
            # new acquisition without initial individual eligibility.
            for mask in range(1<<len(eligible)):
                t=s|sum(1<<i for j,i in enumerate(eligible) if mask>>j&1)
                assert t in present
                M[s,t]+=p**mask.bit_count()*(1-p)**(len(eligible)-mask.bit_count())
        for s in set(range(N))-present:M[s,s]=1
        # One forgetting trigger opportunity per KC exposure, including pair.
        K.append(M@np.linalg.matrix_power(D,len(a)))
    K=np.array(K)
    assert np.allclose(K.sum(axis=-1),1,atol=1e-12)
    assert np.min(K)>=-1e-14
    return K,actions,interior

def oracle(K,actions,H):
    """K: worlds x action x state x state; goal full at final budget.
    All costs in KC-exposure units. If actions differ in cost, maximize over
    affordable actions from V_{h-cost}; no early termination."""
    m,a,N,_=K.shape
    V=np.zeros((H+1,m,N));V[0,:,-1]=1
    for h in range(1,H+1):
        opts=[np.einsum('wst,wt->ws',K[:,j],V[h-len(act)],optimize=True)
              for j,act in enumerate(actions) if len(act)<=h]
        V[h]=np.maximum.reduce(opts)
    return V

def cyclic(K,n,H):
    m,_,N,_=K.shape
    d=np.zeros((m,N));d[:,0]=1
    out=[d[:,-1].copy()]
    for t in range(H):
        d=np.einsum('ws,wst->wt',d,K[:,t%n],optimize=True)
        out.append(d[:,-1].copy())
    return np.stack(out)

def describe(a,inds):
    v=a[inds]
    return {'n':len(v),'min':float(min(v)),'mean':float(np.mean(v)),'max':float(max(v))}

def atlas_experiment(n=5,H=15):
    reps=sorted(set(types(set(families(n)),n).values()));N=1<<n
    M=[metrics(f,n) for f in reps]
    frontier=[];frag=[];mid=[]
    for f in reps:
        S=list(members(f));full=N-1
        def interior(t):
            o=0
            for s in S:
                if s&t==s:o|=s
            return o
        frontier.append(min(sum(bool(f>>(s|1<<i)&1) for i in range(n) if not s>>i&1) for s in S if S!=[] and s!=full and n-s.bit_count()>=2))
        # k of projection fullness equals minimum co-rank of a missing state
        k=min((n-s.bit_count() for s in range(N) if not f>>s&1),default=n)
        frontier[-1]=k
        frag.append(sum(n-interior(full^(1<<i)).bit_count() for i in range(n))/n)
        mid.append(max(s.bit_count()-interior(s^(1<<i)).bit_count() for s in S for i in members(s)))
    groups={'all':np.arange(len(reps)),
            'pair_full':np.flatnonzero(np.array(frontier)>=2),
            'posets':np.flatnonzero([m['poset'] for m in M]),
            'nonposets':np.flatnonzero([not m['poset'] for m in M]),
            'chain':np.flatnonzero([m['paths']==1 for m in M]),
            'independent':np.flatnonzero([m['states']==N for m in M])}
    assert min(frag)==1 and max(frag)==(n+1)/2
    assert all(frag[i]==1 for i in groups['pair_full'])
    rows=[];curves={}
    scenarios=[(1.,0.),(.8,0.),(.6,0.),(.8,.05),(.8,.15),(.6,.15)]
    for p,d in scenarios:
        for kind in (['legal'] if d==0 else ['legal','cascade']):
            Km=[];acts=None
            for f in reps:
                K,acts,_=make_world(f,n,p,d,kind)
                Km.append(K)
            K=np.stack(Km)
            V=oracle(K,acts,H)[:,:,0];C=cyclic(K,n,H)
            if kind=='legal':
                assert np.max(np.ptp(V,axis=1))<1e-12, (p,d,np.max(np.ptp(V,axis=1)))
            if d==0:
                for h in range(H+1):
                    expected=sum(comb(h,j)*p**j*(1-p)**(h-j) for j in range(n,h+1))
                    assert np.max(np.abs(V[h]-expected))<1e-12
            row={'p':p,'d':d,'forgetting':kind,'budget':H}
            row['oracle']={q:describe(V[H],idx) for q,idx in groups.items()}
            row['cyclic']={q:describe(C[H],idx) for q,idx in groups.items()}
            row['oracle_minus_cyclic']={q:describe(V[H]-C[H],idx) for q,idx in groups.items()}
            row['worst_oracle_type']={'family':list(members(reps[int(np.argmin(V[H]))])),
                 'terminal':float(min(V[H]))}
            row['best_oracle_type']={'family':list(members(reps[int(np.argmax(V[H]))])),
                 'terminal':float(max(V[H]))}
            if kind=='cascade':
                row['fragility_vs_terminal_corr']=float(np.corrcoef(frag,V[H])[0,1])
            curves[f'{p}_{d}_{kind}']={q:{'oracle_mean':V[:,idx].mean(axis=1).tolist(),
                                             'cyclic_mean':C[:,idx].mean(axis=1).tolist()} for q,idx in groups.items()}
            rows.append(row)
            print(p,d,kind,'oracle',row['oracle']['all'],'pair_full',row['oracle']['pair_full'],'cyclic',row['cyclic']['all'],flush=True)
    # Pair actions: fixed costs 2 per pair, two forgetting events, acquisition
    # eligibility evaluated jointly at initial state, no synergy.
    pairs=[]
    for p,d,kind in [(.8,0.,'legal'),(.8,.15,'legal'),(.8,.15,'cascade')]:
        K1=[];K2=[]
        for f in reps:
            a,acts1,_=make_world(f,n,p,d,kind)
            b,acts2,_=make_world(f,n,p,d,kind,compound=True)
            K1.append(a);K2.append(b)
        W=oracle(np.stack(K1),acts1,H)[H,:,0]
        Y=oracle(np.stack(K2),acts2,H)[H,:,0]
        gain=Y-W
        assert min(gain)>-1e-12
        if d==0:assert max(gain)<1e-12
        row={'p':p,'d':d,'forgetting':kind,'budget':H,'gain':describe(gain,groups['all']),
             'types_gain_gt_1e-8':int(np.sum(gain>1e-8)),'max_gain_family':list(members(reps[int(np.argmax(gain))]))}
        pairs.append(row);print('pair',row,flush=True)
    return {'n':n,'types':len(reps),'budget':H,'rows':rows,'curves':curves,'compound':pairs,
            'full_fragility':{q:describe(np.array(frag),idx) for q,idx in groups.items()},
            'worst_single_trigger_loss_any_state':{q:describe(np.array(mid),idx) for q,idx in groups.items()},
            'max_mid_fragility_pair_witness':list(members(reps[max(groups['pair_full'],key=lambda j:mid[j])]))}

# Exact finite-horizon probability for fully observed state, unknown topology
# and/or noisy one-bit response. Vector of *unnormalized* world-state masses.
# Homogeneous value recursion: probability mass from each observation branch
# sums, so no posterior rounding or divisions. Floating-point finite summation.
def belief_opt(K,H,obs_mode,n,known=False):
    m,_,N,_=K.shape
    # Full state after action, or binary response about post-action target bit.
    likelihood={}
    for i in range(n):
        if obs_mode=='full':
            likelihood[i]=np.eye(N)
        else:
            accuracy=obs_mode
            q=np.array([accuracy if s>>i&1 else 1-accuracy for s in range(N)])
            likelihood[i]=np.stack([1-q,q])
    nodes=0
    # prune impossible probabilities, no approximate pruning.
    def recurse(b,h):
        nonlocal nodes
        nodes+=1
        if h==0:return float(b[:,-1].sum())
        best=0.
        for i in range(n):
            pred=np.einsum('ws,wst->wt',b,K[:,i],optimize=False)
            u=0.
            for y in likelihood[i]:
                branch=pred*y
                if np.any(branch):u+=recurse(branch,h-1)
            best=max(best,u)
        return best
    if known:
        vals=[]
        for j in range(m):
            # Known world index encoded as point prior (others rows zero).
            b=np.zeros((m,N));b[j,0]=1
            vals.append(recurse(b,H))
        return float(np.mean(vals)),nodes
    b=np.zeros((m,N));b[:,0]=1/m
    return recurse(b,H),nodes

def open_loop_opt(K,n,H):
    m,_,N,_=K.shape;b=np.zeros((m,N));b[:,0]=1/m
    best=-1;word=()
    def visit(b,w):
        nonlocal best,word
        if len(w)==H:
            val=float(b[:,-1].sum())
            if val>best:best=val;word=w
            return
        for i in range(n):visit(np.einsum('ws,wst->wt',b,K[:,i],optimize=False),w+(i,))
    visit(b,())
    return best,word

def observation_experiment(n=3,H=5):
    F=sorted(families(n));m=len(F)
    rows=[]
    # Exact full finite-horizon POMDP tree grows quickly; n=3, H=5.
    for p,d,kind in [(1.,0.,'legal'),(.8,0.,'legal'),(.8,.15,'cascade')]:
        K=np.stack([make_world(f,n,p,d,kind)[0] for f in F])
        acts=[(i,) for i in range(n)]
        full=float(oracle(K,acts,H)[H,:,0].mean())
        blind,word=open_loop_opt(K,n,H)
        fval,fnodes=belief_opt(K,H,'full',n)
        nval,nnodes=belief_opt(K,H,.85,n)
        kval,knodes=belief_opt(K,H,.85,n,known=True)
        none,n0=belief_opt(K,H,.5,n)
        assert abs(none-blind)<1e-10
        assert blind-1e-10<=nval<=fval+1e-10<=full+1e-10
        assert nval<=kval+1e-10<=full+1e-10
        row={'p':p,'d':d,'forgetting':kind,'n':n,'budget':H,'worlds':m,
             'oracle_state_and_topology':full,'unknown_topology_full_state_feedback':fval,
             'known_topology_noisy_target_feedback':kval,'unknown_topology_noisy_target_feedback':nval,
             'optimal_blind':blind,'blind_word':word,'random_feedback_control':none,
             'nodes':{'full':fnodes,'noisy':nnodes,'known':knodes,'uninformative':n0}}
        rows.append(row);print('observation',row,flush=True)
    return rows

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--section',choices=['atlas','obs','both'],default='both')
    a=ap.parse_args()
    if a.section in ('atlas','both'):
        r=atlas_experiment()
        with open('topology_stochastic_atlas_results.json','w') as f:json.dump(r,f,indent=2)
    if a.section in ('obs','both'):
        r=observation_experiment()
        with open('topology_stochastic_observation_results.json','w') as f:json.dump(r,f,indent=2)
