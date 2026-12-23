"""Exact information ceiling on structural reconstruction from endpoint queries.
Runs on same uniform finite atlas, not heldout performance or fitted models.
"""
from atlas import families,types,members,transition
from itertools import permutations
from collections import defaultdict,Counter
import json
n=5;g=4
F=set(families(n));T=types(F,n)
W=sorted(f for f in F if all(f>>(2**i-1)&1 for i in range(1,n+1)))
Q=[p+(g,) for k in range(n) for p in permutations(range(g),k)]
baseline=Q.index(tuple(range(n)))
Q=[w for j,w in enumerate(Q) if j!=baseline]
# 20 directed necessary prerequisite booleans
pairs=[(a,b) for a in range(n) for b in range(n) if a!=b]
def sig(f):
 return tuple(int(all(not s>>b&1 or s>>a&1 for s in members(f))) for a,b in pairs)
def endpoints(f):
 out=[]
 for w in Q:
  s=0
  for a in w:s=transition(f,s,a)
  out.append(s>>g&1)
 return tuple(out)
Y={f:endpoints(f) for f in W}
P={f:sig(f) for f in W}
lengths={f:min([len(w) for w,y in zip(Q,Y[f]) if y]+[n]) for f in W}
rows=[]
for budget in [5,10,17,64]:
 groups=defaultdict(list)
 for f in W:groups[Y[f][:budget]].append(f)
 counts=[Counter(T[f] for f in fs) for fs in groups.values()]
 edge_errors=0;edge_ambiguous=0;goal_ambiguous=0
 edge_sig_ambiguous=0
 for fs in groups.values():
  a=[sum(P[f][j] for f in fs) for j in range(len(pairs))]
  edge_errors+=sum(min(x,len(fs)-x) for x in a)
  edge_ambiguous+=len(fs)*sum(0<x<len(fs) for x in a)
  edge_sig_ambiguous+=len(fs)*int(len({P[f] for f in fs})>1)
  goal_ambiguous+=len(fs)*int(len({lengths[f] for f in fs})>1)
 rows.append(dict(budget=budget,classes=len(groups),max_class_size=max(map(len,groups.values())),
  fraction_worlds_labeled_ambiguous=sum(len(fs) for fs in groups.values() if len(fs)>1)/len(W),
  labeled_exact_recovery_ceiling=len(groups)/len(W),
  unlabeled_exact_recovery_ceiling=sum(max(c.values()) for c in counts)/len(W),
  fraction_worlds_shape_ambiguous=sum(sum(c.values()) for c in counts if len(c)>1)/len(W),
  necessary_edge_hamming_error_floor=edge_errors/(len(W)*len(pairs)),
  fraction_worlds_edge_signature_ambiguous=edge_sig_ambiguous/len(W),
  fraction_world_edge_bits_ambiguous=edge_ambiguous/(len(W)*len(pairs)),
  fraction_worlds_shortest_goal_ambiguous=goal_ambiguous/len(W)))
# witness sharing entire outcome vector but differing necessary edge signature and shape
for fs in groups.values():
 a=fs[0];b=next((f for f in fs if T[f]!=T[a] and P[f]!=P[a]),None)
 if b is not None:break
else:raise RuntimeError('no witness')
assert Y[a]==Y[b] and lengths[a]==lengths[b]
out=dict(worlds=len(W),rows=rows,witness=[dict(states=list(members(f)),necessary_edges=[pair for pair,y in zip(pairs,P[f]) if y],shortest_goal=lengths[f]) for f in [a,b]],note="Uniform counting measure on labeled atlas. Exact oracle Bayes ceilings given known observation law, including all train knowledge; not estimates on human population. Probe queries reset and deterministic.")
print(json.dumps(out,indent=2))
with open('07_geometry_identifiability.json','w') as f:json.dump(out,f,indent=2)
