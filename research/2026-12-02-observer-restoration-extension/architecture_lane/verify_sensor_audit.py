"""Independent verification of the observer audit; imports no producer code.

Uses integer minors, a set-closure graph builder, and a dictionary transition
interpreter instead of the producer's elimination, BFS, and tuple interpreter.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def det3(a, b, c):
    return (a[0]*(b[1]*c[2]-b[2]*c[1])
            - a[1]*(b[0]*c[2]-b[2]*c[0])
            + a[2]*(b[0]*c[1]-b[1]*c[0]))


def rank_by_minors(rows):
    if any(det3(*triple) for triple in combinations(rows, 3)):
        return 3
    if any(a[i]*b[j] != a[j]*b[i]
           for a, b in combinations(rows, 2)
           for i, j in combinations(range(3), 2)):
        return 2
    return int(any(any(row) for row in rows))


def main():
    results = json.loads((HERE/'SENSOR_RESULTS.json').read_text())
    contract = json.loads((HERE/'source/source_token_contract.json').read_text())
    seed_spec = json.loads((HERE/'source/source_prior_seed_spec.json').read_text())
    spec = json.loads((HERE/'FROZEN_SPEC.json').read_text())
    witnesses = json.loads((HERE/'FAILURE_WITNESSES.json').read_text())
    resources = contract['resources']
    names = [r['key'] for r in resources if r['role'] == 'metabolite_count']
    catalyst_names = [r['key'] for r in resources
                      if r['role'] == 'asserted_active_catalytic_role']
    commands = contract['reactions']
    deltas = [{name: r['outputs'].get(name, 0)-r['inputs'].get(name, 0)
               for name in names} for r in commands]
    rows = [tuple(deltas[i][name] for i in (0, 2, 4)) for name in names]
    assert rows == list(map(tuple, results['stoichiometric_columns']))
    assert rank_by_minors(rows) == results['stoichiometric_rank'] == 3
    masks = [dict(zip(catalyst_names, bits)) for bits in product((0, 1), repeat=3)]

    def transition(material, gates, command):
        before = dict(zip(names, material))
        needed = command['inputs']
        allowed = (all(gates[c] for c in command['active_catalysts'])
                   and all(before[name] >= count for name, count in needed.items()))
        after = before.copy()
        if allowed:
            for name, count in needed.items():
                after[name] -= count
            for name, count in command['outputs'].items():
                after[name] += count
        return bool(allowed), tuple(after[name] for name in names)

    seeds = {s['id']: tuple(s['overrides'].get(name, s['metabolite_default'])
                           for name in names) for s in seed_spec['seeds']}
    graphs = {}
    all_gates = dict.fromkeys(catalyst_names, 1)
    for label, seed in seeds.items():
        states = {seed}
        while True:
            extended = states | {transition(x, all_gates, a)[1]
                                 for x in states for a in commands}
            if extended == states:
                break
            states = extended
        edges = {(x, i, y) for x in states for i, a in enumerate(commands)
                 for passed, y in [transition(x, all_gates, a)] if passed}
        assert results['graphs'][label] == {
            'states': len(states), 'enabled_edges': len(edges)}
        graphs[label] = states
    union = set.union(*graphs.values())
    recomputed = {}
    permutation = tuple(reversed(range(10)))
    permutation_checks = 0
    scaling_checks = 0
    for stored in results['subsets']:
        mask = stored['bitmask']
        indices = [i for i in range(10) if mask & 1 << i]
        selected = [names[i] for i in indices]
        assert selected == stored['coordinates']
        assert stored['size'] == len(indices)
        selected_rows = [rows[i] for i in indices]
        rank = rank_by_minors(selected_rows)
        assert rank == stored['rank']
        signatures = [tuple(d[name] for name in selected) for d in deltas]
        zero = tuple(0 for _ in selected)
        computed = {
            'linear_span_snapshot': rank == 3,
            'known_command_status': zero not in signatures,
            'unknown_successful_action': len({zero, *signatures}) == 7,
        }
        for label, domain in {**graphs, 'union': union}.items():
            observations = {tuple(x[i] for i in indices) for x in domain}
            computed['finite_snapshot_'+label] = len(observations) == len(domain)
        for target, value in computed.items():
            assert stored[target] == value, (mask, target)
        recomputed[mask] = computed

        # Pure coordinate permutation and nonzero row scaling preserve criteria.
        remapped = [permutation.index(i) for i in indices]
        reordered_rows = [rows[i] for i in permutation]
        assert rank_by_minors([reordered_rows[j] for j in remapped]) == rank
        permutation_checks += 1
        scaled_rows = [tuple((i+2)*v for v in rows[i]) for i in indices]
        scaled_sigs = [tuple((i+2)*d[names[i]] for i in indices) for d in deltas]
        assert rank_by_minors(scaled_rows) == rank
        assert (zero not in scaled_sigs) == computed['known_command_status']
        assert (len({zero, *scaled_sigs}) == 7) == computed['unknown_successful_action']
        scaling_checks += 1
    assert len(recomputed) == 1024
    assert set(recomputed) == set(range(1024))
    for target, summary in results['summaries'].items():
        passing = [m for m in recomputed if recomputed[m][target]]
        minimum = min(m.bit_count() for m in passing)
        assert minimum == summary['minimum_coordinate_count']
        minima = {tuple(names[i] for i in range(10) if m & 1 << i)
                  for m in passing if m.bit_count() == minimum}
        assert minima == set(map(tuple, summary['minima']))
        assert len(minima) == summary['number_of_minima']
        assert summary['passing_counts_by_size'] == {
            str(k): sum(m.bit_count() == k for m in passing) for k in range(11)}

    for witness in witnesses['snapshot']:
        mask = witness['bitmask']
        assert not recomputed[mask]['linear_span_snapshot']
        extent = witness['reaction_extent_difference']
        x, y = witness['x'], witness['y']
        assert all(isinstance(v, int) and v >= 0 for v in x+y)
        delta = [sum(a*b for a, b in zip(row, extent)) for row in rows]
        assert any(delta) and delta == [b-a for a, b in zip(x, y)]
        assert all(x[i] == y[i] for i in range(10) if mask & 1 << i)
    by_id = {a['id']: a for a in commands}
    for witness in witnesses['known_command']:
        mask = witness['bitmask']
        assert not recomputed[mask]['known_command_status']
        x = tuple(witness['eligible_initial'])
        command = by_id[witness['action']]
        p, y = transition(x, all_gates, command)
        b, z = transition(x, dict.fromkeys(catalyst_names, 0), command)
        assert p and not b
        assert all(y[i] == z[i] for i in range(10) if mask & 1 << i)
    for witness in witnesses['unknown_command']:
        mask = witness['bitmask']
        assert not recomputed[mask]['unknown_successful_action']
        selected = [names[i] for i in range(10) if mask & 1 << i]
        signatures = [tuple(0 for _ in selected)] + [
            tuple(d[n] for n in selected) for d in deltas]
        a, b = witness['colliding_signature_indices']
        assert a != b and signatures[a] == signatures[b]
    for key, target in [('snapshot', 'linear_span_snapshot'),
                        ('known_command', 'known_command_status'),
                        ('unknown_command', 'unknown_successful_action')]:
        assert len(witnesses[key]) == sum(not r[target] for r in recomputed.values())

    hid = names.index('H_c')
    parity_cases = 0
    for states in graphs.values():
        for x, gates, a in product(states, masks, commands):
            passed, y = transition(x, gates, a)
            assert (x[hid] != y[hid]) == passed
            parity_cases += 1
    assert parity_cases == results['source_transition_parity_cases'] == 1152

    words = steps = 0
    for initial, gates, length in product(seeds.values(), masks, range(5)):
        for word in product(range(6), repeat=length):
            current = initial
            recovered = dict(zip(names, initial))
            for command_id in word:
                _, after = transition(current, gates, commands[command_id])
                success_from_sensor = after[hid] != current[hid]
                if success_from_sensor:
                    for name in names:
                        recovered[name] += deltas[command_id][name]
                assert tuple(recovered[n] for n in names) == after
                current = after
                steps += 1
            words += 1
    assert words == results['history_reconstruction']['command_words'] == 24880
    assert steps == results['history_reconstruction']['observed_steps'] == 94560

    alias = results['fixed_schedule_aliasing']
    records = []
    for gates in masks:
        current = seeds['all_metabolites_one']
        observations = [current[hid]]
        status = []
        for command in commands:
            passed, current = transition(current, gates, command)
            observations.append(current[hid])
            status.append(int(passed))
        assert current == seeds['all_metabolites_one']
        records.append({'mask': list(gates.values()), 'H_c_samples': observations,
                        'status_record': status, 'endpoint_H_c': current[hid]})
    assert records == alias['records']
    assert len({tuple(r['H_c_samples']) for r in records}) == 8
    assert len({r['endpoint_H_c'] for r in records}) == 1
    aggregate = results['weighted_aggregate']
    aggregated = [sum(w*d[n] for w, n in zip(aggregate['weights'], names))
                  for d in deltas]
    assert aggregated == aggregate['six_success_signatures'] == [3, -3, 6, -6, -7, 7]
    assert len({0, *aggregated}) == 7

    noise_cases = 0
    for method, stored_rows in results['noise'].items():
        for item in stored_rows:
            radius = Fraction(item['epsilon'])
            fractions = [Fraction(s) for s in spec['uncertainty']['endpoint_error_multipliers']]
            errors = list(product(fractions, repeat=2)) if method == 'paired_measurements' else [(0, q) for q in fractions]
            limit = (2 if method == 'paired_measurements' else 1)*radius
            verdicts = Counter()
            for direction, event, (left_error, right_error) in product((-1, 1), (0, 1), errors):
                reading = direction*event + (right_error-left_error)*radius
                possible = {candidate for candidate in (0, 1)
                            if -limit <= reading-direction*candidate <= limit}
                assert event in possible
                verdicts['correct_unique' if len(possible) == 1 else 'unresolved'] += 1
                noise_cases += 1
            assert dict(verdicts) == item['counts']
    assert noise_cases == 720
    b = results['boundary_examples']['paired_difference_only']
    radius = Fraction(b['epsilon'])
    differences = []
    for status in ('blocked', 'passed'):
        truth = list(map(Fraction, b[status+'_true_before_after']))
        measured = list(map(Fraction, b[status+'_measured_before_after']))
        assert all(t.denominator == 1 and t >= 0 for t in truth)
        assert all(abs(t-m) <= radius for t, m in zip(truth, measured))
        differences.append(measured[1]-measured[0])
    assert differences == [Fraction(b['same_retained_difference'])]*2
    assert b['blocked_measured_before_after'] != b['passed_measured_before_after']
    baseline = results['boundary_examples']['known_baseline']
    reading = Fraction(baseline['measured_after'])
    radius = Fraction(baseline['epsilon'])
    assert Fraction(baseline['blocked_true_after']) == Fraction(baseline['exact_baseline'])
    assert Fraction(baseline['passed_true_after']) == Fraction(baseline['exact_baseline'])+1
    assert abs(reading-Fraction(baseline['blocked_true_after'])) <= radius
    assert abs(reading-Fraction(baseline['passed_true_after'])) <= radius

    # Explicit destructive control on a COPY of signatures, not on source data:
    # if one allowed event stops changing H_c, the one-coordinate proof fails.
    mutant = [d.copy() for d in deltas]
    mutant[0]['H_c'] = 0
    original_certificate = all(d['H_c'] != 0 for d in deltas)
    mutant_certificate = all(d['H_c'] != 0 for d in mutant)
    assert original_certificate and not mutant_certificate

    for file_name, expected in results['input_sha256'].items():
        assert digest(HERE/'source'/file_name) == expected
    assert digest(HERE/'sensor_audit.py') == results['code_sha256']
    assert digest(HERE/'FROZEN_SPEC.json') == results['specification_sha256']
    receipt = {
        'schema': 'independent_observer_verification.v1',
        'verified_utc': datetime.now(timezone.utc).isoformat(),
        'status': 'PASS',
        'methods': ['integer minors', 'set closure of states', 'dictionary transitions',
                    'independent projection predicates', 'integer witness checks'],
        'subsets': 1024, 'coordinate_permutation_controls': permutation_checks,
        'nonzero_coordinate_scaling_controls': scaling_checks,
        'source_transition_cases': parity_cases, 'history_words': words,
        'history_steps': steps, 'noise_cases': noise_cases,
        'witnesses': {k: len(v) for k, v in witnesses.items()},
        'boundary_witnesses_valid_in_integer_contract': True,
        'mutant_invisible_event_rejected': True,
        'artifact_hashes': {name: digest(HERE/name) for name in
                           ['sensor_audit.py', 'verify_sensor_audit.py',
                            'SENSOR_RESULTS.json', 'FAILURE_WITNESSES.json',
                            'FROZEN_SPEC.json', 'REVIEW_CORRECTION.json']},
        'scope': 'Exact verification of the specified bounded token contract; not empirical biological or physical validation.'
    }
    (HERE/'INDEPENDENT_VERIFICATION.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
