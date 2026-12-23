"""Matched-information embedding pilot: actual fit of Euclidean distance, Poincare distance,
and bipartite logistic dot-product graphon kernel on world-by-curriculum response matrix.
Not a skill-adjacency graphon or semantic embedding model. Same train worlds, full response targets,
same holdout shape split, dimensions, observed probe masks, optimization iterations and policy decoder.
Heldout outcomes only used for evaluation. No tuning on test; test infer latent row from observed bits.
"""
from atlas import families,types,members,transition
from itertools import permutations
import numpy as np
from scipy.special import expit
from scipy.spatial.distance import cdist
from sklearn.metrics import roc_auc_score
import json, time
N=5;g=N-1;allF=set(families(N));markers=types(allF,N)
W=sorted(f for f in allF if all(f>>(2**i-1)&1 for i in range(1,N+1)));groups=np.array([markers[f] for f in W]);Q=[p+(g,) for k in range(N) for p in permutations(range(g),k)];L=np.array([len(q) for q in Q]);baseline=Q.index(tuple(range(N)));qnames=[''.join('ABCDG'[i] for i in q) for q in Q]
Y=np.zeros((len(W),len(Q)),dtype=float);C=np.zeros_like(Y)
for i,f in enumerate(W):
 for j,q in enumerate(Q):
  s=0
  for a in q:s=transition(f,s,a)
  Y[i,j]=s>>g&1;cost=len(q)
  if not Y[i,j]:
   for a in range(N):
    cost+=1;s=transition(f,s,a)
    if s>>g&1:break
  C[i,j]=cost
assert np.all(Y[:,baseline]);opt=L[np.argmax(Y,axis=1)];assert np.all(C>=opt[:,None])
valid=np.arange(len(Q))!=baseline;cols=np.flatnonzero(valid);base_local=-1;Y0=Y[:,valid]
# Config fixed in advance; Poincare geodesic /2 matches Euclidean distance near origin, intrinsic radial cap atanh(.97).
CAP=np.arctanh(.97);REG=.005;LR=.025;TRAIN_IT=350;TEST_IT=220;SEEDS=[1701,1702,1703];DIMS=[2,4];BUDGETS=[5,10,17]

def scores(z,q,b,kind):
 if kind=='graphon':return b+z@q.T
 zn=(z*z).sum(axis=1)[:,None];qn=(q*q).sum(axis=1)[None,:];r=np.maximum(zn+qn-2*z@q.T,0)
 if kind=='euclidean':return b-r
 D=1-zn;E=1-qn;u=1+2*r/(D*E);d=np.arccosh(np.maximum(u,1));return b-(d*d)/4

def deriv(z,q,b,y,kind):
 # returns unnormalized derivative of sum of BCE; numerical gradient independently checked before fit.
 l=scores(z,q,b,kind);e=expit(l)-y
 if kind=='graphon':return e@q,e.T@z,e.sum(axis=0),l
 if kind=='euclidean':
  return -2*(e.sum(axis=1)[:,None]*z-e@q),-2*(e.sum(axis=0)[:,None]*q-e.T@z),e.sum(axis=0),l
 zn=(z*z).sum(axis=1)[:,None];qn=(q*q).sum(axis=1)[None,:];r=np.maximum(zn+qn-2*z@q.T,0);D=1-zn;E=1-qn;u=1+2*r/(D*E)
 t=np.maximum(u-1,0);dv=np.full_like(t,.5);mask=t>1e-10;dv[mask]=.5*np.arccosh(u[mask])/np.sqrt(t[mask]*(u[mask]+1))
 A=-4*e*dv/(D*E)
 gz=A.sum(axis=1)[:,None]*z-A@q+((A*r/D).sum(axis=1)[:,None])*z
 gq=A.sum(axis=0)[:,None]*q-A.T@z+((A*r/E).sum(axis=0)[:,None])*q
 return gz,gq,e.sum(axis=0),l

def regularizer(a,kind):
 if kind!='poincare':return 2*REG*a
 r=np.linalg.norm(a,axis=1);factor=np.ones_like(r);m=r>1e-10;factor[m]=np.arctanh(r[m])/(r[m]*(1-r[m]**2));return 2*REG*factor[:,None]*a

def project(a,kind):
 cap=.97 if kind=='poincare' else CAP
 r=np.linalg.norm(a,axis=1,keepdims=True);return a*np.minimum(1,cap/np.maximum(r,1e-12))

def init(rng,s,kind):
 a=rng.normal(0,.12,s)
 if kind=='poincare':
  r=np.linalg.norm(a,axis=1,keepdims=True);a=a*np.tanh(r)/np.maximum(r,1e-12)
 return a

def adam(a,grad,m,v,i):
 m=.9*m+.1*grad;v=.999*v+.001*grad**2;return a-LR*(m/(1-.9**i))/(np.sqrt(v/(1-.999**i))+1e-8),m,v

def bce(l,y):return np.mean(np.logaddexp(0,l)-y*l)

def check_grad():
 rng=np.random.default_rng(1)
 for kind in ['euclidean','poincare','graphon']:
  z=init(rng,(4,3),kind);q=init(rng,(5,3),kind);b=rng.normal(size=5);y=rng.integers(0,2,(4,5));gz,gq,gb,l=deriv(z,q,b,y,kind)
  for A,G in [(z,gz),(q,gq),(b,gb)]:
   i=(1,1) if A.ndim==2 else (1,);o=A[i];h=1e-6;A[i]=o+h;hi=bce(scores(z,q,b,kind),y)*y.size;A[i]=o-h;lo=bce(scores(z,q,b,kind),y)*y.size;A[i]=o;assert abs((hi-lo)/(2*h)-G[i])<1e-5,(kind,(hi-lo)/(2*h),G[i])
check_grad()

def train_model(y,d,kind,seed):
 rng=np.random.default_rng(seed);z=init(rng,(len(y),d),kind);q=init(rng,(y.shape[1],d),kind);p=np.clip(y.mean(axis=0),.001,.999);b=np.log(p/(1-p));par=[z,q,b];M=[np.zeros_like(a) for a in par];V=[np.zeros_like(a) for a in par]
 first=float(bce(scores(*par,kind),y))
 for i in range(1,TRAIN_IT+1):
  z,q,b=par;gz,gq,gb,l=deriv(z,q,b,y,kind);grads=[gz/y.shape[1]+regularizer(z,kind),gq/len(y)+regularizer(q,kind),gb/len(y)]
  for j in range(3):par[j],M[j],V[j]=adam(par[j],grads[j],M[j],V[j],i)
  par[0]=project(par[0],kind);par[1]=project(par[1],kind);par[2]=np.clip(par[2],-8,8)
 end=float(bce(scores(*par,kind),y));assert end<first,(kind,first,end)
 return par,first,end

def infer(yobs,q,b,kind,mask,center):
 # Start from mean train latent coordinate, then optimize observed entries only, no unseen Y.
 z=np.tile(center,(len(yobs),1));m=np.zeros_like(z);v=m.copy();qq=q[mask];bb=b[mask]
 for i in range(1,TEST_IT+1):
  gz,_,_,l=deriv(z,qq,bb,yobs,kind);gr=gz/yobs.shape[1]+regularizer(z,kind);z,m,v=adam(z,gr,m,v,i);z=project(z,kind)
 return expit(scores(z,q,b,kind))

def evaluate(P,test,obs,train):
 # forecast p of all 65 words; enforce observed endpoints and known baseline.
 pred=np.zeros((len(test),len(Q)));pred[:,valid]=P;pred[:,baseline]=1;pred[:,cols[obs]]=Y0[test][:,obs]
 hidden=valid.copy();hidden[cols[obs]]=False;yh=Y[test][:,hidden];ph=pred[:,hidden]
 logloss=float(-np.mean(yh*np.log(np.clip(ph,1e-6,1))+(1-yh)*np.log(np.clip(1-ph,1e-6,1))))
 auc=float(roc_auc_score(yh.ravel(),ph.ravel()))
 # Common conservative fallback estimator using only training loss conditional on unsuccessful initial word.
 # All models use identical cost decoder. True actual fallback cost is evaluated on heldout worlds.
 fail=1-Y[train];fb=np.divide((fail*(C[train]-L)).sum(axis=0),fail.sum(axis=0),out=np.full(len(Q),float(N)),where=fail.sum(axis=0)>0)
 estimated=L+(1-pred)*fb;pick=np.argmin(estimated,axis=1);loss=C[test,pick];r=loss-opt[test]
 return {'regret':float(r.mean()),'oracle_cost_rate':float(np.mean(r==0)),'initial_word_success':float(np.mean(Y[test,pick])),'heldout_response_logloss':logloss,'heldout_response_auc':auc}

results=[];t0=time.time()
for seed in SEEDS:
 rng=np.random.default_rng(seed);gg=np.unique(groups);rng.shuffle(gg);testg=gg[:len(gg)//5];train=np.flatnonzero(~np.isin(groups,testg));test=np.flatnonzero(np.isin(groups,testg));train=rng.choice(train,1200,replace=False);test=rng.choice(test,500,replace=False);assert not set(groups[train])&set(groups[test])
 masks=[np.arange(k) for k in BUDGETS]
 for obs in masks:
  obsY=Y0[test][:,obs];dist=cdist(obsY,Y0[train][:,obs],'cityblock');ties=(dist==dist.min(axis=1,keepdims=True));P=(ties.astype(float)@Y0[train])/ties.sum(axis=1,keepdims=True)
  r=evaluate(P,test,obs,train);results.append({'seed':seed,'dimension':0,'budget':len(obs),'model':'conditional_frequency',**r})
  # Direct shortest observed success else baseline (no inference) as safe deployment decision baseline.
  hits=Y0[test][:,obs].astype(bool);pick=np.where(hits.any(axis=1),cols[obs[np.argmax(hits,axis=1)]],baseline);rr=C[test,pick]-opt[test]
  results.append({'seed':seed,'dimension':0,'budget':len(obs),'model':'direct_safe','regret':float(rr.mean()),'oracle_cost_rate':float(np.mean(rr==0)),'initial_word_success':1.})
 for d in DIMS:
  for kind in ['euclidean','poincare','graphon']:
   par,first,end=train_model(Y0[train],d,kind,seed+11*d)
   z,q,b=par
   for obs in masks:
    P=infer(Y0[test][:,obs],q,b,kind,obs,z.mean(axis=0));r=evaluate(P,test,obs,train)
    results.append({'seed':seed,'dimension':d,'budget':len(obs),'model':kind,'train_BCE_initial':first,'train_BCE_final':end,**r})
   print(seed,d,kind,round(end,3),[round(v['regret'],3) for v in results[-3:]],'elapsed',round(time.time()-t0,1),flush=True)
summary={}
for r in results:
 key=(r['model'],r['dimension'],r['budget']);summary.setdefault(key,[]).append(r)
summary=[{'model':k[0],'dimension':k[1],'budget':k[2],**{a:float(np.mean([v[a] for v in rs])) for a in ['regret','oracle_cost_rate','initial_word_success','heldout_response_logloss','heldout_response_auc'] if a in rs[0]},'regret_range':[min(v['regret'] for v in rs),max(v['regret'] for v in rs)]} for k,rs in summary.items()]
out={'worlds':len(W),'dimensions':DIMS,'budget_queries':{str(k):[qnames[j] for j in cols[:k]] for k in BUDGETS},'seeds':SEEDS,'summary':summary,'raw':results,'regularization':REG,'training_iterations':TRAIN_IT,'inference_iterations':TEST_IT,'runtime':time.time()-t0}
with open('06_equal_budget_geometry.json','w') as o:json.dump(out,o,indent=2)
for r in summary:print(r)
