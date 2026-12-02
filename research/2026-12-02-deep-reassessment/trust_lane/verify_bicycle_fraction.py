"""Independent standard-library audit of exact matrix/stability certificates.

Uses Fraction polynomial arithmetic and Sturm's theorem, not SymPy or NumPy.
Its scope is the declared decimal linear model. It does not validate real bicycles.
"""
from fractions import Fraction as F
from decimal import Decimal
from pathlib import Path
from math import gcd, lcm
from functools import reduce
from datetime import datetime, timezone
import json, hashlib

HERE = Path(__file__).resolve().parent

def trim(p):
    p=list(p)
    while len(p)>1 and p[-1]==0:p.pop()
    return p

def add(a,b):
    return trim([(a[i] if i<len(a) else F(0))+(b[i] if i<len(b) else F(0)) for i in range(max(len(a),len(b)))])

def neg(a):return [-x for x in a]
def sub(a,b):return add(a,neg(b))

def mul(a,b):
    out=[F(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):out[i+j]+=x*y
    return trim(out)

def derivative(p):return trim([i*p[i] for i in range(1,len(p))] or [F(0)])

def remainder(a,b):
    a=trim(a);b=trim(b)
    assert b!=[0]
    while a!=[0] and len(a)>=len(b):
        k=len(a)-len(b);q=a[-1]/b[-1]
        a=sub(a,[F(0)]*k+[q*x for x in b])
    return a

def value(p,x):
    y=F(0)
    for c in reversed(p):y=y*x+c
    return y

def sign(x):return (x>0)-(x<0)

def sturm(p):
    chain=[trim(p),derivative(p)]
    if chain[-1]==[0]:return chain[:1]
    while True:
        r=neg(remainder(chain[-2],chain[-1]))
        if r==[0]:return chain
        chain.append(r)

def variations(chain,x):
    signs=[sign(p[-1] if x is None else value(p,x)) for p in chain]
    signs=[a for a in signs if a]
    return sum(a!=b for a,b in zip(signs,signs[1:]))

def count(chain,lo,hi):return variations(chain,lo)-variations(chain,hi)

def primitive(p):
    den=reduce(lcm,[x.denominator for x in p],1)
    a=[int(x*den) for x in p]
    common=reduce(gcd,[abs(x) for x in a],0)
    return trim([F(x//common) for x in a])

def determinant(a):return a[0][0]*a[1][1]-a[0][1]*a[1][0]

def mixed(a,b):
    return a[0][0]*b[1][1]+b[0][0]*a[1][1]-a[0][1]*b[1][0]-b[0][1]*a[1][0]

def reconstruct(mats,g):
    M,C,K0,K2=[[[F(str(x)) for x in row] for row in mats[k]] for k in ['M','C1','K0','K2']]
    a4=[determinant(M)]
    a3=[F(0),mixed(M,C)]
    a2=[g*mixed(M,K0),F(0),mixed(M,K2)+determinant(C)]
    a1=[F(0),g*mixed(C,K0),F(0),mixed(C,K2)]
    a0=[g*g*determinant(K0),F(0),g*mixed(K0,K2),F(0),determinant(K2)]
    d2=sub(mul(a3,a2),mul(a4,a1))
    d3=sub(sub(mul(mul(a3,a2),a1),mul(a4,mul(a1,a1))),mul(mul(a3,a3),a0))
    reduced={}
    for key,poly,shift in [('a3_over_v',a3,1),('delta2_over_v',d2,1),('delta3_over_v2',d3,2),('a0',a0,0)]:
        assert all(c==0 for c in poly[:shift])
        poly=poly[shift:]
        assert all(c==0 for c in poly[1::2])
        reduced[key]=primitive(poly[::2])
    assert a4[0]>0
    return reduced

def audit(data,results):
    cases=[];isolations=0;sign_checks=0
    for label,mats in data['matrices'].items():
        for key in ['g_9p81','g_1_control']:
            case=results['models'][label][key]
            pol=reconstruct(mats,F(case['g']))
            roots=[]
            for name,p in pol.items():
                record=case['reduced_hurwitz_polynomials'][name]
                assert p==list(reversed([F(x) for x in record['coefficients_high_to_low']])),(label,key,name,'coefficient mismatch')
                chain=sturm(p)
                assert value(p,F(0))!=0
                assert len(chain[-1])==1,'All present roots must be simple.'
                intervals=record['positive_root_intervals_u']
                assert count(chain,F(0),None)==len(intervals)
                for r in intervals:
                    lo,hi=F(r['lo']),F(r['hi'])
                    assert 0<lo<hi and hi-lo<F(1,10**26)
                    assert value(p,lo)!=0 and value(p,hi)!=0
                    assert count(chain,lo,hi)==1 and r['multiplicity']==1
                    roots.append((lo,hi,name));isolations+=1
            roots.sort()
            assert len(roots)==case['all_positive_root_count']
            assert all(a[1]<b[0] for a,b in zip(roots,roots[1:]))
            ranges=case['complete_open_interval_classification']
            assert len(ranges)==len(roots)+1
            for i,r in enumerate(ranges):
                x=F(r['sample_u'])
                assert x>(F(0) if i==0 else roots[i-1][1])
                if i<len(roots):assert x<roots[i][0]
                expected={name:sign(value(p,x)) for name,p in pol.items()}
                assert r['signs']==expected
                assert r['strictly_stable']==all(v>0 for v in expected.values())
                sign_checks+=len(expected)
            cases.append({'model':label,'gravity':case['g'],'root_count':len(roots),'stable_open_intervals':sum(r['strictly_stable'] for r in ranges),'passed':True})
    return cases,isolations,sign_checks

def main():
    raw=(HERE/'MATRIX_INPUTS.json').read_bytes();result_raw=(HERE/'EXACT_BICYCLE_RESULTS.json').read_bytes()
    data=json.loads(raw,parse_float=Decimal);results=json.loads(result_raw)
    assert results['input_sha256']==hashlib.sha256(raw).hexdigest()
    assert results['script_sha256']==hashlib.sha256((HERE/'exact_bicycle_certificate.py').read_bytes()).hexdigest()
    assert results['frozen_spec_sha256']==hashlib.sha256((HERE/'FROZEN_SPEC.json').read_bytes()).hexdigest()
    # Simple known polynomials check the root counter, including a repeated root.
    assert count(sturm([F(2),F(-3),F(1)]),F(0),None)==2
    assert count(sturm([F(1),F(-2),F(1)]),F(0),None)==1
    assert count(sturm([F(1),F(0),F(1)]),F(0),None)==0
    cases,isolations,sign_checks=audit(data,results)
    # One falsified coefficient must be rejected by the independent reconstruction.
    altered=json.loads(result_raw)
    altered['models']['PRINTED']['g_9p81']['reduced_hurwitz_polynomials']['a0']['coefficients_high_to_low'][0]='-1'
    caught=False
    try:audit(data,altered)
    except AssertionError:caught=True
    assert caught
    receipt={'created_utc':datetime.now(timezone.utc).isoformat(),'scope':'Independent Fraction polynomial reconstruction, Sturm root counts, isolation bounds and interval signs; same declared finite-decimal models.','producer_imported':False,'sympy_or_numpy_used':False,'cases':cases,'isolated_roots_verified':isolations,'interval_signs_verified':sign_checks,'tampered_coefficient_rejected':caught,'all_passed':True,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'result_sha256':hashlib.sha256(result_raw).hexdigest()}
    (HERE/'FRACTION_VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
