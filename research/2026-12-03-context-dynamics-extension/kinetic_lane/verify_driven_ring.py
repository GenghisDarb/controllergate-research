"""Independent ring checks use Fourier-vector residuals and path fluxes."""
from pathlib import Path
from datetime import datetime,timezone
import copy,hashlib,json
import mpmath as m
P=Path(__file__).resolve().parent;m.mp.dps=60
cfg=json.loads((P/'DRIVEN_RING_DESIGN.json').read_text())
data=json.loads((P/'DRIVEN_RING_RESULTS.json').read_text())
eps=m.mpf('1e-45')

def eq(a,b):assert abs(a-b)<eps,(a,b)
def check(row):
 n,A=row['N'],row['total_affinity'];p=m.mpf(row['p']);q=m.mpf(row['q'])
 eq(p+q,1);eq(n*m.log(p/q),A)
 Q=m.matrix(n,n)
 for i in range(n):Q[i,i]=-1;Q[i,(i+1)%n]=p;Q[i,(i-1)%n]=q
 for k in range(n):
  z=m.exp(2*m.pi*m.j*k/n);v=m.matrix([z**j for j in range(n)])
  lam=p*(z-1)+q*(1/z-1)
  assert max(abs(x) for x in Q*v-lam*v)<eps
  assert m.re(lam)<eps
 fundamental=p*(m.exp(2*m.pi*m.j/n)-1)+q*(m.exp(-2*m.pi*m.j/n)-1)
 eq(-m.re(fundamental),m.mpf(row['decay_rate']))
 eq(abs(m.im(fundamental)),m.mpf(row['oscillation_angular_frequency']))
 r=m.tanh(m.mpf(A)/(2*n))/m.tan(m.pi/n)
 eq(r,m.mpf(row['coherence_ratio']));eq(r/(2*m.pi),m.mpf(row['periods_per_efold']))
 currents=[(p-q)/n for _ in range(n)]
 entropy=sum(j*m.log(p/q) for j in currents)
 eq(entropy,m.mpf(row['entropy_production_rate_kB_units']))
 eq(currents[0],m.mpf(row['stationary_cycle_current']))
 eq(1/(-m.re(fundamental)),m.mpf(row['relaxation_time']))
 assert row['ensemble_oscillation_undamped'] is False
 if A:
  assert entropy>0 and r>0
  eq(2*m.pi/abs(m.im(fundamental)),m.mpf(row['mean_phase_period']))
  assert r<m.mpf(A)/(2*m.pi)
  # The ratio for a full clockwise loop to its reverse is exp(A).
  eq(m.log((p/q)**n),A)
 else:eq(entropy,0);assert row['mean_phase_period'] is None
 return n*n

assert {(r['N'],r['total_affinity']) for r in data['cases']}=={(n,a) for n in cfg['sizes'] for a in cfg['total_cycle_affinities']}
ops=sum(check(r) for r in data['cases'])
for A in cfg['total_cycle_affinities']:
 rows=sorted([r for r in data['cases'] if r['total_affinity']==A],key=lambda r:r['N'])
 if A:assert all(m.mpf(b['coherence_ratio'])>m.mpf(a['coherence_ratio']) for a,b in zip(rows,rows[1:]))
controls=[]
target=next(r for r in data['cases'] if r['total_affinity']>0)
for key in ['entropy_production_rate_kB_units','coherence_ratio']:
 row=copy.deepcopy(target);row[key]=str(m.mpf(row[key])*row['N'])
 try:check(row)
 except AssertionError:controls.append({'mutation':key+'_multiplied_by_N','rejected':True})
 else:raise AssertionError('corruption accepted')
receipt={'schema':'independent_driven_ring_verification.v1','checked_utc':datetime.now(timezone.utc).isoformat(),
 'status':'PASS','producer_imported':False,'cases':len(data['cases']),'fourier_vector_component_checks':ops,'controls':controls,
 'scope':'Explicit separate driven finite Markov ring, conditional local-detailed-balance interpretation; analytic finite-size formulas only, no general-network conjecture promoted to theorem',
 'hashes':{n:hashlib.sha256((P/n).read_bytes()).hexdigest() for n in ['DRIVEN_RING_DESIGN.json','DRIVEN_RING_RESULTS.json','driven_ring.py','verify_driven_ring.py']}}
(P/'DRIVEN_RING_VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
