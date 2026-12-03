"""Targeted review of the producer validator, distinct from independent replay."""
from pathlib import Path
from copy import deepcopy
import hashlib
import importlib.util
import json

HERE = Path(__file__).resolve().parent
LANE = HERE.parent / 'record_lane'
path = LANE / 'closed_probe.py'
loader = importlib.util.spec_from_file_location('reviewed_contract_validator', path)
module = importlib.util.module_from_spec(loader)
loader.loader.exec_module(module)
base = json.loads((LANE / 'source_cache/source_token_contract.json').read_text())
module.load_model(deepcopy(base))
cases = {}


def check(name, mutate):
    x = deepcopy(base)
    mutate(x)
    try:
        module.load_model(x)
    except ValueError as error:
        cases[name] = {'rejected': True, 'reason': str(error)}
    else:
        raise AssertionError('Malformed model accepted: ' + name)


check('missing_reverse', lambda x: x['reactions'][0].update(reverse_event='absent'))
check('nonreciprocal_reverse', lambda x: x['reactions'][1].update(reverse_event=x['reactions'][2]['id']))
check('duplicate_gate_across_pairs', lambda x: [x['reactions'][i].update(active_catalysts=['active_LDH']) for i in (2, 3)])
check('unequal_inverse', lambda x: x['reactions'][0]['inputs'].update(H_c=2))
check('reverse_gate_mismatch', lambda x: x['reactions'][1].update(active_catalysts=['active_GAPDH']))
check('unknown_gate', lambda x: x['reactions'][0].update(active_catalysts=['unknown']))
check('noninteger_stoichiometry', lambda x: x['reactions'][0]['inputs'].update(H_c=1.5))
check('duplicate_reaction_id', lambda x: x['reactions'][1].update(id=x['reactions'][0]['id']))
check('self_reverse', lambda x: x['reactions'][0].update(reverse_event=x['reactions'][0]['id']))
result = {'validator_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
          'valid_source_accepted': True, 'mutations': cases,
          'scope': 'Reviewer supplied mutations call the actual validator under test. Numerical replication is separate and imports no producer functions.'}
(HERE / 'RECORD_VALIDATOR_REVIEW.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
