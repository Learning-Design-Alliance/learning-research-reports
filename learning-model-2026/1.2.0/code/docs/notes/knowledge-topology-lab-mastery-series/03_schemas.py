"""Exact toy schema induction versus memorized concrete chunks.
Task x,y -> z, 4 values each. True z=x (role binding); candidate families constant, x-only,
y-only, arbitrary cell lookup, uniform over functions within each family. No neuroscience or cognitive fit.
Same eight deterministic demonstrations but different task variation. Exact rational Bayesian family likelihoods.
"""
from itertools import product
from fractions import Fraction as F
from collections import Counter
import json
D=range(4);cells=list(product(D,D));families=['constant','X','Y','XY'];true=lambda p:p[0]
key={'constant':lambda p:0,'X':lambda p:p[0],'Y':lambda p:p[1],'XY':lambda p:p}
menus={'massed':[(0,0)]*8,'vary_filler':[(0,y) for y in D]*2,'vary_role':[(x,0) for x in D]*2,'confounded_diagonal':[(x,x) for x in D]*2,'crossed':[(x,y) for x in D for y in [0,1]]}
# Equal prior mass on each family; note nested families overlap intentionally as distinct generative mechanisms.
priors={'equal':dict.fromkeys(families,F(1,4)),'lookup_heavy_90':{'constant':F(1,30),'X':F(1,30),'Y':F(1,30),'XY':F(9,10)},'lookup_heavy_99':{'constant':F(1,300),'X':F(1,300),'Y':F(1,300),'XY':F(99,100)}}

def posterior(examples,prior):
 tables={};raw={}
 for h in families:
  tab={};ok=True
  for p in examples:
   k=key[h](p);z=true(p)
   if k in tab and tab[k]!=z:ok=False
   tab[k]=z
  tables[h]=tab;raw[h]=prior[h]*F(1,4)**len(tab) if ok else F(0)
 Z=sum(raw.values());post={h:v/Z for h,v in raw.items()}
 return post,tables

def predict(p,post,tab):
 ps=[sum(post[h]*(F(int(tab[h][key[h](p)]==z)) if key[h](p) in tab[h] else F(1,4)) for h in families) for z in D];assert sum(ps)==1
 return ps

def eval_menu(xs,prior):
 post,tab=posterior(xs,prior);novel=[p for p in cells if p not in xs];assert novel
 belief=[];wrong=0;active=0;right=0;cost=[];shifted=[]
 for p in novel:
  ps=predict(p,post,tab);z=max(D,key=lambda z:(ps[z],-z));belief.append(ps[true(p)]);select=ps[z]>=F(95,100);active+=select;right+=select and z==true(p);wrong+=select and z!=true(p)
  # Safe fallback is 3 control units; macro correct costs 1, incorrect 1+3+6 error penalty.
  act=ps[z]>F(7,9);cost.append(1 if act and z==true(p) else 10 if act else 3)
  shifted_true=(p[0]+1)%4 if p[1]==3 else p[0];shifted.append(1 if act and z==shifted_true else 10 if act else 3)
 return {'posterior_families':{k:float(v) for k,v in post.items()},'unique_training_cells':len(set(xs)),'unseen_cells':len(novel),'mean_predictive_probability_true_on_unseen':float(sum(belief)/len(belief)),'certified_novel_macro_coverage':active/len(novel),'certified_novel_wrong':wrong,'cost_on_unseen_original_world':sum(cost)/len(cost),'cost_on_unseen_context_shift_world':sum(shifted)/len(shifted),'rote_chunk_coverage_on_unseen':0.0}
rows={name:{p:eval_menu(xs,prior) for p,prior in priors.items()} for name,xs in menus.items()}
# Dynamic confidence trajectory: count exact distinct evidence rather than repeated trials.
traj={}
for name,xs in menus.items():
 traj[name]=[{'n_observations':m,'novel_macro_coverage':eval_menu(xs[:m],priors['equal'])['certified_novel_macro_coverage'],'X_posterior':eval_menu(xs[:m],priors['equal'])['posterior_families']['X']} for m in range(1,len(xs)+1)]
# Under unrestricted deterministic f(x,y), every unseen cell has four possible outputs, no strict logical identification.
for name,xs in menus.items():assert 4**(16-len(set(xs)))>=4
out={'task_space':16,'menus':{k:[list(p) for p in v] for k,v in menus.items()},'rows':rows,'learning_trajectory':traj,'arbitrary_function_counts':{k:4**(16-len(set(v))) for k,v in menus.items()}}
with open('03_schemas.json','w') as f:json.dump(out,f,indent=2)
for k,r in rows.items(): print(k,r['equal'],'heavy 99',r['lookup_heavy_99']['mean_predictive_probability_true_on_unseen'])
