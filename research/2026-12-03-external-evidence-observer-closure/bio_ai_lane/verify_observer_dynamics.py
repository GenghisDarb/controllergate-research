"""Independent standard-library reconstruction and exact block-rate check.

Does not import observer_dynamics.py or NumPy/SciPy. This is a separate
same-session implementation, not external replication or independent reviewers.
"""
from collections import defaultdict, deque
from itertools import product
from pathlib import Path
from datetime import datetime, timezone
import hashlib,json,math

P=Path(__file__).resolve().parent
result=json.loads((P/'RESULTS.json').read_text())
contract=json.loads((P/'inputs/source_token_contract.json').read_text())
prior=json.loads((P/'inputs/source_prior_seed_spec.json').read_text())
old=json.loads((P/'inputs/kinetic_results.json').read_text())
names=[x['key'] for x in contract['resources'] if x['role']=='metabolite_count']
assert names==result['species']
reactions=contract['reactions'];mi=[names.index(k) for k in ('PYR_c','LACT_e','BPG13_c')]
masklist=list(product((0,1),repeat=3));prior_by_id={x['id']:x for x in prior['seeds']}
vectors=[tuple(r['outputs'].get(k,0)-r['inputs'].get(k,0) for k in names) for r in reactions]
needs=[tuple(r['inputs'].get(k,0) for k in names) for r in reactions]
key=lambda c:(c['seed'],tuple(c['mask']),c['rates'])
source={key(c):c for c in old['cases']}
ratechoices={'symmetric':[1]*6,'asymmetric':[2,1,3,1,5,1]}
rows_checked=0;subsetchecks=0;witnesschecks=0

def rebuild(states,mask,rates):
    global rows_checked
    lookup={tuple(s):i for i,s in enumerate(states)};Q=[]
    for i,x in enumerate(states):
        row=[0]*len(states)
        for j,(v,inp,k) in enumerate(zip(vectors,needs,ratechoices[rates])):
            if mask[j//2] and all(a>=b for a,b in zip(x,inp)):
                target=tuple(a+b for a,b in zip(x,v));assert target in lookup
                intensity=k
                for a,b in zip(x,inp):intensity*=math.factorial(a)//math.factorial(a-b)
                row[lookup[target]]+=intensity
        row[i]-=sum(row);Q.append(row);rows_checked+=1
    return Q

def blocktest(Q,labels):
    groups=defaultdict(list)
    for i,label in enumerate(labels):groups[tuple(label)].append(i)
    groups=list(groups.values());ok=True
    for src in groups:
        for dest in groups:
            rates={sum(Q[i][j] for j in dest) for i in src}
            if len(rates)>1:ok=False
    return ok,len(groups)==len(Q),len(groups)==1,len(groups)

def compare(Q,labels,a):
    global witnesschecks
    ok,inj,const,n=blocktest(Q,labels)
    assert (ok,inj,const,n)==(a['lumpable'],a['injective'],a['constant'],a['blocks'])
    if not ok:
        w=a['witness'];i,j=w['state_indices'];target=w['target_block']
        assert tuple(labels[i])==tuple(labels[j])==tuple(w['source_observation'])
        actual=[sum(Q[s][t] for t in target) for s in (i,j)]
        assert actual==w['aggregate_rates'] and actual[0]!=actual[1]
        wanted=tuple(w['target_observation'])
        assert target==[k for k,x in enumerate(labels) if tuple(x)==wanted]
        witnesschecks+=1

for c in old['cases']:
    Q=rebuild(c['states'],c['mask'],c['rates'])
    assert Q==[[int(v) for v in r] for r in c['generator']]
    seed=prior_by_id[c['seed']]
    s=tuple(seed['overrides'].get(n,seed['metabolite_default']) for n in names)
    assert tuple(c['states'][0])==s
    visited={0};queue=deque([0])
    while queue:
        i=queue.popleft()
        for j,q in enumerate(Q[i]):
            if q>0 and j not in visited:visited.add(j);queue.append(j)
    assert len(visited)==len(Q)
    p=next(x for x in result['extent_positive_control'] if key(x)==key(c))
    compare(Q,[tuple(x[i] for i in mi) for x in c['states']],p)

for c in result['all_active_projection_sweep']:
    oldcase=source[key(c)];states=oldcase['states'];Q=rebuild(states,c['mask'],c['rates'])
    assert len(c['subsets'])==1024
    for a in c['subsets']:
        chosen=[i for i in range(10) if a['subset_bits']&(1<<i)]
        assert a['observed']==[names[i] for i in chosen]
        compare(Q,[tuple(x[i] for i in chosen) for x in states],a);subsetchecks+=1

for c in result['changing_context']:
    base=source[key(c)];xs=base['states'];joint=[(x,m) for x in xs for m in masklist]
    per_mask={m:rebuild(xs,m,c['rates']) for m in masklist}
    Q=[[0]*len(joint) for _ in joint]
    for i,(x,m) in enumerate(joint):
        xi=i//8
        for dest,rate in enumerate(per_mask[m][xi]):
            if rate>0:Q[i][dest*8+i%8]+=rate
        for bit in range(3):
            mm=list(m);mm[bit]^=1;Q[i][xi*8+masklist.index(tuple(mm))]+=1
        Q[i][i]=-sum(Q[i])
    labels={
        'material_only':[tuple(x) for x,m in joint],
        'extent_only':[tuple(x[i] for i in mi) for x,m in joint],
        'extent_and_context':[tuple(x[i] for i in mi)+tuple(m) for x,m in joint],
        'context_only':[tuple(m) for x,m in joint]}
    for keyname,values in labels.items():compare(Q,values,c['observers'][keyname])
    assert c['joint_states']==len(joint)
    assert c['directed_edges']==sum(q>0 for row in Q for q in row)

# Explicit negative control: merge all source states into one observer cell and
# falsely call that an injective functional isomorphism. The checker rejects it.
largest=max(old['cases'],key=lambda x:len(x['states']))
assert not blocktest(rebuild(largest['states'],largest['mask'],largest['rates']),[()] * len(largest['states']))[1]
receipt={'completed_utc':datetime.now(timezone.utc).isoformat(),'status':'PASS',
    'independence':'Separate same-session standard-library implementation; no experiment script import, not external replication',
    'reconstructed_generator_rows':rows_checked,'checked_subsets':subsetchecks,'checked_failure_witnesses':witnesschecks,
    'checked_fixed_marker_cases':len(old['cases']),'checked_dynamic_observers':4*len(result['changing_context']),
    'negative_control_constant_observation_not_isomorphism':True,
    'results_sha256':hashlib.sha256((P/'RESULTS.json').read_bytes()).hexdigest(),
    'checker_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
(P/'INDEPENDENT_VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
