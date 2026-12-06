"""Independent dictionary interpreter and graph-closure certificate review.

Does not import the producer. It replays declared event order through a
pair-oriented reservation scheduler and checks all saved cases and controls.
"""
from pathlib import Path
from itertools import product
from copy import deepcopy
from collections import Counter
import datetime
import hashlib
import json

P=Path(__file__).resolve().parent
contract=json.loads((P/'inputs/source_token_contract.json').read_text())
seed_spec=json.loads((P/'inputs/source_prior_seed_spec.json').read_text())
spec=json.loads((P/'FROZEN_SPEC.json').read_text())
results=json.loads((P/'RESULTS.json').read_text())
certs=json.loads((P/'NO_GO_CERTIFICATES.json').read_text())
cases=json.loads((P/'COMPARISON_CASES.json').read_text())
witnesses=json.loads((P/'WITNESSES.json').read_text())
keys=[r['key'] for r in contract['resources'] if r['role']=='metabolite_count']
gates=spec['mask_order'];commands=contract['reactions'];worlds=list(product([0,1],repeat=3))
gated=[gates.index(r['active_catalysts'][0]) for r in commands]
reverse=[next(i for i,r in enumerate(commands) if r['id']==c['reverse_event']) for c in commands]
seeds={s['id']:{k:s['overrides'].get(k,s['metabolite_default']) for k in keys} for s in seed_spec['seeds']}
seeds['recycling_seed_prepared']=seeds['recycling_seed'].copy()
seeds['recycling_seed_prepared']['H_c']+=1;seeds['recycling_seed_prepared']['LACT_c']+=1
vector=lambda d:tuple(d[k] for k in keys)
dictionary=lambda x:dict(zip(keys,x))

def available(x,a):return all(x[k]>=v for k,v in commands[a]['inputs'].items())
def execute(x,mask,a):
    r=commands[a];active=mask[gated[a]]
    if not active or not available(x,a):return 0,x.copy()
    y=x.copy()
    for k,v in r['inputs'].items():y[k]-=v
    for k,v in r['outputs'].items():y[k]+=v
    return 1,y

def markers(x):return [-x['PYR_c'],x['LACT_e'],x['BPG13_c']]

def check_no_go(c):
    x=seeds[c['seed']];mask=list(c['initial_mask']);a=c['first_action'];passed,post=execute(x,mask,a)
    assert passed and list(vector(post))==c['post_success'] and list(vector(x))==c['initial']
    g=gated[a];mask[g]=0
    assert g==c['disabled_gate'] and mask==c['disabled_mask']
    # Independent monotone set closure, not the producer's breadth-first queue.
    nodes={vector(post)}
    while True:
        expanded=nodes|{vector(execute(dictionary(s),mask,a)[1]) for s in nodes for a in range(6)}
        if expanded==nodes:break
        nodes=expanded
    assert nodes=={tuple(z) for z in c['reachable_states']}
    assert vector(x) not in nodes and not c['original_material_reachable']
    offset=markers(post)[g]-markers(x)[g]
    assert offset==c['marker_offset'] and abs(offset)==1
    assert all(markers(dictionary(s))[g]==markers(post)[g] for s in nodes)
    node_order=[tuple(z) for z in c['reachable_states']];ids={z:i for i,z in enumerate(node_order)}
    edges=set()
    for s in nodes:
        for a in range(6):
            passed,y=execute(dictionary(s),mask,a)
            if passed:edges.add((ids[s],a,ids[vector(y)]))
    assert edges=={tuple(e) for e in c['edges']}
    return len(nodes)*6

def replay(row,break_lease=False):
    mode=row['mode'];initial=seeds[row['seed']].copy();x=initial.copy()
    actual=dict(enumerate(row['initial_mask']));wanted=actual.copy();epoch=0
    locked=set(range(3)) if mode=='batch_lease' else set()
    statuses=[];schedule=[];hist=[];snapshots=[];global_states=[list(actual.values())]
    def change_requests(boundary):
        nonlocal epoch
        for when,gate in row['events']:
            if when!=boundary:continue
            wanted[gate]=1-wanted[gate]
            delayed=gate in locked and not break_lease
            if not delayed:
                actual[gate]=wanted[gate];epoch+=1;global_states.append(list(actual.values()))
            hist.append({'kind':'request','boundary':boundary,'gate':gate,'deferred':delayed,
                         'effective':list(actual.values()),'desired':list(wanted.values()),'epoch':epoch})
    for pair in range(3):
        first=pair*2
        if not available(initial,first):first=reverse[first]
        assert available(initial,first)
        actions=[first,reverse[first]];schedule.extend(actions)
        if mode=='pair_lease':
            locked.add(pair);snapshots.append({'gate':pair,'value':actual[pair],'acquired_epoch':epoch})
        for part,a in enumerate(actions):
            boundary=2*pair+part;change_requests(boundary)
            passed,x=execute(x,actual,a);statuses.append(passed)
            hist.append({'kind':'command','boundary':boundary,'action':a,'passed':passed,
                         'material':list(vector(x)),'effective':list(actual.values()),'epoch':epoch})
        if mode=='pair_lease':
            locked.remove(pair)
            if actual[pair]!=wanted[pair]:
                actual[pair]=wanted[pair];epoch+=1;global_states.append(list(actual.values()))
            hist.append({'kind':'pair_release','boundary':2*pair+1,'gate':pair,'effective':list(actual.values()),'epoch':epoch})
    change_requests(6);before=list(actual.values())
    if mode=='batch_lease':
        if actual!=wanted:actual=wanted.copy();epoch+=1;global_states.append(list(actual.values()))
        hist.append({'kind':'batch_release','boundary':6,'effective':list(actual.values()),'epoch':epoch})
    decoded=[statuses[2*j] for j in range(3)] if all(statuses[2*j]==statuses[2*j+1] for j in range(3)) else None
    expected={'schedule':schedule,'initial_material':list(vector(initial)),'statuses':statuses,
              'final_material':list(vector(x)),'material_restored':x==initial,'decoded_mask':decoded,
              'initial_match':decoded==row['initial_mask'],'current_match':decoded==list(actual.values()),
              'final_mask':list(actual.values()),'before_release_mask':before,'initial_epoch':0,'final_epoch':epoch,
              'batch_snapshot':row['initial_mask'] if mode=='batch_lease' else None,'pair_snapshots':snapshots,
              'context_history':global_states,'decoded_mask_ever_existed':decoded is not None and decoded in global_states,'history':hist}
    for k,v in expected.items():assert row[k]==v,(k,row[k],v)
    return expected

def main():
    expected_cases=[]
    for seed in spec['no_go_study']['seeds']:
        for mask in worlds:
            for a in range(6):
                if execute(seeds[seed],mask,a)[0]:expected_cases.append((seed,tuple(mask),a))
    actual_cases=[(c['seed'],tuple(c['initial_mask']),c['first_action']) for c in certs]
    assert set(expected_cases)==set(actual_cases) and len(actual_cases)==len(set(actual_cases))
    transition_checks=sum(check_no_go(c) for c in certs)
    # Source-derived independent marker matrix: explicitly inspect each dict update.
    origin={k:10 for k in keys};start=markers(origin)
    matrix=[]
    for a in [0,2,4]:
        ok,y=execute(origin,[1,1,1],a);matrix.append([p-q for p,q in zip(markers(y),start)])
    assert matrix==[[1,0,0],[0,1,0],[0,0,1]]
    observed=Counter()
    for row in cases:
        replay(row);observed[(row['mode'],row['seed'],tuple(row['initial_mask']),tuple(map(tuple,row['events'])))]+=1
    expected=Counter((mode,seed,mask,ev) for mode in spec['comparison_study']['modes']
                     for seed in spec['comparison_study']['seeds'] for mask in worlds
                     for ev in [()]+[((b,g),) for b in range(7) for g in range(3)])
    assert observed==expected
    for mode,summary in results['comparisons'].items():
        rows=[r for r in cases if r['mode']==mode]
        assert summary['cases']==len(rows)
        for key in ['material_restored','initial_match','current_match','decoded_mask_ever_existed']:
            assert summary[key]==sum(r[key] for r in rows)
        assert summary['decoded']==sum(r['decoded_mask'] is not None for r in rows)
    witness_rows=[]
    for pair in ['initial_erasure_pair','current_after_last_observation_pair']:
        for row in witnesses[pair]:replay(row);witness_rows.append(row)
        a,b=witnesses[pair]
        assert a['statuses']==b['statuses'] and a['final_material']==b['final_material']
    for key in ['two_switch_fractured_context','stale_current_claim']:
        replay(witnesses[key]);witness_rows.append(witnesses[key])
    replay(witnesses['bypassed_lease'],break_lease=True);witness_rows.append(witnesses['bypassed_lease'])
    assert not witnesses['two_switch_fractured_context']['decoded_mask_ever_existed']
    assert witnesses['two_switch_fractured_context']['material_restored']
    assert not witnesses['bypassed_lease']['material_restored']
    controls=[]
    bad=deepcopy(certs[0]);bad['reachable_states']=[]
    for label,fn in [('incomplete_reachable_certificate',lambda:check_no_go(bad))]:
        try:fn()
        except AssertionError:controls.append({'mutation':label,'rejected':True})
        else:raise AssertionError('Mutant admitted')
    bad_case=deepcopy(next(r for r in cases if not r['material_restored']));bad_case['material_restored']=True
    stale=deepcopy(witnesses['stale_current_claim']);stale['current_match']=True
    for label,row in [('false_restoration_flag',bad_case),('stale_epoch_labeled_current',stale)]:
        try:replay(row)
        except AssertionError:controls.append({'mutation':label,'rejected':True})
        else:raise AssertionError('Mutant admitted')
    receipt={'schema':'changing_context_independent_verification.v1','verified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
             'status':'PASS','producer_imported':False,'method':'Dictionary transitions; set fixed-point reachability; independent pair-oriented reservation replay; exact event/history comparison.',
             'no_go_cases':len(certs),'no_go_transition_checks':transition_checks,'comparison_cases':len(cases),
             'comparison_primitive_command_checks':6*len(cases),'witness_cases':len(witness_rows),'negative_controls':controls,
             'artifact_sha256':{n:hashlib.sha256((P/n).read_bytes()).hexdigest() for n in ['FROZEN_SPEC.json','RESULTS.json','NO_GO_CERTIFICATES.json','COMPARISON_CASES.json','WITNESSES.json','changing_context.py','verify_changing_context.py','WITNESS_CORRECTION.json']},
             'scope':'Same-session independent implementation, not outside replication or measured biological lease behavior.'}
    (P/'INDEPENDENT_VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
