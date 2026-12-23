"""Exact endpoint-noise sensitivity: independent symmetric bit-flip, repeated cohorts."""
from pilot import *
from math import comb
import sympy as sp
from fractions import Fraction
names=list(map(name,Q));support=['G','AG','BG','CG','ABG','ACG','BCG','CBG'];J=[names.index(s) for s in support];base=names.index('ABCG')
polys=[]
for i in range(len(W)):
 true=sum(1<<k for k,j in enumerate(J) if R[i][j][-1]);counts=[0]*9
 for errors in range(256):
  obs=true^errors
  chosen=J[(obs&-obs).bit_length()-1] if obs else base
  if OPT[i]>>chosen&1:counts[errors.bit_count()]+=1
 assert counts[0]==1
 polys.append(counts)
p=sp.symbols('p', real=True)
# Symbolic polynomial valid for each world (no Monte Carlo error).
exprs=[sp.expand(sum(c*p**k*(1-p)**(8-k) for k,c in enumerate(counts))) for counts in polys]
# All eight majority classifications correct suffices. In a world with a unique
# optimal query, this provides a conservative bound; exact probabilities below.
for ex in exprs:assert ex.subs(p,0)==1

def majority_error(e,m):
 return sum(Fraction(comb(m,k))*e**k*(1-e)**(m-k) for k in range(m//2+1,m+1))
def assess(e,m):
 u=majority_error(e,m);probs=[sum(Fraction(c)*u**k*(1-u)**(8-k) for k,c in enumerate(poly)) for poly in polys]
 return dict(replicates=m,endpoint_error=float(e),majority_error=float(u),worst_success=float(min(probs)),mean_success=float(sum(probs)/len(probs)),lower_bound_all_correct=float((1-u)**8),total_cohorts=8*m,practice_offers=19*m)
rows=[];thresholds=[]
for e in [Fraction(1,20),Fraction(1,10),Fraction(1,5),Fraction(3,10)]:
 for m in [1,3,5,9,15,25]:rows.append(assess(e,m))
 for m in range(1,102,2):
  a=assess(e,m)
  if a['worst_success']>=0.95:thresholds.append(a);break
result={'noise_model':'independent symmetric flip on terminal binary acquisition only; identical initially empty cohorts, no stochastic latent acquisition','thresholds_95':thresholds,'rows':rows,'symbolic_example_world_0':str(exprs[0]),'unique_symbolic_polynomials':len(set(exprs))}
with open('noise_results.json','w') as f:json.dump(result,f,indent=2)
print(json.dumps(thresholds,indent=2))
