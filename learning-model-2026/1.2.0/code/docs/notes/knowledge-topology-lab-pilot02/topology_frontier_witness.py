#!/usr/bin/env python3
"""Explicit ranked-window adversarial subfamily: any of first k missing KCs
in hidden ranking can be acquired. Check whether this family realizes the
upper bound for all k, without enumerating all antimatroids at larger n."""
from itertools import permutations
from math import factorial
from knowledge_topology_control import solve
import json,time

def run(n,k):
 orders=list(permutations(range(n)));size=(len(orders)+7)//8
 raw={(s,i):bytearray(size) for s in range(1<<n) for i in range(n) if not s>>i&1}
 for j,order in enumerate(orders):
  for s in range((1<<n)-1):
   available=[i for i in order if not s>>i&1][:k]
   for i in available:raw[s,i][j//8]|=1<<(j%8)
 mask={key:int.from_bytes(arr,'little') for key,arr in raw.items()}
 r=solve(n,mask,(1<<len(orders))-1)
 return {'n':n,'k':k,'rankings':factorial(n),'upper_bound':sum(range(n,0,-k)),**r}

if __name__=='__main__':
 out=[]
 for n in (5,6):
  for k in range(1,n+1):
   t=time.time();r=run(n,k);r['seconds']=time.time()-t
   out.append(r);print(r,flush=True)
 with open('topology_frontier_witness_results.json','w') as f:json.dump(out,f,indent=2)
