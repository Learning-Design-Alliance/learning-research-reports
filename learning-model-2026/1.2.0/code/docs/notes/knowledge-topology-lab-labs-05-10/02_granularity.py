"""Exact commutation of pair aggregation with action menus; compare actual costs.
Causal abstraction/bisimulation test, not new universal theorem.
"""
from atlas import families,types,members,transition
from itertools import combinations
from collections import defaultdict,Counter
from math import inf
import json
n=5;N=1<<n;reps=sorted(set(types(set(families(n)),n).values()))
summary=defaultdict(Counter);worst={};witness={}
for f in reps:
 states=list(members(f));fset=set(states)
 for a,b in combinations(range(n),2):
  block=(1<<a)|(1<<b);outside=[i for i in range(n) if i not in [a,b]]
  # block encoding is appended separately, preserving all other named skills
  maps={'AND':lambda s:(s&~block,int(s&block==block)), 'OR':lambda s:(s&~block,int(bool(s&block))), 'COUNT':lambda s:(s&~block,(s&block).bit_count())}
  menus={'fine':[(i,) for i in range(n)],'macro_AB':[(i,) for i in outside]+[(a,b)],'macro_BA':[(i,) for i in outside]+[(b,a)],'macro_two_sweeps':[(i,) for i in outside]+[(a,b,a,b)]}
  def successor(s,w):
   for i in w:s=transition(f,s,i)
   return s
  for typ,pi in maps.items():
   exact_menu={}
   for kind,words in menus.items():
    key=f'{typ}/{kind}';summary[key]['cases']+=1
    buckets=defaultdict(set);by={}
    for s in states:
     p=pi(s);sg=tuple(pi(successor(s,w)) for w in words);buckets[p].add(sg)
     if p in by and by[p][1]!=sg and key not in witness:witness[key]={'family':states,'pair':[a,b],'states':[by[p][0],s],'projection':p,'successor_signatures':[by[p][1],sg],'words':words}
     by[p]=(s,sg)
    exact=all(len(v)==1 for v in buckets.values());exact_menu[kind]=exact;summary[key]['exact']+=exact;summary[key]['nontrivial_exact']+=exact and len(buckets)<len(states)
    if not exact or typ!='AND' or kind=='fine':continue
    # Exact coarse transition graph at fixed menu word cost. Compare to fine optimum for block or outside skill.
    goals=[block]+[1<<i for i in outside];overall=0;unreachable=0
    for goal in goals:
     d={};fine={}
     for s in sorted(states,key=int.bit_count,reverse=True):
      if s&goal==goal:d[s]=fine[s]=0;continue
      d[s]=min((len(w)+d[t] for w in words if (t:=successor(s,w))!=s),default=inf)
      fine[s]=min(((t^s).bit_count() for t in states if t&s==s and t&goal==goal),default=inf)
      assert d[s]>=fine[s]
      if d[s]==inf:unreachable+=1
      else:overall=max(overall,int(d[s]-fine[s]))
    summary[key]['all_goals_all_states_same_fine_cost']+=overall==0 and unreachable==0
    summary[key]['some_unreachable']+=unreachable>0
    worst[key]=max(worst.get(key,0),overall)
   summary[f'{typ}/either_two_offer_order']['cases']+=1
   summary[f'{typ}/either_two_offer_order']['exact']+=exact_menu['macro_AB'] or exact_menu['macro_BA']
# Generic theorem: if AND map is a genuine merge (not injective), it cannot commute with all named fine actions and full mastery reachable;
# every pair merge here is noninjective because a full learning sequence adds its first block skill alone.
assert summary['AND/fine']['exact']==0
r={'topologies':len(reps),'pair_cases':len(reps)*10,'summary':dict(summary),'worst_finite_extra_micro_offers':worst,'first_witnesses':witness}
with open('02_granularity.json','w') as o:json.dump(r,o,indent=2)
for k,v in summary.items():print(k,dict(v),'worst finite cost error',worst.get(k))
