"""Weak-field consequences of the previously declared scalar candidate.

No observed data are fitted. The Cassini comparison uses a published long-range
two-error-bar compatibility endpoint, not a new experimental likelihood.
"""
from pathlib import Path
import hashlib
import json
import sympy as s

P=Path(__file__).resolve().parent
cfg=json.loads((P/'FROZEN_SPEC.json').read_text())
M,m,g,r,mu,Ms=s.symbols('M m gamma_c r mu M_source',positive=True)
b=s.symbols('b',real=True)
chi=s.symbols('chi',real=True)
F=M**2+2*g*chi
Z=1+6*g**2/M**2
K=M**2*(1/F+s.Rational(3,2)*(s.diff(F,chi)/F)**2)
assert s.simplify(K.subs(chi,0)-Z)==0
matter_log=-s.log(F/M**2)/2
beta=s.simplify(M*s.diff(matter_log,chi).subs(chi,0)/s.sqrt(Z))
a=s.simplify(2*beta**2)
assert s.simplify(a-2*g**2/(M**2+6*g**2))==0
# Primary formula, with common normalization factored from the action:
# F_lit=F/M^2 and W_lit=1/M^2.
Flit=F/M**2;Wlit=1/M**2
a_lit=(s.diff(Flit,chi)**2/(3*s.diff(Flit,chi)**2+2*Flit*Wlit)).subs(chi,0)
assert s.simplify(a-a_lit)==0
mass_lit=(Flit*s.diff(m**2*chi**2/M**2,chi,2)/(3*s.diff(Flit,chi)**2+2*Flit*Wlit)).subs(chi,0)
assert s.simplify(mass_lit-m**2/Z)==0

green=s.exp(-mu*r)/r
assert s.simplify(s.diff(green,r,2)+2*s.diff(green,r)/r-mu**2*green)==0
scalar=g*Ms/(4*s.pi*M**2*Z)*green
U=Ms/(8*s.pi*M**2*r)
deltaF=2*g*scalar
assert s.simplify(deltaF/(2*M**2)-a*U*s.exp(-mu*r))==0
Ut=U*(1+a*s.exp(-mu*r));Us=U*(1-a*s.exp(-mu*r))
ratio=s.simplify(Us/Ut)
force=s.simplify((-s.diff(Ut,r))/(-s.diff(U,r))-1)
assert s.simplify(force-a*(1+mu*r)*s.exp(-mu*r))==0
ab=s.simplify(a.subs(g,b*M));Zb=s.simplify(Z.subs(g,b*M))
long=s.factor(ratio.subs({g:b*M,mu:0}))
assert s.simplify(long-(1+4*b*b)/(1+8*b*b))==0
assert s.simplify(long.subs(b,-b)-long)==0
assert long.subs(b,0)==1
assert s.limit(long,b,s.oo)==s.Rational(1,2)
assert s.limit(ratio,mu,s.oo)==1
assert s.simplify(s.diff(long,b)+8*b/(1+8*b*b)**2)==0

lower=s.Rational(cfg['published_comparison']['lower_gamma_exact'])
b2max=s.solve(s.Eq((1+4*s.Symbol('q'))/(1+8*s.Symbol('q')),lower),s.Symbol('q'))[0]
assert b2max==s.Rational(1,159992)
bmax=s.sqrt(b2max)
assert s.simplify(long.subs(b,bmax)-lower)==0
long_rows=[];grid=[]
for bv in map(s.Rational,cfg['numeric_grid']['b_rationals']):
 value=s.factor(long.subs(b,bv))
 long_rows.append({'b':str(bv),'a_exact':str(ab.subs(b,bv)),
                  'gamma_exact':str(value),'gamma_minus_one':float(value-1),
                  'inside_published_two_sigma_interval':bool(value>=lower)})
 for x in map(s.Rational,cfg['numeric_grid']['mu_r_rationals']):
  av=ab.subs(b,bv);e=s.exp(-x)
  grid.append({'b':str(bv),'mu_r':str(x),'metric_ratio':float((1-av*e)/(1+av*e)),
               'potential_extra_fraction':float(av*e),'force_extra_fraction':float(av*(1+x)*e),
               'observational_classification':'not applied outside long-range row; this is a local response grid'})

# Explicitly wrong formulas must differ on the fixed nonzero sample.
sample={b:s.Rational(1,5)}
controls={
 'missing_factor_two_in_amplitude_rejected': bool(s.simplify((ab/2-ab).subs(sample))!=0),
 'confusing_potential_with_force_rejected':bool(s.simplify((ab*s.exp(-1)-ab*2*s.exp(-1)).subs(sample))!=0),
 'inverted_metric_ratio_rejected': bool(s.simplify((1/long-long).subs(sample))!=0),
 'coupling_sign_is_not_observable_here': bool(s.simplify(long.subs(b,-b)-long)==0)
}
assert all(controls.values())

# One local ratio cannot separately identify amplitude and range.
q=s.Rational(1,1000)
aliases=[]
for av in [s.Rational(1,1000),s.Rational(1,100),s.Rational(1,10)]:
 bv2=s.simplify(av/(2-6*av));x=s.log(av/q)
 assert s.simplify((1-av*s.exp(-x))/(1+av*s.exp(-x))-(1-q)/(1+q))==0
 aliases.append({'a':str(av),'b_squared':str(bv2),'mu_r':str(x),'same_metric_ratio':str((1-q)/(1+q)),
                 'status':'analytic identification example; not Cassini geometry'})

out={'schema':'weak_field_results.v1','spec_sha256':hashlib.sha256((P/'FROZEN_SPEC.json').read_bytes()).hexdigest(),
     'producer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
     'derived':{'Z':str(Zb),'a':str(ab),'long_range_gamma':str(long),'mass_squared':'m^2/(1+6b^2)',
                'force_extra_fraction':'a*(1+mu*r)*exp(-mu*r)','b_sign_alias':True,
                'tensor_G':'1/(8*pi*M^2)','long_range_measured_G':'tensor_G*(1+a)'},
     'cassini_comparison':{'central_gamma_minus_one':2.1e-5,'quoted_error':2.3e-5,
       'interval_convention':'central +/-2 quoted errors, Gaussian interpretation from primary theory comparison; compatibility check only',
       'lower_gamma_exact':str(lower),'b_max_exact':str(bmax),'b_max_numeric':float(bmax),
       'b_squared_max_exact':str(b2max),'a_max_exact':str(s.factor(ab.subs(b,bmax))),
       'scope':'unscreened long range across experimental region, weak point-source model; not raw data fit or all-gravity viability'},
     'long_range_examples':long_rows,'local_grid':grid,'local_response_aliases':aliases,'negative_controls':controls,
     'symbolic_identities_passed':True,'primary_metric_formula_match':True,
     'physical_interpretation':'Constrains a newly stated conventional candidate; does not confirm TORUS or fix its free parameters.'}
(P/'RESULTS.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'bound':out['cassini_comparison'],'examples':long_rows,'local_grid_cases':len(grid),'status':'PASS'},indent=2))
