"""Exact restoring diagnosis over every restricted set of fixed contexts.

State and transition declarations are pinned inputs. No new biological dynamics
or empirical prior distribution is inferred. The AND/OR fixed point, rather
than a chosen search horizon, classifies the complete finite belief domain.
"""
from collections import Counter, deque
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json

HERE=Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load():
    contract=json.loads((HERE/'inputs/source_token_contract.json').read_text())
    spec=json.loads((HERE/'inputs/source_prior_seed_spec.json').read_text())
    names=[x['key'] for x in contract['resources'] if x['role']=='metabolite_count']
    gates=[x['key'] for x in contract['resources'] if x['role']=='asserted_active_catalytic_role']
    actions=[]
    for r in contract['reactions']:
        before=tuple(r['inputs'].get(k,0) for k in names)
        delta=tuple(r['outputs'].get(k,0)-r['inputs'].get(k,0) for k in names)
        g=gates.index(r['active_catalysts'][0])
        actions.append((r['id'],before,delta,g,r['reverse_event']))
    seeds={r['id']:tuple(r['overrides'].get(k,r['metabolite_default']) for k in names) for r in spec['seeds']}
    return names,gates,actions,seeds


def enabled(x,a):
    return all(p>=q for p,q in zip(x,a[1]))


def step(x,mask,a):
    if not ((mask>>(2-a[3]))&1) or not enabled(x,a):
        return 0,x
    return 1,tuple(p+d for p,d in zip(x,a[2]))


def material_graph(initial,actions):
    states=[initial];lookup={initial:0};queue=deque([initial])
    while queue:
        x=queue.popleft()
        for a in actions:
            status,y=step(x,7,a)
            if y not in lookup:
                lookup[y]=len(states);states.append(y);queue.append(y)
                if len(states)>10000:raise RuntimeError('Frozen graph cap exceeded')
    return states,lookup


def successor_table(states,lookup,actions):
    edges=[]
    for x in states:
        rows=[]
        for a in actions:
            on=sum(1<<m for m in range(8) if step(x,m,a)[0])
            y=tuple(p+d for p,d in zip(x,a[2])) if on else x
            rows.append((on,lookup[y] if on else lookup[x]))
        edges.append(rows)
    return edges


def successors(edges,inventory,possibilities,action):
    on,target=edges[inventory][action]
    yes=possibilities&on;no=possibilities&(~on&255)
    return tuple(v for v in ((1,target*256+yes) if yes else None,
                             (0,inventory*256+no) if no else None) if v is not None)


def solve(states,edges):
    n=len(states)*256;rank=[None]*n;policy=[None]*n
    for m in range(8):rank[1<<m]=0
    rounds=[];level=1
    while True:
        added=[]
        for xi in range(len(states)):
            for b in range(1,256):
                node=xi*256+b
                if rank[node] is not None:continue
                for a in range(6):
                    su=successors(edges,xi,b,a)
                    rr=[rank[j] for _,j in su]
                    if all(v is not None for v in rr):
                        cost=1+max(rr)
                        # Synchronous least-fixpoint rounds are minimal horizons.
                        assert cost==level
                        added.append((node,a));break
        if not added:break
        for node,a in added:rank[node]=level;policy[node]=a
        rounds.append({'horizon':level,'new_winning_beliefs':len(added)})
        level+=1
    return rank,policy,rounds


def context_equivalence(states,lookup,actions):
    # Independent algorithmic view: refine the deterministic Mealy machine
    # states (material, fixed mask) by all possible future status words.
    nodes=[(xi,m) for xi in range(len(states)) for m in range(8)]
    colors=[0]*len(nodes);rounds=0
    while True:
        signatures=[]
        for xi,m in nodes:
            sig=[]
            for a in actions:
                status,y=step(states[xi],m,a)
                sig.append((status,colors[lookup[y]*8+m]))
            signatures.append(tuple(sig))
        ids={};new=[]
        for sig in signatures:
            if sig not in ids:ids[sig]=len(ids)
            new.append(ids[sig])
        rounds+=1
        if new==colors:break
        colors=new
    groups={}
    for m in range(8):groups.setdefault(colors[m],[]).append(m)
    return list(groups.values()),rounds


def replay(initial,b,rank,policy,states,lookup,actions):
    traces=[]
    for mask in range(8):
        if not b&(1<<mask):continue
        x=initial;belief=b;aa=[];ss=[]
        while not (x==initial and belief.bit_count()==1):
            node=lookup[x]*256+belief;oldrank=rank[node]
            assert oldrank is not None and oldrank>0
            a=policy[node];status,y=step(x,mask,actions[a])
            newbelief=sum(1<<m for m in range(8) if belief&(1<<m) and step(x,m,actions[a])[0]==status)
            assert newbelief&(1<<mask)
            x=y;belief=newbelief;aa.append(a);ss.append(status)
            assert rank[lookup[x]*256+belief]<oldrank
        assert belief==1<<mask and x==initial
        traces.append({'mask':mask,'commands':aa,'statuses':ss,'length':len(aa)})
    assert max(t['length'] for t in traces)==rank[b]
    return traces


def main():
    names,gates,actions,seeds=load();results={};trace_count=0
    for seed,initial in seeds.items():
        states,lookup=material_graph(initial,actions);edges=successor_table(states,lookup,actions)
        rank,policy,rounds=solve(states,edges)
        classes,refine_rounds=context_equivalence(states,lookup,actions)
        priors=[]
        for b in range(1,256):
            theorem_predict=all(sum(bool(b&(1<<m)) for m in c)<=1 for c in classes)
            assert (rank[b] is not None)==theorem_predict
            traces=replay(initial,b,rank,policy,states,lookup,actions) if rank[b] is not None else []
            trace_count+=len(traces)
            priors.append({'prior_bitset':b,'masks':[m for m in range(8) if b&(1<<m)],
                           'minimum_worst_case_commands':rank[b],'traces':traces})
        summary={'material_states':len(states),'belief_states':len(states)*255,
                 'winning_belief_states':sum(v is not None for v in rank),
                 'losing_belief_states':sum(v is None for i,v in enumerate(rank) if i%256),
                 'winning_initial_priors':sum(rank[b] is not None for b in range(1,256)),
                 'losing_initial_priors':sum(rank[b] is None for b in range(1,256)),
                 'minimum_worst_case_cost_distribution':dict(sorted(Counter(rank[b] for b in range(1,256) if rank[b] is not None).items())),
                 'initial_context_equivalence_classes':classes,'partition_refinement_rounds':refine_rounds,
                 'fixed_point_rounds':rounds}
        results[seed]={'initial_inventory':list(initial),'material_states':[list(x) for x in states],
                       'summary':summary,'rank_by_inventory':[rank[i*256:(i+1)*256] for i in range(len(states))],
                       'policy_by_inventory':[policy[i*256:(i+1)*256] for i in range(len(states))],
                       'initial_priors':priors}
    assert results['all_metabolites_one']['rank_by_inventory'][0][255]==6
    assert results['recycling_seed']['rank_by_inventory'][0][255] is None
    assert all(results[s]['rank_by_inventory'][0][1<<m]==0 for s in seeds for m in range(8))
    result={'schema':'restricted_context_restoring_results.v1','executed_utc':datetime.now(timezone.utc).isoformat(),
            'specification_sha256':sha(HERE/'FROZEN_SPECIFICATION.json'),'producer_sha256':sha(Path(__file__)),
            'input_sha256':{n:sha(HERE/'inputs'/n) for n in ['source_token_contract.json','source_prior_seed_spec.json']},
            'metabolite_order':names,'gate_order':gates,'mask_encoding':'binary digits in gate_order, e.g.001=only GAPDH on',
            'action_order':[a[0] for a in actions],'all_priors_tested':510,'winning_trace_replays':trace_count,'seeds':results}
    (HERE/'RESTRICTED_CONTEXT_RESULTS.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
    summary={'winning_trace_replays':trace_count,'seeds':{k:v['summary'] for k,v in results.items()},
             'selected_cases':{s:{str(b):results[s]['initial_priors'][b-1] for b in [255,170,160,10,129,163]} for s in seeds}}
    (HERE/'RESULT_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
