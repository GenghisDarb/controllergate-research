"""Extend the retained real-offdiagonal theta-product model globally.

No new physical constant is fitted. Sign and integer-shift equivalences are
changes of modular representation, not physically hidden chirality.
"""
from pathlib import Path
import hashlib
import itertools
import json
import mpmath as mp

ROOT=Path(__file__).resolve().parent
DESIGN=ROOT/'FROZEN_DESIGN.json'
cfg=json.loads(DESIGN.read_text())['ghost_experiment']
mp.mp.dps=cfg['precision_decimal_digits']
even=[(a,b) for a in itertools.product((0,1),repeat=2)
      for b in itertools.product((0,1),repeat=2)
      if sum(x*y for x,y in zip(a,b))%2==0]


def number(x):
    if '/' in x:
        a,b=x.split('/');return mp.mpf(a)/mp.mpf(b)
    return mp.mpf(x)


def theta(a,b,z,radius):
    terms=[]
    for n,m in itertools.product(range(-radius,radius+1),repeat=2):
        u=mp.mpf(n)+mp.mpf(a[0])/2
        v=mp.mpf(m)+mp.mpf(a[1])/2
        exponent=-mp.pi*(u*u+v*v)+2j*mp.pi*(z*u*v+u*b[0]/2+v*b[1]/2)
        terms.append(mp.exp(exponent))
    return mp.fsum(terms)


def product(z,radius=None):
    r=cfg['summation_radius'] if radius is None else radius
    return mp.fprod(theta(a,b,z,r)**2 for a,b in even)


def fmt(x):return mp.nstr(x,55)


def main():
    rows=[];cache={}
    for zstr in cfg['z_values']:
        z=number(zstr);p=product(z);cache[zstr]=p
        rows.append({'z':zstr,'P10_real':fmt(mp.re(p)),'P10_imag':fmt(mp.im(p)),
                     'absolute_P10':fmt(abs(p)),
                     'exact_zero_by_modular_equivalence':z==mp.floor(z)})
    sym=[]
    for zstr in ('1/100','1/4','1/2','3/4'):
        z=number(zstr);p=cache[zstr]
        ev=abs(product(-z)-p);period=abs(product(z+1)-p)
        assert ev<mp.mpf('1e-60') and period<mp.mpf('1e-60')
        sym.append({'z':zstr,'even_symmetry_absolute_error':fmt(ev),'unit_period_absolute_error':fmt(period)})
    tail=abs(product(mp.mpf('.01'),cfg['independent_tail_check_radius'])-cache['1/100'])
    assert tail<mp.mpf('1e-60')
    eta=mp.gamma(mp.mpf(1)/4)/(2*mp.pi**(mp.mpf(3)/4))
    coefficient=2**14*mp.pi**2*eta**48
    observed=abs(cache['1/1000'])/mp.mpf('.001')**2
    assert abs(observed/coefficient-1)<mp.mpf('1e-5')
    assert abs(cache['1/2'])>abs(cache['3/4'])>abs(cache['1'])
    result={'schema':'ghost_modular_extension.v1','frozen_design_sha256':hashlib.sha256(DESIGN.read_bytes()).hexdigest(),
            'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'precision_decimal_digits':mp.mp.dps,'rows':rows,'symmetry_checks':sym,
            'radius7_vs8_absolute_error_at_0_01':fmt(tail),
            'weak_coupling_coefficient':fmt(coefficient),
            'observed_ratio_at_0_001':fmt(observed),
            'weak_coupling_relative_error_at_0_001':fmt(abs(observed/coefficient-1)),
            'global_monotonicity_counterexample':['1/2','3/4','1'],
            'analytic_statements':[
                'B=[[0,1],[1,0]] is integral symmetric, so Omega(z+1)=Omega(z)+B is a modular translation.',
                'A=diag(1,-1) gives Omega(-z)=A Omega(z) A^T; det(A)^10=1 for the weight10 product.',
                'Integer z is equivalent to the block-diagonal product; its zero is exact, not inferred from a finite-precision small number.',
                'The valid local quadratic signal is not a globally monotone coupling-strength scale.',
                'These symmetries are coordinate/basis redundancies; recovering the raw sign would not establish a new physical distinction.'
            ],
            'claim_boundary':'Continuation of a declared genus-two mathematical toy. No corrected ghost coefficient is identified as a physical constant; no fourteen-layer result or physical chirality is inferred.'}
    (ROOT/'GHOST_MODULAR_RESULTS.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'rows':len(rows),'symmetries':len(sym),'tail_error':fmt(tail),
                      'weak_coefficient':fmt(coefficient),'selected_values':[{k:v for k,v in x.items() if k in ('z','absolute_P10')} for x in rows if x['z'] in ('0','1/4','1/2','3/4','1')]},indent=2))


if __name__=='__main__':main()
