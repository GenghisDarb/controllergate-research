"""Independent dictionary-state verification of the complete rank certificate.

Does not import the producer or its simulator/fixed-point/partition routines.
Checks every finite/infinite Bellman claim, all policy paths and pair witnesses.
"""
from collections import deque
from copy import deepcopy
from pathlib import Path
import hashlib
import json

HERE=Path(__file__).resolve().parent


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def verify(result,collect=False):
    contract=json.loads((HERE/'inputs/source_token_contract.json').read_text())
    seed_spec=json.loads((HERE/'inputs/source_prior_seed_spec.json').read_text())
    chemicals=[r['key'] for r in contract['resources'] if r['role']=='metabolite_count']
    gates=[r['key'] for r in contract['resources'] if r['role']=='asserted_active_catalytic_role']
    actions=contract['reactions']
    masks={m:{g:int(format(m,'03b')[i]) for i,g in enumerate(gates)} for m in range(8)}
    seeds={s['id']:{k:s['overrides'].get(k,s['metabolite_default']) for k in chemicals} for s in seed_spec['seeds']}
    canonical=lambda d:tuple(d[k] for k in chemicals)
    def execute(x,context,command):
        r=actions[command];y=x.copy()
        permitted=all(context[g]==1 for g in r['active_catalysts'])
        ready=all(x[k]>=v for k,v in r['inputs'].items())
        if not permitted or not ready:return 0,y
        for k,v in r['inputs'].items():y[k]-=v
        for k,v in r['outputs'].items():y[k]+=v
        assert min(y.values())>=0
        return 1,y
    counts={'beliefs':0,'action_branch_checks':0,'individual_mask_transitions':0,'winning_traces':0,'pair_context_checks':0,'winning_rank_checks':0,'losing_trap_checks':0}
    witnesses={}
    for seed,initial in seeds.items():
        saved=result['seeds'][seed];vectors=[tuple(x) for x in saved['material_states']]
        assert vectors[0]==canonical(initial) and len(set(vectors))==len(vectors)
        node_of={x:i for i,x in enumerate(vectors)}
        reachable={canonical(initial)};queue=deque([initial])
        while queue:
            x=queue.popleft()
            for command in range(6):
                _,y=execute(x,masks[7],command);ky=canonical(y)
                if ky not in reachable:reachable.add(ky);queue.append(y)
        assert reachable==set(vectors),'Material graph certificate changed'
        values=saved['rank_by_inventory'];policy=saved['policy_by_inventory']
        assert len(values)==len(vectors)==len(policy)
        for xi,v in enumerate(vectors):
            x=dict(zip(chemicals,v));assert len(values[xi])==256==len(policy[xi])
            for b in range(1,256):
                counts['beliefs']+=1;value=values[xi][b];chosen=policy[xi][b]
                goal=xi==0 and b.bit_count()==1
                costs=[]
                for command in range(6):
                    groups={}
                    for m in range(8):
                        if not b&(1<<m):continue
                        status,y=execute(x,masks[m],command);ky=canonical(y)
                        counts['individual_mask_transitions']+=1
                        if status not in groups:groups[status]={'inventory':ky,'masks':0}
                        assert groups[status]['inventory']==ky,'Shared-status inventory property failed'
                        groups[status]['masks']|=1<<m
                    child_values=[values[node_of[g['inventory']]][g['masks']] for g in groups.values()]
                    costs.append(None if any(c is None for c in child_values) else 1+max(child_values))
                    counts['action_branch_checks']+=1
                if goal:
                    assert value==0 and chosen is None
                elif value is None:
                    assert all(c is None for c in costs),'Invalid losing trap'
                    assert chosen is None
                    counts['losing_trap_checks']+=1
                else:
                    assert type(value) is int and value>0
                    finite=[c for c in costs if c is not None]
                    assert finite and value==min(finite),'Invalid minimum-rank certificate'
                    assert type(chosen) is int and 0<=chosen<6 and costs[chosen]==value,'Invalid winning action'
                    counts['winning_rank_checks']+=1
        pair_rows=[];equivalent=[]
        for first in range(8):
            for second in range(first+1,8):
                counts['pair_context_checks']+=1
                seen={canonical(initial)};q=deque([(initial,[])])
                word=None
                while q and word is None:
                    x,prefix=q.popleft()
                    for command in range(6):
                        a,xa=execute(x,masks[first],command);b,xb=execute(x,masks[second],command)
                        if a!=b:word=prefix+[command];break
                        assert xa==xb
                        key=canonical(xa)
                        if key not in seen:seen.add(key);q.append((xa,prefix+[command]))
                if word is None:equivalent.append((first,second))
                pair_rows.append({'contexts':[first,second],'distinguishing_word':word,'common_states_explored':len(seen)})
        classes=[]
        for m in range(8):
            for group in classes:
                if (min(m,group[0]),max(m,group[0])) in equivalent:
                    group.append(m);break
            else:classes.append([m])
        assert sorted(classes)==sorted(saved['summary']['initial_context_equivalence_classes'])
        initial_wins=0
        for row in saved['initial_priors']:
            bitset=row['prior_bitset'];contexts=[m for m in range(8) if bitset&(1<<m)]
            assert contexts==row['masks']
            predicted=all(len(set(contexts)&set(c))<=1 for c in classes)
            value=values[0][bitset]
            assert (value is not None)==predicted
            assert row['minimum_worst_case_commands']==value
            if value is None:assert row['traces']==[];continue
            initial_wins+=1
            assert sorted(t['mask'] for t in row['traces'])==contexts
            lengths=[]
            for trace in row['traces']:
                counts['winning_traces']+=1
                actual=trace['mask'];x=initial.copy();possibilities=bitset
                for command,status in zip(trace['commands'],trace['statuses']):
                    xi=node_of[canonical(x)];oldrank=values[xi][possibilities]
                    assert command==policy[xi][possibilities]
                    observed,y=execute(x,masks[actual],command);assert observed==status
                    remains=sum(1<<m for m in range(8) if possibilities&(1<<m) and execute(x,masks[m],command)[0]==status)
                    assert remains&(1<<actual)
                    possibilities=remains;x=y
                    assert values[node_of[canonical(x)]][possibilities]<oldrank
                assert len(trace['commands'])==len(trace['statuses'])==trace['length']
                assert x==initial and possibilities==1<<actual
                lengths.append(trace['length'])
            assert max(lengths)==value
        assert initial_wins==saved['summary']['winning_initial_priors']
        witnesses[seed]={'equivalence_classes':classes,'pair_checks':pair_rows}
    assert counts['winning_traces']==result['winning_trace_replays']
    return counts,witnesses


def main():
    path=HERE/'RESTRICTED_CONTEXT_RESULTS.json';result=json.loads(path.read_text())
    assert result['specification_sha256']==sha(HERE/'FROZEN_SPECIFICATION.json')
    assert result['producer_sha256']==sha(HERE/'restricted_diagnosis.py')
    counts,witnesses=verify(result)
    mutations=[]
    changed=deepcopy(result);changed['seeds']['all_metabolites_one']['rank_by_inventory'][0][255]=5
    try:verify(changed)
    except AssertionError:mutations.append({'mutation':'understate_full_prior_cost','rejected':True})
    else:raise AssertionError('Rank corruption accepted')
    changed=deepcopy(result);changed['seeds']['all_metabolites_one']['material_states'][1][0]+=1
    try:verify(changed)
    except AssertionError:mutations.append({'mutation':'alter_material_successor_inventory','rejected':True})
    else:raise AssertionError('Graph corruption accepted')
    changed=deepcopy(result)
    # A rank-one node needs a specific restoring command; a self-loop cannot be
    # a rank-one winner. Find and corrupt an action with an actual failed check.
    found=False
    rows=changed['seeds']['all_metabolites_one']
    for xi,rankrow in enumerate(rows['rank_by_inventory']):
        if found:break
        for b,value in enumerate(rankrow):
            if value!=1:continue
            old=rows['policy_by_inventory'][xi][b]
            for candidate in range(6):
                if candidate==old:continue
                rows['policy_by_inventory'][xi][b]=candidate
                try:verify(changed)
                except AssertionError:
                    mutations.append({'mutation':'wrong_restoring_policy_action','rejected':True,'inventory_index':xi,'prior_bitset':b,'original_action':old,'corrupt_action':candidate});found=True;break
            rows['policy_by_inventory'][xi][b]=old
            if found:break
    assert found
    receipt={'schema':'independent_restricted_certificate_review.v1','source_result_sha256':sha(path),
             'producer_sha256':sha(HERE/'restricted_diagnosis.py'),'verifier_sha256':sha(Path(__file__)),
             'specification_sha256':sha(HERE/'FROZEN_SPECIFICATION.json'),'checks':counts,
             'all_certificates_valid':True,'negative_controls':mutations,
             'scope':'Independent dictionary transition and direct Bellman/trap verification; no producer imports. Outcome-aware check within the same research session, not outside replication.'}
    (HERE/'INDEPENDENT_VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    (HERE/'PAIRWISE_DISTINGUISHABILITY_CERTIFICATES.json').write_text(json.dumps(witnesses,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':main()
