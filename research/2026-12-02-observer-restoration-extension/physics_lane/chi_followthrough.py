#!/usr/bin/env python3
"""Frozen, source-scoped checks. This does not simulate physical TORUS gates.

Reproduce the archived Appendix H-B rules; verify explicitly new conditional
repairs. Only writes beside this script. Source files remain read-only.
"""
from __future__ import annotations

import hashlib
import json
import math
import platform
import argparse
from pathlib import Path

import numpy as np
import sympy as s

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCES = ROOT / "project_sources"
DESIGN_PATH = HERE / "FROZEN_DESIGN.json"
DESIGN = json.loads(DESIGN_PATH.read_text())


def zero(expr):
    return s.simplify(expr) == 0


def serial(expr):
    return str(s.simplify(expr))


def baseline():
    N = s.symbols("N", nonnegative=True)
    g = s.exp(-N / 125)
    width = s.sqrt(s.Rational(1, 20)) * g
    p = 2 * width / s.Rational(9, 10)
    # For all N>=0, the interval lies strictly inside [0.1,1].
    assert s.Rational(3, 4) - s.sqrt(s.Rational(1, 20)) > s.Rational(1, 10)
    assert s.Rational(3, 4) + s.sqrt(s.Rational(1, 20)) < 1
    assert zero(p - 2 * s.sqrt(5) * g / 9)
    assert s.limit(p, N, s.oo) == 0
    assert s.limit(g, N, s.oo) == 0
    bound = math.sqrt(math.log(16 / 1e-6) / (2 * 10000))
    cases = []
    trials = []
    for n, stated_g, stated_p in zip(
        DESIGN["baseline_reproduction"]["bundles"],
        DESIGN["baseline_reproduction"]["source_reported_coupling"],
        DESIGN["baseline_reproduction"]["source_reported_acceptance"],
    ):
        exact_p = p.subs(N, n)
        numerical_p = float(exact_p)
        gn = math.exp(-n / 125)
        cases.append({
            "N": n, "g_exact": serial(g.subs(N, n)), "g_numeric": gn,
            "source_reported_g": stated_g,
            "acceptance_exact": serial(exact_p),
            "acceptance_numeric": numerical_p,
            "source_reported_acceptance": stated_p,
            "difference_source_minus_oracle": stated_p - numerical_p,
            "source_table_outside_simultaneous_sampling_bound": abs(stated_p - numerical_p) > bound,
        })
        for seed in DESIGN["baseline_reproduction"]["replication_seeds"]:
            # Independent named stream for every bundle and seed.
            rng = np.random.default_rng(np.random.SeedSequence([seed, n]))
            A = rng.uniform(0.1, 1.0, size=10000)
            accepted = int(np.count_nonzero((A - 0.75) ** 2 / gn ** 2 < 0.05))
            phat = accepted / 10000
            trials.append({"N": n, "seed": seed, "accepted": accepted,
                           "trials": 10000, "acceptance": phat,
                           "absolute_error": abs(phat - numerical_p),
                           "within_bound": abs(phat - numerical_p) <= bound})
    assert all(c["source_table_outside_simultaneous_sampling_bound"] for c in cases)
    assert all(c["within_bound"] for c in trials)
    gstar = s.Rational(7, 20)
    repaired = gstar + (1 - gstar) * s.exp(-N / 125)
    assert zero(s.diff(repaired, N) + (repaired - gstar) / 125)
    assert repaired.subs(N, 0) == 1
    assert s.limit(repaired, N, s.oo) == gstar
    tracking_p = 2 * s.sqrt(s.Rational(1, 20)) / s.Rational(1, 2)
    repair_rows = [{"N": n,
                    "shifted_g": float(repaired.subs(N, n)),
                    "shifted_acceptance": float((2*s.sqrt(5)/9 * repaired).subs(N, n)),
                    "tracking_acceptance": float(tracking_p)}
                   for n in [0, 14, 70, 140, 1000]]
    return {
        "oracle": serial(p),
        "oracle_assumptions": "N>=0; uniform proposal on[0.1,1]; Amax=.75; threshold=.05; g=exp(-N/125)",
        "limit": 0, "g_limit": 0,
        "sampling_bound": bound,
        "bound_meaning": "Hoeffding plus union bound over 8 fixed runs gives failure probability <=1e-6; independent of normal approximation",
        "cases": cases, "replications": trials,
        "controls": {"source_table_rejected": True, "all_replications_within_bound": True},
        "new_shifted_decay": {"formula": serial(repaired),
                              "g_limit": serial(gstar),
                              "acceptance_limit": serial(2*s.sqrt(5)/9*gstar),
                              "acceptance_limit_numeric": float(2*s.sqrt(5)/9*gstar),
                              "free_parameter": "g_star=0.35 was imposed, not estimated or derived"},
        "new_tracking_proposal": {"formula": "A=.75+gZ; Z~Uniform[-.25,.25]",
                                  "acceptance_exact": serial(tracking_p),
                                  "acceptance_numeric": float(tracking_p),
                                  "proposal_absolute_width": "g/2 ->0",
                                  "feasible_absolute_width": "g/sqrt(5) ->0",
                                  "interpretation": "Preserves controlled proposal success, not feasible volume or a coupling floor"},
        "repair_examples": repair_rows,
        "source_one_bundle_decay_exact": serial(1-s.exp(-s.Rational(1,14))),
        "source_one_bundle_decay_numeric": float(1-s.exp(-s.Rational(1,14))),
    }


def covariant_completion():
    # Gaussian operator block, with a specified symmetric inverse and boundaries.
    chi, gamma, R, K = s.symbols("chi gamma R K", real=True, nonzero=True)
    raw = -K*chi**2/2 + gamma*R*chi
    completed = -K*(chi-gamma*R/K)**2/2 + gamma**2*R**2/(2*K)
    assert zero(raw-completed)
    assert zero(s.diff(raw, chi).subs(chi, gamma*R/K))
    # K is m^2-Box, not the potential-energy matrix for an independent R.

    # Independent FLRW component check of the covariant conservation identity.
    t = s.symbols("t", real=True)
    x = s.Function("chi")(t)
    H = s.Function("H")(t)
    M2, m2 = s.symbols("M2 m2", positive=True)
    F = M2+2*gamma*x
    E00 = 3*F*H**2-s.diff(x,t)**2/2-m2*x**2/2+3*H*s.diff(F,t)
    Epp = -F*(2*s.diff(H,t)+3*H**2)-s.diff(x,t)**2/2+m2*x**2/2-s.diff(F,t,2)-2*H*s.diff(F,t)
    Rflrw = 6*(s.diff(H,t)+2*H**2)
    Echi = -s.diff(x,t,2)-3*H*s.diff(x,t)-m2*x+gamma*Rflrw
    identity = s.diff(E00,t)+3*H*(E00+Epp)-Echi*s.diff(x,t)
    assert zero(identity)
    # Negative control: remove the required -g_ab Box(F) metric term.
    E00_bad = E00-s.diff(F,t,2)-3*H*s.diff(F,t)
    Epp_bad = Epp+s.diff(F,t,2)+3*H*s.diff(F,t)
    bad = s.simplify(s.diff(E00_bad,t)+3*H*(E00_bad+Epp_bad)-Echi*s.diff(x,t))
    h = s.symbols("h", nonzero=True)
    badexample = s.simplify(bad.subs(H,h).subs(x,t**2).doit().subs({h:1,gamma:2}))
    assert badexample == -24

    # Trace/scalar elimination: no identification of D with ladder depth.
    D, F0, X, RR, TT, xx = s.symbols("D F0 X RR TT xx")
    tr = -(D-2)*F0*RR/2-TT+2*gamma*(D-1)*X
    Rsolve = s.solve(tr, RR)[0]
    scalar = s.simplify(X-m2*xx+gamma*Rsolve)
    Z = 1+4*gamma**2*(D-1)/((D-2)*F0)
    assert zero(scalar-(Z*X-m2*xx-2*gamma*TT/((D-2)*F0)))
    dimensions = []
    for d in [3,4,12,13,14,15,16]:
        zn = s.simplify(Z.subs({D:d,F0:1,gamma:s.Rational(1,5)}))
        pole = s.Rational(9,1)/zn
        assert zn > 0 and pole > 0
        dimensions.append({"spacetime_D":d,"Z_at_F0_1_gamma_1_5":serial(zn),
                           "pole_mass_squared_at_m2_9":serial(pole)})
    return {
        "status":"NEW CANDIDATE, not original TORUS",
        "action":"int sqrt(-g)[F(chi)R/2 -(grad chi)^2/2 -m^2 chi^2/2 -F_ab F^ab/4]+S_m; F(chi)=M^(D-2)+2 gamma chi",
        "scalar_equation":"Box chi-m^2 chi+gamma R=0",
        "metric_equation":"F(chi)G_ab=T_ab(m)+T_ab(chi)+T_ab(Maxwell)+nabla_a nabla_b F-g_ab Box F",
        "gauge_equation":"nabla_a F^ab=0; dF=0 (source-free choice)",
        "conservation_identity":"nabla^a E_ab=-E_chi nabla_b chi on matter and Maxwell equations",
        "gaussian_completion_checked":True,
        "effective_action_term":"gamma^2/2 * R (m^2-Box)^(-1) R, with self-adjoint boundary prescription; causal response requires initial/boundary data",
        "low_derivative_R2_coefficient":"gamma^2/(2*m^2)>0",
        "low_derivative_condition":"Eigenvalues of Box small in magnitude relative to m^2; excludes the pole/resonant regime",
        "flrw_identity_residual":serial(identity),
        "missing_trace_term_control_residual":serial(bad),
        "control_at_chi_t2_H1_gamma2":serial(badexample),
        "linearized_R":serial(Rsolve),
        "kinetic_factor_Z":serial(Z),
        "physical_scalar_pole_mass_squared":"m^2/Z",
        "dimension_examples":dimensions,
        "free_parameters":["M", "m", "gamma", "background", "boundary/initial data"],
        "restrictions":["Real scalar, torsion-free Levi-Civita; no proof that archived torsion/phase/controller chi fields are the same object", "Local healthy-sign conditions do not prove nonlinear or cosmological stability", "No physical constants or unique ladder depth selected", "Scalar sign reversal chi->-chi, gamma->-gamma leaves scalar/gravity observables invariant unless an external sign reference fixes chi"],
    }


def finite_response():
    q,x,v,u,k,mu2,g,eq,ex,f = s.symbols("q chi qdot chidot kappa mu2 gamma etaq etachi force",real=True)
    energy=(v**2+u**2+k*q**2+mu2*x**2)/2-g*q*x
    square=(v**2+u**2)/2+mu2*(x-g*q/mu2)**2/2+(k-g**2/mu2)*q**2/2
    assert zero(energy-square)
    qdd=f-eq*v-k*q+g*x
    xdd=-ex*u-mu2*x+g*q
    edot=s.diff(energy,q)*v+s.diff(energy,x)*u+s.diff(energy,v)*qdd+s.diff(energy,u)*xdd
    assert zero(edot-(f*v-eq*v**2-ex*u**2))
    w=s.symbols("omega",real=True)
    Kq=k-w**2-s.I*eq*w
    Kx=mu2-w**2-s.I*ex*w
    B=s.Matrix([[Kq,-g],[-g,Kx]])
    assert zero(B.inv()[0,0]-1/(Kq-g**2/Kx))
    correction=-g**2/Kx
    real_correction=-g**2*(mu2-w**2)/((mu2-w**2)**2+ex**2*w**2)
    imaginary_correction=-g**2*ex*w/((mu2-w**2)**2+ex**2*w**2)
    assert zero(s.re(correction)-real_correction)
    assert zero(s.im(correction)-imaginary_correction)
    examples=[]
    example_subs={k:4,mu2:9,g:2,eq:s.Rational(1,5),ex:s.Rational(3,10)}
    for omega in [0,2,3,4]:
        subs={**example_subs,w:omega}
        corr=s.simplify(correction.subs(subs))
        response=s.simplify((1/(Kq-g**2/Kx)).subs(subs))
        examples.append({"omega":omega,"auxiliary_correction_exact":str(corr),
                         "real_correction":float(s.re(corr)),"imaginary_correction":float(s.im(corr)),
                         "q_response_real":float(s.re(response)),"q_response_imaginary":float(s.im(response))})
    controls=[]
    for coupling in [0,2,6,7]:
        A=s.Matrix([[4,-coupling],[-coupling,9]])
        eigs=sorted(A.eigenvals(), key=lambda z:float(z))
        status="strictly positive" if eigs[0]>0 else ("zero mode" if eigs[0]==0 else "unstable quadratic energy")
        controls.append({"gamma":coupling,"determinant":str(A.det()),
                         "eigenvalues":[str(e) for e in eigs],"status":status})
    assert [r["status"] for r in controls] == ["strictly positive","strictly positive","zero mode","unstable quadratic energy"]
    assert zero((Kq-g**2/Kx).subs(g,-g)-(Kq-g**2/Kx))
    return {
        "completing_square_checked":True,
        "relaxed_static_stiffness": "kappa-gamma^2/mu2",
        "positive_energy_iff":"kappa>0, mu2>0, kappa*mu2>gamma^2",
        "energy_rate":serial(edot),
        "energy_rate_balance_checked":True,
        "effective_dynamic_stiffness":serial(Kq-g**2/Kx),
        "real_auxiliary_correction":serial(real_correction),
        "imaginary_auxiliary_correction":serial(imaginary_correction),
        "schur_response_matches_full_inverse":True,
        "frequency_examples":examples,"stability_controls":controls,
        "sign_alias_checked":True,
        "interpretation":"A passive coupled mode softens static stiffness relative to clamped chi. Its reactive correction changes sign above the auxiliary bare resonance. This is established coupled-oscillator mathematics and not a no-go for positive R^2 in a Lorentzian field action.",
    }


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-dir',type=Path,default=SOURCES,
                        help='Optional archive folder for fresh provenance verification; math checks do not require private archives')
    args=parser.parse_args()
    source_hashes=[]
    for item in DESIGN["source_targets"]:
        p=args.source_dir/item["file"]
        source_hashes.append({"id":item["id"],"path":str(p),
                              "source_available":p.is_file(),
                              "sha256":hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None,
                              "physical_lf_lines":item["physical_lf_lines"]})
    result={"design_id":DESIGN["design_id"],
            "design_sha256":hashlib.sha256(DESIGN_PATH.read_bytes()).hexdigest(),
            "script_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "runtime":{"python":platform.python_version(),"numpy":np.__version__,"sympy":s.__version__},
            "sources":source_hashes,"baseline":baseline(),
            "covariant_completion":covariant_completion(),"finite_response":finite_response(),
            "all_assertions_passed":True}
    (HERE/"RESULTS.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({"all_assertions_passed":True,
                      "baseline":[[v["N"],v["acceptance_numeric"]] for v in result["baseline"]["cases"]],
                      "floor_acceptance":result["baseline"]["new_shifted_decay"]["acceptance_limit_numeric"],
                      "tracking_acceptance":result["baseline"]["new_tracking_proposal"]["acceptance_numeric"],
                      "FLRW_residual":result["covariant_completion"]["flrw_identity_residual"],
                      "missing_term_control":result["covariant_completion"]["control_at_chi_t2_H1_gamma2"]},indent=2))


if __name__=="__main__":
    main()
