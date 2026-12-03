"""Independent certificate/record verifier; imports no producer or prior parser.

Uses dictionaries for resources, paired-state search for context equivalence,
and a reverse-dependency priority queue for exact AND/OR ranks.
"""
from collections import defaultdict, deque, Counter
from datetime import datetime, timezone
from pathlib import Path
import copy
import hashlib
import heapq
import json
import math

P=Path(__file__).resolve().parent
source=json.loads((P/'inputs/source_token_contract.json').read_text())
seedfile=json.loads((P/'inputs/source_prior_seed_spec.json').read_text())
result=json.loads((P/'RESULTS.json').read_text())
names=[r['key'] for r in source['resources'] if r['role']=='metabolite_count']
gates=[r['key'] for r in source['resources'] if r['role']=='asserted_active_catalytic_role']
reactions=source['reactions']
MASKS=range(8)

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bits(b):return tuple(m for m in MASKS if b&(1<<m))

def transition(x,m,a):
    values=dict(zip(names,x));r=reactions[a]
    gate_allowed={k:bool(m&(1<<(2-j))) for j,k in enumerate(gates)}
    ok=all(gate_allowed[k] for k in r['active_catalysts']) and all(values[k]>=v for k,v in r['inputs'].items())
    if not ok:return 0,x
    for k,v in r['inputs'].items():values[k]-=v
    for k,v in r['outputs'].items():values[k]+=v
    return 1,tuple(values[k] for k in names)

def initial_inventory(seed):
    base=seed.removesuffix('_prepared')
    row=next(r for r in seedfile['seeds'] if r['id']==base)
    d={k:row['overrides'].get(k,row['metabolite_default']) for k in names}
    if seed.endswith('_prepared'):
        d['H_c']+=1;d['LACT_c']+=1
    return tuple(d[k] for k in names)

def reachable(initial):
    seen={initial}
    while True:
        larger=seen|{transition(x,7,a)[1] for x in seen for a in range(6)}
        if larger==seen:return seen
        seen=larger

def separating_word(initial,m1,m2):
    q=deque([(initial,initial,())]);visited={(initial,initial)}
    while q:
        x,y,w=q.popleft()
        for a in range(6):
            o1,u=transition(x,m1,a);o2,v=transition(y,m2,a)
            if o1!=o2:return w+(a,)
            if (u,v) not in visited:visited.add((u,v));q.append((u,v,w+(a,)))
    return None

def independent_classes(initial):
    evidence=[];eq={m:{m} for m in MASKS}
    for m in MASKS:
        for n in range(m+1,8):
            word=separating_word(initial,m,n)
            evidence.append({'left':m,'right':n,'equivalent':word is None,'distinguishing_commands':word})
            if word is None:eq[m].add(n);eq[n].add(m)
    groups=[]
    for m in MASKS:
        group=sorted(eq[m])
        if group not in groups:groups.append(group)
    assert all(all(eq[m]==set(g) for m in g) for g in groups)
    return groups,evidence

def beliefs(states):return [(i,b) for i in range(len(states)) for b in range(1,256)]

def make_graph(states):
    index={x:i for i,x in enumerate(states)};forward={};branchcount=0;transitions=0
    for i,b in beliefs(states):
        for a in range(6):
            observations={}
            for m in bits(b):
                status,y=transition(states[i],m,a);transitions+=1
                old=observations.get(status)
                if old is None:observations[status]=[index[y],1<<m]
                else:assert old[0]==index[y];old[1]|=1<<m
            branches={o:(xi,bb) for o,(xi,bb) in observations.items()}
            branchcount+=len(branches);forward[(i,b,a)]=branches
    return forward,branchcount,transitions

def within_one(b,classes):return any(set(bits(b)).issubset(c) for c in classes)

def ranks_and_policy(states,forward,classes):
    waiting={};max_seen={};reverse=defaultdict(list)
    for (i,b,a),branches in forward.items():
        successors=set(branches.values());key=(i,b,a)
        waiting[key]=len(successors);max_seen[key]=0
        for dest in successors:reverse[dest].append(key)
    queue=[(0,(0,b)) for b in range(1,256) if within_one(b,classes)];heapq.heapify(queue)
    ranks={}
    while queue:
        rank,node=heapq.heappop(queue)
        if node in ranks:continue
        ranks[node]=rank
        for key in reverse[node]:
            waiting[key]-=1;max_seen[key]=max(max_seen[key],rank)
            if waiting[key]==0:
                parent=key[:2]
                if parent not in ranks:heapq.heappush(queue,(max_seen[key]+1,parent))
    policy={}
    for node,rank in ranks.items():
        if rank==0:continue
        i,b=node;choices=[]
        for a in range(6):
            dest=forward[(i,b,a)].values()
            if all(j in ranks for j in dest):choices.append((1+max(ranks[j] for j in dest),a))
        assert choices and min(choices)[0]==rank
        policy[node]=min(choices)[1]
    return ranks,policy

def check_saved_solution(states,forward,classes,saved):
    ranks,policy=ranks_and_policy(states,forward,classes)
    n=0;traps=0
    for i,b in beliefs(states):
        assert saved['ranks'][i][b]==ranks.get((i,b))
        assert saved['policy'][i][b]==policy.get((i,b))
        if (i,b) not in ranks:
            assert all(any(child not in ranks for child in forward[(i,b,a)].values()) for a in range(6));traps+=1
        n+=1
    assert saved['minimum_worst_case_full_domain']==ranks.get((0,255))
    assert saved['winning']==len(ranks) and saved['losing']==traps
    return ranks,policy,n,traps

def record_checks(initial,record,classes):
    assert record['model_sha256']==digest(P/'inputs/source_token_contract.json')
    histories={m:initial for m in MASKS}
    for event in record['commands_observed']:
        survivors={}
        for m,x in histories.items():
            status,y=transition(x,m,event['action'])
            if status==event['status']:survivors[m]=y
        histories=survivors
        assert histories,'No surviving context'
    possible=sorted(histories)
    assert all(x==next(iter(histories.values())) for x in histories.values())
    final=next(iter(histories.values()))
    found=next((c for c in classes if set(possible).issubset(c)),None)
    assert record['full_domain_compatible_contexts']==possible
    assert record['identified_behavioral_class']==found
    assert record['raw_context_exact']==(len(possible)==1)
    assert record['identified_raw_context']==(possible[0] if len(possible)==1 else None)
    assert record['final_inventory_from_contract']==list(final)
    expected='verified_under_declared_transition_contract' if final==initial else 'not_restored'
    assert record['material_restoration']==expected
    prior=record['supplied_prior']
    if prior is None:status='not_supplied'
    elif set(possible).issubset(prior):status='entailed_within_declared_model'
    elif not set(possible).intersection(prior):status='refuted_by_trace'
    else:status='undetermined'
    assert record['supplied_prior_status']==status
    assert record['model_completeness']=='assumed_not_certified_by_trace'
    assert record['context_fixed']=='assumed' and record['status_integrity']=='assumed'
    assert record['physical_biology_validation'] is False
    return possible,final

def main():
    assert result['specification_sha256']==digest(P/'FROZEN_SPECIFICATION.json')
    assert result['producer_sha256']==digest(P/'context_controller.py')
    for name,expected in result['source_sha256'].items():assert digest(P/'inputs'/name)==expected
    counts=Counter();paircerts={};contexts={};prior_summaries={};stage={}
    for seed,row in result['seeds'].items():
        initial=initial_inventory(seed);assert list(initial)==row['initial_inventory']
        states=list(map(tuple,row['material_states']));assert len(states)==len(set(states))
        assert states[0]==initial and set(states)==reachable(initial)
        classes,pairs=independent_classes(initial);assert classes==row['behavioral_classes']
        paircerts[seed]=pairs;counts['pairwise_context_checks']+=len(pairs)
        forward,branches,transitions=make_graph(states)
        counts['feasible_observation_branches']+=branches;counts['individual_context_transitions']+=transitions
        for target,cs in [('raw_context',[[m] for m in MASKS]),('behavioral_class',classes)]:
            ranks,policy,n,traps=check_saved_solution(states,forward,cs,row[target])
            counts['belief_certificate_checks']+=n;counts['losing_trap_checks']+=traps
            if target=='behavioral_class':contexts[seed]=(initial,states,classes,forward,ranks,policy)
        _,_,_,_,ranks,policy=contexts[seed]
        lengthcounts=Counter();seen_transcripts=defaultdict(list);statuses=Counter()
        for entry in row['traces']:
            m=entry['actual_context_for_evaluation_only'];x=initial;b=255
            trace=entry['record']['commands_observed']
            for ev in trace:
                i=states.index(x);assert ev['action']==policy[(i,b)]
                status,y=transition(x,m,ev['action']);assert status==ev['status']
                j,bb=forward[(i,b,ev['action'])][status]
                assert states[j]==y and ranks[(j,bb)]<ranks[(i,b)]
                x=y;b=bb;counts['policy_steps']+=1
            assert x==initial and ranks[(0,b)]==0 and entry['plant_material_restored_in_fixture']
            possible,final=record_checks(initial,entry['record'],classes)
            assert m in possible and possible in classes and final==initial
            assert entry['commands']==len(trace)
            lengthcounts[len(trace)]+=1;counts['policy_traces']+=1
            seen_transcripts[tuple((e['action'],e['status']) for e in trace)].append(m)
            statuses[entry['record']['supplied_prior_status']]+=1
        assert sorted(sorted(c) for c in seen_transcripts.values())==sorted(classes)
        assert {str(k):v for k,v in sorted(lengthcounts.items())}==row['command_count_distribution']
        probabilities=[len(c)/8 for c in classes]
        observable=-sum(p*math.log2(p) for p in probabilities)
        residual=sum(len(c)/8*math.log2(len(c)) for c in classes)
        info=row['information'];assert info['class_probabilities']==probabilities
        assert abs(observable-info['max_observable_context_information_bits'])<1e-12
        assert abs(residual-info['residual_context_entropy_bits'])<1e-12
        assert abs(observable+residual-3)<1e-12
        assert info['distribution_free_claim'] is False
        prior_summaries[seed]=dict(statuses)
        stage[seed]={'class_minimax':ranks[(0,255)],'information_bits':observable,
                     'residual_bits':residual,'actual_contexts':8}
    legacy=result['legacy_prior_audit']['rows'];legacy_counts=Counter()
    for row in legacy:
        initial,_,classes,_,_,_=contexts[row['seed']]
        possible,final=record_checks(initial,row['audited_record'],classes)
        assert row['actual_context_for_evaluation_only'] in possible and final==initial
        unsupported=not(len(possible)==1 and possible[0]==row['legacy_reported_context'])
        assert row['unsupported_singleton_claim']==unsupported
        assert row['legacy_answer_correct']==(row['actual_context_for_evaluation_only']==row['legacy_reported_context'])
        legacy_counts['cases']+=1;legacy_counts['unsupported_singletons_flagged']+=unsupported
        legacy_counts['actual_wrong_legacy_answers']+=not row['legacy_answer_correct']
        legacy_counts['actual_out_of_prior_detected']+=row['audited_record']['supplied_prior_status']=='refuted_by_trace'
        counts['legacy_records_checked']+=1
    for k,v in legacy_counts.items():assert result['legacy_prior_audit']['summary'][k]==v

    # Mutations concern substantive certificates and certainty, not text cosmetics.
    mutations=[]
    seed='recycling_seed';initial,states,classes,forward,ranks,policy=contexts[seed]
    merged=[classes[0]+classes[1]]+classes[2:]
    try:
        assert merged==independent_classes(initial)[0]
    except AssertionError:mutations.append({'name':'merge_distinguishable_classes','rejected':True})
    else:raise AssertionError('Class corruption undetected')
    corrupt=copy.deepcopy(result['seeds'][seed]['behavioral_class']);corrupt['ranks'][0][255]-=1
    try:check_saved_solution(states,forward,classes,corrupt)
    except AssertionError:mutations.append({'name':'understate_optimal_worst_case','rejected':True})
    else:raise AssertionError('Rank corruption undetected')
    rec=copy.deepcopy(result['seeds'][seed]['traces'][0]['record']);rec['raw_context_exact']=True;rec['identified_raw_context']=0
    try:record_checks(initial,rec,classes)
    except AssertionError:mutations.append({'name':'promote_ambiguous_class_to_singleton','rejected':True})
    else:raise AssertionError('Unsupported singleton undetected')
    rec=copy.deepcopy(result['legacy_prior_audit']['rows'][0]['audited_record']);rec['supplied_prior_status']='entailed_within_declared_model'
    first=result['legacy_prior_audit']['rows'][0];ini,_,cs,_,_,_=contexts[first['seed']]
    try:record_checks(ini,rec,cs)
    except AssertionError:mutations.append({'name':'promote_undetermined_prior_to_validated','rejected':True})
    else:raise AssertionError('False prior validation undetected')
    counts['mutants_rejected']=len(mutations)
    receipt={'schema':'independent_maximal_context_verification.v1','verified_utc':datetime.now(timezone.utc).isoformat(),
             'status':'PASS','producer_imported':False,'methods':['dictionary transitions','product-state distinguishing-word search','priority-queue AND/OR ranks','full-domain per-context record replay'],
             'counts':dict(counts),'seed_summary':stage,'prior_status_counts_after_full_classification':prior_summaries,
             'negative_controls':mutations,'hashes':{n:digest(P/n) for n in ['FROZEN_SPECIFICATION.json','context_controller.py','RESULTS.json','independent_verify.py']},
             'scope':'Separate implementation within the research session; checks the specified fixed-context model, not biological validity or completeness of the eight-context domain.'}
    (P/'INDEPENDENT_VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    (P/'PAIRWISE_CERTIFICATES.json').write_text(json.dumps(paircerts,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
