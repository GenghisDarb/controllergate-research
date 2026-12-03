"""Exact diagnosis under globally bounded record errors and material-restoring macros.

Costs count two-command probe/inverse pairs, not arbitrary primitive strategies.
Original prior-study code is imported only for a source-model material check.
"""
from collections import deque, Counter
from itertools import product
from pathlib import Path
import hashlib
import importlib.util
import json
import sys
import time

HERE=Path(__file__).resolve().parent
SPEC=HERE/'SPECIFICATION.json'
RESPONSES=tuple(product((0,1),repeat=2))

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def masks(m):return tuple(product((0,1),repeat=m))

def child(costs,gate,response,worlds,e):
    return tuple(min(e+1,c+sum(r!=w[gate] for r in response)) for c,w in zip(costs,worlds))

def live(costs,e):return tuple(i for i,c in enumerate(costs) if c<=e)

def solve(m,e,cap):
    worlds=masks(m);start=(0,)*len(worlds)
    nodes=[start];ids={start:0};actions=[];queue=deque([0])
    while queue:
        i=queue.popleft();state=nodes[i]
        if len(live(state,e))==1:
            actions.append([]);continue
        outgoing=[]
        for gate in range(m):
            branches={}
            for response in RESPONSES:
                nxt=child(state,gate,response,worlds,e)
                if not live(nxt,e):continue
                if nxt not in ids:
                    ids[nxt]=len(nodes);nodes.append(nxt);queue.append(ids[nxt])
                    if len(nodes)>cap:raise RuntimeError('Declared state cap exceeded')
                branches[''.join(map(str,response))]=ids[nxt]
            outgoing.append(branches)
        actions.append(outgoing)
    assert len(actions)==len(nodes)
    values={};choices={};terminal={}
    # All components are monotone; every non-self successor has strictly larger sum.
    # Self-loop actions cannot guarantee progress against an adversarial reporter.
    for i in sorted(range(len(nodes)),key=lambda i:sum(nodes[i]),reverse=True):
        possible=live(nodes[i],e)
        if len(possible)==1:
            values[i]=0;terminal[i]=possible[0];continue
        candidates=[]
        for gate,branches in enumerate(actions[i]):
            successors=set(branches.values())
            assert all(j==i or sum(nodes[j])>sum(nodes[i]) for j in successors)
            if i in successors or any(j not in values for j in successors):continue
            candidates.append((1+max(values[j] for j in successors),gate))
        if candidates:
            v,g=min(candidates);values[i]=v;choices[i]=g
    assert len(values)==len(nodes), 'A full-mask binary query model should be solvable'
    certificate={'m':m,'e':e,'worlds':worlds,'root':0,'nodes':[
        {'costs':s,'value':values[i],'gate':choices.get(i),'terminal_mask':terminal.get(i),
         'branches':actions[i]} for i,s in enumerate(nodes)]}
    return certificate

def replay(cert,extra_errors=0):
    m,e=cert['m'],cert['e'];worlds=cert['worlds'];nodes=cert['nodes']
    counts=Counter();lengths=Counter();examples={};total_nodes=0
    def walk(world_id,i,used,history,bound):
        nonlocal total_nodes
        total_nodes+=1;n=nodes[i]
        if n['terminal_mask'] is not None:
            verdict='CORRECT' if n['terminal_mask']==world_id else 'WRONG'
            counts[verdict]+=1;lengths[len(history)]+=1
            examples.setdefault(verdict,{'truth':worlds[world_id],'inferred':worlds[n['terminal_mask']],
              'errors':used,'macros':len(history),'history':history})
            return
        gate=n['gate']
        for response in RESPONSES:
            cost=sum(r!=worlds[world_id][gate] for r in response)
            if used+cost>bound:continue
            key=''.join(map(str,response));nxt=n['branches'][gate].get(key)
            if nxt is None:
                counts['UNRESOLVED_OUTSIDE_DECLARED_MODEL']+=1;continue
            # The saved winning policy decreases its value at every admitted branch.
            assert nodes[nxt]['value']<n['value']
            walk(world_id,nxt,used+cost,history+[[gate,key]],bound)
    for w in range(len(worlds)):walk(w,0,0,[],e+extra_errors)
    return {'declared_e':e,'actual_bound':e+extra_errors,'terminal_counts':dict(counts),
       'macro_count_distribution':dict(sorted(lengths.items())),'visited_prefixes':total_nodes,
       'examples':examples,'scope':'All truth-consistent response words that terminate at the policy stopping rule; no fictitious error positions after termination.'}

def check_source_macros():
    source=HERE/'source_inputs'
    if not source.exists():raise RuntimeError('Pinned public source inputs are required')
    contract=json.loads((source/'source_token_contract.json').read_text())
    spec=json.loads((source/'source_prior_seed_spec.json').read_text())
    loader=importlib.util.spec_from_file_location('pinned_source',source/'source_causal_history.py')
    module=importlib.util.module_from_spec(loader);loader.loader.exec_module(module)
    keys,_,actions,step=module.parse(contract)
    names={a[0]:i for i,a in enumerate(actions)}
    mets=[r['key'] for r in contract['resources'] if r['role']=='metabolite_count']
    cats=[r['key'] for r in contract['resources'] if r['role']=='asserted_active_catalytic_role']
    pairs=[];seen=set()
    for r in contract['reactions']:
        if r['id'] in seen:continue
        rev=next(s for s in contract['reactions'] if s['id']==r['reverse_event'])
        assert rev['reverse_event']==r['id'] and r['inputs']==rev['outputs'] and r['outputs']==rev['inputs']
        assert r['active_catalysts']==rev['active_catalysts']
        pairs.append((r,rev));seen.update((r['id'],rev['id']))
    seeds=[]
    for row in spec['seeds']:
        x={k:row['overrides'].get(k,row['metabolite_default']) for k in mets}
        if row['id']=='recycling_seed':x['H_c']+=1;x['LACT_c']+=1
        seeds.append((row['id']+('_prepared' if row['id']=='recycling_seed' else ''),x))
    checked=0;details=[]
    for label,x in seeds:
        for b in product((0,1),repeat=3):
            joined={**x,**dict(zip(cats,b))};state=tuple(joined[k] for k in keys)
            for first,second in pairs:
                if not all(x[k]>=n for k,n in first['inputs'].items()):first,second=second,first
                assert all(x[k]>=n for k,n in first['inputs'].items())
                s1,y=step(state,names[first['id']]);s2,z=step(y,names[second['id']])
                cat=first['active_catalysts'][0];expected='PASS' if joined[cat] else 'BLOCK'
                assert (s1,s2)==(expected,expected) and z==state
                checked+=1
        details.append({'seed':label,'material':x})
    # Gate failure is an action/model fault, not a corrupt status bit.
    x=seeds[0][1];joined={**x,**{k:1 for k in cats}};initial=tuple(joined[k] for k in keys)
    first,second=pairs[0];s1,y=step(initial,names[first['id']]);cat=first['active_catalysts'][0]
    changing=dict(zip(keys,y));changing[cat]=0
    s2,z=step(tuple(changing[k] for k in keys),names[second['id']])
    failed_material=any(z[keys.index(k)]!=initial[keys.index(k)] for k in mets)
    assert s1=='PASS' and s2=='BLOCK' and failed_material
    return {'checked_seed_mask_pair_cases':checked,'all_material_returns_and_repeated_truth_bits':True,
            'seed_details':details,'gate_change_counterexample':{'statuses':[s1,s2],'material_return_failed':failed_material},
            'input_sha256':{p.name:sha(p) for p in sorted(source.iterdir()) if p.is_file()}}

def main():
    cfg=json.loads(SPEC.read_text());out=[];certdir=HERE/'certificates';certdir.mkdir(exist_ok=True)
    for case in cfg['cases']:
        m,e=case['m'],case['e'];started=time.perf_counter();c=solve(m,e,cfg['method']['state_cap'])
        p=certdir/f'm{m}_e{e}.json';p.write_text(json.dumps(c,separators=(',',':'))+'\n')
        traces=replay(c);assert set(traces['terminal_counts'])=={'CORRECT'}
        actual=c['nodes'][0]['value'];expected=m if e==0 else m+1 if e==1 else 2*m+1
        assert actual==expected,(m,e,actual,expected)
        row={'m':m,'e':e,'belief_states':len(c['nodes']),'optimal_worst_case_macros':actual,
             'optimal_worst_case_commands':2*actual,'uniform_fixed_repetition_commands':2*m*(e+1),
             'policy_replay':traces,'certificate':str(p.relative_to(HERE)),'certificate_sha256':sha(p),
             'elapsed_seconds':time.perf_counter()-started}
        if m==3 and e==1:row['one_beyond_error_budget']=replay(c,1)
        out.append(row)
        print(json.dumps({k:row[k] for k in ['m','e','belief_states','optimal_worst_case_macros','elapsed_seconds']}),flush=True)
    result={'schema':'closed_macro_results.v1','spec_sha256':sha(SPEC),'code_sha256':sha(Path(__file__)),
            'source_macro_checks':check_source_macros(),'cases':out,
            'status':'ALL_DECLARED_CASES_COMPLETE','scope':'Optimal only within two-command restoring macros and bounded report flips; not arbitrary interleaved primitive commands or faulting physical processes.'}
    (HERE/'RESULTS.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'status':result['status'],'source_macro_checks':result['source_macro_checks']['checked_seed_mask_pair_cases']}))

if __name__=='__main__':main()
