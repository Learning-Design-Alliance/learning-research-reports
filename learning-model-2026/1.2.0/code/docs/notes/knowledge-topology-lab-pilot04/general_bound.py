"""Constructive proof certificates for the exact fixed-experiment bound.
No Lean certification. Validate every canonical query and witness through n=6.
"""
from itertools import permutations
from math import factorial
from atlas import transition, members
import json

def candidates(n):
 m=n-1;g=m
 return [p+(g,) for l in range(m+1) for p in permutations(range(m),l)]

def canonical(n):
 m=n-1;g=m;out=[]
 for k in range(m):
  remain=range(k+1,m)
  for r in range(m-k):
   out.extend(tuple(range(k))+p+(g,) for p in permutations(remain,r))
 return out

def witness(n,q):
 # S = skills in q except G, proper subset; pivot = first omitted skill.
 m=n-1;g=1<<m;S=sum(1<<i for i in q[:-1]);pivot=next(1<<j for j in range(m) if not (S>>j&1))
 prefs={sum(1<<i for i in q[:k]) for k in range(len(q))}
 base=[x for x in range(1<<m) if x&pivot or x&S in prefs]
 F=sum(1<<x for x in base);H=F
 for x in base:
  if x&S==S:
   H|=1<<(x|g)
   if x!=S:F|=1<<(x|g)
 return F,H

def verify_family(f,n):
 vals=list(members(f));assert 0 in vals and (1<<n)-1 in vals
 assert all(f>>(s|t)&1 for s in vals for t in vals)
 assert all(s==0 or any(f>>(s^(1<<i))&1 for i in members(s)) for s in vals)

def trace(f,q):
 s=0;v=[]
 for a in q:
  t=transition(f,s,a);v.append(t!=s);s=t
 return tuple(v)

def verify(n):
 Q=candidates(n);canon=canonical(n)
 assert len(canon)==len(set(canon))==sum(factorial(t)//factorial(t-r) for t in range(n-1) for r in range(t+1))
 for q in canon:
  F,H=witness(n,q);verify_family(F,n);verify_family(H,n)
  assert all(trace(F,tuple(range(n)))) and all(trace(H,tuple(range(n))))
  assert [w for w in Q if trace(F,w)!=trace(H,w)]==[q]
  assert trace(H,q)[-1] and not trace(F,q)[-1]
  # q is uniquely shortest in H; all F successes strictly longer.
  for w in Q:
   if len(w)<=len(q):
    assert not trace(F,w)[-1]
    assert trace(H,w)[-1]==(w==q)
 return {'n':n,'all_queries':len(Q),'canonical_necessary_sufficient':len(canon),'constructive_pairs_verified':len(canon),'offer_cost':sum(map(len,canon))}
rows=[verify(n) for n in range(2,7)]
counts=[{'n':n,'fixed_minimum':sum(factorial(t)//factorial(t-r) for t in range(n-1) for r in range(t+1))} for n in range(2,11)]
print(json.dumps({'checked':rows,'formula':counts},indent=2))
with open('general_results.json','w') as f:json.dump({'checked':rows,'formula':counts},f,indent=2)
