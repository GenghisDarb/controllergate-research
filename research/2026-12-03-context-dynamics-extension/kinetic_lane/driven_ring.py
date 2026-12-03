"""Separate driven Markov ring comparator; not a source reaction-network edit."""
from pathlib import Path
import hashlib,json,math
import numpy as np
import mpmath as mp

P=Path(__file__).resolve().parent
D=P/'DRIVEN_RING_DESIGN.json';cfg=json.loads(D.read_text());mp.mp.dps=60
cases=[]
for N in cfg['sizes']:
 for A in cfg['total_cycle_affinities']:
  p=1/(1+mp.exp(-mp.mpf(A)/N));q=1-p;drift=p-q;theta=2*mp.pi/N
  decay=1-mp.cos(theta);omega=drift*mp.sin(theta)
  ratio=omega/decay
  assert mp.almosteq(ratio,mp.tanh(mp.mpf(A)/(2*N))*mp.cot(mp.pi/N),abs_eps=mp.mpf('1e-50'),rel_eps=mp.mpf('1e-50'))
  Q=np.zeros((N,N))
  for j in range(N):Q[j,(j+1)%N]=float(p);Q[j,(j-1)%N]=float(q);Q[j,j]=-1
  eigen=np.linalg.eigvals(Q)
  theory=np.array([complex(p*(mp.e**(2j*mp.pi*k/N)-1)+q*(mp.e**(-2j*mp.pi*k/N)-1)) for k in range(N)])
  # Match multisets without relying on unstable sorting of conjugate roundoff.
  remaining=list(eigen)
  errors=[]
  for z in theory:
   j=min(range(len(remaining)),key=lambda j:abs(remaining[j]-z))
   errors.append(abs(remaining.pop(j)-z))
  assert max(errors)<1e-9
  assert np.linalg.matrix_rank(Q,tol=1e-10)==N-1
  assert np.max(abs(np.ones(N)/N@Q))<1e-12
  current=drift/N
  entropy=current*A
  edge_entropy=N*current*mp.log(p/q)
  assert mp.almosteq(entropy,edge_entropy,abs_eps=mp.mpf('1e-50'),rel_eps=mp.mpf('1e-50'))
  if A:
   assert entropy>0 and omega>0 and ratio<mp.mpf(A)/(2*mp.pi)
   assert not mp.almosteq(drift*A,entropy)
  else:assert entropy==current==omega==ratio==0
  row={'N':N,'total_affinity':A,'p':str(p),'q':str(q),'decay_rate':str(decay),'oscillation_angular_frequency':str(omega),
       'coherence_ratio':str(ratio),'periods_per_efold':str(ratio/(2*mp.pi)),
       'mean_phase_period':str(2*mp.pi/omega) if A else None,'relaxation_time':str(1/decay),
       'stationary_probability_each':f'1/{N}','stationary_cycle_current':str(current),
       'entropy_production_rate_kB_units':str(entropy),'max_matrix_eigenvalue_error':float(max(errors)),
       'wrong_entropy_formula_rejected':bool(A),'ensemble_oscillation_undamped':False}
  cases.append(row)
comparisons=[]
for A in cfg['total_cycle_affinities']:
 rows=[r for r in cases if r['total_affinity']==A]
 if A:assert all(mp.mpf(a['coherence_ratio'])<mp.mpf(b['coherence_ratio']) for a,b in zip(rows,rows[1:]))
 r14=next(r for r in rows if r['N']==14);r15=next(r for r in rows if r['N']==15)
 comparisons.append({'affinity':A,'R14':r14['coherence_ratio'],'R15':r15['coherence_ratio'],
   'R15_minus_R14':str(mp.mpf(r15['coherence_ratio'])-mp.mpf(r14['coherence_ratio'])),
   'fourteen_selected':False,'large_N_R_limit':str(mp.mpf(A)/(2*mp.pi))})
out={'schema':'driven_ring_results.v1','design_sha256':hashlib.sha256(D.read_bytes()).hexdigest(),
 'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'cases':cases,'comparisons':comparisons,
 'eigenvalue_formula':'lambda_k=p(exp(2pi*i*k/N)-1)+q(exp(-2pi*i*k/N)-1)',
 'monotonicity_proof':'For a=A/2,b=pi,x=1/N, d(log(tanh(ax)cot(bx)))/dx=2a/sinh(2ax)-2b/sin(2bx)<0 because sinh(u)>u and sin(v)<v for N>2; hence R rises withN at fixed positiveA.',
 'status':'ALL_CHECKS_PASS','scope':'Illustrative driven phase process, no biochemical mapping or unique14; finite CTMC modes damp, uniform stationary marginals can conceal current and dissipation.'}
(P/'DRIVEN_RING_RESULTS.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(comparisons))
