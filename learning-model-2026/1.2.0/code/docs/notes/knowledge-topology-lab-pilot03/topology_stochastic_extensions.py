#!/usr/bin/env python3
"""Additional controlled experiments: correlated/bridging pairs, graded mastery."""
from knowledge_topology_lab import families,types,metrics,members
from topology_stochastic import make_world, oracle
from itertools import product
import numpy as np,json
from math import comb

def compound(n=5,H=15):
    reps=sorted(set(types(set(families(n)),n).values()))
    out=[]
    for p,d,kind in [(.8,0.,'legal'),(.8,.15,'cascade')]:
        values={}
        for semantics in (False,True,'joint','bridge'):
            k=[];acts=None
            for f in reps:
                K,acts,_=make_world(f,n,p,d,kind,compound=semantics)
                k.append(K)
            values[str(semantics)]=oracle(np.stack(k),acts,H)[H,:,0]
        A=values['False'];I=values['True'];J=values['joint'];B=values['bridge']
        def desc(x):return {'min':float(np.min(x)),'mean':float(np.mean(x)),'max':float(np.max(x)),
                            'improved_count':int(np.sum(x>1e-8))}
        assert min(I-A)>-1e-12
        # Joint and bridge are additional alternative activity semantics, not
        # supersets of independent pair acts, hence J>=I isn't assumed.
        assert min(J-A)>-1e-12 and min(B-A)>-1e-12
        out.append({'p':p,'d':d,'forgetting':kind,'budget':H,'gain_independent_pair':desc(I-A),
                    'gain_joint_pair':desc(J-A),'gain_bridge_pair':desc(B-A),
                    'gain_bridge_vs_joint':desc(B-J),
                    'max_bridge_gain_type':list(members(reps[int(np.argmax(B-J))])),
                    'chain':{k:float(v[next(j for j,f in enumerate(reps) if metrics(f,n)['paths']==1)]) for k,v in values.items()},
                    'independent':{k:float(v[next(j for j,f in enumerate(reps) if metrics(f,n)['states']==1<<n)]) for k,v in values.items()}})
        print('compound',out[-1],flush=True)
    return out

def graded(n=3,H=9,p=.8,levels=2):
    # states have 0..levels partial increments; mastered iff final increment.
    # No forgetting. Hard: must be admissible before any increment.
    # Late: partial increments permitted before prerequisites are met;
    # final increment alone must respect binary feasibility.
    S=list(product(range(levels+1),repeat=n));si={s:i for i,s in enumerate(S)}
    F=list(families(n));N=len(S);m=len(F)
    # Discard graded states whose *mastered* set is not feasible; no entry.
    result=[]
    def run(kind):
        K=np.zeros((m,n,N,N))
        for j,f in enumerate(F):
            for i,s in enumerate(S):
                master=sum(1<<a for a,v in enumerate(s) if v==levels)
                for a in range(n):
                    if not f>>master&1 or s[a]==levels:K[j,a,i,i]=1;continue
                    allowed=bool(f>>(master|1<<a)&1)
                    if kind=='late' and s[a]<levels-1:allowed=True
                    if allowed:
                        t=list(s);t[a]+=1
                        K[j,a,i,si[tuple(t)]]=p;K[j,a,i,i]=1-p
                    else:K[j,a,i,i]=1
        assert np.allclose(K.sum(axis=-1),1)
        # For fixed 0..levels lexicographic states full is last and empty first.
        V=oracle(K,[(i,) for i in range(n)],H)[H,:,0]
        ref=sum(comb(H,k)*p**k*(1-p)**(H-k) for k in range(n*levels,H+1))
        assert np.max(abs(V-ref))<1e-12
        b=np.zeros((m,N));b[:,0]=1
        for h in range(H):b=np.einsum('ws,wst->wt',b,K[:,h%n],optimize=True)
        cyclic=b[:,-1]
        # Exact open-loop search over all n^H sequences, joint design mass.
        b=np.zeros((m,N));b[:,0]=1/m;best=-1;word=()
        def visit(d,w):
            nonlocal best,word
            if len(w)==H:
                v=d[:,-1].sum()
                if v>best:best=float(v);word=w
                return
            for i in range(n):
                visit(np.einsum('ws,wst->wt',d,K[:,i],optimize=False),w+(i,))
        visit(b,())
        return {'oracle':float(ref),'cyclic_mean':float(cyclic.mean()),'cyclic_min':float(cyclic.min()),
                'cyclic_max':float(cyclic.max()),'optimal_blind_mean':best,'optimal_blind_word':word}
    for k in ('hard','late'):
        r={'n':n,'labeled_worlds':m,'levels':levels+1,'p':p,'budget':H,'gate':k,**run(k)}
        result.append(r);print('graded',r,flush=True)
    return result

if __name__=='__main__':
    out={'compound':compound(),'graded':graded()}
    with open('topology_stochastic_extensions_results.json','w') as f:json.dump(out,f,indent=2)
