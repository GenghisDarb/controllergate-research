"""Separate implementation reviewing the root observer-inference experiment.

Uses a positive Poisson/uniformization series, scalar moment identities and
Fraction certificates. It never imports the producer or scipy.linalg.expm.
This verifies mathematics and implementation, not the full external theorems.
"""
from pathlib import Path
from fractions import Fraction as F
from datetime import datetime, timezone
from collections import Counter
import json,hashlib,math

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent/'observer_inference_lane'
r=json.loads((ROOT/'RESULTS.json').read_text())
spec=json.loads((ROOT/'FROZEN_DESIGN.json').read_text())
checks=0;maximum_error=0.
def close(a,b,tol=5e-10):
    global checks,maximum_error
    err=abs(a-b);assert err<=tol,(a,b,err);checks+=1;maximum_error=max(maximum_error,err)

def ring_distribution(n,p,q,t):
    # Uniformization with jump rate p+q; only nonnegative summands.
    lam=p+q;pf=p/lam;qr=q/lam
    state=[1.]+[0.]*(n-1);w=math.exp(-lam*t);out=[w]+[0.]*(n-1)
    for m in range(1,max(4*n,int(10*lam*t)+100)+1):
        state=[pf*state[(j-1)%n]+qr*state[(j+1)%n] for j in range(n)]
        w*=lam*t/m
        out=[v+w*z for v,z in zip(out,state)]
    close(sum(out),1.)
    return out

finite_checks=0
for c in r['ring']['cases']:
    n=c['N'];a=c['affinity'];p=1/(1+math.exp(-a/n));q=1-p
    dtheta=2*math.pi/n
    epr=(p-q)*math.log(p/q)
    close(c['true_epr'],epr)
    close(c['forward'],p);close(c['reverse'],q)
    D=(p+q)*(1-math.cos(dtheta));W=(p-q)*math.sin(dtheta)
    close(c['D'],D);close(c['W'],W)
    # Direct algebra for the uniform ring, not a reproof of the general bound.
    sharp=2*abs(p-q)*math.atanh(abs(p-q)) if a else 0.
    close(c['Ma_preprint_bound'],sharp);close(sharp,epr)
    close(c['Raux_short_time_bound'],2*(p-q)**2/(p+q))
    close(c['disk_bound'],W*W/D)
    for point in c['lags']:
        t=point['lag'];probs=ring_distribution(n,p,q,t)
        chi=sum(z*math.sin(dtheta*j) for j,z in enumerate(probs))
        denominator=sum(z*math.sin(dtheta*j)**2 for j,z in enumerate(probs))
        endpoint=sum(z*math.log(z/probs[(-j)%n]) for j,z in enumerate(probs))/t
        bound=2*chi*chi/(t*denominator)
        close(point['chi'],chi);close(point['product_denominator'],denominator)
        close(point['Raux_bound'],bound);close(point['endpoint_KL_bound'],endpoint)
        assert -1e-10<=bound<=endpoint+1e-10<=epr+2e-10
        finite_checks+=1

def mat_distribution(Q,t,start=0):
    n=len(Q);rate=float(max(-Q[i][i] for i in range(n)))
    jump=[[float(Q[i][j])/rate+(i==j) for j in range(n)] for i in range(n)]
    assert min(min(row) for row in jump)>-1e-15
    state=[float(i==start) for i in range(n)];w=math.exp(-rate*t);out=[w*z for z in state]
    for m in range(1,max(4*n,int(10*rate*t)+100)+1):
        state=[math.fsum(state[i]*jump[i][j] for i in range(n)) for j in range(n)]
        w*=rate*t/m;out=[v+w*z for v,z in zip(out,state)]
    close(sum(out),1.);return out

base=[[F(x) for x in row] for row in r['hidden_lifts']['base_generator']]
n=len(base);exact_entries=0;stationary_entries=0;lift_return_checks=0
for c in r['hidden_lifts']['cases']:
    labels=c['labels'];sizes=Counter(labels);m=len(labels)
    Q=[[F(x) for x in row] for row in c['generator']];pi=[F(x) for x in c['stationary']]
    for i,a in enumerate(labels):
        for j,b in enumerate(labels):
            if i!=j:
                wanted=(F(1) if a==b else base[a][b])/sizes[b]
                assert Q[i][j]==wanted and Q[i][j]>=0
        assert sum(Q[i])==0 and pi[i]==F(1,n*sizes[a])
        for b in range(n):
            assert sum(Q[i][j] for j,bb in enumerate(labels) if bb==b)==base[a][b]
            exact_entries+=1
    for j in range(m):
        assert sum(pi[i]*Q[i][j] for i in range(m))==0;stationary_entries+=1
    epr=0.
    for i in range(m):
        for j in range(i):
            f=pi[i]*Q[i][j];b=pi[j]*Q[j][i]
            if f or b:
                assert f>0 and b>0
                epr+=float(f-b)*math.log(float(f/b))
    close(c['epr'],epr);close(epr,.5*math.log(3))
    for point in c['numerical_checks']:
        t=point['lag'];full=mat_distribution(Q,t)
        observed=[sum(full[i] for i,label in enumerate(labels) if label==b) for b in range(n)]
        direct=ring_distribution(n,.75,.25,t)
        for x,y in zip(observed,direct):close(x,y)
        close(point['observed_return_to_phase0'],observed[0])
        close(point['full_return_to_microstate0'],full[0]);lift_return_checks+=1
    j=next(j for j,b in enumerate(labels) if b==1)
    bad=[row.copy() for row in Q];bad[0][j]+=F(1,7);bad[0][0]-=F(1,7)
    assert sum(bad[0][j] for j,b in enumerate(labels) if b==1)!=base[labels[0]][1]
    assert c['mutant_rejected']

latency_checks=0
for c in r['latency']['cases']:
    k,delay=c['flip_rate'],c['sensor_delay'];auto=lambda t:2*(.5+.5*math.exp(-2*k*abs(t)))-1
    assert c['true_source_epr']==c['valid_bound_after_alignment']==0
    W=4*k*math.exp(-2*k*delay);close(c['W_if_misread_as_instantaneous'],W)
    close(c['D'],4*k)
    naive=W*math.atanh(math.exp(-2*k*delay));close(c['INVALID_naive_bound'],naive)
    assert naive>0
    for point in c['lags']:
        t=point['lag'];ab=auto(t-delay);ba=auto(t+delay)
        close(point['C_ab'],ab);close(point['C_ba'],ba)
        close(point['asymmetry'],ab-ba)
        assert point['aligned_asymmetry']==0
    latency_checks+=1

# Supplemental exploratory analysis: harmonic aliases were not an explicit
# component of the producer's original FROZEN_DESIGN. Keep their verification
# separate from the predeclared ring, lift and latency checks.
predeclared_numerical_checks=checks
alias=r['harmonic_aliases'];valid=[]
reference_ratio=math.tanh(10/28)/math.tan(math.pi/14)
for c in alias['cases']:
    n=c['N'];p,q=c['forward'],c['reverse']
    # Feasibility follows from |bias|<1, equivalently chi<cot(pi/n).
    feasible=reference_ratio<1/math.tan(math.pi/n)
    assert c['admissible_bidirectional']==feasible
    if feasible:valid.append(n)
    close((p+q)*(1-math.cos(2*math.pi/n)),alias['D'])
    close((p-q)*math.sin(2*math.pi/n),alias['W'])
assert valid==list(range(6,29))

receipt={'status':'PASS','completed_utc':datetime.now(timezone.utc).isoformat(),
 'independence':'Separate same-session implementation; no producer import or SciPy matrix exponential; positive uniformization, scalar moments and exact Fractions',
 'ring_cases':len(r['ring']['cases']),'finite_lag_checks':finite_checks,
 'exact_intertwining_entries':exact_entries,'exact_stationarity_entries':stationary_entries,
 'lift_return_probability_cases':lift_return_checks,'latency_cases':latency_checks,
 'numerical_equalities_checked':checks,'max_numerical_error':maximum_error,
 'predeclared_numerical_equalities_checked':predeclared_numerical_checks,
 'supplemental_exploratory_numerical_equalities_checked':checks-predeclared_numerical_checks,
 'analysis_scope':{
  'predeclared':'Ring, exact state lifts, mutant and latency controls in the original FROZEN_DESIGN.json.',
  'supplemental_exploratory':'Harmonic covariance aliases were not explicit in the original FROZEN_DESIGN.json. Their independent verification does not make them prospective.'},
 'alias_admissible_sizes':valid,
 'review_notes':['General external bound theorems are not reproved; ring algebra and all reported examples checked independently.',
 'The internal weight rule equals a rate1 resampling clock; actual off-diagonal switching between two equal clones is1/2. Label this clearly.',
 'Strong-lumpability certificates prove whole projected path-law equality for all starting microstates; covariance aliases have a weaker scope.',
 'Harmonic covariance aliases are supplemental exploratory results, not a predeclared confirmatory analysis.',
 'Both microstate lifts differ from a15-phase or28-phase ring and from TLD functional-layer counts.',
 'Delayed-channel negative controls violate the simultaneous-state-observable premise; they do not refute a valid thermodynamic inequality.'],
 'producer_results_sha256':hashlib.sha256((ROOT/'RESULTS.json').read_bytes()).hexdigest(),
 'producer_code_sha256':hashlib.sha256((ROOT/'observer_inference.py').read_bytes()).hexdigest(),
 'checker_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
(HERE/'ROOT_OBSERVER_VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
