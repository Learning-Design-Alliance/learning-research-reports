"""Toy closed-loop identifiability / selection stress tests. Agency is not equated with attention.
Worlds have same voluntary choice probability and same acquisition gain but differ in hidden
attention gate and conditional acquisition efficiency. Interventions selectively alter one factor.
Exact rational arithmetic; hypothetical construct, not SDT operationalization or causal claims.
"""
from fractions import Fraction as F
from math import comb,log
import sympy as sp,json
# Two worlds indistinguishable under baseline (even if voluntary participation q is logged).
worlds={'attention_bottleneck':(F(1,4),F(4,5)),'acquisition_bottleneck':(F(4,5),F(1,4))};q=F(3,5);p0=F(1,5)
boost=lambda a:3*a/(1+2*a) # odds multiplied by 3, known selective idealized effect
R={}
for name,(a,e) in worlds.items():
 vals={'baseline':a*e,'attention_support':boost(a)*e,'instruction_support':a*boost(e)}
 R[name]={'attention':float(a),'conditional_efficiency':float(e),'participation':float(q),'gain_given_participation':{k:float(v) for k,v in vals.items()},'delayed_probe_p_after_one_participating_activity':{k:float(p0+(1-p0)*v) for k,v in vals.items()}, 'p_after_5_voluntary_opportunities':float(1-(1-p0)*(1-q*a*e)**5)}
assert R['attention_bottleneck']['p_after_5_voluntary_opportunities']==R['acquisition_bottleneck']['p_after_5_voluntary_opportunities']
# Derive full baseline observable distribution equivalence by induction: conditionally on each participation history,
# p after j chosen activities=1-(1-p0)*(1-a*eta)^j. q same, responses Bernoulli(p), hence any finite log law same.
a,e=sp.symbols('a eta',positive=True);j=sp.symbols('j',integer=True,nonnegative=True);p=sp.symbols('p0');fixed=1-(1-p)*(1-a*e)**j
J=sp.Matrix([a*e]).jacobian([a,e]);assert J.rank()==1
# Exact experiment value for n independent standardized probes from ONE label (two worlds uniform prior).
pA=p0+(1-p0)*boost(worlds['attention_bottleneck'][0])*worlds['attention_bottleneck'][1]
pB=p0+(1-p0)*boost(worlds['acquisition_bottleneck'][0])*worlds['acquisition_bottleneck'][1]
# symmetric optimal deployment loss if choose wrong support; use delayed success difference.
regret=pA-pB;assert regret>0
classify=[]
for n in [0,1,2,5,10,20,40,80,160]:
 error=sum(min(F(comb(n,k))*pA**k*(1-pA)**(n-k),F(comb(n,k))*pB**k*(1-pB)**(n-k)) for k in range(n+1))/2
 classify.append({'independent_probe_replications':n,'posterior_decision_error':float(error),'expected_regret':float(error*regret)})
# Endogenous selection: exact Simpson reversal with both strata benefitting from intervention.
# Two equally common latent competence/value strata choose guidance with probabilities r and 1-r.
# Potential delayed outcomes high: independent=.9, guided=.95; low: independent=.25, guided=.5.
h=(F(9,10),F(19,20));l=(F(1,4),F(1,2));ate=((h[1]-h[0])+(l[1]-l[0]))/2
selection=[]
for r in [F(i,20) for i in range(1,20)]:
 naive=(r*h[1]+(1-r)*l[1])-((1-r)*h[0]+r*l[0]);standardized=((h[1]+l[1])-(h[0]+l[0]))/2
 assert standardized==ate
 selection.append({'high_choose_guidance':float(r),'low_choose_guidance':float(1-r),'naive_logged_difference':float(naive),'true_ATE':float(ate)})
# Value relevance versus explanatory schema: distinct causal pathways. Mere teaching choice is not forced.
# Hypothetical relevance doubles voluntary practice q from .4 to .8; explanatory rule triples
# cross-context generalization factor delta from .25 to .75. Each participating activity gives .16 practiced gain.
factorial=[]
for rel,expl in [(0,0),(1,0),(0,1),(1,1)]:
 q0=F(4,5) if rel else F(2,5);d=F(3,4) if expl else F(1,4);gain=F(4,25);factorial.append({'relevance_support':rel,'explanation_support':expl,'participation':float(q0),'practiced_gain_per_opportunity':float(q0*gain),'novel_gain_per_opportunity':float(q0*d*gain),'conditional_novel_gain_given_participation':float(d*gain)})
interaction=factorial[3]['novel_gain_per_opportunity']-factorial[2]['novel_gain_per_opportunity']-factorial[1]['novel_gain_per_opportunity']+factorial[0]['novel_gain_per_opportunity']
out={'worlds':R,'baseline_formula':str(fixed),'baseline_product_jacobian_rank':int(J.rank()),'independent_probe_error':classify,'two_stratum_ATE':float(ate),'selection':selection,'relevance_explanation_factorial':factorial,'novel_gain_interaction':interaction}
with open('05_agency.json','w') as o:json.dump(out,o,indent=2)
print(R);print('probe',classify);print('selection .1',next(x for x in selection if x['high_choose_guidance']==.1));print('factorial',factorial,'interaction',interaction)
