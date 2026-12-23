"""Independent exact rational controls and combinatorial fragility identity."""
from fractions import Fraction as Q
from knowledge_topology_lab import families,types,members
import json,math
def cardinality(n,p,d,H,kind):
    # chain cascade loses a uniformly chosen rank, landing at any lower count
    # (strict chain); independent or legal deletion lose exactly one.
    v=[Q(int(i==n)) for i in range(n+1)]
    for _ in range(H):
        after=[]
        for z in range(n+1):
            if z==0:after.append(v[0]);continue
            loss=v[z-1] if kind=='local' else sum(v[:z])/z
            after.append((1-d)*v[z]+d*loss)
        v=[p*after[i+1]+(1-p)*after[i] if i<n else after[i] for i in range(n+1)]
    return v[0]
def validate():
    x=json.load(open('topology_stochastic_atlas_results.json'))
    exact=[]
    for row in x['rows']:
        p=Q(str(row['p']));d=Q(str(row['d']))
        local=cardinality(x['n'],p,d,row['budget'],'local')
        chain=cardinality(x['n'],p,d,row['budget'],'local' if row['forgetting']=='legal' else 'chain')
        assert abs(float(local)-row['oracle']['independent']['mean'])<1e-12
        assert abs(float(chain)-row['oracle']['chain']['mean'])<1e-12
        exact.append({'p':str(p),'d':str(d),'kind':row['forgetting'],'independent':str(local),'chain':str(chain)})
    n=5;reps=sorted(set(types(set(families(n)),n).values()))
    checks=0
    for f in reps:
        S=list(members(f))
        for s in S:
            if not s:continue
            local=[u for u in S if u&s==u]
            sumloss=0;implications=0
            for i in members(s):
                t=s^(1<<i);interior=0
                for u in local:
                    if u&t==u:interior|=u
                sumloss+=s.bit_count()-interior.bit_count()
                for j in members(s):
                    if i!=j and all(not(u>>j&1) or (u>>i&1) for u in local):
                        implications+=1
            assert sumloss==s.bit_count()+implications
            assert Q(sumloss,s.bit_count())<=Q(s.bit_count()+1,2)
            checks+=1
    results={'rational_controls':exact,
             'fragility_identity_nonempty_states_verified':checks}
    print('verified',checks,'nonempty states from all 672 canonical types, and',len(exact),'rational endpoint controls')
    with open('topology_stochastic_checks_results.json','w') as f: json.dump(results,f,indent=2)
if __name__=='__main__':validate()
