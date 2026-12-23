from itertools import permutations
import json
from knowledge_topology_lab import families
from knowledge_topology_control import eval_policy
out=[]
for n,word,proved_no in [(4,'ABCDABCADBAC',11),(5,'BDCAEBDCABECDBAECBD',18)]:
 w=[ord(c)-65 for c in word]
 def subseq(p):
  it=iter(w)
  return all(any(v==i for v in it) for i in p)
 assert all(subseq(p) for p in permutations(range(n)))
 vals=[eval_policy(n,f,word=w) for f in families(n)]
 assert all(v is not None for v in vals)
 r=dict(n=n,word=word,length=len(word),exhaustive_infeasible_length=proved_no,all_worlds=len(vals),worst=max(vals),mean=sum(vals)/len(vals))
 print(r);out.append(r)
with open('blind_curriculum_results.json','w') as f:json.dump(out,f,indent=2)
