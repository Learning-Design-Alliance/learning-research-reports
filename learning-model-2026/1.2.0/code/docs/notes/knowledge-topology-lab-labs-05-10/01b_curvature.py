"""Intrinsic undirected learner-state geometry, separate from concept/edge geometry.
Eppstein's learning spaces are partial cubes; exact Hamming distance is known.
Compute four-point Gromov hyperbolicity delta over every quadruple of feasible states.
"""
from atlas import families,types,members
from itertools import combinations
from collections import Counter,defaultdict
import numpy as np,json
n=5;N=32;reps=sorted(set(types(set(families(n)),n).values()))
quad=list(combinations(range(N),4));masks=np.array([sum(1<<s for s in q) for q in quad],dtype=np.uint64)
def delta(q):
 a,b,c,d=q;a1=sorted([(a^b).bit_count()+(c^d).bit_count(),(a^c).bit_count()+(b^d).bit_count(),(a^d).bit_count()+(b^c).bit_count()]);assert (a1[2]-a1[1])%2==0;return (a1[2]-a1[1])//2
vals=np.array([delta(q) for q in quad],dtype=int);out=Counter();by_frontier=defaultdict(Counter);by_delta=defaultdict(list)
for F in reps:
 f=np.uint64(F);d=int(max(vals[(masks&f)==masks],default=0));V=list(members(F));front=max(sum(not s>>i&1 and bool(F>>(s|1<<i)&1) for i in range(n)) for s in V)
 assert d<=n//2
 # Independence of current eligible skills -> cube of dimension frontier.
 assert d>=front//2
 out[d]+=1;by_frontier[front][d]+=1;by_delta[d].append(len(V))
r={'worlds':len(reps),'delta_counts':dict(out),'by_max_frontier':dict(by_frontier),'states_by_delta':{d:[min(v),max(v)] for d,v in by_delta.items()},'diameter':n,'known_partial_cube_metric':'Hamming distance on feasible subsets'}
with open('01b_curvature.json','w') as f:json.dump(r,f,indent=2)
print(r)
