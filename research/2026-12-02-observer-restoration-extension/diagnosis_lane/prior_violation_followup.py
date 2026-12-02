"""Outcome-aware followup: challenge the prior with every excluded true mask."""
from pathlib import Path
import hashlib,json

P=Path(__file__).resolve().parent

def main():
    cfg=json.loads((P/'PRIOR_VIOLATION_FOLLOWUP.json').read_text())
    source=json.loads((P/'inputs/source_token_contract.json').read_text())
    result=json.loads((P/'RESTRICTED_CONTEXT_RESULTS.json').read_text())
    chem=result['metabolite_order'];gates=result['gate_order'];actions=source['reactions']
    def execute(x,m,a):
        r=actions[a];context=dict(zip(gates,map(int,format(m,'03b'))));y=x.copy()
        if not all(context[k] for k in r['active_catalysts']) or not all(x[k]>=v for k,v in r['inputs'].items()):
            return 0,y
        for k,v in r['inputs'].items():y[k]-=v
        for k,v in r['outputs'].items():y[k]+=v
        return 1,y
    rows=[];prior=sum(1<<m for m in cfg['prior'])
    for s in cfg['seeds']:
        data=result['seeds'][s];index={tuple(v):i for i,v in enumerate(data['material_states'])}
        start=dict(zip(chem,data['initial_inventory']))
        for true in cfg['true_contexts']:
            x=start.copy();possible=prior;trace=[]
            while not(x==start and possible.bit_count()==1):
                a=data['policy_by_inventory'][index[tuple(x[k] for k in chem)]][possible]
                status,y=execute(x,true,a)
                possible=sum(1<<m for m in range(8) if possible&(1<<m) and execute(x,m,a)[0]==status)
                assert possible
                trace.append({'action':a,'status':status});x=y
            guess=possible.bit_length()-1
            rows.append({'seed':s,'admitted_prior':cfg['prior'],'true_context':true,'true_context_admitted':true in cfg['prior'],
                         'returned_context':guess,'correct':guess==true,'material_restored':x==start,'trace':trace})
    summary={'cases':len(rows),'in_prior_correct':sum(r['correct'] and r['true_context_admitted'] for r in rows),
             'out_of_prior_wrong':sum(not r['correct'] and not r['true_context_admitted'] for r in rows),
             'material_restored':sum(r['material_restored'] for r in rows)}
    assert summary=={'cases':16,'in_prior_correct':4,'out_of_prior_wrong':12,'material_restored':16}
    out={'schema':'prior_violation_results.v1','specification_sha256':hashlib.sha256((P/'PRIOR_VIOLATION_FOLLOWUP.json').read_bytes()).hexdigest(),
         'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'summary':summary,'rows':rows,
         'meaning':'Material restoration and conditional certainty can both hold while a supplied prior is false. This is not a failure of the in-prior theorem.'}
    (P/'PRIOR_VIOLATION_RESULTS.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(summary))

if __name__=='__main__':main()
