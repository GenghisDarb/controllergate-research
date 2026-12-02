"""Portable replay driver. Reviewed study files are copied, never rewritten here.

The default smoke checks relocation and dependencies with bounded replays. Use
--suite all for all new producers/verifiers. Historical source snapshots are
not standalone replication packages and are never launched indiscriminately.
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time

PACKAGE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_manifest():
    path = PACKAGE / 'FILE_MANIFEST.json'
    if not path.exists():
        raise RuntimeError('FILE_MANIFEST.json is required before replay')
    manifest = json.loads(path.read_text())
    for row in manifest['files']:
        candidate = PACKAGE / row['path']
        if not candidate.is_file() or digest(candidate) != row['sha256']:
            raise RuntimeError('Manifest identity failed: ' + row['path'])
    return len(manifest['files'])


def closure_direct_smoke(work):
    """Compare published direct curves without rerunning 4096-draw nulls."""
    import numpy as np
    folder = work / 'closure_lane'
    path = folder / 'run_closure_comparison.py'
    loader = importlib.util.spec_from_file_location('portable_closure_direct', path)
    module = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(module)
    rows = json.loads((folder / 'INPUT_LADDER.json').read_text())['rows']
    saved = json.loads((folder / 'COMPARISON_RESULTS.json').read_text())
    checked, largest = 0, 0.0
    for direct in saved['direct']:
        ordered = rows if direct['order'] == 'original' else sorted(rows, key=lambda r: r['name'])
        v = np.array([r['value'] for r in ordered]); s = np.array([r['sigma'] for r in ordered])
        x25 = np.concatenate([np.log10(v), np.log10(np.maximum(1e-30, np.abs(s / v)))])
        x26 = np.concatenate([np.log(v), np.log(s)])
        for key, fn, data in [
            ('N25_curve', module.window_scores, x25),
            ('N26_linear_curve', lambda x, ns: module.lag_scores(x, ns, False), x26),
            ('N26_cyclic_curve', lambda x, ns: module.lag_scores(x, ns, True), x26),
        ]:
            ns = list(map(int, direct[key]))
            expected = np.array(list(direct[key].values()))
            error = float(np.max(np.abs(fn(data, ns)[0] - expected)))
            if error > 1e-12:
                raise AssertionError((direct['order'], key, error))
            largest = max(largest, error); checked += len(ns)
    if (folder / 'source_cache').exists():
        raise AssertionError('Private closure source cache must be absent from public replay')
    return {'check': 'closure_direct_public_input', 'curve_entries': checked,
            'max_absolute_difference': largest, 'private_notebooks_required': False,
            'null_permutations_rerun': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--suite', choices=['smoke', 'record', 'closure', 'physics', 'trust', 'all'], default='smoke')
    parser.add_argument('--output-dir', type=Path, required=True, help='Fresh directory outside this package; it must not exist')
    args = parser.parse_args()
    out = args.output_dir.expanduser().resolve()
    if out == PACKAGE or PACKAGE in out.parents:
        raise ValueError('Use an output directory outside the preserved package')
    checked_files = verify_manifest()
    out.mkdir(parents=True, exist_ok=False)
    work = out / 'work'
    shutil.copytree(PACKAGE, work, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    logs = out / 'logs'; logs.mkdir()
    original = {str(p.relative_to(PACKAGE)): digest(p) for p in PACKAGE.rglob('*') if p.is_file()}
    env = dict(os.environ); env['PYTHONDONTWRITEBYTECODE'] = '1'
    checks = []

    def run(relative):
        path = work / relative
        started = time.perf_counter()
        process = subprocess.run([sys.executable, str(path)], cwd=path.parent, env=env,
                                 capture_output=True, text=True, encoding='utf-8')
        logname = relative.replace('/', '__') + '.log'
        (logs / logname).write_text(process.stdout + process.stderr, encoding='utf-8')
        checks.append({'script': relative, 'exit_code': process.returncode,
                       'elapsed_seconds': time.perf_counter() - started, 'log': 'logs/' + logname})
        if process.returncode:
            raise RuntimeError('Replay failed: ' + relative + '; inspect ' + logname)

    suites = {'record': [
        'record_lane/closed_probe.py', 'record_lane/record_noise_followup.py',
        'closure_lane/independent_record_review.py', 'closure_lane/check_record_validator.py'],
        'closure': ['closure_lane/run_closure_comparison.py', 'closure_lane/paired_input_sensitivity.py'],
        'physics': ['physics_lane/orientation_certificate.py', 'physics_lane/independent_interval_review.py',
                    'physics_lane/ghost_modular_extension.py', 'physics_lane/ghost_invariant_norm.py', 'physics_lane/action_repair.py'],
        'trust': ['trust_lane/exact_bicycle_certificate.py', 'trust_lane/verify_bicycle_fraction.py',
                  'trust_lane/recovered_source/trust_core/run_tests.py']}
    if args.suite == 'smoke':
        checks.append(closure_direct_smoke(work))
        for job in suites['record'] + ['closure_lane/paired_input_sensitivity.py',
                                     'physics_lane/independent_interval_review.py',
                                     'physics_lane/action_repair.py', 'trust_lane/verify_bicycle_fraction.py']:
            run(job)
    else:
        chosen = list(suites) if args.suite == 'all' else [args.suite]
        for name in chosen:
            for job in suites[name]:
                run(job)
    unchanged = all((PACKAGE / name).is_file() and digest(PACKAGE / name) == h for name, h in original.items())
    if not unchanged:
        raise AssertionError('Preserved package changed during replay')
    receipt = {'schema': 'portable_replay_receipt.v1', 'suite': args.suite,
               'manifest_entries_verified': checked_files, 'python': sys.version,
               'preserved_package_unchanged': unchanged, 'checks': checks,
               'scope': 'Portability and selected reproduction; see each study for scientific scope. No network access requested.'}
    (out / 'REPLAY_RECEIPT.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
