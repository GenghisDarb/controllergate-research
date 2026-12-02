"""A conditional orientation certificate from two uncertain frame probes.

This is a research extension of the recorded PHASE_V2 measurement proposal.
It assumes one invertible real linear transport acts on both probes and that
endpoint frame conventions are registered. It certifies only determinant sign.
It does not infer O(2) rigidity or physical-space topology from an arbitrary field.
All input decimal/rational strings are interpreted exactly using Fraction.
"""
from fractions import Fraction as Q
from pathlib import Path
import hashlib
import importlib.util
import json
import math
import random
import sys

ROOT = Path(__file__).resolve().parent


def rational(value):
    if isinstance(value, bool):
        raise ValueError("Boolean coordinates or bounds are not numbers")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Coordinates and bounds must be finite")
    return value if isinstance(value, Q) else Q(str(value))


def interval_product(a, b):
    corners = [x*y for x in a for y in b]
    return min(corners), max(corners)


def determinant_interval(vectors, bound):
    """Exact determinant range on a componentwise error box.

    Each determinant product uses disjoint coordinates, so the interval's
    endpoints are attained on the unconstrained four-coordinate box.
    Additional common-map constraints could narrow it, never widen it.
    """
    b = rational(bound)
    if b < 0:
        raise ValueError("An absolute error bound cannot be negative")
    v, w = [[rational(x) for x in row] for row in vectors]
    first = interval_product((v[0]-b, v[0]+b), (w[1]-b, w[1]+b))
    second = interval_product((v[1]-b, v[1]+b), (w[0]-b, w[0]+b))
    return first[0]-second[1], first[1]-second[0]


def interval_sign(bounds):
    low, high = bounds
    return 1 if low > 0 else -1 if high < 0 else None


def certify_orientation(source, target, *, source_error=None, target_error=None,
                        error_kind=None, registered_transport=False):
    base = {"operator_id": "TWO_FRAME_ORIENTATION_BOX_V1",
            "status": "UNRESOLVED", "parity": None,
            "orientation_only": True, "physical_topology_established": False}
    if not registered_transport:
        return {**base, "reason": "TRANSPORT_MODEL_OR_FRAME_REGISTRATION_MISSING"}
    if error_kind != "DETERMINISTIC_COMPONENTWISE" or source_error is None or target_error is None:
        return {**base, "reason": "DETERMINISTIC_ERROR_CONTRACT_MISSING"}
    if len(source) != 2 or len(target) != 2 or any(len(v) != 2 for v in list(source)+list(target)):
        return {**base, "reason": "TWO_TWO_DIMENSIONAL_PROBES_REQUIRED"}
    sx = determinant_interval(source, source_error)
    sy = determinant_interval(target, target_error)
    signs = interval_sign(sx), interval_sign(sy)
    result = {**base, "source_determinant_interval": [str(x) for x in sx],
              "target_determinant_interval": [str(x) for x in sy]}
    if None in signs:
        return {**result, "reason": "UNCERTAIN_OR_DEGENERATE_FRAME_ORIENTATION"}
    return {**result, "status": "CERTIFIED_WITHIN_DECLARED_MODEL",
            "parity": signs[0]*signs[1],
            "reason": "BOTH_EXACT_DETERMINANT_INTERVALS_EXCLUDE_ZERO"}


def rotation(t, s=1):
    t = rational(t)
    c, sn = (1-t*t)/(1+t*t), 2*t/(1+t*t)
    return ((c, -s*sn), (sn, s*c))


def action(matrix, vector):
    return tuple(sum(row[i]*vector[i] for i in range(2)) for row in matrix)


def multiply(a, b):
    return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(2)) for j in range(2)) for i in range(2))


def transpose(a):
    return tuple(zip(*a))


def det(matrix):
    return matrix[0][0]*matrix[1][1]-matrix[0][1]*matrix[1][0]


def noisy(vectors, bound, rng):
    return [tuple(x + bound*Q(rng.randint(-1000, 1000), 1000) for x in v) for v in vectors]


def certified(source, target, b):
    return certify_orientation(source, target, source_error=b, target_error=b,
                               error_kind="DETERMINISTIC_COMPONENTWISE", registered_transport=True)


def main():
    design_path = ROOT/'FROZEN_DESIGN.json'
    design = json.loads(design_path.read_text())
    cfg = design['orientation_experiment']
    rng = random.Random(cfg['seed'])
    qs = [Q(0), Q(1,1000), Q(1,10), Q(1,2), Q(1)]
    bounds = [rational(x) for x in cfg['coordinate_error_bounds']]
    parameters = [rational(x) for x in cfg['rational_rotation_parameters']]
    records = []
    example = None
    wrong = 0
    for q in qs:
        source = [(Q(1),Q(0)), (Q(1),q)]
        for bound in bounds:
            count = issued = rejected = 0
            for s in cfg['parities']:
                for t in parameters:
                    matrix = rotation(t,s)
                    assert det(matrix) == s
                    target = [action(matrix,v) for v in source]
                    for _ in range(cfg['noise_trials_per_cell']):
                        obs_x, obs_y = noisy(source,bound,rng), noisy(target,bound,rng)
                        out = certified(obs_x,obs_y,bound)
                        count += 1
                        if out['parity'] is None:
                            rejected += 1
                        else:
                            issued += 1
                            wrong += out['parity'] != s
                        if q == 0:
                            assert out['parity'] is None
                        # Scaling the coordinates and their error boxes is a
                        # change of positive units, not extra observations.
                        if count <= 4:
                            sx = [[1000*x for x in v] for v in obs_x]
                            sy = [[1000*x for x in v] for v in obs_y]
                            assert certified(sx,sy,1000*bound)['parity'] == out['parity']
                        if example is None and q == 1 and bound == Q(1,100) and s == -1:
                            example = {'source':[[str(x) for x in v] for v in obs_x],
                                       'target':[[str(x) for x in v] for v in obs_y],
                                       'bound':str(bound),'result':out}
            records.append({'frame_opening_q':str(q),'coordinate_bound':str(bound),
                            'cases':count,'certified':issued,'unresolved':rejected})
    assert wrong == 0
    base = [(Q(1),Q(0)), (Q(0),Q(1))]
    r = certify_orientation(base,base,source_error=0,target_error=0,
                            error_kind='STANDARD_DEVIATION',registered_transport=True)
    assert r['parity'] is None
    assert certify_orientation(base,base)['parity'] is None
    assert certified(base[:1],base[:1],0)['parity'] is None
    identity = rotation(0,1)
    reflection = rotation(0,-1)
    assert action(identity,(Q(1),Q(0))) == action(reflection,(Q(1),Q(0)))

    # Source O(2) API is consulted only as a reference for generating maps.
    # Inferred parity is not substituted for a fully identified O(2) angle.
    sp = importlib.util.spec_from_file_location('retained_phase_v2', ROOT/'source_phase_v2.py')
    module = importlib.util.module_from_spec(sp)
    sys.modules[sp.name] = module
    sp.loader.exec_module(module)
    loops=[]
    for length in cfg['loop_lengths']:
        for desired in (-1,1):
            for trial in range(cfg['loops_per_length_per_parity']):
                signs = [rng.choice((-1,1)) for _ in range(length-1)]
                signs.append(desired*math.prod(signs))
                ts = [rng.choice(parameters) for _ in range(length)]
                edges = [rotation(t,s) for t,s in zip(ts,signs)]
                gauges = [rotation(rng.choice(parameters),rng.choice((-1,1))) for _ in range(length)]
                gauges.append(gauges[0])
                before=[];after=[]
                for i,edge in enumerate(edges):
                    source=base;target=[action(edge,v) for v in base]
                    b = rational(cfg['loop_noise_bound'])
                    pre=certified(noisy(source,b,rng),noisy(target,b,rng),b)
                    gx=[action(gauges[i],v) for v in source]
                    gy=[action(gauges[i+1],v) for v in target]
                    post=certified(noisy(gx,b,rng),noisy(gy,b,rng),b)
                    assert pre['parity'] is not None and post['parity'] is not None
                    assert pre['parity']==signs[i]
                    assert post['parity']==int(det(gauges[i])*det(gauges[i+1]))*signs[i]
                    before.append(pre['parity']);after.append(post['parity'])
                assert math.prod(before)==math.prod(after)==desired
                maps=[module.O2Element(2*math.atan(float(t)),s) for t,s in zip(ts,signs)]
                production=module.o2_loop_monodromy(maps,transition_provenance='SUPPLIED_MODEL_TRANSITION_MAPS')
                assert production['parity']==desired
                loops.append({'length':length,'trial':trial,'truth':desired,
                              'inferred':math.prod(before),'local_gauge_inferred':math.prod(after)})

    # A visible failure if the caller understates its bound: this is excluded
    # by, and demonstrates the necessity of, the deterministic error contract.
    false_bound=certified(base,base,0)
    out_of_contract={'true_map_parity':-1,'true_target':[['1','0'],['0','-1']],
                     'reported_target':[['1','0'],['0','1']],
                     'actual_coordinate_error':2,'falsely_reported_bound':0,
                     'reported_certificate':false_bound,
                     'scope':'Incorrect bounds can invalidate the certificate; no bound is inferred from data.'}
    result={'schema':'two_frame_orientation_execution.v1',
            'frozen_design_sha256':hashlib.sha256(design_path.read_bytes()).hexdigest(),
            'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'source_phase_v2_sha256':hashlib.sha256((ROOT/'source_phase_v2.py').read_bytes()).hexdigest(),
            'arithmetic':'Exact fractions of recorded rational inputs and error bounds',
            'cases':sum(x['cases'] for x in records),
            'certificates':sum(x['certified'] for x in records),
            'unresolved':sum(x['unresolved'] for x in records),
            'wrong_in_contract_certificates':wrong,'strata':records,
            'single_probe_identity_reflection_indistinguishable':True,
            'missing_or_statistical_bound_abstains':True,
            'positive_unit_rescaling_verified':True,
            'loops':loops,'loop_count':len(loops),'example':example,
            'understated_bound_counterexample':out_of_contract,
            'claim_boundary':'Conditional orientation of a specified linear transport from bounded-error probe pairs. No orthogonality proof, physical topology, biological isomorphism, new sample-independent error rate, or N14 selection.'}
    (ROOT/'ORIENTATION_RESULTS.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('cases','certificates','unresolved','wrong_in_contract_certificates','loop_count')},indent=2))


if __name__=='__main__':
    main()
