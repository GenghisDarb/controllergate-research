"""Exact finite-dimensional repair; does not derive physical constants.

For positive definite M and nonzero h, the unique minimum of
  E(w) = 1/2 w^T M w, h^T w = c
is c M^-1 h / (h^T M^-1 h). This file uses positive diagonal M to
check the algebra in rational arithmetic. The proof for general M is
completion of the square on the constraint hyperplane.

Historical source inputs are algebraic formulas, not claimed MC data.
"""
from fractions import Fraction as Q
from pathlib import Path
import hashlib
import json


def dot(a, b):
    return sum((x*y for x, y in zip(a, b)), Q(0))


def energy(w, metric):
    return dot(w, [m*x for m, x in zip(metric, w)])/2


def solution(h, c, metric):
    invh = [x/m for x, m in zip(h, metric)]
    denominator = dot(h, invh)
    return [c*x/denominator for x in invh], -c/denominator


def run():
    studies = []
    for n in (12, 13, 14, 15):
        h = list(map(Q, range(1, n+1)))
        for name, m in (("identity", [Q(1)]*n), ("diag_h", h)):
            w, multiplier = solution(h, Q(1), m)
            assert dot(h, w) == 1
            assert all(mi*wi + multiplier*hi == 0
                       for mi, wi, hi in zip(m, w, h))
            perturbations = []
            for j in range(1, n):
                d = [Q(0)]*n
                d[0], d[j] = h[j], -h[0]
                assert dot(h, d) == 0
                wp = [wi+di for wi, di in zip(w, d)]
                delta = energy(wp, m)-energy(w, m)
                assert delta == energy(d, m) and delta > 0
                perturbations.append(str(delta))
            studies.append({"N": n, "metric": name,
                            "constraint_exact": True,
                            "stationarity_exact": True,
                            "w_first_two_ratio": str(w[1]/w[0]),
                            "energy": str(energy(w, m)),
                            "tangent_checks": len(perturbations),
                            "all_energy_differences_positive": True})
    root = Path(__file__).resolve().parent
    result = {
        "schema": "torus-action-algebra-repair-v1",
        "design_sha256": hashlib.sha256((root/"FOLLOWUP_ACTION_DESIGN.json").read_bytes()).hexdigest(),
        "classification": "STANDARD_CONSTRAINED_QUADRATIC_APPLICATION",
        "historical_checks": {
            "sqrt_k_plus_one_h_squared_sum": sum(range(1, 15)),
            "source_reported_sum": 52,
            "correct_lambda_for_c_2pi_over_14": "-pi/735",
            "source_reported_lambda": "-pi/364",
            "source_demo_action_gradient": "w (constant nonzero vector)",
            "source_demo_action_hessian": "zero matrix",
            "source_demo_growth_correction_depends_on_omega": False,
            "source_demo_action_bounded_below_on_R14": False,
            "source_minimum_norm_scalar_equation": "w+Lambda*h=0",
            "distinct_source_diagonal_equation": "diag(h)*w+Lambda*h=0 implies w=-Lambda*ones"
        },
        "results": studies,
        "total_exact_tangent_checks": sum(x["tangent_checks"] for x in studies),
        "proof": "Write w=w_star+d with h^T d=0. Since M w_star=-Lambda h, the cross term d^T M w_star vanishes. E(w)-E(w_star)=d^T M d/2>0 for d!=0.",
        "not_established": ["A physical origin for h or M", "N=14 selection", "Fundamental constant values", "The historical million-chain results", "A covariant field action"]
    }
    output=root/"ACTION_REPAIR_RESULTS.json"
    output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": output.name, "models": len(studies),
                      "exact_tangent_checks": result["total_exact_tangent_checks"],
                      "historical_h_squared_sum": sum(range(1,15))}))


if __name__ == "__main__":
    run()
