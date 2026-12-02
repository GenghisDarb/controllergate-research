"""Exact positive-speed Hurwitz classification for two declared decimal models.

This is an algebraic extension of an existing numerical benchmark repair.
It is not a certificate for uncertain measured bicycles or nonlinear dynamics.
"""
from __future__ import annotations
from pathlib import Path
from decimal import Decimal
from datetime import datetime, timezone
import json, hashlib
import sympy as s
import numpy as np

HERE = Path(__file__).resolve().parent
u, v, lam = s.symbols('u v lam', real=True)

def q(x):
    return s.Rational(str(x))

def primitive(expr):
    p=s.Poly(s.expand(expr),u,domain=s.QQ)
    scale, integer=p.clear_denoms()
    content, pp=integer.primitive()
    # Retain sign. All removed factors above are positive here.
    assert scale>0 and content>0
    return pp

def matrix_pencil(mats,g):
    M,C,K0,K2=[s.Matrix([[q(x) for x in row] for row in mats[k]]) for k in ['M','C1','K0','K2']]
    p=s.Poly(s.expand((lam**2*M+lam*v*C+g*K0+v**2*K2).det()),lam)
    a4,a3,a2,a1,a0=p.all_coeffs()
    d2=s.expand(a3*a2-a4*a1)
    d3=s.expand(a3*a2*a1-a4*a1*a1-a3*a3*a0)
    reduced={
       'a3_over_v':s.cancel(a3/v),
       'delta2_over_v':s.cancel(d2/v),
       'delta3_over_v2':s.cancel(d3/v**2),
       'a0':a0,
    }
    pol={}
    for name,e in reduced.items():
        e=s.Poly(e,v)
        assert all(k[0]%2==0 for k in e.monoms())
        eu=sum(c*u**(k[0]//2) for k,c in e.terms())
        pol[name]=primitive(eu)
    assert a4>0
    return (M,C,K0,K2),p,pol,a4

def certificate(mats,g):
    matrices,p,pol,a4=matrix_pencil(mats,g)
    all_roots=[]; descriptions={}
    for name,P in pol.items():
        roots=[]
        for (lo,hi),mult in P.intervals(eps=s.Rational(1,10**26)):
            if hi<=0: continue
            assert lo>0
            root={'lo':str(lo),'hi':str(hi),'multiplicity':int(mult),'speed_approx':float(s.sqrt((lo+hi)/2))}
            roots.append(root);all_roots.append((lo,hi,name,mult))
        descriptions[name]={'coefficients_high_to_low':[str(x) for x in P.all_coeffs()], 'positive_root_intervals_u':roots}
    all_roots.sort(key=lambda r:r[0])
    assert all(all_roots[i][1]<all_roots[i+1][0] for i in range(len(all_roots)-1))
    ranges=[]
    for i in range(len(all_roots)+1):
        left=s.Rational(0) if i==0 else all_roots[i-1][1]
        right=None if i==len(all_roots) else all_roots[i][0]
        sample=left+1 if right is None else (left+right)/2
        signs={name:int(s.sign(P.eval(sample))) for name,P in pol.items()}
        ranges.append({'lower_root':None if i==0 else all_roots[i-1][2], 'upper_root':None if right is None else all_roots[i][2], 'sample_u':str(sample),'signs':signs,'strictly_stable':all(x>0 for x in signs.values()),'lower_speed_approx':0.0 if i==0 else float(s.sqrt(sum(all_roots[i-1][:2])/2)), 'upper_speed_approx':None if right is None else float(s.sqrt(sum(all_roots[i][:2])/2))})
    # Matrix eigenvalues are only independent numerical checks of the exact result.
    M,C,K0,K2=[np.array(a,dtype=float) for a in matrices]
    mismatches=[]
    for j in range(201):
        speed=s.Rational(j,20);uu=speed**2
        hurwitz=bool(speed>0 and all(P.eval(uu)>0 for P in pol.values()))
        f=float(speed)
        A=np.block([[np.zeros((2,2)),np.eye(2)],[-np.linalg.solve(M,float(g)*K0+f*f*K2),-np.linalg.solve(M,f*C)]])
        eig=bool(max(np.linalg.eigvals(A).real)<0)
        if hurwitz!=eig:mismatches.append({'speed':float(speed),'hurwitz':hurwitz,'eigenvalues':eig})
    assert not mismatches
    coeff=[str(s.expand(x)) for x in p.all_coeffs()]
    return {'g':str(g),'leading_coefficient_a4':str(a4),'characteristic_coefficients_high_to_low':coeff,'reduced_hurwitz_polynomials':descriptions,'all_positive_root_count':len(all_roots),'complete_open_interval_classification':ranges,'numerical_crosscheck':{'speeds':201,'mismatches':mismatches}},p

def main():
    raw=(HERE/'MATRIX_INPUTS.json').read_bytes()
    data=json.loads(raw,parse_float=Decimal)
    out={'schema':'exact_decimal_bicycle_hurwitz_certificate.v1','created_utc':datetime.now(timezone.utc).isoformat(),'frozen_spec_sha256':hashlib.sha256((HERE/'FROZEN_SPEC.json').read_bytes()).hexdigest(),'input_sha256':hashlib.sha256(raw).hexdigest(),'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'scope':'Rational finite-decimal matrix models; not a measured-world or nonlinear certificate','models':{},'checks':[]}
    for label,mats in data['matrices'].items():
        main_result,p=certificate(mats,q(data['g']))
        control_result,p1=certificate(mats,s.Rational(1))
        # Exact polynomial identity after lambda,v scaling by sqrt(g).
        scale=q(data['g'])
        scaled=s.expand(p1.as_expr().subs({lam:lam/s.sqrt(scale),v:v/s.sqrt(scale)})*scale**2-p.as_expr())
        assert scaled==0
        assert sum(r['strictly_stable'] for r in main_result['complete_open_interval_classification'])==1
        out['models'][label]={'g_9p81':main_result,'g_1_control':control_result,'exact_gravity_rescaling_identity':str(scaled)}
        out['checks'].extend([{'name':label+'_all_positive_roots_isolated','pass':True},{'name':label+'_grid_eigenvalue_crosscheck','pass':True},{'name':label+'_gravity_rescaling','pass':True}])
    (HERE/'EXACT_BICYCLE_RESULTS.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'models':{k:[r for r in v['g_9p81']['complete_open_interval_classification'] if r['strictly_stable']] for k,v in out['models'].items()},'checks':len(out['checks'])},indent=2))

if __name__=='__main__':main()
