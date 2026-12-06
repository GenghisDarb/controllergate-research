#!/usr/bin/env python3
"""Exact HRA continuation repair checks, scoped by FOLLOWUP_HRA_DESIGN.json."""
import hashlib
import json
from pathlib import Path
import sympy as s

HERE=Path(__file__).resolve().parent
DP=HERE/'FOLLOWUP_HRA_DESIGN.json'
design=json.loads(DP.read_text())
z=s.symbols('z')
results=[]
for N in design['tested_dimensions']:
    U=s.zeros(N)
    for j in range(N): U[(j+1)%N,j]=1
    A=s.diag(*range(N))
    seam=s.zeros(N); seam[0,N-1]=1
    comm=A*U-U*A
    defect=comm-U
    assert U**N==s.eye(N)
    assert all(U**k!=s.eye(N) for k in range(1,N))
    assert U.T*U==s.eye(N)
    assert defect==-N*seam
    assert defect.rank()==1
    assert comm!=U
    # Check phase algebra in the cyclotomic number field exactly.
    phi=s.Poly(s.cyclotomic_poly(N,z),z)
    V=s.diag(*[z**j for j in range(N)])
    bad=V*U-z*U*V
    remainders=[s.rem(s.Poly(v,z),phi).as_expr() for v in bad]
    assert all(v==0 for v in remainders)
    assert all(s.rem(s.Poly(z**(N*j)-1,z),phi).as_expr()==0 for j in range(N))
    # The missing term accumulates into the exact contradiction N*I.
    telescoped=s.zeros(N)
    for k in range(N): telescoped += U**k * comm * U**(N-1-k)
    assert telescoped==s.zeros(N)
    uncorrected=N*U**N
    assert uncorrected==N*s.eye(N) and uncorrected!=s.zeros(N)
    results.append({'ladder_N':N,'exact_minimal_period':N,'observer_inner_product_invariant':True,
                    'boundary_defect_rank':1,'boundary_defect_nonzero_entry':[0,N-1,-N],
                    'weyl_relation_exact':True,'phase_clock_period_N':True,
                    'cyclotomic_polynomial':str(phi.as_expr()),
                    'uncorrected_cyclic_commutator_trace':int(s.trace(uncorrected)),
                    'repaired_cyclic_commutator_trace':int(s.trace(telescoped))})
t,e=s.symbols('t e',real=True)
q=s.cos(t)+e*(s.cos(t)-1)
lag=s.diff(q,t)**2/2-2*q**2
action=s.simplify(s.integrate(lag,(t,0,2*s.pi)))
first=s.simplify(s.diff(action,e).subs(e,0))
assert q.subs(t,0)==1 and q.subs(t,2*s.pi)==1
assert first==-3*s.pi
result={'design_sha256':hashlib.sha256(DP.read_bytes()).hexdigest(),
        'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'cases':results,
        'fixed_endpoint_periodic_counterexample':{'q':'cos(t)+e*(cos(t)-1)',
           'L':'qdot^2/2-2*q^2','endpoints':'q(0)=q(2pi)=1 for all e',
           'action':str(action),'first_variation_at_e0':str(first),
           'conclusion':'Cyclic endpoint closure does not imply stationarity of an independently specified action'},
        'all_checks_passed':True,
        'publication_status':'Known finite Weyl algebra applied as a precise TORUS consistency repair, not a novel fundamental-physics discovery'}
(HERE/'HRA_RESULTS.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'dimensions':[r['ladder_N'] for r in results],'all_checks_passed':True,
                  'first_variation':str(first),'boundary_defect_rank_every_case':1},indent=2))
