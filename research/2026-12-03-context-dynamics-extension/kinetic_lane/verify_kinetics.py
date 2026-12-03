"""Separate certificate checker: no producer imports.

Uses dictionary reaction execution, set-closure enumeration, exact rational
graph Laplacians and direct hitting-time residual checks.
"""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
import copy, hashlib, json, math
from datetime import datetime, timezone
import numpy as np
from scipy.linalg import eigvals, expm
import sympy as s

P=Path(__file__).resolve().parent
contract=json.loads((P/'inputs/source_token_contract.json').read_text())
spec=json.loads((P/'FROZEN_DESIGN.json').read_text())
seedrows=json.loads((P/'inputs/source_prior_seed_spec.json').read_text())['seeds']
result=json.loads((P/'RESULTS.json').read_text())
names=[r['key'] for r in contract['resources'] if r['role']=='metabolite_count']
commands=contract['reactions'];gate_names=['active_LDH','active_BSG_MCT','active_GAPDH']

def step(x,r):
 d=dict(zip(names,x))
 if any(d[k]<v for k,v in r['inputs'].items()):return None
 for k,v in r['inputs'].items():d[k]-=v
 for k,v in r['outputs'].items():d[k]+=v
 return tuple(d[k] for k in names)

def validate_case(c):
 seed=next(r for r in seedrows if r['id']==c['seed'])
 rates=next(r for r in spec['rate_cases'] if r['id']==c['rates'])
 mask=dict(zip(gate_names,c['mask']))
 initial=tuple(seed['overrides'].get(k,seed['metabolite_default']) for k in names)
 states={initial}
 while True:
  nxt=set(states)
  for x in states:
   for r in commands:
    if mask[r['active_catalysts'][0]]:
     y=step(x,r)
     if y is not None:nxt.add(y)
  if nxt==states:break
  states=nxt
 saved=[tuple(x) for x in c['states']]
 assert len(saved)==len(set(saved)) and set(saved)==states and saved[0]==initial
 ids={x:i for i,x in enumerate(saved)};n=len(saved)
 Q=s.zeros(n,n);edge_count=0
 for x in states:
  d=dict(zip(names,x));i=ids[x]
  for a,r in enumerate(commands):
   if not mask[r['active_catalysts'][0]]:continue
   y=step(x,r)
   if y is None:continue
   k=rates['forward' if a%2==0 else 'reverse'][a//2]
   propensity=k
   for name,order in r['inputs'].items():
    propensity*=math.factorial(d[name])//math.factorial(d[name]-order)
   Q[i,ids[y]]+=propensity;edge_count+=1
  Q[i,i]=-sum(Q[i,j] for j in range(n) if j!=i)
 assert edge_count==c['directed_edges']
 assert Q==s.Matrix([[s.Rational(x) for x in r] for r in c['generator']])
 ref=dict(zip(names,map(s.Rational,c['reference_concentrations'])))
 for j in range(3):
  r=commands[2*j]
  f=rates['forward'][j]*s.prod(ref[k]**v for k,v in r['inputs'].items())
  b=rates['reverse'][j]*s.prod(ref[k]**v for k,v in r['outputs'].items())
  assert f==b
 weights=[s.prod(ref[k]**x/math.factorial(x) for k,x in zip(names,state)) for state in saved]
 pi=s.Matrix([w/sum(weights) for w in weights])
 assert list(pi)==[s.Rational(x) for x in c['stationary_probability']]
 assert (pi.T*Q)==s.zeros(1,n)
 W=s.diag(*pi);L=-W*Q
 assert L==L.T
 # Exact graph Dirichlet form: L = sum conductance*(e_i-e_j)(e_i-e_j)^T.
 gram=s.zeros(n,n)
 for i in range(n):
  for j in range(i+1,n):
   w=pi[i]*Q[i,j]
   assert w==pi[j]*Q[j,i] and w>=0
   if w:
    b=s.zeros(n,1);b[i]=1;b[j]=-1;gram+=w*b*b.T
 assert gram==L and L.rank()==n-1
 vals=eigvals(np.array(Q,dtype=float))
 assert max(abs(vals.imag))<1e-9
 assert np.allclose(np.sort(vals.real),c['real_spectrum'],atol=1e-9)
 if n>1:
  gap=-np.sort(vals.real)[-2]
  assert abs(gap-c['spectral_gap'])<1e-9 and gap>0
  A=Q[1:,1:];h=A.LUsolve(-s.ones(n-1,1))
  for row in c['first_return_after_departure']:
   j=row['successor_index'];assert s.Rational(row['mean_hitting_time'])==h[j-1]
   assert s.Rational(row['escape_rate'])==-Q[j,j]
   for trow in row['deadlines']:
    t=trow['time'];survival=float((expm(np.array(A,dtype=float)*t)@np.ones(n-1))[j-1])
    assert abs(survival-trow['nonreturn_probability'])<1e-9
    assert abs(trow['hit_probability']+survival-1)<1e-9
    assert trow['no_jump_lower_bound']>0
    assert abs(trow['no_jump_lower_bound']-math.exp(float(Q[j,j])*t))<1e-14
  assert s.Rational(c['mean_return_cycle_time'])==1/(pi[0]*(-Q[0,0]))
 else:assert c['spectral_gap'] is None
 hcoord=np.array([state[names.index('H_c')] for state in saved],float)
 pa=np.array(pi,dtype=float).reshape(-1);g=hcoord-pa@hcoord
 for trow in c['H_c_autocovariance']:
  value=float(np.dot(pa*g,expm(np.array(Q,dtype=float)*trow['t'])@g))
  assert abs(value-trow['covariance'])<1e-9
  assert abs(value-trow['spectral_sum'])<1e-9
 assert c['stationary_entropy_production']==0
 assert c['uniform_probability_control_rejected']==(Q!=Q.T)
 return {'states':n,'directed_edges':edge_count,'rational_balance_pairs':n*n,'hitting_successors':len(c['first_return_after_departure'])}

expected={(seed['id'],rates['id'],mask) for seed in seedrows for rates in spec['rate_cases'] for mask in product((0,1),repeat=3)}
actual={(c['seed'],c['rates'],tuple(c['mask'])) for c in result['cases']}
assert actual==expected and len(actual)==len(result['cases'])
checks=[validate_case(c) for c in result['cases']]
controls=[]
selected=next(c for c in result['cases'] if len(c['states'])>1)
for mutation in ['probability','generator','gap']:
 c=copy.deepcopy(selected)
 if mutation=='probability':c['stationary_probability'][0]=str(2*F(c['stationary_probability'][0]))
 if mutation=='generator':c['generator'][0][0]=str(F(c['generator'][0][0])+1)
 if mutation=='gap':c['spectral_gap']=-c['spectral_gap']
 try:validate_case(c)
 except AssertionError:controls.append({'mutation':mutation,'rejected':True})
 else:raise AssertionError('Invalid certificate was accepted')
receipt={'schema':'independent_kinetics_verification.v1','checked_utc':datetime.now(timezone.utc).isoformat(),
         'producer_imported':False,'status':'PASS','cases':len(checks),
         'counts':{k:sum(r[k] for r in checks) for k in checks[0]},
         'method':'Dictionary event execution, set-closure graphs, exact rational stationary weights and Dirichlet-form Gram identity; direct generator spectrum and hitting-time checks',
         'controls':controls,'hashes':{n:hashlib.sha256((P/n).read_bytes()).hexdigest() for n in ['FROZEN_DESIGN.json','kinetic_extension.py','RESULTS.json','verify_kinetics.py']},
         'scope':'Separate implementation in the same research session; no outside replication or empirical rate validation.'}
(P/'INDEPENDENT_VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
