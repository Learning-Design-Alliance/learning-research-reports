"""Exploratory extension: test fixed-query omission lower bounds at n=5."""
from atlas import families, transition
from itertools import permutations
from collections import Counter
import json, time
n=5;g=n-1;W=[f for f in families(n) if all(f>>(2**i-1)&1 for i in range(1,n+1))];Q=[p+(g,) for k in range(n) for p in permutations(range(g),k)];m=len(Q);nn=lambda q:''.join('ABCDG'[i] for i in q)
print('worlds',len(W),'queries',m,flush=True)
R=[];O=[];L=[]
for f in W:
 goal=trace=0;best=None;opts=0
 for j,q in enumerate(Q):
  s=0;v=0
  for k,a in enumerate(q):
   t=transition(f,s,a);v|=int(t!=s)<<k;s=t
  trace|=v<<(j*n)
  if s>>g&1:
   goal|=1<<j
   if best is None:best=len(q)
   if len(q)==best:opts|=1<<j
 assert opts
 R.append((goal,trace));O.append(opts);L.append(best)

def stats(keys):
 cells={};counts=Counter(keys)
 for k,o in zip(keys,O):cells[k]=cells.get(k,(1<<m)-1)&o
 return dict(cells=len(cells),decision_ready_worlds=sum(counts[k] for k,o in cells.items() if o),singleton_worlds=sum(v==1 for v in counts.values()),largest_cell=max(counts.values()))

def check(ch,bits):
 obs=[r[ch] for r in R];res={}
 for cap in range(1,n+1):
  k=sum(len(q)<=cap for q in Q);mask=(1<<(k*bits))-1;res[str(cap)]=stats([o&mask for o in obs])
 essential=[];fullmask=(1<<(m*bits))-1;omissions={}
 for j,q in enumerate(Q):
  mask=fullmask^(((1<<bits)-1)<<(j*bits));keys=[o&mask for o in obs];st=stats(keys)
  if st['decision_ready_worlds']<len(W):essential.append(j);omissions[nn(q)]={'nonready_worlds':len(W)-st['decision_ready_worlds']}
 keep=sum(((1<<bits)-1)<<(j*bits) for j in essential);res['essential_only']=stats([o&keep for o in obs]);res['essential_queries']=[nn(Q[j]) for j in essential];res['essential_count']=len(essential);res['essential_offers']=sum(len(Q[j]) for j in essential);res['omission_results']=omissions
 return res
r={'worlds':len(W),'oracle_lengths':dict(Counter(L)),'queries':m,'goal':check(0,1),'trace':check(1,n)}
print(json.dumps({k:({k2:v for k2,v in a.items() if k2 not in ['essential_queries','omission_results']} if isinstance(a,dict) else a) for k,a in r.items()},indent=2),flush=True)
with open('scale_results.json','w') as f:json.dump(r,f,indent=2)
