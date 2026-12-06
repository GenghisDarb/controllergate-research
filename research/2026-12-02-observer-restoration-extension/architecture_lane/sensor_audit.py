"""Exact task-specific observer audit of the pinned reaction contract.

All subset counts concern selections of named metabolite coordinates. A weighted
aggregate is a separately specified measurement class, not free sensor hardware.
"""
from collections import Counter, deque
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from datetime import datetime, timezone
import hashlib, importlib.util, json, math
import sympy as sp

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'source'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rank(rows):
    if not rows:return 0
    a=[[F(v) for v in row] for row in rows];i=0
    for j in range(len(a[0])):
        p=next((k for k in range(i,len(a)) if a[k][j]),None)
        if p is None:continue
        a[i],a[p]=a[p],a[i];v=a[i][j];a[i]=[x/v for x in a[i]]
        for k in range(len(a)):
            if k!=i:
                v=a[k][j];a[k]=[x-v*y for x,y in zip(a[k],a[i])]
        i+=1
        if i==len(a):break
    return i

def model():
    c=json.loads((SOURCE/'source_token_contract.json').read_text())
    keys=[r['key'] for r in c['resources'] if r['role']=='metabolite_count']
    cats=[r['key'] for r in c['resources'] if r['role']=='asserted_active_catalytic_role']
    reactions=c['reactions']; cols=[]
    for r in reactions:
        cols.append(tuple(r['outputs'].get(k,0)-r['inputs'].get(k,0) for k in keys))
    assert len(keys)==10 and len(cats)==3 and len(reactions)==6
    for i in (0,2,4):assert cols[i+1]==tuple(-x for x in cols[i])
    s=list(map(list,zip(cols[0],cols[2],cols[4])))
    return c,keys,cats,reactions,cols,s

def step(x,g,r,keys,cats):
    on=all(g[cats.index(c)] for c in r['active_catalysts'])
    ready=all(x[keys.index(k)]>=v for k,v in r['inputs'].items())
    if not(on and ready):return False,x
    return True,tuple(x[i]+r['outputs'].get(k,0)-r['inputs'].get(k,0) for i,k in enumerate(keys))

def graph(x0,reactions,keys,cats):
    q=deque([x0]);seen={x0};edges=set()
    while q:
        x=q.popleft()
        for a,r in enumerate(reactions):
            passed,y=step(x,(1,1,1),r,keys,cats)
            if passed:
                edges.add((x,a,y))
                if y not in seen:
                    seen.add(y);q.append(y)
                    if len(seen)>10000:raise RuntimeError('unexpected state domain')
    return sorted(seen),edges

def project(x,j):return tuple(x[i] for i in j)
def has_unique(states,j):return len({project(x,j) for x in states})==len(states)
def summary(rows,key):
    yes=[r for r in rows if r[key]]
    m=min(r['size'] for r in yes)
    return {'minimum_coordinate_count':m,'number_of_minima':sum(r['size']==m for r in yes),
            'minima':[r['coordinates'] for r in yes if r['size']==m],
            'passing_counts_by_size':{str(k):sum(r['size']==k for r in yes) for k in range(11)}}

def main():
    c,keys,cats,reactions,cols,s=model(); masks=list(product((0,1),repeat=3)); assert rank(s)==3
    cfg=json.loads((SOURCE/'source_prior_seed_spec.json').read_text())
    seeds={r['id']:tuple(r['overrides'].get(k,r['metabolite_default']) for k in keys) for r in cfg['seeds']}
    graphs={name:graph(x,reactions,keys,cats) for name,x in seeds.items()}
    universe=sorted(set(x for states,edges in graphs.values() for x in states))
    rows=[];null_witnesses=[];unknown_witnesses=[];known_witnesses=[]
    for bits in product((0,1),repeat=10):
        j=tuple(i for i,b in enumerate(bits) if b);pr=[s[i] for i in j]
        sigs=[project(v,j) for v in cols];all_sigs=[tuple(0 for _ in j)]+sigs
        rr=rank(pr);static=rr==3;known=all(any(v) for v in sigs);unknown=len(set(all_sigs))==7
        row={'bitmask':sum(1<<i for i in j),'coordinates':[keys[i] for i in j],'size':len(j),'rank':rr,
             'linear_span_snapshot':static,'known_command_status':known,'unknown_successful_action':unknown}
        for name,(states,edges) in graphs.items():row['finite_snapshot_'+name]=has_unique(states,j)
        row['finite_snapshot_union']=has_unique(universe,j)
        rows.append(row)
        # Independent SymPy rank check; nullspace witness is made integral.
        mat=sp.Matrix(pr) if pr else sp.zeros(0,3)
        assert int(mat.rank())==rr
        if not static:
            n=mat.nullspace()[0];den=sp.ilcm(*[v.q for v in n]);z=tuple(int(v*den) for v in n)
            dx=tuple(sum(v*w for v,w in zip(row_s,z)) for row_s in s)
            assert any(dx) and not any(project(dx,j))
            x=tuple(max(0,-v) for v in dx);y=tuple(xi+di for xi,di in zip(x,dx))
            assert min(x+y)>=0 and project(x,j)==project(y,j)
            null_witnesses.append({'bitmask':row['bitmask'],'reaction_extent_difference':z,'x':x,'y':y})
        if not known:
            a=next(i for i,v in enumerate(sigs) if not any(v));r=reactions[a]
            x=tuple(r['inputs'].get(k,0) for k in keys)
            yes,y=step(x,(1,1,1),r,keys,cats);no,z=step(x,(0,0,0),r,keys,cats)
            assert yes and not no and project(y,j)==project(z,j)
            known_witnesses.append({'bitmask':row['bitmask'],'action':r['id'],'eligible_initial':x})
        if not unknown:
            pairs=[(a,b) for a in range(7) for b in range(a+1,7) if all_sigs[a]==all_sigs[b]]
            a,b=pairs[0];unknown_witnesses.append({'bitmask':row['bitmask'],'colliding_signature_indices':[a,b]})

    # Compare transitions with the earlier independent tuple interpreter.
    loader=importlib.util.spec_from_file_location('prior_causal',SOURCE/'source_causal_history.py')
    prior=importlib.util.module_from_spec(loader);loader.loader.exec_module(prior)
    pkeys,_,actions,pstep=prior.parse(c)
    hid=keys.index('H_c'); transitions=0; full_material_collisions=[]
    for name,(states,edges) in graphs.items():
        for x,g,a in product(states,masks,range(6)):
            passed,y=step(x,g,reactions[a],keys,cats)
            joined=dict(zip(keys,x));joined.update(zip(cats,g));tx=tuple(joined[k] for k in pkeys)
            label,ty=pstep(tx,a); expected=dict(zip(keys,y));expected.update(zip(cats,g))
            assert label==('PASS' if passed else 'BLOCK') and ty==tuple(expected[k] for k in pkeys)
            delta=y[hid]-x[hid]
            inferred=delta!=0
            assert inferred==passed and delta in (0,cols[a][hid])
            transitions+=1
        for x in states:
            full_material_collisions.append({'seed_graph':name,'material':x,'indistinguishable_masks':8})

    # All finite words to depth4, retain command identities and H_c samples only.
    traces=0;observed_steps=0
    for name,x0 in seeds.items():
        for g in masks:
            for length in range(5):
                for word in product(range(6),repeat=length):
                    x=x0;reconstructed=x0
                    for a in word:
                        passed,y=step(x,g,reactions[a],keys,cats)
                        delta=y[hid]-x[hid]; inferred=delta!=0
                        reconstructed=tuple(v+(cols[a][i] if inferred else 0) for i,v in enumerate(reconstructed))
                        assert reconstructed==y
                        x=y;observed_steps+=1
                    traces+=1

    spec=json.loads((ROOT/'FROZEN_SPEC.json').read_text());noise={}
    for method in ['paired_measurements','exact_known_baseline']:
        results=[]
        for e in map(F,spec['uncertainty']['radii']):
            counts=Counter();bound=2*e if method=='paired_measurements' else e
            multiplier=[F(v) for v in spec['uncertainty']['endpoint_error_multipliers']]
            errors=list(product(multiplier,repeat=2)) if method=='paired_measurements' else [(F(0),v) for v in multiplier]
            for expected,truth,(q0,q1) in product([-1,1],[0,1],errors):
                observed=F(expected*truth)+(q1-q0)*e
                candidates=[b for b in [0,1] if abs(observed-b*expected)<=bound]
                assert truth in candidates
                verdict='correct_unique' if candidates==[truth] else 'unresolved'
                counts[verdict]+=1
            results.append({'epsilon':str(e),'counts':dict(counts),'guaranteed_unique_strict_threshold':str(F(1,4) if method=='paired_measurements' else F(1,2))})
        noise[method]=results
    # Boundary witness: same measurements admit block and a +1 successful event.
    boundary={'paired_difference_only':{'epsilon':'1/4','blocked_true_before_after':['1','1'],'passed_true_before_after':['1','2'],'blocked_measured_before_after':['3/4','5/4'],'passed_measured_before_after':['5/4','7/4'],'same_retained_difference':'1/2','scope':'Only the difference is retained by this decoder. The two raw measurement pairs are different and an exact known baseline is stronger information.'},
              'known_baseline':{'epsilon':'1/2','exact_baseline':'1','blocked_true_after':'1','passed_true_after':'2','measured_after':'3/2'}}
    # Both witnesses now use valid integer counts; the first deliberately
    # coarsens the two measured endpoints to their difference before decoding.
    fixed=[];x0=seeds['all_metabolites_one']
    for g in masks:
        x=x0;hs=[x[hid]];statuses=[]
        for a in range(6):
            passed,x=step(x,g,reactions[a],keys,cats);hs.append(x[hid]);statuses.append(int(passed))
        assert x==x0
        fixed.append({'mask':g,'H_c_samples':hs,'status_record':statuses,'endpoint_H_c':x[hid]})
    assert len({tuple(r['H_c_samples']) for r in fixed})==8

    # A separately declared measurement class: scalar linear aggregation.
    weights=tuple(range(1,11));agg=[sum(w*v for w,v in zip(weights,col)) for col in cols]
    assert all(agg) and len(set([0]+agg))==7
    all_targets=['linear_span_snapshot','known_command_status','unknown_successful_action']+['finite_snapshot_'+n for n in graphs]+['finite_snapshot_union']
    result={'schema':'task_specific_sensor_audit.v1','executed_utc':datetime.now(timezone.utc).isoformat(),
      'code_sha256':sha(Path(__file__)),'specification_sha256':sha(ROOT/'FROZEN_SPEC.json'),
      'input_sha256':{p.name:sha(p) for p in SOURCE.iterdir() if p.is_file() and p.suffix!='.pyc'},
      'metabolite_order':keys,'catalyst_order':cats,'stoichiometric_columns':s,'stoichiometric_rank':rank(s),
      'graphs':{n:{'states':len(v[0]),'enabled_edges':len(v[1])} for n,v in graphs.items()},
      'sensor_subsets':len(rows),'summaries':{k:summary(rows,k) for k in all_targets},
      'subsets':rows,'source_transition_parity_cases':transitions,'history_reconstruction':{'command_words':traces,'observed_steps':observed_steps,'max_word_length':4,'all_material_histories_exact':True},
      'hidden_context_snapshot':{'both_initial_seeds_have8_masks_with_same_complete_material':True,'no_coordinate_subset_identifies_all_masks_from_initial_snapshot':True},
      'noise':noise,'boundary_examples':boundary,'fixed_schedule_aliasing':{'per_command_H_c_classes':8,'endpoint_H_c_classes':1,'records':fixed},
      'weighted_aggregate':{'weights':weights,'six_success_signatures':agg,'all7_outcomes_distinct':True,'caution':'A different measurement class. Computing this sum from ten sensors does not reduce physical acquisition cost.'},
      'witness_counts':{'snapshot_nullspace':len(null_witnesses),'invisible_known_command':len(known_witnesses),'unknown_action_collision':len(unknown_witnesses)}}
    (ROOT/'SENSOR_RESULTS.json').write_text(json.dumps(result,indent=2)+'\n')
    (ROOT/'FAILURE_WITNESSES.json').write_text(json.dumps({'snapshot':null_witnesses,'known_command':known_witnesses,'unknown_command':unknown_witnesses},indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['subsets','input_sha256','fixed_schedule_aliasing','noise']},indent=2))

if __name__=='__main__':main()
