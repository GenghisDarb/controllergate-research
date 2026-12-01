"""Reconstruct the saved finite reaction model; account for origin information.

Exploratory extension of a known witness, not a new blind experiment.
No network, nonstandard dependency, kinetic clock or thermodynamic model.
"""
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
import hashlib
import importlib.util
import json
import math

ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def entropy(labels):
    n = len(labels)
    return -sum((count/n)*math.log2(count/n) for count in Counter(labels).values())


def conditional_entropy(origins, records):
    # Compute independently by grouping records, rather than subtracting joint H.
    groups = defaultdict(list)
    for origin, record in zip(origins, records):
        groups[record].append(origin)
    return sum(len(group)/len(origins)*entropy(group) for group in groups.values())


def main():
    manifest = json.loads((ROOT/'SOURCE_MANIFEST_SUBSET.json').read_text())
    local_names = {
        'causal/model/token_contract.json': 'source_token_contract.json',
        'causal/model/prior_seed_spec.json': 'source_prior_seed_spec.json',
        'causal/causal_history.py': 'source_causal_history.py',
        'causal/FOLLOWUP_RESULTS.json': 'source_followup_results.json',
        'causal/derive_witnesses.py': 'source_derive_witnesses.py',
    }
    verified = []
    for entry in manifest['files']:
        path = ROOT/local_names[entry['path']]
        assert path.stat().st_size == entry['bytes'], str(path)
        assert digest(path) == entry['sha256'], str(path)
        verified.append(entry['path'])

    contract = json.loads((ROOT/'source_token_contract.json').read_text())
    prior = json.loads((ROOT/'source_prior_seed_spec.json').read_text())
    archived_witness = json.loads((ROOT/'source_followup_results.json').read_text())
    resources = contract['resources']
    keys = [row['key'] for row in resources]
    reactions = {row['id']: row for row in contract['reactions']}

    # Independent dictionary implementation: do not use archived transition logic.
    def command(state, event):
        quantities = dict(zip(keys, state))
        reaction = reactions[event]
        if not all(quantities[key] >= count for key, count in reaction['inputs'].items()):
            return 'BLOCK', state
        if not all(quantities[key] >= 1 for key in reaction['active_catalysts']):
            return 'BLOCK', state
        following = quantities.copy()
        for key, count in reaction['inputs'].items():
            following[key] -= count
        for key, count in reaction['outputs'].items():
            following[key] += count
        return 'PASS', tuple(following[key] for key in keys)

    # Load the archived implementation only for a separate parity check.
    spec = importlib.util.spec_from_file_location('archived_causal_history', ROOT/'source_causal_history.py')
    archived = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(archived)
    old_keys, _, old_actions, old_step = archived.parse(contract)
    assert old_keys == keys
    old_ids = [action[0] for action in old_actions]

    graphs = {}
    comparisons = 0
    for seed in prior['seeds']:
        initial = tuple(seed['overrides'].get(row['key'], seed['metabolite_default']
                          if row['role'] == 'metabolite_count' else seed['catalyst_default'])
                        for row in resources)
        states_seen = {initial}
        pending = deque([initial])
        edges = set()
        while pending:
            state = pending.popleft()
            for event in reactions:
                status, successor = command(state, event)
                if status == 'PASS':
                    edges.add((state, event, successor))
                    if successor not in states_seen:
                        states_seen.add(successor)
                        pending.append(successor)
                if len(states_seen) > 10000:
                    raise RuntimeError('State cap exceeded')
        states = sorted(states_seen)
        archived_states, archived_edges = archived.reachable(old_step, initial, len(old_ids), 10000)
        assert states == archived_states
        assert len(edges) == len(archived_edges)
        injective = {}
        for event in reactions:
            images = []
            for state in states:
                outcome = command(state, event)
                assert outcome == old_step(state, old_ids.index(event))
                comparisons += 1
                images.append(outcome)
            injective[event] = len(set(images)) == len(states)
            assert injective[event]
        graphs[seed['id']] = {
            'initial_state': initial, 'states': states,
            'state_count': len(states), 'enabled_edges': len(edges),
            'state_plus_status_injective_by_command': injective,
        }

    assert [(g['state_count'], g['enabled_edges']) for g in graphs.values()] == [(18, 58), (6, 10)]
    states = graphs['recycling_seed']['states']
    ids = {state: i for i, state in enumerate(states)}
    lactate = keys.index('LACT_e')
    origin_ids = [i for i, state in enumerate(states) if state[lactate] == 0]
    event = 'R-HSA-71849'
    rows = []
    for origin in origin_ids:
        status, successor = command(states[origin], event)
        rows.append({'before_id': origin, 'after_id': ids[successor], 'status': status,
                     'before_state': states[origin], 'after_state': successor,
                     'external_lactate_after': successor[lactate]})

    saved = archived_witness['initial_identification_impossibility']['certificate'][0]
    saved_rows = next(row for row in saved['actions'] if row['event'] == event)['outcomes'][0]['transitions']
    assert [{'before_id': row['before_id'], 'after_id': row['after_id'], 'status': row['status']}
            for row in rows] == saved_rows

    channels = {
        'full_successor_X1': [row['after_id'] for row in rows],
        'status_R': [row['status'] for row in rows],
        'external_lactate_Y': [row['external_lactate_after'] for row in rows],
        'X1_and_R': [(row['after_id'], row['status']) for row in rows],
        'Y_and_R': [(row['external_lactate_after'], row['status']) for row in rows],
    }
    scores = {}
    for name, labels in channels.items():
        h_cond = conditional_entropy(origin_ids, labels)
        assert abs(h_cond - (entropy(origin_ids)-entropy(labels))) < 1e-12
        scores[name] = {
            'record_entropy_bits': entropy(labels),
            'origin_conditional_entropy_bits': h_cond,
            'origin_mutual_information_bits': entropy(origin_ids)-h_cond,
            'number_of_distinct_records': len(set(labels)),
        }
    conditional_status = conditional_entropy(channels['status_R'], channels['full_successor_X1'])
    assert abs(scores['full_successor_X1']['origin_conditional_entropy_bits'] - float(Fraction(4, 5))) < 1e-12
    assert scores['X1_and_R']['origin_conditional_entropy_bits'] == 0
    assert scores['Y_and_R']['origin_conditional_entropy_bits'] > 0
    assert abs(conditional_status - .8) < 1e-12
    report = {
        'schema': 'controllergate_origin_entropy_extension.v1',
        'executed_utc': datetime.now(timezone.utc).isoformat(),
        'evidence_type': 'Fresh exact-state reconstruction and Shannon calculation; exploratory extension of a previously selected witness',
        'source_commit': manifest['commit'],
        'source_files_hash_verified_against_pinned_manifest': verified,
        'source_function_transition_parity_count': comparisons,
        'resource_order': keys,
        'reconstructed_graphs': graphs,
        'selected_event': {'id': event, 'title': reactions[event]['title'],
                           'inputs': reactions[event]['inputs'], 'outputs': reactions[event]['outputs']},
        'assumed_prior': 'Uniform over the five reconstructed states with external lactate zero; not inferred from biological frequencies',
        'rows': rows,
        'entropy_of_origin_bits': entropy(origin_ids),
        'channels': scores,
        'H_status_given_full_successor_bits': conditional_status,
        'lost_origin_information_without_status_bits_exact': '4/5',
        'scope': [
            'Untimed deterministic finite reaction-command model; all three catalysts fixed active',
            'The command changes the model state; a passive repeated read does not',
            'Full successor plus status identifies the previous full state for each fixed command',
            'Status alone and the external-lactate readout plus status do not identify all five origins in one step',
            'No claim of thermodynamic entropy production, heat, work, black-hole formation, physical time or quantum gravity',
            'No claim that these Shannon values are empirical biological probabilities',
            'No unique fourteen-layer selection; known information theory applied to a project-specific witness',
        ],
        'extension_script_sha256': digest(Path(__file__)),
    }
    (ROOT/'ENTROPY_EXTENSION_RESULTS.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({'graphs': {key: [g['state_count'], g['enabled_edges']] for key, g in graphs.items()},
                      'source_parity_transitions': comparisons,
                      'H_origin_bits': report['entropy_of_origin_bits'],
                      'channels': scores, 'H_status_given_successor_bits': conditional_status}, indent=2))


if __name__ == '__main__':
    main()
