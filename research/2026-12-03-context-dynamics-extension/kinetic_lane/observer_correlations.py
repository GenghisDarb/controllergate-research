"""Declared analytic observer followup on the separate driven ring."""
from pathlib import Path
import hashlib
import json

import mpmath as mp

P = Path(__file__).resolve().parent
D = P / 'OBSERVER_TEST_DESIGN.json'
cfg = json.loads(D.read_text())
mp.mp.dps = cfg['tolerances']['formula_decimal_digits']
N = cfg['N']
gamma = 1 - mp.cos(2 * mp.pi / N)
cases = []
for affinity in cfg['total_cycle_affinities']:
    A = mp.mpf(affinity)
    p = 1 / (1 + mp.exp(-A / N))
    q = 1 - p
    omega = (p - q) * mp.sin(2 * mp.pi / N)
    chi = omega / gamma
    inverse_affinity = 2 * N * mp.atanh(chi * mp.tan(mp.pi / N))
    assert abs(inverse_affinity - A) < mp.mpf('1e-50')
    values = []
    for lag in cfg['time_lags']:
        t = mp.mpf(str(lag))
        envelope = mp.exp(-gamma * t)
        cc = envelope * mp.cos(omega * t) / 2
        cs = envelope * mp.sin(omega * t) / 2
        values.append({'lag':lag, 'C_cc':str(cc), 'C_ss':str(cc),
                       'C_cs':str(cs), 'C_sc':str(-cs),
                       'ordered_asymmetry':str(2 * cs),
                       'same_observable_asymmetry':'0'})
    cases.append({'N':N, 'affinity':affinity, 'p':str(p), 'q':str(q),
                  'gamma':str(gamma), 'omega':str(omega), 'chi':str(chi),
                  'known_uniform_ring_affinity_reconstructed':str(inverse_affinity),
                  'general_max_cycle_affinity_lower_bound':str(2 * mp.pi * abs(chi)),
                  'correlations':values})
out = {'schema':'observer_cross_correlation_results.v1',
       'design_sha256':hashlib.sha256(D.read_bytes()).hexdigest(),
       'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
       'correlation_convention':cfg['cross_correlation_convention'],
       'cases':cases,
       'status':'ANALYTIC_RESULTS_COMPLETE',
       'scope':cfg['scope']}
(P / 'OBSERVER_TEST_RESULTS.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps([{'A':r['affinity'],'chi':r['chi'],
                  'general_affinity_lower_bound':r['general_max_cycle_affinity_lower_bound'],
                  'asymmetry_t1':next(c['ordered_asymmetry'] for c in r['correlations'] if c['lag']==1)}
                 for r in cases]))
