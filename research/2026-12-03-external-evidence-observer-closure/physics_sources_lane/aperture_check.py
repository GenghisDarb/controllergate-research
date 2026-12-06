"""Exact finite-aperture topological-charge example; no experimental data fitted.

Run with the dependency-rich Python runtime. See APERTURE_DESIGN.json.
The skyrmion field and degree calculation are established mathematics. This
artifact makes a relevant observation-model limitation explicit and reproducible.
"""
from pathlib import Path
import hashlib
import json
import math
import platform

import numpy as np
import scipy
from scipy.integrate import quad
import sympy as sp
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
design = json.loads((HERE / 'APERTURE_DESIGN.json').read_text())
x, y = sp.symbols('x y', real=True)
R, A, r = sp.symbols('R A r', positive=True)
d = x*x + y*y + R*R
S = sp.Matrix([2*R*x/d, 2*R*y/d, (x*x+y*y-R*R)/d])
assert sp.simplify(S.dot(S)) == 1
density = sp.factor(S.dot(S.diff(x).cross(S.diff(y))) / (4*sp.pi))
assert sp.simplify(density + R**2 / (sp.pi*d**2)) == 0
radial_density = density.subs({x:r, y:0})
finite_charge = sp.simplify(sp.integrate(2*sp.pi*r*radial_density, (r,0,A)))
assert sp.simplify(finite_charge + A**2/(A**2+R**2)) == 0
global_charge = sp.limit(finite_charge, A, sp.oo)
assert global_charge == -1

rows = []
for scale in design['scales_R']:
    radius = design['fixed_aperture_A']
    exact = -radius**2/(radius**2+scale**2)
    numeric, error = quad(lambda rr: -2*scale**2*rr/(rr*rr+scale*scale)**2,
                          0, radius, epsabs=1e-12, epsrel=1e-12)
    assert abs(numeric-exact) < 1e-11
    adaptive_radius = design['adaptive_aperture_ratio_A_over_R']*scale
    adaptive_charge = -adaptive_radius**2/(adaptive_radius**2+scale**2)
    rows.append({
        'scale_R': scale,
        'fixed_aperture_A': radius,
        'global_charge': int(global_charge),
        'fixed_aperture_charge': exact,
        'radial_quadrature_charge': numeric,
        'quadrature_error_estimate': error,
        'absolute_quadrature_difference': abs(numeric-exact),
        'adaptive_aperture_A': adaptive_radius,
        'adaptive_aperture_charge': adaptive_charge,
        'fixed_aperture_verdicts': {
            str(threshold): abs(exact) >= threshold
            for threshold in design['illustrative_absolute_charge_thresholds']
        }
    })

thresholds = [{'minimum_fraction_of_global_charge': u,
               'minimum_aperture_over_scale': math.sqrt(u/(1-u))}
              for u in design['illustrative_absolute_charge_thresholds']]
result = {
    'classification': 'Exact analytic and synthetic observation-model example; not new physical evidence',
    'design_sha256': hashlib.sha256((HERE/'APERTURE_DESIGN.json').read_bytes()).hexdigest(),
    'runtime': {'python': platform.python_version(), 'sympy': sp.__version__,
                'scipy': scipy.__version__, 'numpy': np.__version__},
    'unit_norm_verified': True,
    'density': str(density),
    'finite_disk_charge': str(finite_charge),
    'global_degree_for_all_positive_scales': int(global_charge),
    'rows': rows,
    'aperture_requirements': thresholds,
    'inference': 'The same global topological degree can produce different finite-aperture verdicts. A lower measured charge alone does not identify a topological transition.',
    'conditions': [
        'The field remains smooth and normalized, including at the origin.',
        'The boundary at infinity is constant and unchanged, so whole-plane degree is well-defined.',
        'A finite aperture generally has a nonconstant boundary field; its integrated density is not required to be an integer.',
        'The adaptive aperture holds the captured fraction constant in this symmetric scale-deformation model; it is not a general recovery theorem for noisy or singular fields.',
        'Physical changes, observer changes, and changes to the analysis domain must be registered separately.'
    ]
}
(HERE/'APERTURE_RESULTS.json').write_text(json.dumps(result,indent=2)+'\n')

xx = np.linspace(0,10,501)
fig, ax = plt.subplots(figsize=(8,4.8), constrained_layout=True)
ax.plot(xx, xx*xx/(1+xx*xx), color='#2355a6', lw=2.7,
        label='Charge fraction captured by the aperture')
ax.axhline(1, color='#555555', ls='--', lw=1.3, label='Global degree magnitude = 1')
ax.axhline(.95, color='#9f3d2a', ls=':', lw=1.8, label='Illustrative 95% threshold')
for row in rows:
    ratio = row['fixed_aperture_A']/row['scale_R']
    value = abs(row['fixed_aperture_charge'])
    ax.scatter([ratio],[value],s=58,color='#9f3d2a',zorder=3)
    ax.annotate(f"R = {row['scale_R']}, captured {value:.3f}",
                (ratio,value),xytext=(10,-26 if ratio>4 else -18),
                textcoords='offset points',fontsize=9)
ax.set(xlabel='Aperture radius / texture scale (A / R)',
       ylabel='Magnitude of integrated charge in the aperture',
       title='Finite view can change a topological-charge verdict',
       xlim=(0,10),ylim=(0,1.08))
ax.spines[['top','right']].set_visible(False)
ax.grid(alpha=.18)
ax.legend(loc='lower right',fontsize=8,frameon=False)
fig.savefig(HERE/'APERTURE_WITNESS.png',dpi=180)
plt.close(fig)
print(json.dumps(result,indent=2))
