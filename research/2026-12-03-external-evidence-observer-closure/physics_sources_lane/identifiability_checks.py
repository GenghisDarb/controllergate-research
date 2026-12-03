"""Synthetic/analytic checks declared in FROZEN_DESIGN.json.

No outside experimental data are fitted. No physical cosmology is replicated.
Outputs illustrate what an experiment can and cannot identify from its retained
observables; the algebraic equivalences are elementary, established mathematics.
"""
from pathlib import Path
import json
import math
import hashlib
import platform
import numpy as np
import scipy
from scipy.linalg import expm
import sympy as sp

HERE = Path(__file__).resolve().parent
design = json.loads((HERE / 'FROZEN_DESIGN.json').read_text())
d = design['check_1']
transitions = d['generator_transitions']
Q = np.zeros((4, 4))
for i, j, rate in transitions:
    Q[j, i] += rate
    Q[i, i] -= rate
p0 = np.array(d['initial_distribution'], dtype=float)
t = np.linspace(d['time_grid']['start'], d['time_grid']['stop'], d['time_grid']['count'])
base = np.array([expm(Q * tt) @ p0 for tt in t])
common_rows = []
for f in d['factors']:
    scaled = np.array([expm((Q / f) * (f * tt)) @ p0 for tt in t])
    common_rows.append({'f': f, 'max_absolute_error': float(np.max(np.abs(scaled-base))),
                        'max_total_variation': float(np.max(np.sum(np.abs(scaled-base),axis=1)/2))})

f = 3.0
Qbroken = Q / f
extra = transitions[0][2] * (1 - 1/f)
Qbroken[1,0] += extra
Qbroken[0,0] -= extra
broken = np.array([expm(Qbroken * (f * tt)) @ p0 for tt in t])
tv = np.sum(np.abs(broken-base), axis=1)/2
physical_clock_fixed = np.array([expm((Q/f)*tt) @ p0 for tt in t])
fixed_tv = np.sum(np.abs(physical_clock_fixed-base), axis=1)/2

# Symbolic log-ratio Jacobian, divided by log(f): r_i = (b-a_i)*log(f).
# The stated ranks require fixed f>0 and f!=1. At f=1 the ratio Jacobian is zero.
# A common shift to every a_i and b is exactly invisible for any m.
m = 7
J = sp.zeros(m,m+1)
for i in range(m):
    J[i,i] = -1
    J[i,m] = 1
null = J.nullspace()
assert J.rank() == m
assert null == [sp.ones(m+1,1)]
J_external = J.col_join(sp.Matrix([[0]*m+[1]]))
assert J_external.rank() == m+1
g, dt, fs = sp.symbols('Gamma delta_t f', positive=True)
survival_ratio = sp.simplify(sp.exp(-(g/fs)*(fs*dt))/sp.exp(-g*dt))
assert survival_ratio == 1

# Temporal double-slit toy. We divide by the common |G(nu)|^2, so below
# intensities are normalized envelope-free interference factors in [0,4].
d2 = design['check_2']['parameters']
nus = np.array(d2['detunings_THz'], dtype=float)
delta = d2['original_delay_fs'] * 1e-3  # ps
delta_alt = d2['alternative_delay_fs'] * 1e-3
phase_model = 2+2*np.cos(2*np.pi*nus*delta+np.pi)
delay_model = 2+2*np.cos(2*np.pi*nus*delta_alt)
optical_rows = [{'detuning_THz':float(nu), 'phase_pi_model':float(a),
                 'delay_only_model':float(b), 'absolute_difference':float(abs(a-b))}
                for nu,a,b in zip(nus,phase_model,delay_model)]
reference = next(row for row in optical_rows if row['detuning_THz']==d2['reference_detuning_THz'])
assert reference['absolute_difference'] < 1e-12
assert max(row['absolute_difference'] for row in optical_rows) > 1

# Here f0 is a measured carrier frequency, not a universal bound.
carrier_THz = 230.2
carrier_period_fs = 1000/carrier_THz

result = {
    'classification':'synthetic plus exact analytic demonstration; not original physical evidence',
    'runtime':{'python':platform.python_version(), 'numpy':np.__version__, 'scipy':scipy.__version__, 'sympy':sp.__version__},
    'design_sha256':hashlib.sha256((HERE/'FROZEN_DESIGN.json').read_bytes()).hexdigest(),
    'generator_column_sums':Q.sum(axis=0).tolist(),
    'common_scaling':common_rows,
    'one_channel_break':{'f':f,'max_total_variation':float(tv.max()),'time_of_max_in_baseline_units':float(t[tv.argmax()]),
                        'baseline_final':base[-1].tolist(),'changed_final':broken[-1].tolist(),
                        'final_total_variation':float(tv[-1])},
    'external_fixed_clock':{'f':f, 'max_total_variation':float(fixed_tv.max()),'final_total_variation':float(fixed_tv[-1])},
    'symbolic_identifiability':{'channels':m,'parameters':m+1,'ratio_only_rank':J.rank(),
                                'rank_assumption':'fixed f>0, f!=1; displayed J is normalized by log(f)',
                                'null_vector':[1]*(m+1),'rank_with_independent_clock':J_external.rank(),
                                'paired_survival_ratio':str(survival_ratio)},
    'optical_phase_delay':{'rows':optical_rows,'reference_detuning_equal':reference,
                           'carrier_frequency_THz':carrier_THz,'carrier_period_fs':carrier_period_fs,
                           'caveat':'Broadband intensity need not reconstruct an arbitrary complex aperture; registered delay or phase-sensitive data are required for a general inversion.'},
    'conclusions':[
        'A shared positive change of rate and internal clock can preserve the entire orbit indexed by that clock.',
        'The exact common-scaling direction is unidentifiable from rate ratios; relative rate changes or an external clock restore information.',
        'Equality of BBN abundance outputs under deliberately paired rescalings is a consistency check conditional on those rescalings, not a preference test for a model.',
        'A scalar optical pi phase at one detuning is ambiguous with a delay change; independent calibration and multichannel acquisition are necessary.',
        'No result identifies 14 or physical time reversal.'
    ]
}
(HERE/'IDENTIFIABILITY_RESULTS.json').write_text(json.dumps(result,indent=2,default=int)+'\n')
print(json.dumps({k:result[k] for k in ['common_scaling','one_channel_break','external_fixed_clock','symbolic_identifiability']},indent=2,default=int))
print('optical reference equality:',reference)
print('carrier period fs:',carrier_period_fs)
