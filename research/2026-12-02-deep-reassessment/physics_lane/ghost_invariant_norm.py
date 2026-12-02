"""Standard modular-weight normalization applied to the corrected ghost toy."""
from pathlib import Path
import hashlib
import itertools
import json
import mpmath as mp

ROOT=Path(__file__).resolve().parent
specpath=ROOT/'FOLLOWUP_GHOST_NORM_DESIGN.json'
cfg=json.loads(specpath.read_text())
mp.mp.dps=cfg['precision_decimal_digits']
even=[(a,b) for a in itertools.product((0,1),repeat=2)
      for b in itertools.product((0,1),repeat=2)
      if sum(x*y for x,y in zip(a,b))%2==0]


def theta(a,b,omega):
    r=cfg['summation_radius'];terms=[]
    for n,m in itertools.product(range(-r,r+1),repeat=2):
        u=mp.mpf(n)+mp.mpf(a[0])/2;v=mp.mpf(m)+mp.mpf(a[1])/2
        exponent=mp.pi*1j*(omega[0,0]*u*u+2*omega[0,1]*u*v+omega[1,1]*v*v+u*b[0]+v*b[1])
        terms.append(mp.exp(exponent))
    return mp.fsum(terms)


def product(omega):return mp.fprod(theta(a,b,omega)**2 for a,b in even)
def norm(omega,p):return mp.det(mp.matrix([[mp.im(v) for v in row] for row in omega.tolist()]))**5*abs(p)
def fmt(x):return mp.nstr(x,60)


def main():
    rows=[]
    for zs in cfg['inputs']:
        a,b=zs.split('/');z=mp.mpf(a)/mp.mpf(b)
        omega=mp.matrix([[1j,z],[z,1j]]);transformed=-omega**-1
        p=product(omega);pt=product(transformed)
        expected=mp.det(omega)**10*p
        weight_error=abs(pt-expected)/abs(expected)
        i=norm(omega,p);it=norm(transformed,pt)
        invariant_error=abs(i-it)/i
        assert weight_error<mp.mpf(cfg['acceptance_relative_error'])
        assert invariant_error<mp.mpf(cfg['acceptance_relative_error'])
        rows.append({'z':zs,'raw_original':fmt(abs(p)),'raw_transformed':fmt(abs(pt)),
                     'raw_magnitude_ratio':fmt(abs(pt)/abs(p)),
                     'predicted_ratio':fmt((1+z*z)**10),
                     'normalized_original':fmt(i),'normalized_transformed':fmt(it),
                     'weight_relative_error':fmt(weight_error),
                     'normalized_relative_error':fmt(invariant_error)})
    result={'schema':'ghost_invariant_norm_results.v1',
            'followup_design_sha256':hashlib.sha256(specpath.read_bytes()).hexdigest(),
            'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'status':'THREE_DECLARED_TRANSFORM_CHECKS_PASS',
            'precision_decimal_digits':mp.mp.dps,'rows':rows,
            'proof':'det Im(Omega prime)=det Im(Omega)/abs(det(C Omega+D))^2 and a weight10 modular form multiplies by det(C Omega+D)^10. The fifth power times magnitude therefore cancels the basis factor.',
            'preservation':'On the earlier real-offdiagonal family Im(Omega)=I, so the normalized diagnostic equals the earlier raw magnitude exactly.',
            'novelty':'Application of established modular normalization to the project toy; not a new modular theorem or physical constant.'}
    (ROOT/'GHOST_INVARIANT_RESULTS.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
