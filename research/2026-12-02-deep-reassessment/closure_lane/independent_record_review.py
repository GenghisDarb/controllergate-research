"""Independent verification of the neighboring record lane.

This reviewer read the claimed outcomes before writing this verifier. It is a
verification, not a new preregistered experiment. It imports no producer code.
The transition is an integer-vector matrix update with explicit input tests.
"""
from pathlib import Path
from itertools import product, combinations, combinations_with_replacement
from collections import Counter, deque
import hashlib
import json
import math

HERE = Path(__file__).resolve().parent
LANE = HERE.parent / 'record_lane'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    contract = json.loads((LANE / 'source_cache/source_token_contract.json').read_text())
    seed_spec = json.loads((LANE / 'source_cache/source_prior_seed_spec.json').read_text())
    producer = json.loads((LANE / 'CLOSED_PROBE_RESULTS.json').read_text())
    noise = json.loads((LANE / 'RECORD_NOISE_RESULTS.json').read_text())
    met = [r['key'] for r in contract['resources'] if r['role'] == 'metabolite_count']
    cats = [r['key'] for r in contract['resources'] if r['role'] == 'asserted_active_catalytic_role']
    rs = contract['reactions']
    ids = [r['id'] for r in rs]
    pre = [tuple(r['inputs'].get(k, 0) for k in met) for r in rs]
    delta = [tuple(r['outputs'].get(k, 0) - r['inputs'].get(k, 0) for k in met) for r in rs]
    gate = [cats.index(r['active_catalysts'][0]) for r in rs]
    reverse = [ids.index(r['reverse_event']) for r in rs]
    pairs = [(i, j) for i, j in enumerate(reverse) if i < j]
    assert len(pairs) == len(cats) == 3
    assert len(set(gate[a] for a, b in pairs)) == 3
    for a, b in pairs:
        assert reverse[b] == a and gate[a] == gate[b]
        assert all(u == -v for u, v in zip(delta[a], delta[b]))
        assert rs[a]['inputs'] == rs[b]['outputs']
        assert rs[a]['outputs'] == rs[b]['inputs']

    def resource_ok(x, action):
        return all(x[j] >= needed for j, needed in enumerate(pre[action]))

    def step(x, mask, action):
        success = bool(mask[gate[action]]) and resource_ok(x, action)
        return ('PASS', tuple(v + d for v, d in zip(x, delta[action]))) if success else ('BLOCK', x)

    def schedule(x):
        out = []
        for a, b in pairs:
            if resource_ok(x, a):
                out.append((a, b))
            elif resource_ok(x, b):
                out.append((b, a))
            else:
                return None
        return out

    def run(x0, mask, adaptive, mutation=None):
        plan = schedule(x0)
        if plan is None:
            return None
        x, mask, used = x0, list(mask), False
        acts, status, snapshots = [], [], []
        for a, b in plan:
            label, x = step(x, mask, a)
            acts.append(ids[a]); status.append(label); snapshots.append(x)
            if not used and label == 'PASS' and mutation == 'omit_reverse':
                used = True
                continue
            if not used and label == 'PASS' and mutation == 'disable_after_pass':
                used = True
                mask[gate[a]] = 0
            if not adaptive or label == 'PASS':
                label, x = step(x, mask, b)
                acts.append(ids[b]); status.append(label); snapshots.append(x)
        return {'actions': acts, 'statuses': status,
                'material_trace': [dict(zip(met, z)) for z in snapshots],
                'final': dict(zip(met, x)), 'commands': len(acts),
                'material_restored': x == x0}

    masks = list(product((0, 1), repeat=3))
    seeds = {r['id']: tuple(r['overrides'].get(k, r['metabolite_default']) for k in met)
             for r in seed_spec['seeds']}
    # A 3x3 diagonal minor gives an exact rank certificate without calling
    # the producer's Fraction elimination or any numerical rank estimator.
    minor_rows = [met.index(k) for k in ('PYR_c', 'H_e', 'GA3P_c')]
    minor = [[delta[a][j] for a, b in pairs] for j in minor_rows]
    assert minor == [[-1, 0, 0], [0, 1, 0], [0, 0, -1]]
    determinant = 1
    checks, traces, graph_counts = [], [], {}
    for name, x0 in seeds.items():
        reached, queue, edges = {x0}, deque([x0]), set()
        while queue:
            x = queue.popleft()
            for a in range(len(rs)):
                status, y = step(x, (1, 1, 1), a)
                if status == 'PASS':
                    edges.add((x, a, y))
                    if y not in reached:
                        reached.add(y); queue.append(y)
        expected = producer['seeds'][name]
        assert len(reached) == expected['source_graph_state_count']
        assert len(edges) == expected['source_graph_enabled_edges']
        graph_counts[name] = {'states': len(reached), 'enabled_edges': len(edges)}
        for label, adaptive in [('fixed', False), ('adaptive', True)]:
            original = expected['protocols'][label]['traces']
            for mask, row in zip(masks, original):
                out = run(x0, mask, adaptive)
                if out is None:
                    assert row['verdict'] == 'UNRESOLVED_PREPARATION'
                else:
                    for key, val in out.items():
                        assert row[key] == val, (name, label, mask, key)
                    assert out['material_restored']
                    assert out['commands'] == (3 + sum(mask) if adaptive else 6)
                    traces.append({'seed': name, 'scheme': label, 'mask': mask, **out})
                checks.append({'seed': name, 'scheme': label, 'mask': mask, 'matched': True})
    x0 = seeds['recycling_seed']
    feasible = []
    for total in (0, 1, 2):
        for tokens in combinations_with_replacement(range(10), total):
            count = Counter(tokens)
            x = tuple(v + count[i] for i, v in enumerate(x0))
            feasible.append({'total_added': total, 'additions': {met[j]: v for j, v in count.items()},
                             'feasible': schedule(x) is not None})
    assert len(feasible) == 66
    minimum = min(r['total_added'] for r in feasible if r['feasible'])
    winners = [r for r in feasible if r['feasible'] and r['total_added'] == minimum]
    assert winners == [{'total_added': 2, 'additions': {'H_c': 1, 'LACT_c': 1}, 'feasible': True}]
    for a, b in zip(feasible, producer['preparation_search']['all_candidates']):
        assert all(a[k] == b[k] for k in a)
    for row in producer['preparation_search']['verified_minimal_preparation_traces']:
        x = tuple(row['initial'][k] for k in met)
        out = run(x, tuple(row['mask'][k] for k in cats), True)
        assert all(out[k] == row[k] for k in out)
        checks.append({'seed': 'minimal_preparation', 'matched': True})
    all_block = [mask for mask in masks if all(step(x0, mask, a) == ('BLOCK', x0) for a in range(6))]
    assert [dict(zip(cats, mask)) for mask in all_block] == producer['recycling_all_block_fixed_point_masks']
    all_one = seeds['all_metabolites_one']
    for mutation in ('omit_reverse', 'disable_after_pass'):
        out = run(all_one, (1, 1, 1), True, mutation)
        assert not out['material_restored']
        original = producer['negative_controls'][mutation]
        assert all(out[k] == original[k] for k in out)

    # Entropies are independently calculated from explicit transcript fibers.
    information = {}
    for label in ('fixed', 'adaptive'):
        rows = [x for x in traces if x['scheme'] == label]
        for name, key in [('actions_without_status', 'actions'), ('command_count', 'commands'), ('endpoint_inventory', 'final')]:
            counts = Counter(json.dumps(x[key], sort_keys=True) for x in rows)
            info = -sum(n / 8 * math.log2(n / 8) for n in counts.values())
            expected = producer['seeds']['all_metabolites_one']['protocols'][label]['information'][name]['mutual_information_bits']
            assert math.isclose(info, expected, abs_tol=1e-14)
            information[label + '/' + name] = {'bits': info, 'fiber_sizes': sorted(counts.values())}

    # Decode by group majority + total minority count, independently of the
    # producer's nearest-codeword enumeration. Source protocols establish that
    # each hidden bit appears twice per fixed run.
    noise_checks = {}
    for repeat in (1, 2):
        groups = [[6 * r + 2 * j + q for r in range(repeat) for q in (0, 1)] for j in range(3)]
        by_errors = {}
        for errors in range(2 if repeat == 1 else 4):
            tally = Counter()
            for mask in masks:
                clean = [mask[j] for r in range(repeat) for j in range(3) for q in (0, 1)]
                for corrupt in combinations(range(6 * repeat), errors):
                    word = list(clean)
                    for q in corrupt:
                        word[q] = 1 - word[q]
                    weights = [sum(word[q] for q in group) for group in groups]
                    ties = any(w == repeat for w in weights)
                    distance = sum(min(w, 2 * repeat - w) for w in weights)
                    inferred = tuple(int(w > repeat) for w in weights)
                    label = 'UNRESOLVED' if ties or distance > repeat - 1 else ('CORRECT' if inferred == mask else 'WRONG')
                    tally[label] += 1
            old = noise['recording_error_cases'][str(repeat)]['cases_by_error_count'][str(errors)]
            assert dict(tally) == old['outcomes'] and sum(tally.values()) == old['case_count']
            by_errors[errors] = dict(tally)
        noise_checks[repeat] = by_errors

    # A false BLOCK on first successful probe makes the adaptive policy omit
    # its inverse; other pairs are still applied and reversed as commanded.
    x, observed = all_one, []
    for i, (a, b) in enumerate(schedule(all_one)):
        actual, x = step(x, (1, 1, 1), a)
        report = 'BLOCK' if i == 0 else actual
        observed.append(report)
        if report == 'PASS':
            actual, x = step(x, (1, 1, 1), b)
            observed.append(actual)
    assert x != all_one
    assert dict(zip(met, x)) == noise['adaptive_false_block_witness']['final']
    assert observed == noise['adaptive_false_block_witness']['reported']

    # The rank-deficient counterexample uses cyclic token transfers. It is
    # diagnosed in3commands when allactive, since its three columns sum to0.
    dependent = []
    for mask in masks:
        x = [1, 1, 1]; passed = []
        for i in range(3):
            assert x[i] >= 1
            if mask[i]:
                x[i] -= 1; x[(i + 1) % 3] += 1; passed.append(i)
        commands = 3
        if x != [1, 1, 1]:
            for i in reversed(passed):
                assert x[(i + 1) % 3] >= 1
                x[(i + 1) % 3] -= 1; x[i] += 1; commands += 1
        assert x == [1, 1, 1]
        dependent.append({'mask': list(mask), 'commands': commands, 'material_restored': True})
    assert dependent == noise['dependent_rank_counterexample']['results']

    result = {'schema': 'independent_record_review.v1', 'producer_functions_imported': False,
        'reviewer_code_sha256': sha(Path(__file__)),
        'reviewed_files_sha256': {str(q.relative_to(LANE)): sha(q) for q in
            [LANE/'closed_probe.py', LANE/'SPECIFICATION.json', LANE/'CLOSED_PROBE_RESULTS.json',
             LANE/'record_noise_followup.py', LANE/'FOLLOWUP_SPECIFICATION.json', LANE/'RECORD_NOISE_RESULTS.json',
             LANE/'source_cache/source_token_contract.json']},
        'exact_rank_minor': minor, 'minor_determinant': determinant, 'rank': 3,
        'graphs': graph_counts, 'protocol_trace_checks': len(checks),
        'preparation_candidates': 66, 'minimum_preparations': winners,
        'all_block_masks': all_block, 'information': information,
        'record_error_checks': noise_checks,
        'record_error_total_cases': sum(sum(v.values()) for a in noise_checks.values() for v in a.values()),
        'adaptive_false_block_independently_verified': True,
        'dependent_rank_counterexample_independently_verified': True,
        'result': 'PASS under stated finite deterministic model assumptions',
        'scope': 'Outcome-aware independent verification, not external biological data, independent preregistration, or theorem novelty assessment.'}
    (HERE/'INDEPENDENT_RECORD_REVIEW.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
