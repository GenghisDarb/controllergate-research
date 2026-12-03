"""Declared mass-action extension of the pinned source token network.

This is a new dimensionless illustrative model, not measured biochemical rates.
All outputs are relative to this script; no prior artifact is modified.
"""
from pathlib import Path
from itertools import product
from collections import deque
from fractions import Fraction as F
import hashlib, json, math, platform
import numpy as np
import scipy
from scipy.linalg import expm
import sympy as s

P=Path(__file__).resolve().parent
cfg=json.loads((P/'FROZEN_DESIGN.json').read_text())
contract=json.loads((P/'inputs/source_token_contract.json').read_text())
seedspec=json.loads((P/'inputs/source_prior_seed_spec.json').read_text())
names=[x['key'] for x in contract['resources'] if x['role']=='metabolite_count']
idx={x:i for i,x in enumerate(names)}
reactions=contract['reactions']
pairs=[reactions[i:i+2] for i in (0,2,4)]
assert all(a['reverse_event']==b['id'] and a['inputs']==b['outputs'] and a['outputs']==b['inputs'] for a,b in pairs)
vectors=[];inputs=[]
for r in reactions:
 inputs.append(tuple(r['inputs'].get(k,0) for k in names))
 vectors.append(tuple(r['outputs'].get(k,0)-r['inputs'].get(k,0) for k in names))
S=s.Matrix(10,3,lambda i,j:vectors[2*j][i])
assert S.rank()==3

def frac(x):return str(F(x))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def reference(rates):
 c=[F(1)]*10
 ratio=[F(a,b) for a,b in zip(rates['forward'],rates['reverse'])]
 c[idx['PYR_c']]=1/ratio[0];c[idx['LACT_e']]=ratio[1];c[idx['BPG13_c']]=ratio[2]
 for j in range(3):
  assert math.prod(c[i]**vectors[2*j][i] for i in range(10))==ratio[j]
 return c

def propensity(x,a,k):
 if any(xi<need for xi,need in zip(x,inputs[a])):return 0
 return k*math.prod(math.prod(range(xi-need+1,xi+1)) for xi,need in zip(x,inputs[a]))

def graph(start,mask,rates):
 ks=[v for j in range(3) for v in (rates['forward'][j],rates['reverse'][j])]
 states=[start];index={start:0};queue=deque([start]);edges=[]
 while queue:
  x=queue.popleft();row=[]
  for a in range(6):
   q=propensity(x,a,ks[a]) if mask[a//2] else 0
   if q:
    y=tuple(xi+vi for xi,vi in zip(x,vectors[a]))
    if y not in index:
     index[y]=len(states);states.append(y);queue.append(y)
     assert len(states)<=10000
    row.append((a,index[y],q))
  edges.append(row)
 return states,edges

def check_case(seed,mask,rates):
 start=tuple(seed['overrides'].get(k,seed['metabolite_default']) for k in names)
 states,edges=graph(start,mask,rates);n=len(states)
 c=reference(rates)
 weights=[math.prod(ci**xi/F(math.factorial(xi)) for ci,xi in zip(c,x)) for x in states]
 z=sum(weights);pi=[w/z for w in weights]
 Q=[[F(0) for _ in states] for _ in states]
 for i,row in enumerate(edges):
  for a,j,q in row:Q[i][j]+=q
  Q[i][i]=-sum(Q[i])
 assert sum(pi)==1
 for i in range(n):
  assert sum(Q[i])==0
  for j in range(n):assert pi[i]*Q[i][j]==pi[j]*Q[j][i]
 assert all(sum(pi[i]*Q[i][j] for i in range(n))==0 for j in range(n))
 qa=np.array(Q,dtype=float);pa=np.array(pi,dtype=float)
 H=np.sqrt(pa[:,None])*qa/np.sqrt(pa[None,:])
 assert np.max(np.abs(H-H.T))<1e-10
 vals,vecs=np.linalg.eigh((H+H.T)/2)
 qvals=np.linalg.eigvals(qa)
 assert np.max(np.abs(qvals.imag))<1e-9
 assert np.allclose(np.sort(qvals.real),vals,atol=1e-9)
 assert abs(vals[-1])<1e-9 and (n==1 or vals[-2]<0)
 f=np.array([x[idx['H_c']] for x in states],dtype=float)
 mean=np.dot(pa,f);g=np.sqrt(pa)*(f-mean);amplitudes=(vecs.T@g)**2
 autocov=[]
 for t in cfg['numerical_checks']['autocorrelation_times']:
  direct=float(np.dot(pa*(f-mean),expm(qa*t)@(f-mean)))
  spectral=float(np.dot(amplitudes,np.exp(vals*t)))
  assert abs(direct-spectral)<1e-9 and direct>-1e-9
  autocov.append({'t':t,'covariance':direct,'spectral_sum':spectral})
 assert all(b['covariance']<=a['covariance']+1e-9 for a,b in zip(autocov,autocov[1:]))
 hitting=[]
 if n>1:
  qsub=s.Matrix([[s.Rational(Q[i][j].numerator,Q[i][j].denominator) for j in range(1,n)] for i in range(1,n)])
  h=-qsub.inv()*s.ones(n-1,1)
  assert all(v>0 for v in h)
  for j in sorted({j for _,j,_ in edges[0]}):
   lam=-Q[j][j]
   deadlines=[]
   for t in cfg['numerical_checks']['deadline_times']:
    survival=float((expm(np.array(qsub,dtype=float)*t)@np.ones(n-1))[j-1])
    lb=math.exp(-float(lam)*t)
    assert survival>=lb-1e-9 and survival>=-1e-9 and survival<=1+1e-9
    deadlines.append({'time':t,'hit_probability':1-survival,'nonreturn_probability':survival,'no_jump_lower_bound':lb,'strict_lower_bound_expression':f'exp(-({lam})*({t})) > 0'})
   hitting.append({'successor_index':j,'mean_hitting_time':str(h[j-1]),'escape_rate':frac(lam),'deadlines':deadlines})
  mean_after_departure=sum(s.Rational(q)*h[j-1] for _,j,q in edges[0])/s.Rational(-Q[0][0])
  cycle_mean=1/s.Rational(-Q[0][0])+mean_after_departure
  assert s.simplify(cycle_mean-1/(s.Rational(pi[0].numerator,pi[0].denominator)*s.Rational(-Q[0][0])))==0
 else:cycle_mean=None
 uniform_failure=any(Q[i][j]!=Q[j][i] for i in range(n) for j in range(n))
 first_edge=next(((i,j) for i,row in enumerate(edges) for _,j,_ in row),None)
 mutation_rejected=None
 if first_edge:
  i,j=first_edge
  mutation_rejected=pi[i]*(2*Q[i][j])!=pi[j]*Q[j][i]
  assert mutation_rejected
 return {'seed':seed['id'],'mask':list(mask),'rates':rates['id'],'states':states,'directed_edges':sum(map(len,edges)),
         'edges':edges,'reference_concentrations':[frac(x) for x in c],
         'stationary_probability':[frac(x) for x in pi],'generator':[[frac(x) for x in r] for r in Q],
         'exact_detailed_balance':True,'stationary_entropy_production':0,
         'real_spectrum':vals.tolist(),'max_original_eigenvalue_imaginary_part':float(max(abs(qvals.imag))),
         'spectral_gap':float(-vals[-2]) if n>1 else None,'H_c_autocovariance':autocov,
         'first_return_after_departure':hitting,'mean_return_cycle_time':str(cycle_mean) if cycle_mean is not None else None,
         'uniform_probability_control_rejected':uniform_failure,'single_edge_mutation_control_rejected':mutation_rejected}

cases=[check_case(seed,mask,rates) for rates in cfg['rate_cases'] for seed in seedspec['seeds'] for mask in product((0,1),repeat=3)]

# A declared positive off-equilibrium vector checks the dissipation sign and identity.
diss=[]
for rates in cfg['rate_cases']:
 c=reference(rates);x=[s.Integer(1)]*10;x[idx['H_c']]=2
 vf=[];vr=[]
 for j in range(3):
  vf.append(rates['forward'][j]*math.prod(x[i]**inputs[2*j][i] for i in range(10)))
  vr.append(rates['reverse'][j]*math.prod(x[i]**inputs[2*j+1][i] for i in range(10)))
 dx=S*s.Matrix([a-b for a,b in zip(vf,vr)])
 grad=[s.log(xi/s.Rational(ci.numerator,ci.denominator)) for xi,ci in zip(x,c)]
 derivative=sum(a*b for a,b in zip(grad,dx))
 dissipation=-sum((a-b)*s.log(a/b) for a,b in zip(vf,vr))
 assert s.simplify(s.expand_log(derivative-dissipation,force=True))==0
 assert float(derivative)<0 and float(-dissipation)>0
 diss.append({'rate_case':rates['id'],'positive_concentration_vector':[str(v) for v in x],
              'direct_gradient_dot_vector_field':str(derivative),'negative_flux_affinity_sum':str(dissipation),
              'numeric_derivative':float(derivative),'wrong_sign_rejected':True})

result={'schema':'source_kinetic_extension_results.v1','spec_sha256':sha(P/'FROZEN_DESIGN.json'),'script_sha256':sha(Path(__file__)),
        'runtime':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__,'sympy':s.__version__},
        'species':names,'source_pair_rank':int(S.rank()),'forward_stoichiometry':[[int(v) for v in row] for row in S.tolist()],
        'complex_count':len({tuple(r['inputs'].get(k,0) for k in names) for r in reactions}),
        'linkage_classes':3,'deficiency':0,'cases':cases,'dissipation_controls':diss,
        'summary':{'cases':len(cases),'total_states':sum(len(c['states']) for c in cases),'total_directed_edges':sum(c['directed_edges'] for c in cases),
          'uniform_probability_controls_rejected':sum(c['uniform_probability_control_rejected'] for c in cases),
          'edge_mutation_controls_rejected':sum(c['single_edge_mutation_control_rejected'] is True for c in cases),
          'singleton_cases':sum(len(c['states'])==1 for c in cases)},
        'status':'ALL_DECLARED_CHECKS_PASS',
        'limits':'Conditional new closed mass-action realization, not measured kinetics, full-cell validation or rejection of all meanings of TORUS resonance.'}
(P/'RESULTS.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result['summary']))
for c in cases:
 if c['mask']==[1,1,1]:print(json.dumps({k:c[k] for k in ['seed','rates','spectral_gap','mean_return_cycle_time']}))
