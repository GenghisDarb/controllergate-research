"""Maximal context diagnosis with restoration, without excluding unverified contexts.

The plant oracle is used only by the evaluation runner. The controller receives
command/status history, computes inventory from the known start, and retains
all eight source contexts until the observed trace excludes one.
"""
from collections import deque, Counter
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import math

HERE=Path(__file__).resolve().parent
SPEC=HERE/'FROZEN_SPECIFICATION.json'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def source():
    c=json.loads((HERE/'inputs/source_token_contract.json').read_text())
    seed_spec=json.loads((HERE/'inputs/source_prior_seed_spec.json').read_text())
    names=[r['key'] for r in c['resources'] if r['role']=='metabolite_count']
    gates=[r['key'] for r in c['resources'] if r['role']=='asserted_active_catalytic_role']
    actions=[]
    for r in c['reactions']:
        assert len(r['active_catalysts'])==1
        actions.append({'id':r['id'],'need':tuple(r['inputs'].get(k,0) for k in names),
                        'delta':tuple(r['outputs'].get(k,0)-r['inputs'].get(k,0) for k in names),
                        'gate':gates.index(r['active_catalysts'][0]),'reverse':r['reverse_event']})
    seeds={r['id']:tuple(r['overrides'].get(k,r['metabolite_default']) for k in names) for r in seed_spec['seeds']}
    prepared=list(seeds['recycling_seed'])
    for k in ['H_c','LACT_c']:prepared[names.index(k)]+=1
    seeds['recycling_seed_prepared']=tuple(prepared)
    return c,names,gates,actions,seeds

def step(x,mask,a):
    passes=bool(mask&(1<<(2-a['gate']))) and all(v>=n for v,n in zip(x,a['need']))
    return (1,tuple(v+d for v,d in zip(x,a['delta']))) if passes else (0,x)

def generic_step(x,mask,r,names,gates):
    values=dict(zip(names,x)); permissions={g:bool(mask&(1<<(2-i))) for i,g in enumerate(gates)}
    if not all(permissions[g] for g in r['active_catalysts']) or not all(values[k]>=v for k,v in r['inputs'].items()):return 0,x
    y=values.copy()
    for k,v in r['inputs'].items():y[k]-=v
    for k,v in r['outputs'].items():y[k]+=v
    return 1,tuple(y[k] for k in names)

def graph(initial,actions):
    xs=[initial];ix={initial:0};queue=deque([initial])
    while queue:
        x=queue.popleft()
        for a in actions:
            _,y=step(x,7,a)
            if y not in ix:
                ix[y]=len(xs);xs.append(y);queue.append(y)
                assert len(xs)<=10000,'Frozen material cap'
    return xs,ix

def equivalence(xs,ix,actions):
    color=[0]*(len(xs)*8);rounds=0
    while True:
        labels={};new=[]
        for x in xs:
            for mask in range(8):
                sig=tuple((o,color[ix[y]*8+mask]) for o,y in (step(x,mask,a) for a in actions))
                new.append(labels.setdefault(sig,len(labels)))
        rounds+=1
        if new==color:break
        color=new
    classes={}
    for mask in range(8):classes.setdefault(color[mask],[]).append(mask)
    return list(classes.values()),rounds

def edge_table(xs,ix,actions):
    rows=[]
    for xi,x in enumerate(xs):
        row=[]
        for a in actions:
            yes=sum(1<<mask for mask in range(8) if step(x,mask,a)[0])
            target=ix[step(x,7,a)[1]]
            row.append((yes,target))
        rows.append(row)
    return rows

def successors(edges,xi,b,a):
    passing,target=edges[xi][a]
    yes=b&passing;no=b&(255^passing)
    return [(1,target*256+yes)]*(yes!=0)+[(0,xi*256+no)]*(no!=0)

def goal(b,classes):return any(all(not(b&(1<<m)) or m in c for m in range(8)) for c in classes)

def synthesize(xs,edges,classes):
    ranks=[None]*(len(xs)*256);policy=[None]*len(ranks)
    for b in range(1,256):
        if goal(b,classes):ranks[b]=0
    rounds=[];depth=1
    while True:
        changes=[]
        for xi in range(len(xs)):
            for b in range(1,256):
                n=xi*256+b
                if ranks[n] is not None:continue
                for a in range(6):
                    rr=[ranks[j] for _,j in successors(edges,xi,b,a)]
                    if all(v is not None for v in rr):
                        assert 1+max(rr)==depth
                        changes.append((n,a));break
        if not changes:break
        for n,a in changes:ranks[n]=depth;policy[n]=a
        rounds.append({'depth':depth,'new_winning_beliefs':len(changes)})
        depth+=1
    return {'ranks':[ranks[i*256:(i+1)*256] for i in range(len(xs))],
            'policy':[policy[i*256:(i+1)*256] for i in range(len(xs))],
            'rounds':rounds,'winning':sum(v is not None for v in ranks),
            'losing':sum(v is None for i,v in enumerate(ranks) if i%256),
            'minimum_worst_case_full_domain':ranks[255]}

def audit(initial,trace,actions,classes,model_hash,supplied_prior=None):
    x=initial;b=255
    for e in trace:
        a=actions[e['action']];status=e['status']
        assert status in (0,1)
        b=sum(1<<m for m in range(8) if b&(1<<m) and step(x,m,a)[0]==status)
        if not b:
            return {'trace_consistent_with_model':False,'full_domain_compatible_contexts':[],
                    'material_restoration':'not_certified','raw_context_exact':False,
                    'identified_behavioral_class':None,'supplied_prior_status':'undetermined'}
        if status:x=tuple(v+d for v,d in zip(x,a['delta']))
    compatible=[m for m in range(8) if b&(1<<m)]
    found=next((c for c in classes if all(m in c for m in compatible)),None)
    if supplied_prior is None:prior_status='not_supplied'
    elif all(m in supplied_prior for m in compatible):prior_status='entailed_within_declared_model'
    elif not any(m in supplied_prior for m in compatible):prior_status='refuted_by_trace'
    else:prior_status='undetermined'
    return {'schema':'restoring_diagnosis_record.v1','model_sha256':model_hash,
            'trace_consistent_with_model':True,'initial_inventory':list(initial),
            'commands_observed':trace,'final_inventory_from_contract':list(x),
            'material_restoration':'verified_under_declared_transition_contract' if x==initial else 'not_restored',
            'full_domain_compatible_contexts':compatible,'identified_behavioral_class':found,
            'raw_context_exact':len(compatible)==1,'identified_raw_context':compatible[0] if len(compatible)==1 else None,
            'supplied_prior':supplied_prior,'supplied_prior_status':prior_status,
            'model_completeness':'assumed_not_certified_by_trace','context_fixed':'assumed',
            'status_integrity':'assumed','physical_biology_validation':False}

def run_policy(initial,mask,solution,xs,ix,actions,classes,model_hash,plant):
    x=initial;plant_x=initial;b=255;trace=[]
    while not(x==initial and goal(b,classes)):
        rank=solution['ranks'][ix[x]][b]
        assert rank is not None and rank>0
        a=solution['policy'][ix[x]][b]
        status,plant_x=plant(plant_x,mask,a)
        new_b=sum(1<<m for m in range(8) if b&(1<<m) and step(x,m,actions[a])[0]==status)
        assert new_b&(1<<mask)
        if status:x=tuple(v+d for v,d in zip(x,actions[a]['delta']))
        b=new_b;trace.append({'action':a,'status':status})
        assert x==plant_x and solution['ranks'][ix[x]][b]<rank
    record=audit(initial,trace,actions,classes,model_hash,[0,7])
    assert record['material_restoration']=='verified_under_declared_transition_contract'
    assert mask in record['full_domain_compatible_contexts']
    assert record['full_domain_compatible_contexts']==record['identified_behavioral_class']
    return {'actual_context_for_evaluation_only':mask,'commands':len(trace),'record':record,
            'plant_material_restored_in_fixture':plant_x==initial}

def entropy(class_sizes,total=8):
    probabilities=[n/total for n in class_sizes]
    output=-sum(p*math.log2(p) for p in probabilities)
    residual=sum(n/total*math.log2(n) for n in class_sizes)
    return {'prior':'uniform over eight masks','class_probabilities':probabilities,'initial_entropy_bits':3.0,
            'max_observable_context_information_bits':output,'residual_context_entropy_bits':residual,
            'sum_check':output+residual,'distribution_free_claim':False}

def main():
    contract,names,gates,actions,seeds=source();out={};mh=sha(HERE/'inputs/source_token_contract.json')
    comparisons=0
    for seed,initial in seeds.items():
        xs,ix=graph(initial,actions);classes,rounds=equivalence(xs,ix,actions);edges=edge_table(xs,ix,actions)
        raw=synthesize(xs,edges,[[m] for m in range(8)])
        quot=synthesize(xs,edges,classes)
        traces=[]
        for mask in range(8):
            p=lambda x,m,a:step(x,m,actions[a])
            g=lambda x,m,a:generic_step(x,m,contract['reactions'][a],names,gates)
            t=run_policy(initial,mask,quot,xs,ix,actions,classes,mh,p)
            v=run_policy(initial,mask,quot,xs,ix,actions,classes,mh,g)
            assert t==v;traces.append(t)
        for x in xs:
            for m in range(8):
                for ai,a in enumerate(actions):
                    assert step(x,m,a)==generic_step(x,m,contract['reactions'][ai],names,gates)
                    comparisons+=1
        assert max(t['commands'] for t in traces)==quot['minimum_worst_case_full_domain']
        transcripts=Counter(tuple((e['action'],e['status']) for e in t['record']['commands_observed']) for t in traces)
        assert sorted(transcripts.values())==sorted(map(len,classes))
        out[seed]={'initial_inventory':list(initial),'material_states':[list(x) for x in xs],
                   'behavioral_classes':classes,'partition_refinement_rounds':rounds,
                   'raw_context':raw,'behavioral_class':quot,'traces':traces,
                   'information':entropy(list(map(len,classes))),
                   'command_count_distribution':dict(sorted(Counter(t['commands'] for t in traces).items())),
                   'average_commands_under_uniform_masks':sum(t['commands'] for t in traces)/8}
    legacy=json.loads((HERE/'inputs/source_prior_violation_results.json').read_text());rows=[]
    for row in legacy['rows']:
        initial=seeds[row['seed']];classes=out[row['seed']]['behavioral_classes']
        rec=audit(initial,row['trace'],actions,classes,mh,row['admitted_prior'])
        assert row['true_context'] in rec['full_domain_compatible_contexts']
        unsupported=not(rec['raw_context_exact'] and rec['identified_raw_context']==row['returned_context'])
        rows.append({'seed':row['seed'],'actual_context_for_evaluation_only':row['true_context'],
                     'legacy_reported_context':row['returned_context'],'legacy_answer_correct':row['correct'],
                     'unsupported_singleton_claim':unsupported,'audited_record':rec})
    result={'schema':'maximal_restoring_context_results.v1','executed_utc':datetime.now(timezone.utc).isoformat(),
            'specification_sha256':sha(SPEC),'producer_sha256':sha(Path(__file__)),
            'source_sha256':{p.name:sha(p) for p in sorted((HERE/'inputs').glob('*.json'))},
            'metabolite_order':names,'gate_order':gates,'actions':[a['id'] for a in actions],
            'generic_comparison_transition_cases':comparisons,'seeds':out,
            'legacy_prior_audit':{'rows':rows,'summary':{'cases':len(rows),
                'unsupported_singletons_flagged':sum(r['unsupported_singleton_claim'] for r in rows),
                'actual_wrong_legacy_answers':sum(not r['legacy_answer_correct'] for r in rows),
                'actual_out_of_prior_detected':sum(r['audited_record']['supplied_prior_status']=='refuted_by_trace' for r in rows),
                'prior_statuses':dict(Counter(r['audited_record']['supplied_prior_status'] for r in rows))}}}
    (HERE/'RESULTS.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
    summary={'seeds':{s:{'material_states':len(r['material_states']),'classes':r['behavioral_classes'],
                         'raw_context_worst_case':r['raw_context']['minimum_worst_case_full_domain'],
                         'class_worst_case':r['behavioral_class']['minimum_worst_case_full_domain'],
                         'command_count_distribution':r['command_count_distribution'],
                         'average_commands_under_uniform_masks':r['average_commands_under_uniform_masks'],
                         'information':r['information']} for s,r in out.items()},
             'generic_transition_cases':comparisons,'legacy_prior_audit':result['legacy_prior_audit']['summary']}
    (HERE/'SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
