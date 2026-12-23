"""Exact Bayesian experimental decision tree with noisy goal endpoints (integer likelihoods).
Noise e in {0,.1,.2}; fresh identical empty-start learners; no learning randomness. Transfer loss
= extra actual offers using terminal selected curriculum with reliable fallback, relative to oracle.
Compare entropy-greedy (topology), EVSI-greedy (decision), horizon-optimal decision selection.
"""
from atlas import families,transition
from itertools import permutations
from functools import lru_cache
from fractions import Fraction
import numpy as np
from scipy.special import xlogy
import json
n=4;g=3;W=sorted(f for f in families(n) if all(f>>(2**i-1)&1 for i in range(1,n+1)));N=len(W)
Q=[p+(g,) for k in range(n) for p in permutations(range(g),k)];L=np.array([len(q) for q in Q],dtype=np.int64);name=lambda w:''.join('ABCG'[i] for i in w)
Y=[];C=[]
for f in W:
 y=[];c=[]
 for q in Q:
  s=0
  for a in q:s=transition(f,s,a)
  y.append(s>>g&1);cost=len(q)
  if not s>>g&1:
   for a in range(n):
    cost+=1;s=transition(f,s,a)
    if s>>g&1:break
  assert s>>g&1;c.append(cost)
 Y.append(y);C.append(c)
Y=np.array(Y);C=np.array(C,dtype=np.int64);oracle=L[np.argmax(Y,axis=1)];R=C-oracle[:,None];assert (R>=0).all()
# Constant tests are useless; identical outcome channels can be merged taking shortest query.
queries=[];seen=set()
for j in range(len(Q)):
 k=tuple(Y[:,j]);
 if k in seen or len(set(k))==1:continue
 seen.add(k);queries.append(j)

def compute(e):
 den=10;num=e;like=np.array([np.where(Y[:,j]==o,den-num,num) for j in queries for o in [0,1]],dtype=np.int64).reshape(len(queries),2,N)
 @lru_cache(None)
 def risk(w):
  a=np.array(w,dtype=np.int64);r=a@R;j=int(np.argmin(r));return int(r[j]),j
 @lru_cache(None)
 def opt(w,h):
  if h==0 or sum(w)==0:return risk(w)[0],-1
  a=np.array(w,dtype=np.int64);best=None;bj=-1
  for k,j in enumerate(queries):
   if not np.any(a*like[k,0]) or not np.any(a*like[k,1]):continue
   score=sum(opt(tuple(a*like[k,o]),h-1)[0] for o in [0,1])
   if best is None or (score,L[j],j)<(best,L[bj],bj):best,bj=score,j
  if best is None:return risk(w)[0]*den**h,-1
  return best,bj
 def entropy(w):
  a=np.array(w,dtype=float);s=a.sum()
  if s==0:return 0.
  q=a/s;return float(-xlogy(q,q).sum()/np.log(2))
 def choice(w,h,mode):
  if mode=='optimal':return opt(w,h)[1]
  a=np.array(w,dtype=np.int64);s=a.sum();opts=[]
  for k,j in enumerate(queries):
   ws=[tuple(a*like[k,o]) for o in [0,1]]
   # Minimize expected posterior entropy or expected minimum regret.
   if mode=='entropy':score=sum(sum(z)*entropy(z) for z in ws)
   else:score=sum(risk(z)[0] for z in ws)
   opts.append((score,L[j],j))
  return min(opts)[2]
 root=tuple([1]*N)
 def evaluate(mode,H):
  # Recursively integrate exact posterior mass of outcomes. Expected regret is exact Fraction.
  def visit(w,h):
   if not sum(w):return (0,0,0.)
   if h==0:
    v,_=risk(w);return (v,0,sum(w)*entropy(w))
   j=choice(w,h,mode)
   if j==-1:return (risk(w)[0]*den**h,0,sum(w)*den**h*entropy(w))
   a=np.array(w,dtype=np.int64);k=queries.index(j);vals=[visit(tuple(a*like[k,o]),h-1) for o in [0,1]]
   return (sum(v[0] for v in vals),sum(v[1] for v in vals)+int(L[j])*sum(w)*den**h,sum(v[2] for v in vals))
  a,b,c=visit(root,H);z=N*den**H
  if mode=='optimal':assert a==opt(root,H)[0]
  return dict(first=name(Q[choice(root,H,mode)]) if H else None,regret=float(Fraction(a,z)),regret_exact=str(Fraction(a,z)),mean_test_offers=float(Fraction(b,z)),posterior_entropy_bits=c/z)
 rows={str(h):{m:evaluate(m,h) for m in ['entropy','evsi','optimal']} for h in range(1,4)}
 # Cost-aware DP: objective = deployment regret + lambda times the number of experimental offers per target deployment.
 # LAMBDA is a modelling tradeoff, not money or a human population prior.
 priced={}
 for milli in [10,50,100,250]:
  @lru_cache(None)
  def val(w,h):
   # cost scaled by 1000*den^h
   best=1000*risk(w)[0]*den**h;bj=-1
   if h==0 or sum(w)==0:return best,bj
   a=np.array(w,dtype=np.int64)
   for k,j in enumerate(queries):
    this=milli*int(L[j])*sum(w)*den**h+sum(val(tuple(a*like[k,o]),h-1)[0] for o in [0,1])
    if this<best:best,bj=this,j
   return best,bj
  v,j=val(root,3);priced[str(milli/1000)]={'optimal_objective':v/(1000*N*den**3),'first':name(Q[j]) if j!=-1 else 'STOP','states':val.cache_info().currsize};val.cache_clear()
 result=dict(noise=e/den,initial_regret=risk(root)[0]/N,initial_entropy=entropy(root),rows=rows,costed_lookahead_3=priced,exact_dp_nodes=opt.cache_info().currsize)
 print('noise',e,rows['3'],'priced',priced,flush=True)
 return result
out={'worlds':N,'queries':[name(Q[j]) for j in queries],'results':[compute(e) for e in [0,1,2]]}
with open('05_uncertainty.json','w') as f:json.dump(out,f,indent=2)
