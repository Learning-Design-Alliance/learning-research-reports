"""Mechanistic toy crossover: guided vs unguided retrieval conditional learning.
Not a human fit, rates are hypothetical. Outcomes deliberately separate current correct response,
completion effort, durable learning. No explicit expertise*guidance interaction term: it arises
from mixing success/failure branches as schema reliability p changes.
"""
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
from collections import Counter
import sympy as sp,json
p,g,s,f=sp.symbols('p g s f',real=True)
D=sp.factor((1-p)*(p*s+(1-p)*f-g));assert sp.factor(D-(1-p)*(f-g+p*(s-f)))==0
# Scan exact parameter combinations; equalities separately, no population interpretation.
levels=[F(1,20),F(2,20),F(3,20),F(4,20),F(5,20)];classes=Counter()
for G,S,B in product(levels,repeat=3):
 lo=B-G;hi=S-G
 if lo<0<hi:lab='guidance_to_retrieval'
 elif lo>0>hi:lab='retrieval_to_guidance'
 elif lo>=0 and hi>=0 and (lo or hi):lab='retrieval_weakly_dominates'
 elif lo<=0 and hi<=0 and (lo or hi):lab='guidance_weakly_dominates'
 else:lab='equal'
 classes[lab]+=1
G,S,B=F(3,20),F(5,20),F(1,20);thr=(G-B)/(S-B);assert thr==F(1,2)
# Completion effort: unaided attempt cost 1, failure costs extra 4; guided cost 2. Threshold .75.
rows=[]
for v in [F(i,20) for i in range(21)]:
 guided_gain=(1-v)*G;unaided_gain=(1-v)*(v*S+(1-v)*B)
 rows.append({'p':float(v),'current_correct_guided':1,'current_correct_unguided':float(v),'effort_guided':2,'effort_unguided':float(1+4*(1-v)),'learning_gain_guided':float(guided_gain),'learning_gain_unguided':float(unaided_gain),'learning_best':'guide' if guided_gain>unaided_gain else 'retrieve' if guided_gain<unaided_gain else 'tie'})
# Exact finite-horizon DP for endpoint durable mastery after equal number of activity episodes.
# p after the sequence determined by counts of guide, successful retrieval, failed retrieval + feedback.
def solve(p0,horizon):
 @lru_cache(None)
 def value(a,b,c,h,policy):
  p=1-(1-p0)*(1-G)**a*(1-S)**b*(1-B)**c
  if h==0:return p
  vg=value(a+1,b,c,h-1,policy) if policy!='retrieve' else None
  vr=p*value(a,b+1,c,h-1,policy)+(1-p)*value(a,b,c+1,h-1,policy) if policy!='guide' else None
  if policy=='guide':return vg
  if policy=='retrieve':return vr
  if policy=='myopic':return vg if (1-p)*G>=(1-p)*(p*S+(1-p)*B) else vr
  return max(vg,vr)
 r={k:float(value(0,0,0,horizon,k)) for k in ['guide','retrieve','myopic','optimal']};assert r['optimal']>=max(r['guide'],r['retrieve'],r['myopic'])-1e-12
 return {'p0':float(p0),'episodes':horizon,**r}
policies=[solve(F(i,10),h) for i in [1,3,4,6,9] for h in [1,5,10]]
# Transfer-specific expertise mismatch: two possible worlds same practiced p but different novel-context p.
contexts=[]
for actual in [F(3,10),F(9,10)]:
 vg=(1-actual)*G;vr=(1-actual)*(actual*S+(1-actual)*B)
 contexts.append({'observed_practiced_p':.9,'true_target_p':float(actual),'guide_gain':float(vg),'retrieve_gain':float(vr),'retire_guidance_regret':float(max(vg,vr)-vr)})
# One counterexample: failure feedback strong enough to dominate guided input, no expertise reversal.
out={'learning_crossing':str(thr),'effort_crossing':'3/4','formula':str(D),'grid_counts':dict(classes),'rows':rows,'policies':policies,'same_practiced_different_transfer':contexts,'parameter_rates':{'guide':float(G),'successful_retrieval':float(S),'failed_retrieval_feedback':float(B)}}
with open('04_reversal.json','w') as o:json.dump(out,o,indent=2)
print('condition counts',classes,'learning threshold',thr);print('10 episodes',[p for p in policies if p['episodes']==10]);print('context mismatch',contexts)
