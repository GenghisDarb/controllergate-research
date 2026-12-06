"""Closed material-state diagnosis in the pinned six-reaction model.

No physical kinetics, energy or biological frequencies are inferred.
Specification and source hashes are retained with every execution.
"""
from collections import Counter, deque
from datetime import datetime, timezone
from fractions import Fraction
from itertools import product, combinations_with_replacement
from pathlib import Path
import hashlib
import importlib.util
import json
import math

HERE = Path(__file__).resolve().parent
INPUTS = HERE / 'source_cache'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_model(contract=None):
    if contract is None:
        contract = json.loads((INPUTS / 'source_token_contract.json').read_text())
    reactions = {r['id']: r for r in contract['reactions']}
    if len(reactions) != len(contract['reactions']):
        raise ValueError('Reaction identifiers must be unique')
    metabolites = [r['key'] for r in contract['resources'] if r['role'] == 'metabolite_count']
    catalysts = [r['key'] for r in contract['resources'] if r['role'] == 'asserted_active_catalytic_role']
    if len(set(metabolites + catalysts)) != len(contract['resources']):
        raise ValueError('Resource identifiers and roles must be distinct and complete')
    for r in contract['reactions']:
        if len(r['active_catalysts']) != 1 or r['active_catalysts'][0] not in catalysts:
            raise ValueError('Every reaction must have one declared catalyst gate')
        for side in ('inputs', 'outputs'):
            if any(k not in metabolites or type(v) is not int or v <= 0 for k, v in r[side].items()):
                raise ValueError('Stoichiometry requires positive integer metabolite coefficients')
    pairs, used = [], set()
    for r in contract['reactions']:
        if r['id'] in used:
            continue
        inverse = reactions.get(r['reverse_event'])
        if inverse is None:
            raise ValueError('Missing declared reverse reaction')
        if inverse['reverse_event'] != r['id'] or inverse['id'] == r['id']:
            raise ValueError('Reverse links must be reciprocal and distinct')
        if r['inputs'] != inverse['outputs'] or r['outputs'] != inverse['inputs']:
            raise ValueError('Paired reaction stoichiometries must be exact inverses')
        if r['active_catalysts'] != inverse['active_catalysts']:
            raise ValueError('Both directions must share the same catalyst gate')
        pairs.append((r, inverse))
        used.update((r['id'], inverse['id']))
    if len(pairs) != len(catalysts) or {r['active_catalysts'][0] for r, _ in pairs} != set(catalysts):
        raise ValueError('Independent pairs require a bijection to catalyst gates')
    assert len(pairs) == len(catalysts) == 3
    return contract, reactions, metabolites, catalysts, pairs


def eligible(material, reaction):
    return all(material[k] >= v for k, v in reaction['inputs'].items())


def transition(material, mask, reaction):
    out = dict(material)
    if not eligible(material, reaction) or not all(mask[k] for k in reaction['active_catalysts']):
        return 'BLOCK', out
    for k, v in reaction['inputs'].items():
        out[k] -= v
    for k, v in reaction['outputs'].items():
        out[k] += v
    assert min(out.values()) >= 0
    return 'PASS', out


def protocol_plan(material, pairs):
    plan, missing = [], []
    for first, second in pairs:
        if eligible(material, first):
            plan.append((first, second))
        elif eligible(material, second):
            plan.append((second, first))
        else:
            missing.append(first['active_catalysts'][0])
    return plan, missing


def run_protocol(initial, mask, pairs, adaptive=True, mutation=None):
    plan, missing = protocol_plan(initial, pairs)
    if missing:
        return {'verdict': 'UNRESOLVED_PREPARATION', 'missing_eligible_pairs': missing}
    material, active = dict(initial), dict(mask)
    actions, statuses, snapshots, inferred = [], [], [], {}
    corrupted = False
    for probe, reverse in plan:
        cat = probe['active_catalysts'][0]
        status, material = transition(material, active, probe)
        actions.append(probe['id']); statuses.append(status); snapshots.append(dict(material))
        inferred[cat] = int(status == 'PASS')
        if status == 'PASS' and mutation == 'disable_after_pass' and not corrupted:
            active[cat] = 0; corrupted = True
        if status == 'PASS' and mutation == 'omit_reverse' and not corrupted:
            corrupted = True
            continue
        if not adaptive or status == 'PASS':
            back, material = transition(material, active, reverse)
            actions.append(reverse['id']); statuses.append(back); snapshots.append(dict(material))
    closed = material == initial
    return {'verdict': 'PASS' if closed else 'FAIL_MATERIAL_RESTORATION',
            'initial': initial, 'mask': mask, 'inferred_mask': inferred,
            'final': material, 'material_restored': closed,
            'commands': len(actions), 'actions': actions, 'statuses': statuses,
            'material_trace': snapshots, 'final_mask': active}


def matrix_rank(rows):
    a = [[Fraction(x) for x in row] for row in rows]
    rank = 0
    for col in range(len(a[0])):
        pivot = next((i for i in range(rank, len(a)) if a[i][col]), None)
        if pivot is None:
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        v = a[rank][col]
        a[rank] = [x / v for x in a[rank]]
        for i in range(len(a)):
            if i != rank:
                v = a[i][col]
                a[i] = [x - v * y for x, y in zip(a[i], a[rank])]
        rank += 1
    return rank


def conditional_information(rows, view):
    groups = Counter(json.dumps(view(row), sort_keys=True) for row in rows)
    n = len(rows)
    residual = sum(count / n * math.log2(count) for count in groups.values())
    return {'uniform_prior_entropy_bits': math.log2(n),
            'observation_classes': len(groups), 'class_sizes': sorted(groups.values()),
            'remaining_mask_entropy_bits': residual,
            'mutual_information_bits': math.log2(n) - residual}


def graph(material, mask, reactions, metabolites):
    key = lambda x: tuple(x[k] for k in metabolites)
    initial = key(material); known = {initial}; queue = deque([initial]); edges = set()
    while queue:
        old = queue.popleft(); x = dict(zip(metabolites, old))
        for action, reaction in reactions.items():
            status, y = transition(x, mask, reaction); new = key(y)
            if status == 'PASS':
                edges.add((old, action, new))
                if new not in known:
                    known.add(new); queue.append(new)
                    if len(known) > 10000:
                        raise RuntimeError('Declared state cap exceeded')
    return sorted(known), edges


def main():
    spec_path = HERE / 'SPECIFICATION.json'
    design = json.loads(spec_path.read_text())
    contract, reactions, metabolites, catalysts, pairs = load_model()
    seed_spec = json.loads((INPUTS / 'source_prior_seed_spec.json').read_text())
    seeds = {r['id']: {k: r['overrides'].get(k, r['metabolite_default']) for k in metabolites}
             for r in seed_spec['seeds']}
    masks = [dict(zip(catalysts, bits)) for bits in product((0, 1), repeat=len(catalysts))]
    columns = [[a['outputs'].get(k, 0) - a['inputs'].get(k, 0) for a, _ in pairs] for k in metabolites]
    rank = matrix_rank(columns)
    assert rank == len(pairs)
    results = {'schema': 'closed_context_diagnosis_results.v1',
               'specification_sha256': digest(spec_path),
               'code_sha256': digest(Path(__file__)),
               'input_sha256': {name: digest(INPUTS / name) for name in
                   ['source_token_contract.json', 'source_prior_seed_spec.json', 'source_causal_history.py']},
               'metabolite_order': metabolites, 'catalyst_order': catalysts,
               'stoichiometric_columns': columns, 'exact_stoichiometric_rank': rank,
               'seeds': {}, 'preparation_search': {}, 'negative_controls': {}}

    # Compare an independent dictionary implementation with the pinned source.
    mod_spec = importlib.util.spec_from_file_location('pinned_causal_history', INPUTS / 'source_causal_history.py')
    old = importlib.util.module_from_spec(mod_spec); mod_spec.loader.exec_module(old)
    old_keys, _, old_actions, old_step = old.parse(contract)
    parity = 0
    for name, material in seeds.items():
        states, edges = graph(material, {k: 1 for k in catalysts}, reactions, metabolites)
        for state in states:
            x = dict(zip(metabolites, state))
            for mask in masks:
                joined = {**x, **mask}; old_x = tuple(joined[k] for k in old_keys)
                for a, old_action in enumerate(old_actions):
                    status, new = transition(x, mask, reactions[old_action[0]])
                    old_status, old_new = old_step(old_x, a)
                    all_new = {**new, **mask}
                    assert (status, tuple(all_new[k] for k in old_keys)) == (old_status, old_new)
                    parity += 1
        seed_result = {'source_graph_state_count': len(states), 'source_graph_enabled_edges': len(edges), 'protocols': {}}
        for adaptive in (False, True):
            label = 'adaptive' if adaptive else 'fixed'
            traces = [run_protocol(material, mask, pairs, adaptive) for mask in masks]
            summary = {'traces': traces, 'verdicts': dict(Counter(t['verdict'] for t in traces))}
            if all(t['verdict'] == 'PASS' for t in traces):
                assert all(t['mask'] == t['inferred_mask'] for t in traces)
                assert all(t['commands'] == (len(pairs) + sum(t['mask'].values()) if adaptive else 2 * len(pairs)) for t in traces)
                views = {'endpoint_inventory': lambda t: t['final'],
                         'status_transcript': lambda t: t['statuses'],
                         'actions_without_status': lambda t: t['actions'],
                         'command_count': lambda t: t['commands'],
                         'intermediate_material_trace': lambda t: t['material_trace']}
                summary['information'] = {k: conditional_information(traces, v) for k, v in views.items()}
                summary['command_range'] = [min(t['commands'] for t in traces), max(t['commands'] for t in traces)]
                summary['uniform_mean_commands'] = sum(t['commands'] for t in traces) / len(traces)
            seed_result['protocols'][label] = summary
        results['seeds'][name] = seed_result
    results['source_transition_parity_cases'] = parity
    assert parity == 1152

    # Exhaust every addition of 0, 1, or 2 tokens to the original recycling seed.
    recycle = seeds['recycling_seed']; candidates = []
    for total in design['environment_preparation_search']['totals']:
        for placement in combinations_with_replacement(range(len(metabolites)), total):
            addition = Counter(metabolites[i] for i in placement)
            prepared = {k: recycle[k] + addition[k] for k in metabolites}
            plan, missing = protocol_plan(prepared, pairs)
            candidates.append({'total_added': total, 'additions': dict(addition), 'feasible': not missing,
                               'missing_pairs': missing})
    feasible = [r for r in candidates if r['feasible']]
    minimum = min((r['total_added'] for r in feasible), default=None)
    minimums = [r for r in feasible if r['total_added'] == minimum]
    results['preparation_search'] = {'candidate_count': len(candidates), 'all_candidates': candidates,
                                     'minimum_total': minimum, 'minimum_preparations': minimums}
    prepared_traces = []
    for row in minimums:
        prepared = {k: recycle[k] + row['additions'].get(k, 0) for k in metabolites}
        for mask in masks:
            t = run_protocol(prepared, mask, pairs)
            assert t['verdict'] == 'PASS' and t['mask'] == t['inferred_mask']
            prepared_traces.append(t)
    results['preparation_search']['verified_minimal_preparation_traces'] = prepared_traces

    # A fixed point witness proves arbitrary-length indistinguishability.
    frozen_masks = []
    for mask in masks:
        outputs = [transition(recycle, mask, r) for r in reactions.values()]
        if all(status == 'BLOCK' and x == recycle for status, x in outputs):
            frozen_masks.append(mask)
    results['recycling_all_block_fixed_point_masks'] = frozen_masks
    assert len(frozen_masks) >= 2

    all_on = {k: 1 for k in catalysts}; baseline = seeds['all_metabolites_one']
    for mutation in ['omit_reverse', 'disable_after_pass']:
        t = run_protocol(baseline, all_on, pairs, mutation=mutation)
        assert not t['material_restored']
        results['negative_controls'][mutation] = t
    results['negative_controls']['fixed_log_without_status'] = results['seeds']['all_metabolites_one']['protocols']['fixed']['information']['actions_without_status']
    assert results['negative_controls']['fixed_log_without_status']['mutual_information_bits'] == 0
    for defect in ['missing_reverse', 'nonreciprocal_reverse', 'duplicate_gate']:
        damaged = json.loads(json.dumps(contract))
        if defect == 'missing_reverse':
            damaged['reactions'][0]['reverse_event'] = 'missing'
        elif defect == 'nonreciprocal_reverse':
            damaged['reactions'][1]['reverse_event'] = damaged['reactions'][2]['id']
        else:
            for i in (2, 3):
                damaged['reactions'][i]['active_catalysts'] = list(damaged['reactions'][0]['active_catalysts'])
        try:
            load_model(damaged)
        except ValueError as error:
            results['negative_controls'][defect + '_contract'] = {'verdict': 'UNRESOLVED_CONTRACT',
                'validator_exception': str(error),
                'reason': 'The supplied contract does not meet the closed-probe theorem assumptions.'}
        else:
            raise AssertionError('Contract defect was not rejected: ' + defect)
    results['scope'] = design['scope']
    results['executed_utc'] = datetime.now(timezone.utc).isoformat()
    (HERE / 'CLOSED_PROBE_RESULTS.json').write_text(json.dumps(results, indent=2) + '\n')
    print(json.dumps({'rank': rank, 'source_transition_parity_cases': parity,
          'all_one_adaptive': {k: v for k, v in results['seeds']['all_metabolites_one']['protocols']['adaptive'].items() if k != 'traces'},
          'minimum_preparations': minimums, 'preparation_candidates': len(candidates),
          'indistinguishable_recycling_fixed_masks': frozen_masks}, indent=2))


if __name__ == '__main__':
    main()
