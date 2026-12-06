"""Changing catalyst contexts and explicit logical lease contracts.

No old producer is imported. Leases add environmental coordination semantics;
they are not assertions that a physical enzyme can be kept active by software.
"""
from pathlib import Path
from collections import deque, Counter
from itertools import product
import hashlib
import json

P=Path(__file__).resolve().parent
CONTRACT=json.loads((P/'inputs/source_token_contract.json').read_text())
SEED_SPEC=json.loads((P/'inputs/source_prior_seed_spec.json').read_text())
SPEC=json.loads((P/'FROZEN_SPEC.json').read_text())
KEYS=tuple(r['key'] for r in CONTRACT['resources'] if r['role']=='metabolite_count')
GATES=tuple(SPEC['mask_order'])
COMMANDS=CONTRACT['reactions']
INDEX={k:i for i,k in enumerate(KEYS)}
ACTION_GATE=tuple(GATES.index(r['active_catalysts'][0]) for r in COMMANDS)
INPUTS=tuple(tuple(r['inputs'].get(k,0) for k in KEYS) for r in COMMANDS)
DELTAS=tuple(tuple(r['outputs'].get(k,0)-r['inputs'].get(k,0) for k in KEYS) for r in COMMANDS)
REVERSE=tuple(next(j for j,s in enumerate(COMMANDS) if s['id']==r['reverse_event']) for r in COMMANDS)
WORLDS=tuple(product((0,1),repeat=3))

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def eligible(x,a):return all(q>=r for q,r in zip(x,INPUTS[a]))
def step(x,b,a):
    if not b[ACTION_GATE[a]] or not eligible(x,a):return 0,x
    return 1,tuple(q+d for q,d in zip(x,DELTAS[a]))
def markers(x):return (-x[INDEX['PYR_c']],x[INDEX['LACT_e']],x[INDEX['BPG13_c']])
def seeds():
    out={s['id']:tuple(s['overrides'].get(k,s['metabolite_default']) for k in KEYS) for s in SEED_SPEC['seeds']}
    y=list(out['recycling_seed']);y[INDEX['H_c']]+=1;y[INDEX['LACT_c']]+=1
    out['recycling_seed_prepared']=tuple(y)
    return out
SEEDS=seeds()

def reachable(start,mask):
    rows=[start];ids={start:0};queue=deque([start]);edges=[]
    while queue:
        x=queue.popleft()
        for a in range(6):
            passed,y=step(x,mask,a)
            if passed:
                if y not in ids:ids[y]=len(rows);rows.append(y);queue.append(y)
                if len(rows)>10000:raise RuntimeError('Frozen state cap exceeded')
                edges.append([ids[x],a,ids[y]])
    return rows,edges

def no_go_cases():
    cases=[]
    for seed in SPEC['no_go_study']['seeds']:
        initial=SEEDS[seed]
        for mask in WORLDS:
            for a in range(6):
                passed,post=step(initial,mask,a)
                if not passed:continue
                gate=ACTION_GATE[a];disabled=list(mask);disabled[gate]=0
                nodes,edges=reachable(post,disabled)
                marker_start=markers(initial)[gate]
                offset=markers(post)[gate]-marker_start
                assert offset in {-1,1}
                assert all(markers(x)[gate]==marker_start+offset for x in nodes)
                assert initial not in nodes
                cases.append({'seed':seed,'initial_mask':mask,'first_action':a,'disabled_gate':gate,
                              'initial':initial,'post_success':post,'disabled_mask':disabled,
                              'marker_offset':offset,'reachable_states':nodes,'edges':edges,
                              'original_material_reachable':False})
    return cases

def schedule_for(x):
    schedule=[]
    for a in (0,2,4):
        selected=a if eligible(x,a) else REVERSE[a]
        assert eligible(x,selected)
        schedule.extend([selected,REVERSE[selected]])
    return schedule

def simulate(seed,initial_mask,events,mode,break_lease=False):
    initial=SEEDS[seed];x=initial;schedule=schedule_for(initial)
    effective=list(initial_mask);desired=list(initial_mask)
    held=set(range(3)) if mode=='batch_lease' else set()
    initial_epoch=0;epoch=0;batch_snapshot=tuple(effective)
    history=[];statuses=[];context_history=[list(effective)];pair_snapshots=[]
    for boundary in range(7):
        if boundary<6 and boundary%2==0 and mode=='pair_lease':
            gate=ACTION_GATE[schedule[boundary]];held.add(gate)
            pair_snapshots.append({'gate':gate,'value':effective[gate],'acquired_epoch':epoch})
        for when,gate in events:
            if when!=boundary:continue
            desired[gate]^=1
            deferred=gate in held and not break_lease
            if not deferred:
                effective[gate]=desired[gate];epoch+=1;context_history.append(list(effective))
            history.append({'kind':'request','boundary':boundary,'gate':gate,'deferred':deferred,
                            'effective':list(effective),'desired':list(desired),'epoch':epoch})
        if boundary==6:break
        a=schedule[boundary];passed,x=step(x,effective,a);statuses.append(passed)
        history.append({'kind':'command','boundary':boundary,'action':a,'passed':passed,'material':x,
                        'effective':list(effective),'epoch':epoch})
        if boundary%2==1 and mode=='pair_lease':
            gate=ACTION_GATE[a];held.remove(gate)
            if effective[gate]!=desired[gate]:
                effective[gate]=desired[gate];epoch+=1;context_history.append(list(effective))
            history.append({'kind':'pair_release','boundary':boundary,'gate':gate,
                            'effective':list(effective),'epoch':epoch})
    before_release=list(effective)
    if mode=='batch_lease':
        held.clear()
        if effective!=desired:effective=list(desired);epoch+=1;context_history.append(list(effective))
        history.append({'kind':'batch_release','boundary':6,'effective':list(effective),'epoch':epoch})
    decoded=tuple(statuses[2*j] for j in range(3)) if all(statuses[2*j]==statuses[2*j+1] for j in range(3)) else None
    return {'seed':seed,'initial_mask':list(initial_mask),'events':events,'mode':mode,
            'schedule':schedule,'initial_material':initial,'statuses':statuses,'final_material':x,
            'material_restored':x==initial,'decoded_mask':decoded,'initial_match':decoded==tuple(initial_mask),
            'current_match':decoded==tuple(effective),'final_mask':effective,'before_release_mask':before_release,
            'initial_epoch':initial_epoch,'final_epoch':epoch,'batch_snapshot':batch_snapshot if mode=='batch_lease' else None,
            'pair_snapshots':pair_snapshots,'context_history':context_history,
            'decoded_mask_ever_existed':decoded is not None and list(decoded) in context_history,'history':history}

def main():
    for j in range(3):
        # In each forward column the three marker coordinates form the identity.
        increment=tuple(markers(DELTAS[2*j]))
        assert increment==tuple(int(k==j) for k in range(3))
    cases=no_go_cases()
    scenarios=[[]]+[[[b,g]] for b in range(7) for g in range(3)]
    comparisons=[];summary={}
    for mode in SPEC['comparison_study']['modes']:
        rows=[]
        for seed in SPEC['comparison_study']['seeds']:
            for mask in WORLDS:
                for events in scenarios:rows.append(simulate(seed,mask,events,mode))
        summary[mode]={'cases':len(rows),'material_restored':sum(r['material_restored'] for r in rows),
                       'decoded':sum(r['decoded_mask'] is not None for r in rows),
                       'initial_match':sum(r['initial_match'] for r in rows),
                       'current_match':sum(r['current_match'] for r in rows),
                       'decoded_mask_ever_existed':sum(r['decoded_mask_ever_existed'] for r in rows)}
        if mode!='immediate':assert all(r['material_restored'] for r in rows)
        if mode=='batch_lease':assert all(r['initial_match'] for r in rows)
        comparisons.extend(rows)
    # Initial-context erasure, final-current change, and fractured rolling read.
    initial_a=simulate('all_metabolites_one',(0,0,1),[[0,2]],'pair_lease')
    initial_b=simulate('all_metabolites_one',(0,0,0),[],'pair_lease')
    current_a=simulate('all_metabolites_one',(0,0,0),[[6,0]],'pair_lease')
    current_b=simulate('all_metabolites_one',(0,0,0),[],'pair_lease')
    fractured=simulate('all_metabolites_one',(0,0,1),[[2,0],[2,2]],'pair_lease')
    assert initial_a['statuses']==initial_b['statuses'] and initial_a['final_material']==initial_b['final_material']
    assert current_a['statuses']==current_b['statuses'] and current_a['final_material']==current_b['final_material']
    assert not fractured['decoded_mask_ever_existed'] and fractured['material_restored']
    bypass=simulate('all_metabolites_one',(1,1,1),[[1,0]],'batch_lease',break_lease=True)
    assert not bypass['material_restored']
    epoch=simulate('all_metabolites_one',(1,1,1),[[0,0]],'batch_lease')
    assert epoch['initial_match'] and not epoch['current_match']
    witnesses={'initial_erasure_pair':[initial_a,initial_b], 'current_after_last_observation_pair':[current_a,current_b],
               'two_switch_fractured_context':fractured,'bypassed_lease':bypass,'stale_current_claim':epoch}
    result={'schema':'changing_context_result.v1','spec_sha256':sha(P/'FROZEN_SPEC.json'),
            'producer_sha256':sha(Path(__file__)),'source_sha256':{f.name:sha(f) for f in (P/'inputs').iterdir()},
            'marker_coordinates':['-PYR_c','LACT_e','BPG13_c'],'marker_forward_matrix':[[1,0,0],[0,1,0],[0,0,1]],
            'no_go':{'cases':len(cases),'reachable_state_total':sum(len(c['reachable_states']) for c in cases),
                     'edge_total':sum(len(c['edges']) for c in cases),'all_original_states_unreachable':True,
                     'by_seed':dict(Counter(c['seed'] for c in cases))},
            'comparisons':summary,'scope':'Logical permissions and exact source actions; no kinetic/biological lease mechanism established.'}
    (P/'RESULTS.json').write_text(json.dumps(result,indent=2)+'\n')
    (P/'NO_GO_CERTIFICATES.json').write_text(json.dumps(cases,indent=2)+'\n')
    (P/'COMPARISON_CASES.json').write_text(json.dumps(comparisons,separators=(',',':'))+'\n')
    (P/'WITNESSES.json').write_text(json.dumps(witnesses,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
