"""Meijaard (2007) Appendix A producer, plus an honestly named legacy model.

The benchmark's decimal physical parameters are exact *model specifications*,
not claims about measured real-world bicycles. The numerical outputs are binary64.
"""
from __future__ import annotations

import csv
from pathlib import Path

import mpmath as mp
import numpy as np
from scipy.optimize import brentq

from common import RESULTS, ROOT, digest, environment, save_json

PRIMARY_URL = "https://arendschwab.com/assets/pdf/meijaard2007linearized.pdf"
PRIMARY_ID = "meijaard-2007-table1-appendixA-v1"
LEGACY_ID = "trust-17634914-v1-pinned-matrices-unidentified-physical-parameters"
PARAMETERS = {
    "w": "1.02", "c": "0.08", "lambda": "pi/10", "g": "9.81",
    "rR": "0.3", "mR": "2", "IRxx": "0.0603", "IRyy": "0.12",
    "xB": "0.3", "zB": "-0.9", "mB": "85", "IBxx": "9.2", "IByy": "11", "IBzz": "2.8", "IBxz": "2.4",
    "xH": "0.9", "zH": "-0.7", "mH": "4", "IHxx": "0.05892", "IHyy": "0.06", "IHzz": "0.00708", "IHxz": "-0.00756",
    "rF": "0.35", "mF": "3", "IFxx": "0.1405", "IFyy": "0.28",
}
PRINTED = {
    "M": [[80.81722, 2.31941332208709], [2.31941332208709, 0.29784188199686]],
    "C1": [[0, 33.86641391492494], [-0.85035641456978, 1.68540397397560]],
    "K0": [[-80.95, -2.59951685249872], [-2.59951685249872, -0.80329488458618]],
    "K2": [[0, 76.59734589573222], [0, 2.65431523794604]],
}
LEGACY = {
    "M": [[4.87735569387, .407911475492], [.407911475492, .203245633856]],
    "C1": [[0, 4.85200252888], [-.488808930325, .751423298199]],
    "K0": [[-8.1786550655, -.709791925937], [-.709791925937, -.206338069868]],
    "K2": [[0, 8.39212115462], [0, .778591689057]],
}
CSV_COLUMNS = ["speed_m_s"] + [s for i in range(1, 5) for s in (f"lam{i}_re", f"lam{i}_im")]


def derive_matrices(parameters=PARAMETERS, dps=60):
    """Direct transcription of Appendix A1--A27, with mpmath arithmetic."""
    with mp.workdps(dps):
        p = {k: mp.pi/10 if v == "pi/10" else mp.mpf(v) for k, v in parameters.items()}
        w, c, lam = p["w"], p["c"], p["lambda"]
        sl, cl = mp.sin(lam), mp.cos(lam)
        rR, rF, mR, mB, mH, mF = (p[k] for k in ("rR", "rF", "mR", "mB", "mH", "mF"))
        xB, zB, xH, zH = (p[k] for k in ("xB", "zB", "xH", "zH"))
        mT = mR + mB + mH + mF
        xT = (mB*xB + mH*xH + mF*w)/mT
        zT = (-mR*rR + mB*zB + mH*zH - mF*rF)/mT
        ITxx = p["IRxx"] + p["IBxx"] + p["IHxx"] + p["IFxx"] + mR*rR**2 + mB*zB**2 + mH*zH**2 + mF*rF**2
        ITxz = p["IBxz"] + p["IHxz"] - mB*xB*zB - mH*xH*zH + mF*w*rF
        ITzz = p["IRxx"] + p["IBzz"] + p["IHzz"] + p["IFxx"] + mB*xB**2 + mH*xH**2 + mF*w**2
        mA = mH + mF
        xA, zA = (mH*xH + mF*w)/mA, (mH*zH - mF*rF)/mA
        IAxx = p["IHxx"] + p["IFxx"] + mH*(zH-zA)**2 + mF*(rF+zA)**2
        IAxz = p["IHxz"] - mH*(xH-xA)*(zH-zA) + mF*(w-xA)*(rF+zA)
        IAzz = p["IHzz"] + p["IFxx"] + mH*(xH-xA)**2 + mF*(w-xA)**2
        uA = (xA-w-c)*cl-zA*sl
        IAll = mA*uA**2 + IAxx*sl**2 + 2*IAxz*sl*cl + IAzz*cl**2
        IAlx = -mA*uA*zA + IAxx*sl + IAxz*cl
        IAlz = mA*uA*xA + IAxz*sl + IAzz*cl
        mu = c/w*cl
        SR, SF = p["IRyy"]/rR, p["IFyy"]/rF
        ST = SR + SF
        SA = mA*uA + mu*mT*xT
        M12 = IAlx + mu*ITxz
        matrices = {
            "M": [[ITxx, M12], [M12, IAll+2*mu*IAlz+mu**2*ITzz]],
            "K0": [[mT*zT, -SA], [-SA, -SA*sl]],
            "K2": [[mp.mpf(0), (ST-mT*zT)*cl/w], [mp.mpf(0), (SA+SF*sl)*cl/w]],
            "C1": [[mp.mpf(0), mu*ST+SF*cl+ITxz*cl/w-mu*mT*zT],
                   [-(mu*ST+SF*cl), IAlz*cl/w+mu*(SA+ITzz*cl/w)]],
        }
        decimals = {k: [[mp.nstr(x, 50) for x in row] for row in mat] for k, mat in matrices.items()}
        return {k: np.array(mat, dtype=float) for k, mat in matrices.items()}, decimals


def eigenvalues(v, matrices, g=9.81):
    M, C, K = matrices["M"], v*matrices["C1"], g*matrices["K0"]+v*v*matrices["K2"]
    A = np.block([[np.zeros((2, 2)), np.eye(2)], [-np.linalg.solve(M, K), -np.linalg.solve(M, C)]])
    return np.linalg.eigvals(A)


def spectral_abscissa(v, matrices):
    return float(np.max(eigenvalues(v, matrices).real))


def produce(out=RESULTS / "bicycle"):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    derived, high_precision = derive_matrices()
    schema = {
        "schema_version": "dynamics-csv-schema-v1", "name": "bicycle-eigenvalues-v1",
        "encoding": "UTF-8", "delimiter": ",", "line_ending": "LF", "header": CSV_COLUMNS,
        "numeric_encoding": "17 significant decimal digits, parsed as finite binary64",
        "row_order": "strictly increasing speed_m_s", "eigenvalue_order": "ascending (real, imaginary), not persistent mode tracking",
        "units": {"speed_m_s": "m/s", "eigenvalue_components": "1/s"},
        "required_columns": CSV_COLUMNS, "extra_columns_allowed": False,
    }
    save_json(out/"csv_schema.json", schema)
    models = [
        (PRIMARY_ID, "meijaard_benchmark", derived, [(4.0, 4.5), (5.8, 6.2)]),
        (LEGACY_ID, "historical_pinned_comparison", {k: np.array(v) for k, v in LEGACY.items()}, [(3.5, 3.8), (5.2, 5.5)]),
    ]
    summaries = []
    for model_id, stem, matrices, brackets in models:
        csv_path = out/(stem+".csv")
        with csv_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(CSV_COLUMNS)
            for i in range(201):
                speed = i/20
                vals = sorted(eigenvalues(speed, matrices), key=lambda z: (z.real, z.imag))
                writer.writerow([format(speed, ".17g")]+[format(float(part), ".17g") for z in vals for part in (z.real, z.imag)])
        roots = [float(brentq(lambda v: spectral_abscissa(v, matrices), *b, xtol=5e-14)) for b in brackets]
        summary = {
            "schema_version": "bicycle-result-v1", "model_id": model_id,
            "equation": "M*q_ddot + v*C1*q_dot + (g*K0+v^2*K2)*q = 0", "state_order": ["lean", "steer", "lean_rate", "steer_rate"],
            "gravity_m_s2": 9.81, "matrices": {k: a.tolist() for k, a in matrices.items()},
            "parameter_provenance": {"source": PRIMARY_URL, "locator": "Table 1 and Appendix A1-A27", "parameters_exact_as_model_specification": PARAMETERS} if model_id == PRIMARY_ID else {
                "source": "https://zenodo.org/records/17634914", "locator": "v1 notebook pinned matrix literals",
                "status": "physical parameter set unidentified; these are not the Meijaard Table 1 benchmark matrices"},
            "matrix_precision": "derived at 60 decimal working digits, then converted to binary64" if model_id == PRIMARY_ID else "original finite decimal literals converted to binary64",
            "transition_speeds_m_s": {"weave": roots[0], "capsize": roots[1]},
            "asymptotic_stability": {"lower_open": roots[0], "upper_open": roots[1], "criterion": "all four eigenvalues have strictly negative real parts"},
            "csv": {"path": csv_path.name, "schema": "csv_schema.json", "rows": 201, **digest(csv_path)},
            "environment": environment(),
            "claim_scope": "numerical reproduction of a specified linear model; no nonlinear bicycle stability or TORUS physics claim",
        }
        if model_id == PRIMARY_ID:
            summary["matrices_decimal_50"] = high_precision
            summary["primary_printed_matrices_14_places"] = PRINTED
            summary["max_abs_matrix_difference_vs_primary_printed"] = max(float(np.max(np.abs(derived[k]-np.array(PRINTED[k])))) for k in derived)
            summary["primary_table2_transition_speeds_m_s"] = {"weave": 4.29238253634111, "capsize": 6.02426201538837}
        save_json(out/(stem+".json"), summary)
        summaries.append(summary)
    save_json(out/"comparison.json", {
        "schema_version": "bicycle-comparison-v1", "model_id": "explicit-two-model-comparison",
        "models": [{"model_id": s["model_id"], "transition_speeds_m_s": s["transition_speeds_m_s"]} for s in summaries],
        "historical_sampled_window_m_s": [3.65, 5.30], "note": "Original sampled window belongs to the pinned model and is not a continuous transition estimate or the canonical Meijaard benchmark."})
    return summaries


if __name__ == "__main__":
    import json
    print(json.dumps([{k: s[k] for k in ("model_id", "transition_speeds_m_s")} for s in produce()], indent=2))
