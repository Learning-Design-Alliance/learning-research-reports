"""Fixed 5-skill geometry benchmark. Prior art recorded in README.
All deterministic binary antimatroids; same baseline ABCDG observed.
Split topology (unlabeled isomorphism class) groups, not individual labels.
Nearest-donor transfer using equally likely ties, donor chooses lexicographic oracle-shortest word.
When donor word fails, append known successful baseline from resulting state, until goal.
Distances are descriptive; structural and probe channels carry DIFFERENT information.
"""
from atlas import families, types, members, transition
from itertools import permutations, combinations
from collections import defaultdict
import numpy as np
from scipy.spatial.distance import cdist
import json
n=5;g=4;N=32
allF=set(families(n)); mark=types(allF,n)
W=np.array(sorted(f for f in allF if all(f>>(2**i-1)&1 for i in range(1,n+1))),dtype=np.int64)
G=np.array([mark[int(f)] for f in W],dtype=np.int64)
Q=[p+(g,) for k in range(n) for p in permutations(range(g),k)];lens=np.array([len(q) for q in Q]);baseline=tuple(range(n));name=lambda w:''.join('ABCDG'[i] for i in w)

def run(f,q,s=0):
 obs=[]
 for a in q:
  t=transition(f,s,a);obs.append(int(s!=t));s=t
 return s,obs

def record(f):
 V=list(members(f)); bits=np.array([int(f>>s&1) for s in range(N)])
 edges=[int(not any(s>>j&1 and not s>>i&1 for s in V)) for i in range(n) for j in range(n) if i!=j]
 rank=[sum(s.bit_count()==r for s in V) for r in range(n+1)]
 # Exact acquisition traces for all permutations of non-goal skills: a target-blind intervention channel.
 non_goal=[b for p in permutations(range(g)) for b in run(f,p)[1]]
 ys=[];cost=[]
 for q in Q:
  st,obs=run(f,q);yes=st>>g&1;ys.append(yes)
  if yes:cost.append(len(q))
  else:
   t=0
   for a in baseline:
    t+=1;st=transition(f,st,a)
    if st>>g&1:break
   assert st>>g&1
   cost.append(len(q)+t)
 return bits,edges,rank,non_goal,ys,cost
A=[record(int(f)) for f in W];X={k:np.array([a[j] for a in A]) for j,k in enumerate(['state_support','necessary_edges','rank_counts','nongoal_traces','success','cost'])}
Y=X['success'];C=X['cost'];opt=np.argmax(Y,axis=1);oracle=lens[opt];assert np.all(Y[np.arange(len(W)),opt]);assert np.all(C>=oracle[:,None]);
# Full graph descriptors and intervention observations are different channels. None use a held-out goal outcome except
# the explicitly declared short-probe channels, which know outcomes only for those short test words.
features={'necessary_edges':X['necessary_edges'],'rank_counts':X['rank_counts'],'state_support':X['state_support'],'nongoal_traces':X['nongoal_traces'],'goal_probes_le2':Y[:,lens<=2],'goal_probes_le3':Y[:,lens<=3]}
# Direct upper-limit diagnostic: given truth of all fixed curricula, optimal costs are directly known, not a learned embedding.
rows=defaultdict(list); splits=[]
for seed in range(5):
 rng=np.random.default_rng(641+seed);groups=np.unique(G);rng.shuffle(groups);testg=groups[:len(groups)//5]
 test=np.flatnonzero(np.isin(G,testg));train=np.flatnonzero(~np.isin(G,testg));assert not set(G[train])&set(G[test]);test=rng.choice(test,min(700,len(test)),replace=False);train=rng.choice(train,min(2400,len(train)),replace=False)
 splits.append(dict(seed=641+seed,train=len(train),test=len(test),train_groups=len(set(G[train])),test_groups=len(set(G[test]))))
 donor=opt[train];loss=C[test[:,None],donor[None,:]];reg=loss-oracle[test,None];ok=Y[test[:,None],donor[None,:]]
 def add(key,weights):
  weights=weights/weights.sum(axis=1,keepdims=True)
  rows[key].append({'regret':float(np.mean(np.sum(weights*reg,axis=1))),'optimal':float(np.mean(np.sum(weights*(reg==0),axis=1))),'initial_success':float(np.mean(np.sum(weights*ok,axis=1)))})
 add('random_donor',np.ones_like(reg,dtype=float))
 for key,A in features.items():
  d=cdist(A[test].astype(float),A[train].astype(float),'cityblock')
  add(key,(d==d.min(axis=1,keepdims=True)).astype(float))
 # Direct policy using declared probes (no donor): choose shortest known success else baseline.
 for cap in [2,3]:
  mask=Y[test]&(lens<=cap);choice=np.where(mask.any(axis=1),np.argmax(mask,axis=1),Q.index(baseline))
  cost=C[test,choice];r=cost-oracle[test];rows[f'direct_probe_le{cap}'].append({'regret':float(r.mean()),'optimal':float(np.mean(r==0)),'initial_success':float(Y[test,choice].mean())})
 r=n-oracle[test];rows['baseline'].append({'regret':float(r.mean()),'optimal':float(np.mean(r==0)),'initial_success':1.})
summary={k:{j:{'mean':float(np.mean([a[j] for a in v])),'min':float(np.min([a[j] for a in v])),'max':float(np.max([a[j] for a in v]))} for j in v[0]} for k,v in rows.items()}
# Same descriptor, different optimal length: exact on full compatible version space.
amb={}
for key,A in features.items():
 groups=defaultdict(list)
 for i,a in enumerate(A):groups[tuple(a)].append(i)
 amb[key]={'classes':len(groups),'ambiguous_length_worlds':sum(len(v) for v in groups.values() if len(set(oracle[v]))>1),'max_length_range':max(int(np.ptp(oracle[v])) for v in groups.values())}
r={'worlds':len(W),'shape_types':len(set(G)),'splits':splits,'summary':summary,'ambiguity':amb,'notes':'Oracle shortest fixed word; ties uniformly over donor worlds, donor uses first shortest word; fallback known baseline after failure; no sampling of human learners.'}
with open('01_geometry.json','w') as f:json.dump(r,f,indent=2)
for k,v in summary.items(): print(k,round(v['regret']['mean'],3),round(v['optimal']['mean'],3),round(v['initial_success']['mean'],3))
print('ambiguity',amb)
