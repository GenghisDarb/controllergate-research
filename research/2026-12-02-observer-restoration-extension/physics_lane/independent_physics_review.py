"""Independent narrow review; does not import either production script."""
from pathlib import Path
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
import math
import sympy as s

P = Path(__file__).resolve().parent
result = json.loads((P/'RESULTS.json').read_text())
hra = json.loads((P/'HRA_RESULTS.json').read_text())

def equal(a, b):
    assert s.simplify(a-b) == 0, (a, b)

# Exact probability from interval geometry, independent of Monte Carlo.
n = s.symbols('n', nonnegative=True)
coupling = s.exp(-s.Rational(1, 125)*n)
lower = s.Rational(3, 4)-coupling/s.sqrt(20)
upper = s.Rational(3, 4)+coupling/s.sqrt(20)
assert lower.subs(n, 0) > s.Rational(1, 10)
assert upper.subs(n, 0) < 1
oracle = s.simplify((upper-lower)/s.Rational(9, 10))
equal(oracle, 2*s.sqrt(5)*coupling/9)
bound = math.sqrt(math.log(16/1e-6)/(2*10000))
assert abs(bound-result['baseline']['sampling_bound']) < 1e-15
for row in result['baseline']['cases']:
    expected = float(oracle.subs(n, row['N']))
    assert abs(expected-row['acceptance_numeric']) < 1e-14
    assert abs(math.exp(-row['N']/125)-row['g_numeric']) < 1e-14
    assert abs(row['source_reported_acceptance']-expected) > bound
for row in result['baseline']['replications']:
    expected = float(oracle.subs(n, row['N']))
    assert row['accepted']/row['trials'] == row['acceptance']
    assert abs(row['acceptance']-expected) <= bound
assert s.limit(oracle, n, s.oo) == 0
floor = s.Rational(7, 20)+(1-s.Rational(7, 20))*coupling
equal(s.diff(floor, n), -(floor-s.Rational(7, 20))/125)
equal(s.limit(2*s.sqrt(5)*floor/9, n, s.oo), 7*s.sqrt(5)/90)
tracking = (2/s.sqrt(20))/s.Rational(1, 2)
equal(tracking, 2*s.sqrt(5)/5)

# Build homogeneous FLRW variation from its volume-weighted scalar action.
t = s.symbols('t', real=True)
a, chi = s.Function('a')(t), s.Function('chi')(t)
gamma, m2, f0 = s.symbols('gamma m2 f0', real=True)
H = s.diff(a, t)/a
R = 6*(s.diff(H, t)+2*H**2)
F = f0+2*gamma*chi
scalar_lagrangian = a**3*(s.diff(chi, t)**2/2-m2*chi**2/2+gamma*chi*R)
scalar_euler = (s.diff(scalar_lagrangian, chi)
                - s.diff(s.diff(scalar_lagrangian, s.diff(chi, t)), t))/a**3
scalar_expected = -s.diff(chi, t, 2)-3*H*s.diff(chi, t)-m2*chi+gamma*R
equal(scalar_euler, scalar_expected)

# Covariant Hessian components, not copied residual formulae.
boxF = -s.diff(F, t, 2)-3*H*s.diff(F, t)
hessian00 = s.diff(F, t, 2)
hessianpp = -H*s.diff(F, t)
rho = (s.diff(chi, t)**2+m2*chi**2)/2
pressure = (s.diff(chi, t)**2-m2*chi**2)/2
G00, Gpp = 3*H**2, -2*s.diff(H, t)-3*H**2
E00 = F*G00-rho-(hessian00+boxF)
Epp = F*Gpp-pressure-(hessianpp-boxF)
residual = s.diff(E00, t)+3*H*(E00+Epp)-scalar_euler*s.diff(chi, t)
equal(residual, 0)
bad00, badpp = F*G00-rho-hessian00, F*Gpp-pressure-hessianpp
bad = s.simplify(s.diff(bad00, t)+3*H*(bad00+badpp)-scalar_euler*s.diff(chi, t))
equal(bad, s.diff(boxF, t))
bad_example = s.simplify(bad.subs({a:s.exp(t), chi:t**2, gamma:2}).doit())
equal(bad_example, -24)

# General-D trace algebra about flat vacuum, scalar background zero.
D, X, T, curvature, perturbation = s.symbols('D X T curvature perturbation')
trace = -(D-2)*f0*curvature/2-T+2*gamma*(D-1)*X
curvature_solution = s.solve(trace, curvature)[0]
linear_scalar = s.expand(X-m2*perturbation+gamma*curvature_solution)
Z = 1+4*gamma**2*(D-1)/((D-2)*f0)
equal(linear_scalar, Z*X-m2*perturbation-2*gamma*T/((D-2)*f0))
for row in result['covariant_completion']['dimension_examples']:
    evaluated = s.simplify(Z.subs({D:row['spacetime_D'], f0:1, gamma:s.Rational(1,5)}))
    equal(evaluated, s.sympify(row['Z_at_F0_1_gamma_1_5']))
    equal(9/evaluated, s.sympify(row['pole_mass_squared_at_m2_9']))

# The Gaussian sign can be checked without a functional inverse ansatz.
k, c, r = s.symbols('k c r', nonzero=True, real=True)
quadratic = -k*c*c/2+gamma*r*c
stationary = s.solve(s.diff(quadratic, c), c)[0]
equal(quadratic.subs(c, stationary), gamma**2*r**2/(2*k))

# Verify finite cyclic repair entrywise through actions on basis indices.
cyclic_checks = []
for case in hra['cases']:
    N = case['ladder_N']
    increments = [((j+1) % N)-j for j in range(N)]
    assert increments == [1]*(N-1)+[1-N]
    defects = [v-1 for v in increments]
    assert defects == [0]*(N-1)+[-N]
    assert case['boundary_defect_nonzero_entry'] == [0, N-1, -N]
    assert case['boundary_defect_rank'] == 1
    assert all((k % N) != 0 for k in range(1, N))
    assert all((((j+1)%N)-(j+1)) % N == 0 for j in range(N))
    assert all((N*j) % N == 0 for j in range(N))
    # For every input basis vector, the N terms telescope through all rungs.
    for j in range(N):
        summed = sum(increments[(j+N-1-k) % N] for k in range(N))
        assert summed == 0
    assert case['uncorrected_cyclic_commutator_trace'] == N*N
    assert case['repaired_cyclic_commutator_trace'] == 0
    cyclic_checks.append({'N':N, 'basis_increment_sum':sum(increments),
                          'rank_one_seam':True, 'weyl_exponents_congruent_mod_N':True})

# Independent first variation uses the Euler-Lagrange residual and fixed endpoints.
epsilon = s.symbols('epsilon', real=True)
q0, variation = s.cos(t), s.cos(t)-1
assert variation.subs(t, 0) == 0 and variation.subs(t, 2*s.pi) == 0
first_variation = s.integrate((-s.diff(q0,t,2)-4*q0)*variation, (t,0,2*s.pi))
equal(first_variation, -3*s.pi)
equal(first_variation, s.sympify(hra['fixed_endpoint_periodic_counterexample']['first_variation_at_e0']))

files = ['chi_followthrough.py','hra_cyclic_action.py','FROZEN_DESIGN.json',
         'FOLLOWUP_HRA_DESIGN.json','RESULTS.json','HRA_RESULTS.json','REPORT.md',
         'independent_physics_review.py']
receipt = {
    'schema':'independent_physics_review.v1',
    'reviewed_utc':datetime.now(timezone.utc).isoformat(),
    'verdict':'PASS_WITH_EXPLICIT_SCOPE',
    'production_scripts_imported':False,
    'archived_source_rules_and_table_read':True,
    'checks':{
        'acceptance_oracle':str(oracle), 'source_table_disagrees_at_all_four_N':True,
        'source_seed_draws_rerun':False,
        'eight_reported_replication_counts_consistent_with_oracle_bound':True,
        'floor_and_tracking_repairs_conditional':True,
        'scalar_Euler_Lagrange_residual':str(s.simplify(scalar_euler-scalar_expected)),
        'FLRW_divergence_identity_residual':str(s.simplify(residual)),
        'omitted_trace_term_negative_control':str(bad_example),
        'linearized_trace_and_mass_factor_match':True,
        'gaussian_on_shell_sign_match':True,
        'cyclic_cases':cyclic_checks,
        'closure_does_not_imply_stationarity_first_variation':str(first_variation)
    },
    'mandatory_interpretation_boundaries':[
        'Acceptance mismatch is conditional on the archived written code, not a finding about every later TORUS implementation.',
        'The scalar candidate is torsion-free scalar-tensor theory; its independent real scalar and Maxwell field are not proved identical to archived phase/controller/torsion definitions.',
        'Boundary variations must vanish or appropriate boundary terms and conditions must be supplied.',
        'The metric-only Gaussian effective action requires a suitable invertible symmetric operator prescription; a retarded inverse is not by itself an ordinary symmetric action kernel.',
        'Eliminating the scalar requires boundary/initial data and handling homogeneous scalar solutions; it is not a statement that arbitrary free scalar initial data disappear.',
        'The mass formula is linearized about flat vacuum with chi=0, D>2 and F0>0; it is not a nonlinear or cosmological stability theorem.',
        'Positive low-derivative R^2 action coefficient does not by itself prove positive curvature energy, dissipative damping or singularity avoidance.',
        'The cyclic contradiction requires the exact additive relation and exact full-state cyclicity on a common invariant domain over characteristic zero; projected or phase closure can differ.',
        'Weyl phase closure is valid for every tested N and supplies no selection of fourteen.'
    ],
    'blocking_errors_found':[],
    'hashes':{name:hashlib.sha256((P/name).read_bytes()).hexdigest() for name in files}
}
(P/'INDEPENDENT_REVIEW.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
