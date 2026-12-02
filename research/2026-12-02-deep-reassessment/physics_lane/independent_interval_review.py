"""Independent vertex-enumeration check of the determinant enclosure."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import hashlib
import json
import random
from orientation_certificate import determinant_interval, certify_orientation

root=Path(__file__).resolve().parent
rng=random.Random(37123)
rows=[]
for _ in range(256):
    c=[F(rng.randint(-100,100),10) for _ in range(4)]
    b=F(rng.randint(0,20),100)
    determinants=[]
    for choices in product((-1,1),repeat=4):
        v=[x+s*b for x,s in zip(c,choices)]
        determinants.append(v[0]*v[3]-v[1]*v[2])
    expected=min(determinants),max(determinants)
    actual=determinant_interval([c[:2],c[2:]],b)
    assert expected==actual
    rows.append({'exact_vertex_min':str(expected[0]),'exact_vertex_max':str(expected[1])})

# A resolved reflected frame and an uncertainty interval containing a true
# degeneracy check the decision separately from the synthetic O(2) generator.
out=certify_orientation([['1','0'],['0','1']],[['1','0'],['0','-1']],
        source_error='1/100',target_error='1/100',
        error_kind='DETERMINISTIC_COMPONENTWISE',registered_transport=True)
assert out['parity']==-1
out2=certify_orientation([['1','0'],['1','1/1000']],[['1','0'],['1','-1/1000']],
        source_error='1/100',target_error='1/100',
        error_kind='DETERMINISTIC_COMPONENTWISE',registered_transport=True)
assert out2['parity'] is None
result={'schema':'independent_interval_review.v1','source_sha256':hashlib.sha256((root/'orientation_certificate.py').read_bytes()).hexdigest(),
        'arithmetic':'Exact rational','random_boxes':256,'vertices_per_box':16,
        'direct_vertex_enumerations':4096,'all_exact_intervals_equal':True,
        'separate_reflection_and_degeneracy_cases_pass':True,
        'scope':'Independent computational route within this lane, not an independent external experiment.'}
(root/'INDEPENDENT_INTERVAL_REVIEW.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
