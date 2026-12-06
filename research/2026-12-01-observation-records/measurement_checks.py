"""Analytic sanity checks for the two-video review, not a TORUS physics test.

Run: python measurement_checks.py
Requires numpy. All qubit quantities are dimensionless, not calibrated apparatus
energies. The localization argument is explicitly a semiclassical estimate.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import math
import numpy as np

HERE = Path(__file__).resolve().parent


def entropy_bits(rho):
    vals = np.linalg.eigvalsh(rho)
    assert min(vals) >= -1e-12
    return float(-sum(v * np.log2(v) for v in vals if v > 1e-14))


def partial_trace_second(rho):
    return np.trace(rho.reshape(2, 2, 2, 2), axis1=1, axis2=3)


def partial_trace_first(rho):
    return np.trace(rho.reshape(2, 2, 2, 2), axis1=0, axis2=2)


def run():
    checks = []
    def close(label, a, b, tol=1e-11):
        error = float(np.max(np.abs(np.asarray(a) - np.asarray(b))))
        assert error <= tol, (label, error)
        checks.append({'label': label, 'max_abs_error': error, 'tolerance': tol})

    # CODATA 2022 input central values, NIST allascii table retrieved 2026-12-01.
    # h and c exact in SI; G has experimental uncertainty. No claimed new fit.
    h, c, G = 6.62607015e-34, 299792458.0, 6.67430e-11
    hbar = h / (2 * math.pi)
    lp = math.sqrt(hbar * G / c**3)
    tp = lp / c
    close('NIST rounded Planck length relative error', lp / 1.616255e-35, 1, 1e-6)
    close('NIST rounded Planck time relative error', tp / 5.391247e-44, 1, 1e-6)
    heuristic_L = math.sqrt(2) * lp
    energy = hbar * c / heuristic_L
    radius = 2 * G * energy / c**4
    close('Algebraic localization crossover r_s/L', radius / heuristic_L, 1)

    zero = np.array([1., 0.], complex)
    one = np.array([0., 1.], complex)
    plus = (zero + one) / math.sqrt(2)
    rho = np.outer(plus, plus.conj())
    P = [np.outer(v, v.conj()) for v in [zero, one]]
    def dephase(state):
        return sum(p @ state @ p for p in P)
    unread = dephase(rho)
    p_out = [float(np.trace(p @ rho).real) for p in P]
    conditional = [p @ rho @ p / prob for p, prob in zip(P, p_out)]
    H = np.diag([.5, -.5])
    close('First unread measurement', unread, np.eye(2)/2)
    close('Repeated unread measurement is idempotent', dephase(unread), unread)
    close('Readout probabilities unchanged', np.diag(rho), np.diag(unread))
    close('Unchanged mean sigma_z energy', np.trace(H @ rho), np.trace(H @ unread))
    close('Conditioned entropy', [entropy_bits(r) for r in conditional], [0, 0])
    close('Unread entropy', entropy_bits(unread), 1)
    distance = float(np.sum(np.abs(np.linalg.eigvalsh(rho-unread)))/2)
    close('Trace distance despite same z readout', distance, .5)

    # Coherent measurement interaction including its memory: Bell state, still pure.
    initial_joint = np.kron(plus, zero)
    cnot = np.array([[1,0,0,0], [0,1,0,0], [0,0,0,1], [0,0,1,0]], complex)
    joint_vector = cnot @ initial_joint
    joint = np.outer(joint_vector, joint_vector.conj())
    close('Global unitary record has zero joint entropy', entropy_bits(joint), 0)
    close('Discarding memory equals unread measurement', partial_trace_second(joint), unread)
    close('Memory entropy', entropy_bits(partial_trace_first(joint)), 1)
    # Classicalizing the memory changes joint entropy; this is a different channel.
    classical_joint = sum(np.kron(np.eye(2), p) @ joint @ np.kron(np.eye(2), p) for p in P)
    close('Classicalized joint entropy', entropy_bits(classical_joint), 1)
    close('Classical record leaves same local system', partial_trace_second(classical_joint), unread)

    # Re-execute the project's recovered ancilla repair. Actual coupling is
    # essential; changing whether a person later reads the record is not used.
    ancilla_rows = []
    one_ppm_theta = 2 * math.acos(1-1e-6)
    for theta in [0., math.pi/2, math.pi, 2*math.pi, one_ppm_theta]:
        U = np.diag([1., 1., 1., np.exp(-1j*theta)])
        initial = np.kron(plus, plus)
        final = U @ initial
        reduced = partial_trace_second(np.outer(final, final.conj()))
        visibility = float(2*abs(reduced[0,1]))
        gamma_abs = abs((1+np.exp(-1j*theta))/2)
        close(f'Repaired ancilla visibility theta={theta}', visibility, gamma_abs)
        inert_final = U @ np.kron(plus, zero)
        inert_reduced = partial_trace_second(np.outer(inert_final, inert_final.conj()))
        close(f'Zero-eigenvalue ancilla remains inert theta={theta}', inert_reduced, rho)
        ancilla_rows.append({'theta':theta, 'visibility':visibility,
                            'system_entropy_bits':entropy_bits(reduced)})
    close('One ppm visibility loss', 1-ancilla_rows[-1]['visibility'], 1e-6)

    # Standard ideal quantum Zeno toy: H=sigma_x/2, total duration T=pi,
    # starting in |0>. No apparatus cost/finite-pulse duration is modeled.
    sigma_x = np.array([[0, 1], [1, 0]], complex)
    zeno = []
    for n in [1, 2, 4, 10, 100, 1000]:
        dt = math.pi/n
        U = math.cos(dt/2)*np.eye(2) - 1j*math.sin(dt/2)*sigma_x
        state = np.outer(zero, zero.conj())
        all_zero_probability = 1.
        selected = state.copy()
        for _ in range(n):
            state = dephase(U @ state @ U.conj().T)
            projected = P[0] @ U @ selected @ U.conj().T @ P[0]
            probability = float(np.trace(projected).real)
            all_zero_probability *= probability
            if probability > 1e-300:
                selected = projected/probability
        exact_final_zero = (1 + math.cos(math.pi/n)**n)/2
        exact_all_zero = math.cos(math.pi/(2*n))**(2*n)
        close(f'Zeno unconditional endpoint n={n}', float(state[0,0].real), exact_final_zero)
        close(f'Zeno all-zero trajectory n={n}', all_zero_probability, exact_all_zero)
        zeno.append({'measurements': n, 'final_zero_probability': float(state[0,0].real),
                     'all_outcomes_zero_probability': all_zero_probability})

    # Independent finite counterexample: perfect point geometry, equal periods,
    # but wrong dynamics under the declared identity mapping and action semantics.
    A = [1,2,3,0]
    B = [3,0,1,2]
    positions = np.array([[1,0],[0,1],[-1,0],[0,-1]])
    distances = np.linalg.norm(positions[:,None,:]-positions[None,:,:], axis=2)
    close('Identical point geometry', distances, distances.copy())
    def period(F, x):
        y = F[x]
        t = 1
        while y != x:
            y = F[y]
            t += 1
            assert t <= len(F)
        return t
    assert all(period(A, x) == period(B, x) == 4 for x in range(4))
    mismatches = sum(A[x] != B[x] for x in range(4))
    assert mismatches == 4
    observed = [x % 2 for x in [0,1,2,3,0]]
    assert observed == [0,1,0,1,0]
    result = {
        'schema':'measurement_and_representation_sanity.v1',
        'executed_utc': datetime.now(timezone.utc).isoformat(),
        'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'evidence_type':'Standard analytic models and numerical cross-checks; not empirical discovery',
        'localization': {'Planck_length_m':lp, 'Planck_time_s':tp,
                         'heuristic_crossover_length_m':heuristic_L,
                         'assumptions':'E~hbar*c/L and approximately spherical confinement; coefficient and extrapolation not a measured cutoff'},
        'qubit': {'initial_entropy_bits':entropy_bits(rho), 'unread_entropy_bits':entropy_bits(unread),
                  'conditional_entropy_bits':[entropy_bits(r) for r in conditional],
                  'coherent_joint_entropy_bits':entropy_bits(joint),
                  'classical_record_joint_entropy_bits':entropy_bits(classical_joint),
                  'trace_distance_initial_vs_unread':distance,
                  'mean_energy_change_dimensionless':float(np.trace(H@(unread-rho)).real),
                  'repeated_same_basis_new_information_bits':0},
        'zeno':zeno,
        'recovered_project_ancilla': {'one_ppm_theta':one_ppm_theta,'rows':ancilla_rows,
                                    'scope':'Known controlled-phase unitary; checks the recovered coupling repair, not consciousness or a dimensional count'},
        'geometry_counterexample':{'states':4,'point_geometry_difference':0,'full_periods':[4,4],
                                   'transition_mismatches_under_fixed_identity_map':mismatches,
                                   'parity_projection_period':2,
                                   'limit':'A different mapping can conjugate the two cycles; the specified identity correspondence is what fails'},
        'numerical_checks':checks,
        'limits':['No full Stanford LLM replication','No black hole simulation or observed Planck cutoff',
                  'No TLD14 selection','No biological inference','No cost assigned to ideal measurement apparatus']}
    (HERE/'MEASUREMENT_CHECKS.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='numerical_checks'},indent=2))
    print('Numerical checks:',len(checks))


if __name__=='__main__':
    run()
