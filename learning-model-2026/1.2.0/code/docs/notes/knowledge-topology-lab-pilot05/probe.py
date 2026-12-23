from atlas import families,types,members
from itertools import combinations
from collections import defaultdict, Counter
from fractions import Fraction
import json
n=5;N=1<<n;U=N-1
reps=sorted(set(types(set(families(n)),n).values()))

def envelope(F,k):
 states=list(members(F))
 masks=[sum(1<<i for i in c) for c in combinations(range(n),k)]
 allowed=[{s&m for s in states} for m in masks]
 J={s for s in range(N) if all(s&m in a for m,a in zip(masks,allowed))}
 # Accessible kernel of the union-closed natural join, reached from empty.
 H={0}
 for s in sorted(J,key=int.bit_count):
  if s and any(s^(1<<i) in H for i in members(s)):H.add(s)
 assert set(states)<=H<=J
 assert all(a|b in H for a in H for b in H)
 return J,H

def distance(V,s,g):
 return min((t^s).bit_count() for t in V if t&s==s and t&g)
# Initial and arbitrary-state exact shortest successful curricula; goal is a single named skill.
results=[]
for k in range(1,n+1):
 out=Counter();initial=Counter();rest=Counter();by_shape=Counter();raw_extra=Counter()
 for F in reps:
  V=set(members(F));J,H=envelope(F,k)
  out['raw_nonaccessible']+=J!=H;out['exact_state_family']+=H==V
  raw_extra[len(H)-len(V)]+=1
  exact_initial=True;exact_all=True;max_initial=0
  for s in V:
   for i in range(n):
    g=1<<i
    if s&g:continue
    d=distance(V,s,g);h=distance(H,s,g);gap=d-h
    assert 0<=gap<=n-k
    rest[gap]+=1;exact_all &= gap==0
    if s==0:initial[gap]+=1;exact_initial &= gap==0;max_initial=max(max_initial,gap)
  out['all_initial_goal_costs_exact']+=exact_initial;out['all_state_goal_costs_exact']+=exact_all
  assert exact_all==(H==V)
  by_shape[max_initial]+=1
 results.append({'arity':k,**out,'initial_gap_histogram':dict(initial),'all_state_gap_histogram':dict(rest),'shape_max_initial_gap':dict(by_shape),'extra_states_histogram':dict(raw_extra)})
print(json.dumps({'n':n,'unlabeled_worlds':len(reps),'results':results},indent=2))
with open('results.json','w') as f:json.dump({'n':n,'unlabeled_worlds':len(reps),'results':results},f,indent=2)
# General sharpness example (any n,k): all non-goal skills free, goal requires >=n-k mastered others.
for n0 in range(2,8):
 for k0 in range(1,n0+1):
  g=1<<(n0-1);F={s for s in range(1<<n0) if not s&g or (s^g).bit_count()>=n0-k0}
  for c in combinations(range(n0),k0):
   mask=sum(1<<i for i in c);assert len({s&mask for s in F})==1<<k0
  assert min(s.bit_count() for s in F if s&g)==n0-k0+1
