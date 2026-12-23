from atlas import families, transition, members
from itertools import permutations, combinations
from collections import defaultdict, Counter
from functools import lru_cache
from fractions import Fraction
import json, time

N=4; G=3; U=tuple(range(N)); FULL=(1<<N)-1
W=list(sorted(f for f in families(N) if all(f>>(2**i-1)&1 for i in range(1,N+1))))
assert len(W)==130
Q=[p+(G,) for k in range(N) for p in permutations(range(G),k)]
name=lambda w: ''.join('ABCG'[i] for i in w)
def trace(f,w):
 s=0; out=[]
 for a in w:
  t=transition(f,s,a);out.append(int(t!=s));s=t
 return tuple(out)
R=[[trace(f,q) for q in Q] for f in W]
OPT=[];COST=[]
for row in R:
 c=min(len(q) for q,t in zip(Q,row) if t[-1]);COST.append(c)
 OPT.append(sum(1<<j for j,(q,t) in enumerate(zip(Q,row)) if len(q)==c and t[-1]))
# All useful fixed curricula can be chosen with no repetition: drop every unsuccessful/redundant offer.
B0=(1<<len(W))-1
regions=[sum(1<<i for i,o in enumerate(OPT) if o>>j&1) for j in range(len(Q))]
@lru_cache(None)
def common(B):
 return any(B&r==B for r in regions)
def partitions(channel):
 P=[]
 for j,q in enumerate(Q):
  d=defaultdict(int)
  for i,r in enumerate(R):
   t=r[j];d[t if channel=='trace' else t[-1]]|=1<<i
  P.append(tuple(d.values()))
 return P

def refine(cells, parts):
 return tuple(x for b in cells for p in parts if (x:=b&p))
def eval_cells(cells):
 return dict(cells=len(cells),decision_ready_cells=sum(common(b) for b in cells),decision_ready_worlds=sum(b.bit_count() for b in cells if common(b)),singleton_worlds=sum(b.bit_count()==1 for b in cells),largest_cell=max(b.bit_count() for b in cells),largest_unresolved=max((b.bit_count() for b in cells if not common(b)),default=0))

def solve(P,maxlen=4):
 ids=[j for j,q in enumerate(Q) if len(q)<=maxlen]
 cells=(B0,)
 for j in ids:cells=refine(cells,P[j])
 if not all(common(b) for b in cells):return None
 @lru_cache(None)
 def dp(B):
  if common(B):return (0,0,-1,-1) # worst number, sum number, first query for each
  options=[]
  for j in ids:
   cs=[x for p in P[j] if (x:=B&p)]
   if len(cs)<2:continue
   vals=[dp(x) for x in cs]
   options.append((1+max(v[0] for v in vals),B.bit_count()+sum(v[1] for v in vals),j))
  assert options
  a=min(options,key=lambda x:(x[0],x[1],x[2]));b=min(options,key=lambda x:(x[1],x[0],x[2]))
  return a[0],b[1],a[2],b[2]
 worst,total,wq,mq=dp(B0)
 # Reconstruct actual policies, verify every world and exact score.
 policies={}
 for mode in ['worst','mean']:
  counts=[];attempts=[];choices=[]
  for i in range(len(W)):
   B=B0;n=0;k=0
   while not common(B):
    j=dp(B)[2 if mode=='worst' else 3];n+=1;k+=len(Q[j]);B=next(B&p for p in P[j] if p>>i&1)
   chosen=next(j for j,r in enumerate(regions) if r&B==B)
   assert OPT[i]>>chosen&1
   counts.append(n);attempts.append(k);choices.append(name(Q[chosen]))
  if mode=='worst':assert max(counts)==worst
  else:assert sum(counts)==total
  policies[mode]={'first_query':name(Q[wq if mode=='worst' else mq]),'worst_queries':max(counts),'mean_queries':float(Fraction(sum(counts),len(W))),'mean_queries_exact':str(Fraction(sum(counts),len(W))),'worst_attempts':max(attempts),'mean_attempts':sum(attempts)/len(W),'query_count_histogram':dict(Counter(counts))}
 return {'dp_states':dp.cache_info().currsize,'policies':policies}

def nonadaptive(P,ids):
 # Exact search in increasing cardinality; tie-break by total offers.
 # All outcomes must permit a common oracle-optimal decision.
 for k in range(len(ids)+1):
  valid=[];tested=0
  for subset in combinations(ids,k):
   tested+=1; cells=(B0,)
   for j in subset:cells=refine(cells,P[j])
   if all(common(b) for b in cells):valid.append(subset)
  if valid:
   best=min(valid,key=lambda t:(sum(len(Q[j]) for j in t),t))
   return {'queries':k,'minimum_designs':len(valid),'cheapest_among_min_count':list(map(lambda j:name(Q[j]),best)),'attempts':sum(len(Q[j]) for j in best),'terminal_level_tested':tested}
 return None

def fmt_family(f):return [''.join('ABCG'[i] for i in members(s)) or '∅' for s in members(f)]
def opts(i):return [name(Q[j]) for j in members(OPT[i])]

def main():
 result={'worlds':len(W),'candidate_queries':list(map(name,Q)),'oracle_lengths':dict(Counter(COST)),'baseline_mean_regret_offers':sum(4-v for v in COST)/len(W),'baseline_worst_regret_offers':max(4-v for v in COST),'channels':{}}
 for channel in ['goal','trace']:
  print('starting',channel,flush=True);P=partitions(channel);r={}
  for l in range(1,5):
   ids=[j for j,q in enumerate(Q) if len(q)<=l];cells=(B0,)
   for j in ids:cells=refine(cells,P[j])
   r[str(l)]=eval_cells(cells)
   if l==4:r['all_cells_sizes']=dict(Counter(b.bit_count() for b in cells))
  print('partitions',r,flush=True)
  # Distinct queries only; constant queries still count in menu but cannot help.
  for l in [3,4]:
   st=time.time();r['adaptive_cap_'+str(l)]=solve(P,l);print('dp',l,r['adaptive_cap_'+str(l)],time.time()-st,flush=True)
   ids=[j for j,q in enumerate(Q) if len(q)<=l and len(P[j])>1]
   r['nonadaptive_cap_'+str(l)]=nonadaptive(P,ids);print('fixed',l,r['nonadaptive_cap_'+str(l)],flush=True)
  result['channels'][channel]=r
 # Unrestricted all permutations of all skills: verify full step-acquisition traces identify every topology.
 words=list(permutations(U));d=defaultdict(list)
 for i,f in enumerate(W):d[tuple(trace(f,q) for q in words)].append(i)
 result['full_permutation_trace_cells']=len(d)
 assert len(d)==len(W)
 # Minimal unresolved goal-only cell after queries up to length 2.
 cells=(B0,);P=partitions('goal')
 for j,q in enumerate(Q):
  if len(q)<=2:cells=refine(cells,P[j])
 b=next(b for b in cells if not common(b))
 i,j=next((i,j) for i,j in combinations(members(b),2) if not OPT[i]&OPT[j])
 result['length2_witness']=[{'family':fmt_family(W[k]),'optimal':opts(k),'observed_short':{name(q):R[k][a][-1] for a,q in enumerate(Q) if len(q)<=2}} for k in [i,j]]
 # Pairwise overlap is insufficient for certifying a common optimal sequence.
 unique={o:i for i,o in enumerate(OPT)}
 triple=next((a,b,c) for a,b,c in combinations(unique,3) if a&b and a&c and b&c and not a&b&c)
 result['pairwise_overlap_witness']=[{'family':fmt_family(W[unique[o]]),'optimal':opts(unique[o])} for o in triple]
 print(json.dumps(result,indent=2),flush=True)
 with open('results.json','w') as f:json.dump(result,f,indent=2)
if __name__=='__main__':main()
