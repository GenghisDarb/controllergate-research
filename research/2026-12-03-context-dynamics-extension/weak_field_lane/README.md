# Weak-field consequence check

Read [REPORT.md](REPORT.md) and [INDEPENDENT_REVIEW.md](INDEPENDENT_REVIEW.md) together. The calculation extends the explicit conventional candidate from the preceding pass; it does not fit an action to Cassini data or identify its free parameters from TORUS.

In a copy, run:

```bash
python independent_weak_field_review.py
```

To regenerate the producer output, run `python weak_field_check.py`. Both require SymPy. The saved result and independent receipt cover exact normalization, weak metric potentials, force conversion, eight long-range examples, 32 local finite-range response points and three exact local parameter aliases. The review supplies explicit field-trace, Cartesian metric and delta-source checks omitted from the first producer's executable implementation.

The bound `|gamma_c/M| <= 1/sqrt(159992)` uses the chosen published two-error-bar compatibility interval and applies only to the unscreened long-range regime described in the report. The finite-range grid is not an experimental fit, and an allowed interval point is not a validation of the full candidate or TORUS.
