"""Declared synthetic observer/entropy/hidden-state checks. No empirical fit.

Row generators: Q[i,j] is rate i -> j. All source formulas are attributed
in REPORT.md. The independent verifier must not import this producer.
"""
from pathlib import Path
from fractions import Fraction as F
import hashlib
import json
import math
import platform
import numpy as np
import scipy
from scipy.linalg import expm

HERE = Path(__file__).resolve().parent


def ring(n, p, q):
    Q = np.zeros((n, n))
    for i in range(n):
        Q[i, (i + 1) % n] = p
        Q[i, (i - 1) % n] = q
        Q[i, i] = -p - q
    return Q


def entropy(Q, pi):
    value = 0.0
    for i in range(len(pi)):
        for j in range(i + 1, len(pi)):
            f, r = pi[i] * Q[i, j], pi[j] * Q[j, i]
            if f > 0 and r > 0:
                value += (f - r) * math.log(f / r)
            elif (f > 0) != (r > 0):
                return float('inf')
    return value


def finite_support_bound(W, D, rho, d):
    if abs(W) < 1e-15:
        return 0.0
    x = abs(W) / D * math.tan(math.pi / d)
    if not 0 < x < 1:
        raise ValueError('Support/geometry domain is violated')
    return 2 * abs(W) / (rho * rho * math.sin(2 * math.pi / d)) * math.atanh(x)


def ring_checks(spec):
    rows = []
    errors = []
    for n in spec['N']:
        theta = 2 * math.pi / n
        angles = np.arange(n) * theta
        a, b = np.cos(angles), np.sin(angles)
        pi = np.ones(n) / n
        for affinity in spec['affinities']:
            bias = math.tanh(affinity / (2 * n))
            p, q = (1 + bias) / 2, (1 - bias) / 2
            Q = ring(n, p, q)
            D = -np.dot(pi * a, Q @ a) - np.dot(pi * b, Q @ b)
            W = np.dot(pi * a, Q @ b) - np.dot(pi * b, Q @ a)
            rate = entropy(Q, pi)
            decay, omega = 1 - math.cos(theta), bias * math.sin(theta)
            decay2, omega2 = 1 - math.cos(2 * theta), bias * math.sin(2 * theta)
            sharp = finite_support_bound(W, D, 1, n)
            assert abs(sharp - rate) < 1e-10
            assert abs(D - decay) < 1e-12 and abs(W - omega) < 1e-12
            lags = []
            for t in spec['lags']:
                P = expm(t * Q)
                corr = lambda x, y: float(np.dot(pi * x, P @ y))
                chi = corr(a, b) - corr(b, a)
                denom = corr(a*a, b*b) + corr(b*b, a*a) - 2*corr(a*b, a*b)
                closed_chi = math.exp(-decay*t) * math.sin(omega*t)
                closed_denom = 0.5 * (1-math.exp(-decay2*t)*math.cos(omega2*t))
                bound = 2 * chi * chi / (t * denom)
                joint = pi[:, None] * P
                endpoint = float(np.sum(joint * np.log(joint / joint.T))) / t
                assert -1e-10 <= bound <= endpoint + 1e-10 <= rate + 2e-10
                err = max(abs(chi-closed_chi), abs(denom-closed_denom))
                assert err < 1e-10
                errors.append(err)
                lags.append({'lag':t, 'chi':chi, 'product_denominator':denom,
                             'Raux_bound':bound, 'endpoint_KL_bound':endpoint,
                             'analytic_error':err})
            rows.append({'N':n, 'affinity':affinity, 'forward':p, 'reverse':q,
                         'D':float(D), 'W':float(W), 'true_epr':rate,
                         'Ma_preprint_bound':sharp,
                         'Raux_short_time_bound':2*bias*bias,
                         'disk_bound':W*W/D, 'lags':lags})
    return {'cases':rows, 'case_count':len(rows), 'finite_lag_count':len(errors),
            'max_analytic_error':max(errors)}


def exact_ring(n, p, q):
    Q = [[F(0) for _ in range(n)] for _ in range(n)]
    for i in range(n):
        Q[i][(i+1)%n]=p
        Q[i][(i-1)%n]=q
        Q[i][i]=-p-q
    return Q


def lift(base, multiplicities):
    labels = [i for i, size in enumerate(multiplicities) for _ in range(size)]
    weights = [F(1,multiplicities[i]) for i in labels]
    n = len(labels)
    Q = [[F(0) for _ in range(n)] for _ in range(n)]
    for i, a in enumerate(labels):
        for j, b in enumerate(labels):
            if i != j:
                Q[i][j] = weights[j] * (F(1) if a == b else base[a][b])
        Q[i][i] = -sum(Q[i])
    pi = [F(1,len(base))*w for w in weights]
    return Q, labels, pi


def exact_lump_residual(Q, labels, base):
    out=[]
    for i, a in enumerate(labels):
        for b in range(len(base)):
            out.append(sum(Q[i][j] for j,x in enumerate(labels) if x==b)-base[a][b])
    return out


def lift_checks(spec):
    n=spec['base_N']
    base=exact_ring(n,F(spec['base_rates']['forward']),F(spec['base_rates']['reverse']))
    B=np.array(base,dtype=float)
    rows=[]
    for mult in [[2]+[1]*(n-1),[2]*n]:
        Q,labels,pi=lift(base,mult)
        residual=exact_lump_residual(Q,labels,base)
        assert all(x==0 for x in residual)
        assert all(sum(pi[i]*Q[i][j] for i in range(len(pi)))==0 for j in range(len(pi)))
        A=np.array(Q,dtype=float)
        projection=np.eye(n)[labels]
        numerical=[]
        for t in spec['numerical_lags']:
            full=expm(t*A)
            projected=full@projection
            target=projection@expm(t*B)
            err=float(np.max(np.abs(projected-target)))
            assert err < 1e-10
            numerical.append({'lag':t, 'max_transition_error':err,
                              'observed_return_to_phase0':float(projected[0,0]),
                              'full_return_to_microstate0':float(full[0,0])})
        mutant=[r.copy() for r in Q]
        j=next(j for j,b in enumerate(labels) if b==1)
        mutant[0][j]+=F(1,7)
        mutant[0][0]-=F(1,7)
        assert any(x!=0 for x in exact_lump_residual(mutant,labels,base))
        eps=entropy(A,np.array(pi,dtype=float))
        assert abs(eps-entropy(B,np.ones(n)/n))<1e-12
        rows.append({'microstates':len(labels),'observable_phases':n,
                     'labels':labels,'stationary':[str(x) for x in pi],
                     'generator':[[str(x) for x in row] for row in Q],
                     'exact_intertwining_entries':len(residual),'all_exact_zero':True,
                     'epr':eps,'numerical_checks':numerical,'mutant_rejected':True})
    return {'base_generator':[[str(x) for x in row] for row in base],
            'cases':rows,'meaning':'Strong lumpability gives equality of the complete projected path law for every initial microstate, not merely a sampled covariance.'}


def latency_checks(spec):
    rows=[]
    for k in spec['telegraph_rates']:
        for delay in spec['delays']:
            # X(t) is a stationary equilibrium symmetric telegraph process.
            # B(t)=X(t-delay) violates the simultaneous-state-observable premise.
            W=4*k*math.exp(-2*k*delay)
            D=4*k
            naive=finite_support_bound(W,D,math.sqrt(2),4)
            traces=[]
            for t in spec['lags']:
                ab=math.exp(-2*k*abs(t-delay))
                ba=math.exp(-2*k*abs(t+delay))
                traces.append({'lag':t,'C_ab':ab,'C_ba':ba,'asymmetry':ab-ba,
                               'aligned_asymmetry':0.0})
            assert naive>0
            rows.append({'flip_rate':k,'sensor_delay':delay,'true_source_epr':0,
                         'W_if_misread_as_instantaneous':W,'D':D,
                         'INVALID_naive_bound':naive,'valid_bound_after_alignment':0,
                         'lags':traces})
    return {'cases':rows,'case_count':len(rows),
            'interpretation':'A deliberate premise-violation counterexample, not a violation of the cited entropy bounds. No claim about the energetic cost of the sensor apparatus.'}


def harmonic_aliases():
    # Follow-up to the known N14/A10 case: which ring sizes can match its
    # entire two-observable covariance function after changing their rates?
    n0=14; d=1-math.cos(2*math.pi/n0)
    w=math.tanh(10/(2*n0))*math.sin(2*math.pi/n0)
    rows=[]
    for n in range(3,29):
        th=2*math.pi/n
        total=d/(1-math.cos(th));diff=w/math.sin(th)
        p,q=(total+diff)/2,(total-diff)/2
        rows.append({'N':n,'forward':p,'reverse':q,'admissible_bidirectional':p>0 and q>0,
                     'same_decay':total*(1-math.cos(th)),
                     'same_omega':diff*math.sin(th)})
    accepted=[r['N'] for r in rows if r['admissible_bidirectional']]
    assert accepted==list(range(6,29))
    return {'reference_N':14,'reference_affinity':10,'D':d,'W':w,'ratio':w/d,
            'min_observable_support_from_ratio':min(accepted),'cases':rows,
            'limit':'Covariance equivalence only: static readout support differs between these rings and can distinguish them if calibrated. This is not a universal N6 physicalization result.'}


def main():
    spec=json.loads((HERE/'FROZEN_DESIGN.json').read_text())
    results={'status':'PASS','provenance':'Synthetic mathematical follow-up; no new physical data',
             'ring':ring_checks(spec['ring']), 'hidden_lifts':lift_checks(spec['lifts']),
             'latency':latency_checks(spec['latency']), 'harmonic_aliases':harmonic_aliases(),
             'software':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__},
             'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             'design_sha256':hashlib.sha256((HERE/'FROZEN_DESIGN.json').read_bytes()).hexdigest()}
    (HERE/'RESULTS.json').write_text(json.dumps(results,indent=2)+'\n')
    selected=next(x for x in results['ring']['cases'] if x['N']==14 and x['affinity']==10)
    print(json.dumps({'status':results['status'],'ring_cases':results['ring']['case_count'],
                      'finite_lag_cases':results['ring']['finite_lag_count'],
                      'max_error':results['ring']['max_analytic_error'],
                      'N14_A10':selected,'lift_states':[x['microstates'] for x in results['hidden_lifts']['cases']],
                      'latency_cases':results['latency']['case_count'],
                      'harmonic_min_support':results['harmonic_aliases']['min_observable_support_from_ratio']},indent=2))


if __name__=='__main__':
    main()
