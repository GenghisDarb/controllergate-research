"""Independent verification of weak-field lane; never imports its producer.

Derive the scalar equation by eliminating the Jordan-frame trace, compute the
linearized Einstein tensor independently in Cartesian coordinates, and use a
Brans--Dicke field change as an amplitude cross-check. Check every reported
numeric row, the exact long-range compatibility endpoint, and selected mutants.
Run: python independent_weak_field_review.py
Requires SymPy; no network, observations, producer execution, or data fitting.
"""
from pathlib import Path
from datetime import datetime, timezone
from fractions import Fraction
import copy
import hashlib
import json
import math
import sympy as s

P = Path(__file__).resolve().parent
spec = json.loads((P / 'FROZEN_SPEC.json').read_text())
reported = json.loads((P / 'RESULTS.json').read_text())
checks = []


def checked(name, condition):
    if not bool(condition):
        raise AssertionError(name)
    checks.append(name)


def zero(name, expression):
    checked(name, s.simplify(expression) == 0)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


M, g, m, chi, T, L, R = s.symbols('M g m chi T L R', real=True)
b = s.Symbol('b', real=True)
# L denotes Box chi. Canonical scalar equation and metric trace follow directly
# from S = integral sqrt(-g)[F R/2 - (dchi)^2/2 - m²chi²/2], F=M²+2g chi.
trace_solution = s.solve(s.Eq(-M**2 * R, T - 6*g*L), R)[0]
scalar_equation = s.expand(L - m**2*chi + g*trace_solution)
Z = s.simplify(scalar_equation.coeff(L))
zero('trace elimination yields positive kinetic factor', Z - (1+6*g**2/M**2))
zero('trace elimination source sign', scalar_equation - (Z*L-m**2*chi-g*T/M**2))
physical_mass_squared = s.simplify(m**2/Z)

# Compute G_mu_nu at linear order from the generic static metric; this does not
# substitute the producer's potentials or its coefficients into a known formula.
t, x, y, z = s.symbols('t x y z', real=True)
coords = [t, x, y, z]
U = s.Function('U')(x, y, z)
V = s.Function('V')(x, y, z)
eta = [-1, 1, 1, 1]
h = s.diag(2*U, 2*V, 2*V, 2*V)
trace_h = sum(eta[k]*h[k, k] for k in range(4))
ricci = s.zeros(4)
for i in range(4):
    for j in range(4):
        divergence = sum(eta[k]*(s.diff(h[k, j], coords[k], coords[i])
                          + s.diff(h[k, i], coords[k], coords[j])) for k in range(4))
        box_h = sum(eta[k]*s.diff(h[i, j], coords[k], 2) for k in range(4))
        ricci[i, j] = s.simplify((divergence-box_h-s.diff(trace_h, coords[i], coords[j]))/2)
ricci_scalar = s.simplify(sum(eta[k]*ricci[k, k] for k in range(4)))
einstein = s.Matrix(4, 4, lambda i, j: ricci[i, j]
                    - (eta[i]*ricci_scalar/2 if i == j else 0))
lap = lambda f: sum(s.diff(f, q, 2) for q in [x, y, z])
zero('direct linear Einstein tensor 00 sign', einstein[0, 0] + 2*lap(V))
zero('direct linear Einstein tensor offdiagonal sign', einstein[1, 2] - s.diff(U-V, x, y))
# M²G00 = rho + lap(deltaF), so V=U_tensor-deltaF/(2M²).
# M²G12 = d12(deltaF), so U=U_tensor+deltaF/(2M²); decaying sourced branch.
u0, df = s.symbols('U_tensor deltaF')
ut = u0 + df/(2*M**2)
us = u0 - df/(2*M**2)
zero('metric potential difference', M**2*(ut-us)-df)
zero('metric 00 sourced relation', -2*M**2*(us-u0)-df)

r, mu, mass_source = s.symbols('r mu mass_source', positive=True)
green = s.exp(-mu*r)/r
zero('Yukawa equation off origin', s.diff(green,r,2)+2*s.diff(green,r)/r-mu**2*green)
zero('Yukawa delta source normalization from flux', s.limit(4*s.pi*r**2*s.diff(green,r),r,0,dir='+')+4*s.pi)
# Static T=-rho: (lap-mu²)chi = -g rho/(M²Z). Flux fixes coefficient.
scalar_solution = g*mass_source*green/(4*s.pi*M**2*Z)
tensor_potential = mass_source/(8*s.pi*M**2*r)
amplitude = s.simplify((2*g*scalar_solution/(2*M**2))/(tensor_potential*s.exp(-mu*r)))
a = s.factor(amplitude.subs(g, b*M))
zero('source normalization gives Yukawa amplitude', a - 2*b**2/(1+6*b**2))

# Independent kinetic normalization via phi=F. For g != 0,
# -(dchi)^2/2=-(dphi)^2/(8g²) = -omega(phi)(dphi)^2/(2phi).
# Hence omega(phi0)=M²/(4g²); the g=0 limit is checked separately.
omega0 = 1/(4*b**2)
zero('Brans-Dicke amplitude cross-check', a - 1/(2*omega0+3))
gamma_long = s.factor((omega0+1)/(omega0+2))
zero('Brans-Dicke and metric ratios agree', gamma_long-(1-a)/(1+a))
zero('sign alias', gamma_long.subs(b,-b)-gamma_long)
zero('zero coupling GR limit', s.limit(gamma_long,b,0)-1)
zero('large coupling limit', s.limit(gamma_long,b,s.oo)-s.Rational(1,2))
zero('gamma monotonic for positive b', s.diff(gamma_long,b)+8*b/(1+8*b**2)**2)
time_potential = tensor_potential*(1+a*s.exp(-mu*r))
force_extra = s.simplify(s.diff(time_potential,r)/s.diff(tensor_potential,r)-1)
zero('force derivative and its extra range factor', force_extra-a*(1+mu*r)*s.exp(-mu*r))
zero('positive mass short-range GR limit', s.limit((1-a*s.exp(-mu*r))/(1+a*s.exp(-mu*r)),r,s.oo)-1)

# Re-derive the endpoint from the recorded original measurement, then solve the
# inequality in q=b². No rounded fitted quantity enters the exact endpoint.
central = Fraction(21, 1000000)
error = Fraction(23, 1000000)
lower_f = 1+central-2*error
upper_f = 1+central+2*error
def exact(q):
    return s.Rational(q.numerator, q.denominator)
lower, upper = exact(lower_f), exact(upper_f)
delta = 1-lower
b2max = s.factor(delta/(4-8*delta))
zero('published chosen endpoint exact', lower-s.Rational(39999,40000))
zero('exact squared bound', b2max-s.Rational(1,159992))
zero('boundary is included', gamma_long.subs(b,s.sqrt(b2max))-lower)
zero('maximum Yukawa amplitude at endpoint', a.subs(b,s.sqrt(b2max))-s.Rational(1,79999))
checked('candidate gamma upper bound makes observed upper endpoint inactive', upper > 1)


def validate_result(data):
    assert data['spec_sha256'] == digest(P/'FROZEN_SPEC.json')
    assert data['producer_sha256'] == digest(P/'weak_field_check.py')
    d = data['derived']
    syms = {'b':b}
    assert s.simplify(s.sympify(d['Z'],locals=syms)-Z.subs(g,b*M)) == 0
    assert s.simplify(s.sympify(d['a'],locals=syms)-a) == 0
    assert s.simplify(s.sympify(d['long_range_gamma'],locals=syms)-gamma_long) == 0
    assert d['mass_squared'] == 'm^2/(1+6b^2)'
    assert d['force_extra_fraction'] == 'a*(1+mu*r)*exp(-mu*r)'
    assert d['tensor_G'] == '1/(8*pi*M^2)'
    assert d['long_range_measured_G'] == 'tensor_G*(1+a)'
    assert d['b_sign_alias'] is True
    c = data['cassini_comparison']
    assert math.isclose(c['central_gamma_minus_one'],float(central),rel_tol=1e-14)
    assert math.isclose(c['quoted_error'],float(error),rel_tol=1e-14)
    assert s.Rational(c['lower_gamma_exact']) == lower
    assert s.Rational(c['b_squared_max_exact']) == b2max
    assert s.simplify(s.sympify(c['b_max_exact'])**2-b2max) == 0
    assert s.Rational(c['a_max_exact']) == s.Rational(1,79999)
    assert math.isclose(c['b_max_numeric'],float(s.sqrt(b2max)),rel_tol=1e-14)
    assert 'not raw data fit' in c['scope'] and 'long range' in c['scope']
    bs = [s.Rational(v) for v in spec['numeric_grid']['b_rationals']]
    xs = [s.Rational(v) for v in spec['numeric_grid']['mu_r_rationals']]
    assert len(data['long_range_examples']) == len(bs)
    for bv, row in zip(bs,data['long_range_examples']):
        av, gv = a.subs(b,bv),gamma_long.subs(b,bv)
        assert s.Rational(row['b']) == bv
        assert s.Rational(row['a_exact']) == av
        assert s.Rational(row['gamma_exact']) == gv
        assert math.isclose(row['gamma_minus_one'],float(gv-1),rel_tol=1e-13,abs_tol=1e-18)
        assert row['inside_published_two_sigma_interval'] == bool(lower <= gv <= upper)
    assert len(data['local_grid']) == len(bs)*len(xs)
    for row,(bv,xv) in zip(data['local_grid'],[(bv,xv) for bv in bs for xv in xs]):
        assert s.Rational(row['b']) == bv and s.Rational(row['mu_r']) == xv
        # Independent numeric implementation uses Python exp, not producer SymPy float.
        eps = float(a.subs(b,bv))*math.exp(-float(xv))
        expected = {'metric_ratio':(1-eps)/(1+eps),
                    'potential_extra_fraction':eps,
                    'force_extra_fraction':eps*(1+float(xv))}
        for key,value in expected.items():
            assert math.isclose(row[key],value,rel_tol=5e-13,abs_tol=1e-30)
        assert row['observational_classification'] == 'not applied outside long-range row; this is a local response grid'
    assert len(data['local_response_aliases']) == 3
    for row in data['local_response_aliases']:
        av = s.Rational(row['a']); qv = s.Rational(row['b_squared'])
        xv = s.sympify(row['mu_r'])
        assert s.simplify(a.subs(b**2,qv)-av) == 0
        alias_gamma = (1-av*s.exp(-xv))/(1+av*s.exp(-xv))
        assert s.simplify(alias_gamma-s.Rational(row['same_metric_ratio'])) == 0
        assert s.Rational(row['same_metric_ratio']) == s.Rational(999,1001)
        assert row['status'] == 'analytic identification example; not Cassini geometry'
    assert data['physical_interpretation'] == 'Constrains a newly stated conventional candidate; does not confirm TORUS or fix its free parameters.'
    return True


checked('all declared results and numeric rows independently reproduced',validate_result(reported))
mutants = []
mutations = [
    ('lost factor two', lambda d: d['derived'].__setitem__('a','b**2/(1+6*b**2)')),
    ('inverted gamma',lambda d:d['derived'].__setitem__('long_range_gamma','(1+8*b**2)/(1+4*b**2)')),
    ('rounded exact threshold',lambda d:d['cassini_comparison'].__setitem__('b_squared_max_exact','1/160000')),
    ('force replaced by potential',lambda d:d['local_grid'][29].__setitem__('force_extra_fraction',d['local_grid'][29]['potential_extra_fraction'])),
    ('local grid claimed as Cassini fit',lambda d:d['local_grid'][1].__setitem__('observational_classification','Cassini allowed')),
    ('scope promoted to confirmation',lambda d:d.__setitem__('physical_interpretation','Confirms TORUS.')),
]
for name, mutate in mutations:
    altered = copy.deepcopy(reported)
    mutate(altered)
    try:
        validate_result(altered)
    except AssertionError:
        mutants.append({'mutation':name,'rejected':True})
    else:
        raise AssertionError('Verifier accepted mutation: '+name)

receipt = {
    'schema':'independent_weak_field_review.v1',
    'verified_utc':datetime.now(timezone.utc).isoformat(),
    'status':'PASS_WITH_EXPLICIT_SCOPE',
    'independence':'No producer imports or execution. Jordan trace elimination, directly computed linearized Einstein tensor, Brans-Dicke variable change, independently evaluated full numeric grid.',
    'files':{name:digest(P/name) for name in ['FROZEN_SPEC.json','weak_field_check.py','RESULTS.json','independent_weak_field_review.py']},
    'symbolic_and_schema_checks':checks,
    'counts':{'named_checks':len(checks),'long_range_rows':8,'finite_range_response_rows':32,'local_parameter_aliases':3,'negative_mutations_rejected':len(mutants)},
    'mutation_checks':mutants,
    'independent_derived':{'omega0':'1/(4*b^2), b != 0','Z':str(Z.subs(g,b*M)),
        'physical_mass_squared':str(physical_mass_squared.subs(g,b*M)),
        'amplitude':str(a),'long_range_gamma':str(gamma_long),'b_squared_max':str(b2max),
        'b_max':str(s.sqrt(b2max)),'source_green_flux':'-4*pi'},
    'source_review':[
        {'url':'https://link.springer.com/article/10.1140/epjc/s10052-024-12723-8','equations':[24,26,27,30,58],
         'status':'Read independently; normalized metric/mass formulas and chosen published endpoint agree.'},
        {'url':'https://pubmed.ncbi.nlm.nih.gov/14508481/','doi':'10.1038/nature01997',
         'status':'Read independently; original reported gamma-1 and quoted uncertainty agree.'}],
    'scope':{
        'claim_type':'Conditional weak-field prediction and published-interval compatibility calculation',
        'not_an_empirical_fit':True,'not_confirmation_of_torus':True,
        'finite_range_data_constraints_not_computed':True,
        'coupling_and_mass_not_inferred_from_tld':True,
        'positive_tensor_coupling_required':'F>0 in the perturbative neighborhood; F0=M²>0 does not prove global positivity for all chi',
        'source_and_homogeneous_conditions_required':True,
        'allowed_by_endpoint_does_not_mean_complete_viability':True},
    'issues':[
        {'severity':'scope','item':'The specification promises trace elimination and the delta-source coefficient; the producer verifies equivalent normalization but does not explicitly derive the trace or delta flux. This independent script supplies both.'},
        {'severity':'editorial','item':'This is a conventional scalar-tensor candidate extension. The calculation cannot establish the TLD layer count, observer mechanism, closure selection, or physical significance of a sign for b.'}]
}
(P/'INDEPENDENT_REVIEW.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'status':receipt['status'],'counts':receipt['counts'],
                  'b_squared_max':str(b2max),'receipt':'INDEPENDENT_REVIEW.json'},indent=2))
