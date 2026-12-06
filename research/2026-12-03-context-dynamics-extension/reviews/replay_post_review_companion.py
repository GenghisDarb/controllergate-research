"""Post-review successful-pair companion to the changing-context illustration.

Standard-library-only independent interpreter. No producer imports or execution.
Writes only reviews/POST_REVIEW_COMPANION_WITNESS.json. The six-command example
was proposed and first replayed during cross-review, after the frozen primary
study and its failed-witness correction; it is not a preregistered result.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent/'changing_context_lane'
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

source_names = ['FROZEN_SPEC.json','RESULTS.json','changing_context.py',
                'verify_changing_context.py','WITNESSES.json','WITNESS_CORRECTION.json',
                'INDEPENDENT_VERIFICATION.json','inputs/source_token_contract.json',
                'inputs/source_prior_seed_spec.json']
before = {name:sha(SOURCE/name) for name in source_names}
contract = json.loads((SOURCE/'inputs/source_token_contract.json').read_text())
seed_spec = json.loads((SOURCE/'inputs/source_prior_seed_spec.json').read_text())
spec = json.loads((SOURCE/'FROZEN_SPEC.json').read_text())
correction = json.loads((SOURCE/'WITNESS_CORRECTION.json').read_text())
primary_verification = json.loads((SOURCE/'INDEPENDENT_VERIFICATION.json').read_text())
gates = spec['mask_order']
assert gates == ['active_LDH','active_BSG_MCT','active_GAPDH']
materials = [r['key'] for r in contract['resources'] if r['role']=='metabolite_count']
seed = next(row for row in seed_spec['seeds'] if row['id']=='all_metabolites_one')
initial = {k:seed['overrides'].get(k,seed['metabolite_default']) for k in materials}
assert all(v==1 for v in initial.values())
reactions = contract['reactions']
by_id = {r['id']:r for r in reactions}

material = initial.copy()
effective = [1,1,0]
desired = effective.copy()
held = set()
epoch = 0
timeline = []
states = [effective.copy()]
statuses = []
pair_results = []

def event(kind, boundary, **fields):
    timeline.append({'sequence_number':len(timeline),'kind':kind,'boundary':boundary,
                     'effective_context':effective.copy(),'requested_context':desired.copy(),
                     'held_gate_indices':sorted(held),'epoch':epoch,
                     'material':material.copy(),**fields})

def request(boundary, gate):
    global epoch
    desired[gate] = 1-desired[gate]
    deferred = gate in held
    if not deferred:
        effective[gate] = desired[gate]
        epoch += 1
        states.append(effective.copy())
    event('permission_change_request',boundary,gate_index=gate,gate=gates[gate],
          requested_value=desired[gate],deferred=deferred)

def execute(reaction,boundary):
    gate = gates.index(reaction['active_catalysts'][0])
    inputs_available = all(material[k]>=v for k,v in reaction['inputs'].items())
    passed = bool(effective[gate] and inputs_available)
    if passed:
        for k,v in reaction['inputs'].items():
            material[k] -= v
        for k,v in reaction['outputs'].items():
            material[k] += v
    statuses.append(int(passed))
    event('primitive_command',boundary,reaction_id=reaction['id'],gate_index=gate,
          input_resources_available=inputs_available,status='PASS' if passed else 'BLOCK',
          complete_initial_material_restored=material==initial)

event('start',0)
for gate in range(3):
    # Source order identifies each forward command and its exact named reverse.
    first = next(r for r in reactions if r['active_catalysts']==[gates[gate]])
    second = by_id[first['reverse_event']]
    assert second['reverse_event']==first['id']
    assert first['inputs']==second['outputs'] and first['outputs']==second['inputs']
    assert second['active_catalysts']==first['active_catalysts']
    assert all(material[k]>=v for k,v in first['inputs'].items())
    start_material = material.copy()
    held.add(gate)
    acquired_value = effective[gate]
    event('pair_acquisition',2*gate,gate_index=gate,gate=gates[gate],
          acquired_value=acquired_value,decoder_receives_value=False)
    if gate == 1:
        # Explicit same-boundary order: acquire MCT first, then change the
        # already-read LDH gate, then the still-unread GAPDH gate.
        request(2,0)
        request(2,2)
    execute(first,2*gate)
    execute(second,2*gate+1)
    pair_statuses = statuses[-2:]
    assert material==start_material==initial
    assert pair_statuses==[acquired_value,acquired_value]==[1,1]
    pair_results.append({'gate_index':gate,'gate':gates[gate],
                         'acquired_value_ground_truth':acquired_value,
                         'observed_status_bits':pair_statuses.copy(),
                         'material_before':start_material,'material_after':material.copy(),
                         'material_restored':True})
    held.remove(gate)
    if effective[gate]!=desired[gate]:
        effective[gate]=desired[gate]
        epoch+=1
        states.append(effective.copy())
    event('pair_release',2*gate+1,gate_index=gate,gate=gates[gate])

# Decode from command statuses alone. Ground-truth masks and snapshots are used
# only by this verifier to test whether the assembled tuple ever existed.
assert all(statuses[2*j]==statuses[2*j+1] for j in range(3))
decoded = [statuses[2*j] for j in range(3)]
assert states==[[1,1,0],[0,1,0],[0,1,1]]
assert statuses==[1]*6 and decoded==[1,1,1]
assert decoded not in states and material==initial
assert held==set()
event('report',6,decoded_context=decoded.copy(),decoded_context_ever_existed=False)
assert {name:sha(SOURCE/name) for name in source_names}==before

out = {
    'schema':'post_review_companion_witness.v1',
    'created_utc':datetime.now(timezone.utc).isoformat(),
    'status':'PASS',
    'baseline_commit':spec['source_baseline'],
    'study_status':'Declared follow-up illustration after the frozen primary study; not part of its single-toggle enumeration or case counts.',
    'chronology':[
        {'event':'primary_specification_frozen','utc':spec['created_utc']},
        {'event':'original_illustrative_witness_failure_and_correction_recorded','utc':correction['created_utc']},
        {'event':'primary_independent_verification','utc':primary_verification['verified_utc']},
        {'event':'complementary_witness_derived_and_first_six_step_replay','phase':'During subsequent cross-review, before writing this executable.'},
        {'event':'portable_independent_replay_written_and_executed','phase':'After parent request to preserve the supplemental witness as a separate follow-up.'}
    ],
    'independence':'No producer imports or execution. Source dictionaries are interpreted directly; all command outcomes and materials are recomputed.',
    'input_sha256':before,
    'review_script_sha256':sha(Path(__file__)),
    'mask_order':gates,'material_order':materials,
    'seed':'all_metabolites_one','initial_material':initial,
    'initial_context':[1,1,0],
    'requests':[{'boundary':2,'order':0,'gate_index':0,'change':'1 to 0'},
                {'boundary':2,'order':1,'gate_index':2,'change':'0 to 1'}],
    'boundary_semantics':'At boundary2 MCT is reserved before either request; LDH has been released and GAPDH not yet acquired. Both requests concern unheld gates and apply in listed order.',
    'observations_available_to_decoder':'Only reaction identity and the six PASS/BLOCK statuses; acquired gate values and effective masks are verifier ground truth.',
    'observed_status_bits':statuses,
    'effective_context_sequence':states,
    'decoded_context':decoded,'decoded_context_ever_existed':False,
    'matches_initial_context':decoded==[1,1,0],
    'matches_current_context_at_report':decoded==effective,
    'final_context':effective,'final_epoch':epoch,
    'material_restored':material==initial,'final_material':material,
    'successful_primitive_commands':sum(statuses),'complete_pairs':pair_results,
    'timeline':timeline,
    'conclusion':'Three nontrivial successful material-return cycles can yield individually correct local observations whose combined context never existed globally.',
    'limits':['Sequential logical schedule, not a concurrent system implementation or physical experiment',
              'Exact actions, known material, correct statuses and controlled permission updates',
              'No change to the frozen primary design, results, original counterexample, or its failed pre-review history']
}
(HERE/'POST_REVIEW_COMPANION_WITNESS.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'status':out['status'],'context_sequence':states,'decoded':decoded,
                  'successful_commands':sum(statuses),'material_restored':material==initial,
                  'timeline_events':len(timeline),'source_files_unchanged':True},indent=2))
