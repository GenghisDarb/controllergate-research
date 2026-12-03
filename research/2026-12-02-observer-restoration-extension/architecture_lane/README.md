# ControllerGate observer architecture audit

Read `REPORT.md` for findings and scope, `FROZEN_SPEC.json` for the pre-execution design, and `INDEPENDENT_VERIFICATION.json` for the verification receipt.

## Reproduction

Python 3.10+ and SymPy are required to run the producer; the independent verifier uses only the Python standard library.

```bash
python sensor_audit.py
python verify_sensor_audit.py
```

The producer writes `SENSOR_RESULTS.json` and `FAILURE_WITNESSES.json` in its own directory. The verifier checks all stored classifications and writes `INDEPENDENT_VERIFICATION.json`. Execution timestamps and content hashes change on a rerun; scientific counts should not.

All inputs are included under `source/`. No network or credentials are needed to reproduce the analysis. Exact repository lineage is recorded in `LINEAGE.json`.

The prior `pre_review/` artifacts are preserved for transparency about a corrected illustrative noise-boundary example. They are not the accepted current results. `REVIEW_CORRECTION.json` describes the issue and repair. `RUN_SUMMARY.json` is a convenience extract of the producer's output.

This is an exact audit of a bounded reaction-token model. It does not provide kinetics, an empirical biological sensor, a novel general observability theorem or a proof of physical fourteen-layer necessity.
