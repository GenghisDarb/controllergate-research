"""Exact state-observation certificates for the pinned finite reaction network.

This implements state-partition lumpability, not species-equivalence reduction.
Rates and gate switching are illustrative; there are no measured biological rates.
"""
from pathlib import Path
from itertools import product
from datetime import datetime, timezone
import hashlib, json, platform
import numpy as np
import scipy
from scipy.linalg import expm

P=Path(__file__).resolve().parent
source=json.loads((P/'inputs/kinetic_results.json').read_text())
cfg=json.loads((P/'FROZEN_DESIGN.json').read_text())
seal=json.loads((P/'DESIGN_SEAL.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'FROZEN_DESIGN.json')==seal['spec_sha256']
for item in seal['inputs']:assert sha(P/item['path'])==item['sha256']
names=source['species']; idx={s:i for i,s in enumerate(names)}
S=np.array(source['forward_stoichiometry'],dtype=np.int64)
marker_idx=[idx[n] for n in cfg['fixed_context']['positive_control']]
masks=list(product((0,1),repeat=3))

def generator(case):
    # Existing fixed-context generators contain exact integer rates.
    return np.array([[int(x) for x in row] for row in case['generator']],dtype=np.int64)

def partition(labels):
    labels=[tuple(x) for x in labels]
    lookup={};blocks=[];which=[]
    for i,key in enumerate(labels):
        if key not in lookup:lookup[key]=len(blocks);blocks.append([])
        j=lookup[key];blocks[j].append(i);which.append(j)
    return blocks,np.array(which,dtype=np.int64)

def examine(Q,labels):
    blocks,which=partition(labels); n=len(Q); b=len(blocks)
    C=np.zeros((n,b),dtype=np.int64);C[np.arange(n),which]=1
    sums=Q@C
    witness=None
    for group in blocks:
        base=group[0]
        for other in group[1:]:
            dif=np.flatnonzero(sums[base]!=sums[other])
            if len(dif):
                k=int(dif[0]);witness={'state_indices':[base,other],'target_block':blocks[k],
                    'aggregate_rates':[int(sums[base,k]),int(sums[other,k])],
                    'source_observation':list(labels[base]),'target_observation':list(labels[blocks[k][0]])}
                break
        if witness:break
    row={'lumpable':witness is None,'injective':b==n,'constant':b==1,'blocks':b,'witness':witness}
    Qbar=sums[[v[0] for v in blocks]] if witness is None else None
    if Qbar is not None: assert np.array_equal(Q@C,C@Qbar)
    return row,which,C,Qbar

def observed(states,indices):return [tuple(x[i] for i in indices) for x in states]

def identity(case):return {'seed':case['seed'],'mask':case['mask'],'rates':case['rates']}

positive=[]
for case in source['cases']:
    states=np.array(case['states'],dtype=np.int64);start=states[0];Q=generator(case)
    answer,_,_,_=examine(Q,observed(states,marker_idx))
    assert answer['injective'] and answer['lumpable']
    for x in states:
        extent=np.array([start[idx['PYR_c']]-x[idx['PYR_c']],x[idx['LACT_e']]-start[idx['LACT_e']],
                         x[idx['BPG13_c']]-start[idx['BPG13_c']]],dtype=np.int64)
        assert np.array_equal(start+S@extent,x)
    positive.append({**identity(case),'state_count':len(states),'exact_reconstruction':True,**answer})

fixed=[]; numerical=[]
for case in source['cases']:
    if case['mask']!=[1,1,1]:continue
    states=case['states'];Q=generator(case);subsets=[];seen={}
    for bits in range(1<<len(names)):
        indices=[i for i in range(len(names)) if bits&(1<<i)]
        ans,which,C,Qbar=examine(Q,observed(states,indices))
        subsets.append({'subset_bits':bits,'observed':[names[i] for i in indices],**ans})
        if ans['lumpable'] and not ans['constant']:
            key=tuple(which)
            if key not in seen:seen[key]=(C,Qbar)
    errs=[]
    for C,Qbar in seen.values():
        for t in (.1,1.,5.):
            err=float(np.max(np.abs(expm(t*Q)@C-C@expm(t*Qbar))))
            assert err<1e-10;errs.append(err)
    numerical.append({**identity(case),'unique_nonconstant_lumpable_partitions':len(seen),
                      'semigroup_checks':len(errs),'max_error':max(errs,default=0.)})
    fixed.append({**identity(case),'state_count':len(states),'subsets':subsets,'summary':{
        'all_subsets':len(subsets),'lumpable':sum(a['lumpable'] for a in subsets),
        'injective':sum(a['injective'] for a in subsets),'constant':sum(a['constant'] for a in subsets),
        'nonconstant_noninjective_lumpable':sum(a['lumpable'] and not a['constant'] and not a['injective'] for a in subsets),
        'minimum_injective_subset_size':min(len(a['observed']) for a in subsets if a['injective'])},
        'designated_observers':[a for a in subsets if a['observed'] in cfg['fixed_context']['designated_observers'] or set(a['observed'])==set(cfg['fixed_context']['positive_control'])]})

changing=[]
for case in source['cases']:
    if case['mask']!=[1,1,1]:continue
    xs=case['states'];n=len(xs);Q=np.zeros((n*8,n*8),dtype=np.int64)
    joint=[(x,list(mask)) for x in xs for mask in masks]
    for i,(x,mask) in enumerate(joint):
        xi=i//8;mi=i%8
        for action,dest,rate in case['edges'][xi]:
            if mask[action//2]:Q[i,dest*8+mi]+=int(rate)
        for bit in range(3):
            flipped=mask.copy();flipped[bit]=1-flipped[bit]
            Q[i,xi*8+masks.index(tuple(flipped))]+=1
        Q[i,i]=-int(Q[i].sum())
    observers={
        'material_only':[tuple(x) for x,m in joint],
        'extent_only':[tuple(x[i] for i in marker_idx) for x,m in joint],
        'extent_and_context':[tuple(x[i] for i in marker_idx)+tuple(m) for x,m in joint],
        'context_only':[tuple(m) for x,m in joint]}
    outcomes={}
    for key,labels in observers.items():
        ans,_,_,_=examine(Q,labels)
        if ans['witness']:
            ans['witness']['source_full_states']=[joint[i] for i in ans['witness']['state_indices']]
            ans['witness']['target_full_states']=[joint[i] for i in ans['witness']['target_block']]
        outcomes[key]=ans
    assert outcomes['extent_and_context']['injective']
    assert outcomes['context_only']['lumpable']
    changing.append({**identity(case),'joint_states':len(joint),'directed_edges':int(np.count_nonzero(Q)-len(Q)),
                     'context_switch_rate_per_bit':1,'observers':outcomes})

result={'schema':'functional_observer_dynamics_results.v1','completed_utc':datetime.now(timezone.utc).isoformat(),
    'spec_sha256':sha(P/'FROZEN_DESIGN.json'),'script_sha256':sha(Path(__file__)),
    'source_results_sha256':sha(P/'inputs/kinetic_results.json'),
    'runtime':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__},
    'species':names,'extent_positive_control':positive,'all_active_projection_sweep':fixed,
    'semigroup_checks':numerical,'changing_context':changing,
    'summary':{'fixed_cases':len(positive),'fixed_state_occurrences':sum(r['state_count'] for r in positive),
      'projection_cases':sum(len(r['subsets']) for r in fixed),'dynamic_cases':len(changing),
      'dynamic_state_occurrences':sum(r['joint_states'] for r in changing),
      'material_only_dynamic_failures':sum(not r['observers']['material_only']['lumpable'] for r in changing),
      'semigroup_checks':sum(r['semigroup_checks'] for r in numerical)},
    'limits':cfg['claim_limits'],'status':'ALL_DECLARED_CERTIFICATES_COMPUTED'}
out=P/'RESULTS.json'
assert not out.exists(),'Refuse to overwrite an existing result'
out.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result['summary'],indent=2))
for r in fixed:print(r['seed'],r['rates'],r['summary'])
