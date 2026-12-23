"""Local consistency vs global fixed binary competence under pair-score observations.
Prior art: acyclic joins and sheaf contextuality. Special stress test, not cognitive contextuality claim.
Each context (i,j) reports exactly one of the two skills mastered. Only retain edges for
which both 01 and 10 are feasible projections; every overlap then has identical {0,1} support.
For each five-skill antimatroid and each connected edge cover, test whether one global feasible state fits.
"""
from atlas import families,types,members
from itertools import combinations
from collections import Counter,defaultdict
import json
n=5;N=32;es=list(combinations(range(n),2));U=31
reps=sorted(set(types(set(families(n)),n).values()))
# Precompute precisely the connected covers and assignments satisfying all pair sums.
covers=[]
for mask in range(1,1<<len(es)):
 E=[e for j,e in enumerate(es) if mask>>j&1];reach={0}
 while True:
  r=reach|{a for a,b in E if b in reach}|{b for a,b in E if a in reach}
  if r==reach:break
  reach=r
 if len(reach)<n:continue
 violations=[sum(((s>>a&1)+(s>>b&1))!=1 for a,b in E) for s in range(N)]
 allowed=[s for s,v in enumerate(violations) if v==0];assert len(allowed) in [0,2]
 kind='tree' if len(E)==n-1 else 'bipartite_cycle' if allowed else 'odd_cycle'
 covers.append((mask,E,allowed,violations,kind))
summary=defaultdict(Counter);examples={};topology_obstructions=set()
for f in reps:
 V=list(members(f));eligible=sum(1<<j for j,(a,b) in enumerate(es) if any(s>>a&1 and not s>>b&1 for s in V) and any(s>>b&1 and not s>>a&1 for s in V))
 for mask,E,allowed,violations,kind in covers:
  if mask&eligible!=mask:continue
  k=summary[kind];k['locally_compatible']+=1;glob=[s for s in allowed if f>>s&1];k[f'global_sections_{len(glob)}']+=1
  if not glob:
   repair=min(violations[s] for s in V);k[f'min_contexts_removed_{repair}']+=1
   if allowed:topology_obstructions.add(f)
   if kind not in examples:examples[kind]={'family':V,'contexts':E,'unrestricted_solutions':allowed,'minimum_deleted_contexts':repair,'best_approximate_states':[s for s in V if violations[s]==repair]}
assert all(k['locally_compatible']==sum(k.get(f'global_sections_{j}',0) for j in range(3)) for k in summary.values())
r={'worlds':len(reps),'connected_covers':len(covers),'summary':dict(summary),'topology_obstruction_types':len(topology_obstructions),'examples':examples}
with open('03_context.json','w') as o:json.dump(r,o,indent=2)
print(json.dumps(r,indent=2))
