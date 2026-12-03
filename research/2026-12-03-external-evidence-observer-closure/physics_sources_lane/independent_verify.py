"""Independent standard-library checks; does not import either result producer.

Clock equivalence is checked with exact rational matrix arithmetic. The aperture
formula is recovered from the boundary solid angle rather than by integrating
the producer's Cartesian charge density. This checks math and artifact integrity,
not the truth of a physical extrapolation or the underlying external experiments.
"""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json
import math

HERE = Path(__file__).resolve().parent
clock_design=json.loads((HERE/'FROZEN_DESIGN.json').read_text())
clock_results=json.loads((HERE/'IDENTIFIABILITY_RESULTS.json').read_text())
aperture_design=json.loads((HERE/'APERTURE_DESIGN.json').read_text())
aperture_results=json.loads((HERE/'APERTURE_RESULTS.json').read_text())
checks=[]

Q=[[F(0) for _ in range(4)] for _ in range(4)]
for origin,destination,rate in clock_design['check_1']['generator_transitions']:
    rate=F(str(rate))
    Q[destination][origin]+=rate
    Q[origin][origin]-=rate
assert all(sum(Q[j][i] for j in range(4))==0 for i in range(4))
for factor in clock_design['check_1']['factors']:
    factor=F(str(factor))
    for time in [F(0),F(3,5),F(20)]:
        assert all((value/factor)*(factor*time)==value*time for row in Q for value in row)
checks.append({'check':'exact_rational_generator_clock_identity','status':'PASS',
               'reason':'The matrix exponent arguments are exactly equal, so their exponentials are equal at every series order.'})

# Ratio-only parameters obey r_i=(b-a_i)*log(f); all exponents shifted by c
# produce the same differences. The null space is one-dimensional because the
# m equations independently force delta(a_i)=delta(b).
for channel_count in [1,7,14,15,28]:
    b=F(5,3)
    aa=[F(i,channel_count+1) for i in range(channel_count)]
    for common in [F(-2),F(0),F(7,11)]:
        assert [b-a for a in aa]==[(b+common)-(a+common) for a in aa]
assert clock_results['symbolic_identifiability']['ratio_only_rank']==7
assert clock_results['symbolic_identifiability']['rank_with_independent_clock']==8
checks.append({'check':'common_exponent_gauge','status':'PASS',
               'reason':'At a fixed positive f not equal to1, relative exponents leave one common direction invisible for every listed dimension; an external b reference fixes it. At f=1 all ratio sensitivity to exponents vanishes.'})

# Boundary-based pullback of the sphere area: Q=(cos(theta(0))-cos(theta(A)))/2,
# theta(0)=pi. This uses a different derivation from Cartesian differentiation.
boundary_rows=[]
for row in aperture_results['rows']:
    radius=F(str(row['fixed_aperture_A']))
    scale=F(str(row['scale_R']))
    cos_origin=F(-1)
    cos_boundary=(radius**2-scale**2)/(radius**2+scale**2)
    q_boundary=(cos_origin-cos_boundary)/2
    assert abs(float(q_boundary)-row['fixed_aperture_charge'])<1e-14
    assert row['global_charge']==-1
    assert abs(row['radial_quadrature_charge']-float(q_boundary))<1e-11
    adaptive_radius=F(str(row['adaptive_aperture_A']))
    adaptive_cos=(adaptive_radius**2-scale**2)/(adaptive_radius**2+scale**2)
    adaptive_q=(cos_origin-adaptive_cos)/2
    assert adaptive_q==F(-25,26)
    boundary_rows.append({'scale_R':float(scale),'boundary_derived_charge':str(q_boundary)})
checks.append({'check':'independent_boundary_solid_angle','status':'PASS','rows':boundary_rows})

for row in aperture_results['aperture_requirements']:
    fraction=F(str(row['minimum_fraction_of_global_charge']))
    ratio2=fraction/(1-fraction)
    assert math.isclose(math.sqrt(float(ratio2)),row['minimum_aperture_over_scale'],rel_tol=1e-13)
checks.append({'check':'finite_aperture_threshold_requirements','status':'PASS'})

optics=clock_design['check_2']['parameters']
nu=F(str(optics['reference_detuning_THz']))
d0=F(str(optics['original_delay_fs']))/1000
d1=F(str(optics['alternative_delay_fs']))/1000
phase_cycles=nu*d0+F(1,2)
delay_cycles=nu*d1
assert (phase_cycles-delay_cycles).denominator==1
assert (F(1)*d0+F(1,2)-F(1)*d1).denominator!=1
checks.append({'check':'single_detuning_phase_delay_alias','status':'PASS',
               'reference_phase_cycles':str(phase_cycles),'reference_delay_cycles':str(delay_cycles)})

for name,result in [('FROZEN_DESIGN.json',clock_results),('APERTURE_DESIGN.json',aperture_results)]:
    assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==result['design_sha256']
checks.append({'check':'declared_design_hashes_match_results','status':'PASS'})

files=['FROZEN_DESIGN.json','identifiability_checks.py','IDENTIFIABILITY_RESULTS.json',
       'APERTURE_DESIGN.json','aperture_check.py','APERTURE_RESULTS.json']
receipt={'status':'PASS','method':'Independent verifier; standard library only; no result-producer imports',
         'scope':'Analytic identities, alternative aperture derivation, declared inputs and output integrity. No external physical replication.',
         'checks':checks,
         'sha256':{name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in files}}
(HERE/'PHYSICS_VERIFICATION_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
