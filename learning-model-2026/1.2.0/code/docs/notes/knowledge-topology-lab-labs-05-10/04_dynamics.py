"""Controlled spectral-normalization and toy bounded coupling; not a human learning model.
All connected unlabeled simple undirected 5-vertex graphs, M=A/rho(A).
Linear fixed point response R=(I-alpha M)^(-1). Nonlinear map sigmoid(beta M(x-.5)).
"""
from itertools import combinations,permutations
import numpy as np
from scipy.special import expit
import sympy as sp
import json
n=5;edges=list(combinations(range(n),2));idx={e:i for i,e in enumerate(edges)}
perms=list(permutations(range(n)));maps=[[idx[tuple(sorted((p[a],p[b])))] for a,b in edges] for p in perms]
reps=[];seen=set()
for z in range(1,1<<len(edges)):
 if z in seen:continue
 E=[e for i,e in enumerate(edges) if z>>i&1];C={0}
 while True:
  nc=C|{a for a,b in E if b in C}|{b for a,b in E if a in C}
  if nc==C:break
  C=nc
 if len(C)!=n:continue
 for mapping in maps:seen.add(sum(1<<mapping[i] for i in range(len(edges)) if z>>i&1))
 reps.append(E)
assert len(reps)==21
rows=[]
for E in reps:
 A=np.zeros((n,n));
 for a,b in E:A[a,b]=A[b,a]=1
 eig,P=np.linalg.eigh(A);M=A/eig[-1];v=np.abs(P[:,-1]);assert np.allclose(np.linalg.eigvalsh(M)[-1],1)
 r={'edges':E,'degrees':A.sum(axis=0).tolist(),'rho_unscaled':float(eig[-1]),'response':{},'bounded':{}}
 for alpha in [.5,.9,.99]:
  R=np.linalg.inv(np.eye(n)-alpha*M);gain=R.sum(axis=0);off=R-np.diag(np.diag(R));r['response'][str(alpha)]={'instruction_total_gain_by_skill':gain.tolist(),'cross_skill_gain_by_input':off.sum(axis=0).tolist(),'min_total':float(gain.min()),'max_total':float(gain.max()),'ratio':float(gain.max()/gain.min()),'max_resolvent_error_pole':float(np.max(np.abs((1-alpha)*R-np.outer(v,v))))}
 for beta in [3.6,4.4,6]:
  xs=[];iters=[]
  for p in [0.,1.]:
   x=np.full(n,p)
   for k in range(50000):
    y=expit(beta*M@(x-.5));error=np.max(np.abs(y-x));x=y
    if error<1e-12:break
   assert k<49999
   xs.append(x.tolist());iters.append(k+1)
  low,high=np.array(xs);assert np.max(np.abs(low+high-1))<1e-9
  r['bounded'][str(beta)]={'low':xs[0],'high':xs[1],'mean_gap':float(np.mean(high-low)),'min_gap':float(np.min(high-low)),'max_gap':float(np.max(high-low)),'iters':iters}
 rows.append(r)
assert all(x['bounded']['3.6']['mean_gap']<1e-9 for x in rows)
assert all(x['bounded']['4.4']['mean_gap']>0 for x in rows)
x,beta=sp.symbols('x beta',positive=True);roots=sp.solve(beta*x*(1-x)-1,x)
lam,b=sp.symbols('lambda b',positive=True);Nmat=sp.zeros(5)
for i in range(4):Nmat[i+1,i]=1
R=(sp.eye(5)-lam*sp.eye(5)-b*Nmat).inv();transfer=sp.factor(R[4,0]);assert sp.simplify(transfer-b**4/(1-lam)**5)==0
out={'graphs':len(rows),'rows':rows,'scalar_fold_x_roots':[str(a) for a in roots],'nonnormal_chain_steady_transfer':str(transfer),'rho_matched_summary':{str(a):{k:float(fun(x['response'][str(a)][q] for x in rows)) for k,fun,q in [('min_over_graph_and_skill',min,'min_total'),('max_over_graph_and_skill',max,'max_total'),('max_within_graph_ratio',max,'ratio')]} for a in [.5,.9,.99]},'bounded_gap_summary':{str(b):[min(x['bounded'][str(b)]['mean_gap'] for x in rows),max(x['bounded'][str(b)]['mean_gap'] for x in rows)] for b in [3.6,4.4,6]}}
with open('04_dynamics.json','w') as f:json.dump(out,f,indent=2)
print(out['rho_matched_summary']);print(out['bounded_gap_summary']);print('nonnormal',transfer)
