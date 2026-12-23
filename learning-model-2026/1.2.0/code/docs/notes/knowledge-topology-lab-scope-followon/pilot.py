"""Four small, exact/analytic diagnostics after repository review. NOT preregistered,
not a run of LearnerSim, no human data, no new claim of novelty."""
import json
from itertools import product
from math import log
import sympy as s
import numpy as np
from scipy.optimize import linprog
from pathlib import Path
R=s.Rational
out={}
# Constant real cellular sheaf on a directed 3-cycle; compare with a true filled 2-cell.
D=s.Matrix([[-1,1,0],[0,-1,1],[1,0,-1]])
E=s.Matrix([[1,1,1]])
assert E*D==s.zeros(1,3)
y=s.Matrix([R(2,10),R(1,10),R(-1,10)])
v=s.ones(3,1)
h=v*(v.dot(y)/v.dot(v))
assert D.T*h==s.zeros(3,1)
assert D.rank()==2 and D.row_join(y).rank()==3
# Each of the three edge-specific nuisance models explains the exact same loop.
repairs=[s.eye(3)[:,i]*sum(y) for i in range(3)]
assert all(D.row_join(y-r).rank()==D.rank() for r in repairs)
# Nontrivial restriction maps: x2=2*x1, x3=3*x2, x1=g*x3.
def twisted(g):
 A=s.Matrix([[-2,1,0],[0,-3,1],[1,0,-g]])
 return dict(closure=str(6*g),H0=3-A.rank(),H1=3-A.rank(),determinant=str(A.det()))
out["cohomology"]={"D0":str(D),"D1_if_filled":str(E),"unfilled":{"H0":3-D.rank(),"H1":3-D.rank()},"filled":{"H0":3-D.rank(),"H1":3-E.rank()-D.rank(),"H2":1-E.rank()},"edge_offsets":[str(x) for x in y],"cycle_sum":str(sum(y)),"harmonic_residual":[str(x) for x in h],"squared_energy":str(h.dot(h)),"filled_cocycle":bool(E*y==s.zeros(1,1)),"all_single_edge_repairs_possible":True,"twisted_identity":twisted(R(1,6)),"twisted_scale":twisted(R(1,5))}
# LearnerSim clipped intrinsic growth isolated exactly as source expression; homogeneous symmetric 2-skill example.
# K=1, r=.002 (source), alpha=rho; full simulator has other updates and caps.
r=.002
rows=[]
for alpha in [.2,.5,.8,.95,.99,1.,1.01]:
 row={"rho":alpha}
 if alpha<1:
  eq=1/(1-alpha)
  deriv=1-r*(1-alpha)
  row.update(balance=eq,from_below_eigenvalue=deriv,linearized_e_fold_days=-1/log(deriv))
  x=np.full(2,1.2*eq);L=1+alpha*x[::-1]
  assert np.array_equal(x,x+r*x*np.maximum(0,1-x/L))
 else: row.update(balance=None,from_below_eigenvalue=None,linearized_e_fold_days=None)
 rows.append(row)
out["isolated_intrinsic_growth"]={"rows":rows,"note":"not full world.py run; homogeneous symmetric K=1, actual clipped intrinsic expression and source r=.002; no finite positive balance for rho>=1; overshoot fixed for rho<1 under clipping"}
# Observable performance, unknown external generation; no independence assumed.
# U potential self performance, A external answer generation, Y observed correctness.
atoms=[(u,a,y) for u,a,y in product([0,1],repeat=3) if a or y==u]
v=lambda f:np.array([int(f(*w)) for w in atoms],float)
U=v(lambda u,a,y:u);A=v(lambda u,a,y:a);Y=v(lambda u,a,y:y);Yext=v(lambda u,a,y:a and y)
def bounds(ext, verified=None):
 eq=[np.ones(len(atoms)),Y];beq=[1,.9]
 if verified is not None:eq.append(Yext);beq.append(verified)
 kw=dict(A_eq=eq,b_eq=beq,A_ub=[A],b_ub=[ext],bounds=(0,None),method="highs")
 lo=linprog(U,**kw);hi=linprog(-U,**kw);assert lo.success and hi.success
 return [round(lo.fun,12),round(-hi.fun,12)]
out["support_attribution"]={"observed_success":.9,"no_independence_bounds":[{"external_fraction_upper":c,"unaided_bounds":bounds(c)} for c in [0,.05,.1,.2,.4,1]],"external_route_independent_example":{"upper_fraction":.2,"bounds":[.875,1.]},"logical_ZPD_support_only":{"unaided":.6,"assisted":.9,"P_assisted_yes_unaided_no":[.3,.4],"under_monotone_support":.3}}
# exact state abstraction for 2 components, 3 ordered performance levels and binary composability.
# Every learner state is (A level, B level, z). Target: integrated task requires both 2 and composition.
states=list(product(range(3),range(3),range(2)))
actions=("A","B","integration")
def transition(x,a):
 q,b,z=x
 if a=="A":return (min(2,q+1),b,z)
 if a=="B":return (q,min(2,b+1),z)
 return (q,b,1 if q>=1 and b>=1 else z)
def target(x):return int(x==(2,2,1))
def assisted(x):
 a,b,z=x
 return int(a>=1 and b>=1)
def stats(phi):
 groups={}
 for x in states:groups.setdefault(phi(x),[]).append(x)
 claim_amb=sum(len(g) for g in groups.values() if len({target(x) for x in g})>1)
 trans_bad=sum(len(g) for g in groups.values() if any(len({phi(transition(x,a)) for x in g})>1 for a in actions))
 return dict(n_groups=len(groups),fraction_states_claim_ambiguous=claim_amb/len(states),fraction_states_transition_ambiguous=trans_bad/len(states))
# exact quotient for same target by deterministic partition refinement
labels={x:target(x) for x in states}
while True:
 sig={x:(labels[x],*(labels[transition(x,a)] for a in actions)) for x in states}
 ids={k:i for i,k in enumerate(dict.fromkeys(sig.values()))}
 new={x:ids[sig[x]] for x in states}
 if len(set(new.values()))==len(set(labels.values())):labels=new;break
 labels=new
maps={"mean_level":lambda x:x[0]+x[1],"thresholded_component_mastery":lambda x:(x[0]==2,x[1]==2),"levels_without_structure":lambda x:x[:2],"mean_plus_structure":lambda x:(x[0]+x[1],x[2]),"assisted_score":assisted,"target_only":target,"exact_goal_quotient":lambda x:labels[x],"full":lambda x:x}
out["abstraction"]={"states":len(states),"actions":actions,"models":{k:stats(f) for k,f in maps.items()},"note":"Hand-built deterministic toy; no LearnerSim fit. ambiguity fractions counted uniformly over finite states not people"}
Path(__file__).with_name("results.json").write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
