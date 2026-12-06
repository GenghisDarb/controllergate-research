from collections import Counter
from itertools import combinations, product
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import closed_probe as cp

HERE = Path(__file__).resolve().parent


def decode(word, codebook, radius):
    distances = [(sum(a != b for a, b in zip(word, code)), mask) for mask, code in codebook.items()]
    best = min(d for d, _ in distances)
    candidates = [mask for d, mask in distances if d == best]
    return candidates[0] if best <= radius and len(candidates) == 1 else None


def main():
    contract, reactions, met, cats, pairs = cp.load_model()
    base = {k: 1 for k in met}
    masks = list(product((0, 1), repeat=3))
    result = {'schema': 'closed_probe_noise_followup.v1', 'recording_error_cases': {}}
    for times in (1, 2):
        codebook = {}
        for bits in masks:
            material = dict(base); code = []
            for repeat in range(times):
                run = cp.run_protocol(material, dict(zip(cats, bits)), pairs, adaptive=False)
                assert run['material_restored']
                code.extend(int(x == 'PASS') for x in run['statuses'])
                material = run['final']
            codebook[bits] = tuple(code)
        distances = [sum(a != b for a, b in zip(codebook[x], codebook[y])) for x, y in combinations(masks, 2)]
        assert min(distances) == 2 * times
        radius = times - 1; by_errors = {}
        for errors in range(2 if times == 1 else 4):
            counts = Counter()
            for bits, code in codebook.items():
                for positions in combinations(range(len(code)), errors):
                    corrupt = list(code)
                    for p in positions:
                        corrupt[p] ^= 1
                    answer = decode(corrupt, codebook, radius)
                    outcome = 'UNRESOLVED' if answer is None else ('CORRECT' if answer == bits else 'WRONG')
                    counts[outcome] += 1
            by_errors[str(errors)] = {'within_declared_error_bound': errors <= radius,
                                     'case_count': sum(counts.values()), 'outcomes': dict(counts)}
            if errors <= radius:
                assert counts.get('WRONG', 0) == counts.get('UNRESOLVED', 0) == 0
        result['recording_error_cases'][str(times)] = {'commands_per_run': 6 * times,
            'minimum_code_distance': min(distances), 'certified_error_radius': radius,
            'cases_by_error_count': by_errors}

    # One corrupted reported outcome changes the adaptive policy's rollback.
    all_on = dict(zip(cats, (1, 1, 1))); material = dict(base); actual = []; reported = []
    plan, missing = cp.protocol_plan(base, pairs); assert not missing
    for i, (probe, reverse) in enumerate(plan):
        status, material = cp.transition(material, all_on, probe)
        report = 'BLOCK' if i == 0 else status
        actual.append(status); reported.append(report)
        if report == 'PASS':
            status, material = cp.transition(material, all_on, reverse)
            actual.append(status); reported.append(status)
    assert material != base
    fixed = cp.run_protocol(base, all_on, pairs, adaptive=False)
    assert fixed['material_restored']
    result['adaptive_false_block_witness'] = {'actual': actual, 'reported': reported,
        'final': material, 'initial': base, 'material_restored': False,
        'fixed_schedule_material_restored_under_same_record_error': True,
        'scope': 'Recorded status flip changes adaptive command selection; fixed command sequence is independent of the report.'}

    # Full-rank assumption is necessary for the command lower bound.
    pairs3 = [({'A': 1}, {'B': 1}), ({'B': 1}, {'C': 1}), ({'C': 1}, {'A': 1})]
    controls = []
    for bits in masks:
        state = {'A': 1, 'B': 1, 'C': 1}; successful = []; statuses = []
        for i, (take, give) in enumerate(pairs3):
            enabled = bool(bits[i]) and all(state[k] >= v for k, v in take.items())
            statuses.append(int(enabled))
            if enabled:
                for k, v in take.items(): state[k] -= v
                for k, v in give.items(): state[k] += v
                successful.append(i)
        commands = 3
        if state != {'A': 1, 'B': 1, 'C': 1}:
            for i in reversed(successful):
                take, give = pairs3[i]
                assert all(state[k] >= v for k, v in give.items())
                for k, v in give.items(): state[k] -= v
                for k, v in take.items(): state[k] += v
                commands += 1
        assert tuple(statuses) == bits and state == {'A': 1, 'B': 1, 'C': 1}
        controls.append({'mask': bits, 'commands': commands, 'material_restored': True})
    assert next(r for r in controls if r['mask'] == (1, 1, 1))['commands'] == 3
    result['dependent_rank_counterexample'] = {'rank': cp.matrix_rank([[-1, 0, 1], [1, -1, 0], [0, 1, -1]]),
        'results': controls, 'interpretation': 'All-active case closes and identifies in3 rather than m+k=6; the independent-column assumption is essential.'}
    result['code_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result['followup_spec_sha256'] = hashlib.sha256((HERE / 'FOLLOWUP_SPECIFICATION.json').read_bytes()).hexdigest()
    result['producer_sha256'] = hashlib.sha256((HERE / 'closed_probe.py').read_bytes()).hexdigest()
    result['executed_utc'] = datetime.now(timezone.utc).isoformat()
    (HERE / 'RECORD_NOISE_RESULTS.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'recording_error_cases': result['recording_error_cases'],
                      'adaptive_material_restored': False, 'dependent_rank': result['dependent_rank_counterexample']['rank']}, indent=2))


if __name__ == '__main__':
    main()
