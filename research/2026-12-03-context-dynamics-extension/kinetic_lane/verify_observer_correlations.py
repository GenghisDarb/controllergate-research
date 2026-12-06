"""Independent transition-matrix checker: imports no analytic producer."""
from pathlib import Path
import copy
import datetime
import hashlib
import json
import math

import numpy as np
from scipy.linalg import expm

P = Path(__file__).resolve().parent
D = P / 'OBSERVER_TEST_DESIGN.json'
R = P / 'OBSERVER_TEST_RESULTS.json'
cfg = json.loads(D.read_text())
cert = json.loads(R.read_text())
tol = cfg['tolerances']['matrix_correlation_absolute']


def verify(data):
    assert data['design_sha256'] == hashlib.sha256(D.read_bytes()).hexdigest()
    assert data['script_sha256'] == hashlib.sha256((P/'observer_correlations.py').read_bytes()).hexdigest()
    assert [row['affinity'] for row in data['cases']] == cfg['total_cycle_affinities']
    checked = 0
    max_error = 0.0
    derived = []
    for row in data['cases']:
        n = cfg['N']
        assert row['N'] == n
        affinity = row['affinity']
        # Rates obtained directly from the declared odds constraint, not producer data.
        odds = math.exp(affinity/n)
        forward, backward = odds/(1+odds), 1/(1+odds)
        Q = np.zeros((n,n))
        for i in range(n):
            Q[i,(i+1)%n] = forward
            Q[i,(i-1)%n] = backward
            Q[i,i] = -forward-backward
        stationary = np.ones(n)/n
        c = np.cos(2*np.pi*np.arange(n)/n)
        s = np.sin(2*np.pi*np.arange(n)/n)
        assert np.max(abs(stationary@Q)) < tol
        # Matrix generator gives the instantaneous slopes and normalized asymmetry.
        cc_slope = (stationary*c)@Q@c
        ss_slope = (stationary*s)@Q@s
        cs_slope = (stationary*c)@Q@s
        sc_slope = (stationary*s)@Q@c
        chi_matrix = (cs_slope-sc_slope)/(2*math.sqrt(cc_slope*ss_slope))
        assert abs(chi_matrix-float(row['chi'])) < cfg['tolerances']['generator_slope_absolute']
        reconstructed = 2*n*math.atanh(chi_matrix*math.tan(math.pi/n))
        assert abs(reconstructed-affinity) < tol
        assert abs(reconstructed-float(row['known_uniform_ring_affinity_reconstructed'])) < tol
        general_bound = 2*math.pi*abs(chi_matrix)
        assert general_bound <= abs(affinity)+tol
        assert abs(general_bound-float(row['general_max_cycle_affinity_lower_bound'])) < tol
        assert [v['lag'] for v in row['correlations']] == cfg['time_lags']
        for observation in row['correlations']:
            transition = expm(Q*observation['lag'])
            assert np.min(transition)>-tol
            assert np.max(abs(transition.sum(axis=1)-1))<tol
            assert np.max(abs(stationary@transition-stationary))<tol
            cc = (stationary*c)@transition@c
            ss = (stationary*s)@transition@s
            cs = (stationary*c)@transition@s
            sc = (stationary*s)@transition@c
            for key,value in [('C_cc',cc),('C_ss',ss),('C_cs',cs),('C_sc',sc),
                              ('ordered_asymmetry',cs-sc),('same_observable_asymmetry',cc-cc)]:
                error = abs(float(observation[key])-value)
                max_error = max(max_error,error)
                assert error<tol, (affinity,observation['lag'],key,error)
                checked += 1
        derived.append({'affinity':affinity,'chi_from_generator':float(chi_matrix),
                        'affinity_reconstructed_from_generator':float(reconstructed)})
    minus,zero,plus = data['cases']
    for m,z,p in zip(minus['correlations'],zero['correlations'],plus['correlations']):
        assert abs(float(m['C_cc'])-float(p['C_cc']))<tol
        assert abs(float(m['ordered_asymmetry'])+float(p['ordered_asymmetry']))<tol
        assert abs(float(z['ordered_asymmetry']))<tol
    return checked,max_error,derived


checked,max_error,derived = verify(cert)
rejections = []
for kind in ['reversed_drive_wrong_sign','driven_asymmetry_false_zero']:
    bad = copy.deepcopy(cert)
    if kind == 'reversed_drive_wrong_sign':
        row = bad['cases'][0]
        point = next(v for v in row['correlations'] if v['lag']==1)
        point['ordered_asymmetry'] = str(-float(point['ordered_asymmetry']))
    else:
        row = bad['cases'][2]
        point = next(v for v in row['correlations'] if v['lag']==1)
        point['ordered_asymmetry'] = '0'
    try:
        verify(bad)
    except AssertionError:
        rejections.append(kind)
    else:
        raise AssertionError('Checker accepted corrupted certificate: '+kind)
receipt = {'schema':'observer_cross_correlation_verification.v1','status':'PASS',
           'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
           'design_sha256':hashlib.sha256(D.read_bytes()).hexdigest(),
           'results_sha256':hashlib.sha256(R.read_bytes()).hexdigest(),
           'checker_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           'method':'Direct scipy.linalg.expm generator matrices; no producer import or Fourier formula used for finite-lag checks',
           'cases':len(cert['cases']), 'matrix_exponentials':len(cert['cases'])*len(cfg['time_lags']),
           'correlation_checks':checked,'max_absolute_correlation_error':max_error,
           'short_time_generator_checks':derived,'corrupted_certificates_rejected':rejections,
           'scope':'Exact declared model expectations with floating-point independent checks; not empirical data or proof of causality from observed correlation'}
(P/'OBSERVER_TEST_VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
