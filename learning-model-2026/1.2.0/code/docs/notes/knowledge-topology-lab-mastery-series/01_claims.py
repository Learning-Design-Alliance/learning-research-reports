"""Partial identification of a scoped joint mastery claim. Prior art ECD, validity, Frechet bounds.
6 binary potential response indicators for a fixed learner under an idealized nonreactive standardized block;
4 target cells: familiar/novel x delayed occasion 1/2, all independent of instructional support (unassisted).
Two ancillary immediate familiar responses: one supported, one unassisted. No stochastic independence assumed in LP.
Synthetic marginals and moments from a product reference solely to define a consistent test instance.
"""
import numpy as np, json, math
from scipy.optimize import linprog
from itertools import combinations,product
from fractions import Fraction
N=6;names=['F_d1','F_d2','N_d1','N_d2','F_now','F_aided']
S=np.array(list(product([0,1],repeat=N)),dtype=int);p=np.array([.9]*4+[.95,.98]);event=np.prod(S[:,:4],axis=1)

def bounds(groups,allowed=None):
 A=[np.ones(len(S))];b=[1.]
 # Complete outcome laws on each measured subset, not just success moment.
 for g in groups:
  for signs in product([0,1],repeat=len(g)):
   A.append(np.all(S[:,g]==signs,axis=1).astype(float));b.append(float(np.prod(np.where(signs,p[list(g)],1-p[list(g)]))))
 lim=None if allowed is None else [(0,None) if x else (0,0) for x in allowed]
 lo=linprog(event,A_eq=A,b_eq=b,bounds=lim,method='highs');hi=linprog(-event,A_eq=A,b_eq=b,bounds=lim,method='highs')
 assert lo.success and hi.success,(lo.message,hi.message)
 assert np.max(np.abs(np.array(A)@lo.x-b))<1e-8 and np.max(np.abs(np.array(A)@hi.x-b))<1e-8
 return {'lo':float(lo.fun),'hi':float(-hi.fun),'witness_lo':[( ''.join(map(str,S[i])),float(v)) for i,v in enumerate(lo.x) if v>1e-8], 'witness_hi':[( ''.join(map(str,S[i])),float(v)) for i,v in enumerate(hi.x) if v>1e-8]}
base=[(4,),(5,)];marg=base+[(i,) for i in range(4)];pair=list(combinations(range(4),2));triple=list(combinations(range(4),3))
menus={'immediate_only':base,'one_target_cell_missing':base+[(0,),(1,),(2,)],'all_target_marginals':marg,'within_context_pairs':marg+[(0,1),(2,3)],'within_occasion_pairs':marg+[(0,2),(1,3)],'all_pairs':marg+pair,'all_triples':marg+triple,'full_joint':marg+[(0,1,2,3)]}
res={k:bounds(v) for k,v in menus.items()}
assert abs(res['all_target_marginals']['lo']-.6)<1e-8 and abs(res['all_target_marginals']['hi']-.9)<1e-8
# Minimal added evidence menu to certify an illustrative threshold .65, conditional on exact supplied laws.
# Only pair/triple blocks are eligible additions, all marginals already known. Minimize number of block types, then total cell slots.
threshold=.65;minimal=[]
for k in range(len(pair+triple)+1):
 for gs in combinations(pair+triple,k):
  b=bounds(marg+list(gs))
  if b['lo']>=threshold-1e-9:minimal.append({'blocks':[[names[i] for i in g] for g in gs],'cell_slots':sum(map(len,gs)),'lo':b['lo'],'hi':b['hi']})
 if minimal:break
least=min(minimal,key=lambda a:a['cell_slots']) if minimal else None
# Monotonic restrictions on potential responses are assumed, not inferred from marginal order. Aided>=immediate, familiar now>=delayed familiar,
# familiar >= novel under matched occasion. Compatible with the specified marginals; stronger order implies nonidentical dependence.
# Use only marginal evidence for these comparisons. No order between delayed occasions; temporal monotonicity rarely valid literally.
maskA=S[:,5]>=S[:,4];maskB=maskA&(S[:,4]>=S[:,0])&(S[:,4]>=S[:,1]);maskC=maskB&(S[:,0]>=S[:,2])&(S[:,1]>=S[:,3]);maskD=maskC&(S[:,0]>=S[:,1])&(S[:,2]>=S[:,3])
struct={'no_assumptions':res['all_target_marginals'],'aid_monotone':bounds(marg,maskA),'plus_no_familiar_gain':bounds(marg,maskB),'plus_familiar_easier':bounds(marg,maskC),'plus_time_monotone':bounds(marg,maskD)}
# If independent comparable future blocks can be sampled, all-success CP L=alpha^(1/r). Separate marginals -> Bonferroni union bound.
# This clean sensitivity is NOT actual sample sizing for human learning.
def minimum_r(thresh,m,alpha=.05):
 r=1
 while max(0,1-m*(1-(alpha/m)**(1/r)))<thresh:r+=1
 return r
sampling=[]
for th in [.65,.8,.9,.95]:
 r=minimum_r(th,4);j=minimum_r(th,1)
 sampling.append(dict(joint_threshold=th,all_success_replications_per_cell=r,separate_offers=4*r,all_success_joint_blocks=j,joint_offers=4*j))
out={'cells':names,'reference_marginals':p.tolist(),'bounds':res,'threshold':threshold,'minimum_added_blocks':k if minimal else None,'minimum_design_count':len(minimal),'cheapest_minimal_design':least,'all_minimal_designs':minimal,'structural_assumptions':struct,'sampling_sensitivity':sampling}
with open('01_claims.json','w') as f:json.dump(out,f,indent=2)
print('bounds',{k:(round(b['lo'],6),round(b['hi'],6)) for k,b in res.items()});print('min',least,len(minimal));print('struct',{k:(round(b['lo'],6),round(b['hi'],6)) for k,b in struct.items()});print('sampling',sampling)
