# Observer, context and restoration extension — 2 December 2026

Start with [REPORT.md](REPORT.md), then the four lane reports. This appends to the earlier `2026-12-02-deep-reassessment` package at source commit `21c6bbb8dcb4769e7002ec68d7b72f549474dacf`, preserved by parent `b215e7a84c70ee08abfa90cece57a004a1d5ea56`.

## Completed findings

- Exact context-sensitive restoring-diagnosis criterion; all 255 nonempty priors for each source seed; an optimal internal preparation example; explicit false-prior failures despite material closure.
- Optimal bounds for adaptation after complete restoring pairs with zero, one or two corrupted status bits. Three-gate, one-error cost improves from 12 to 8 commands in the declared class.
- Exact observer target/sampling distinctions: 3 snapshot coordinates, 1 known-command monitoring coordinate, 2 unknown-event coordinates under their respective information assumptions.
- Later-source Monte Carlo mismatch, conditional targeting repair, finite cyclic action seam repair, and a consistent scalar-tensor candidate with conservation checks.

These are model-level results and mathematical repairs. They do not establish a unique fourteen-layer universe, biochemical predictive superiority, a production ControllerGate release or the validity of every supplied contextual assumption.

## Reproduce the saved certificates

Use Python 3.12 or a compatible Python 3 interpreter. The diagnosis and robust lanes use the standard library. The observer and physics lanes require SymPy; the physics producer additionally requires NumPy. The recorded run used SymPy 1.14.0 and NumPy 2.3.5. No network or credentials are needed for the certificate checks.

From this directory:

```bash
python diagnosis_lane/verify_restricted_certificate.py
python robust_lane/independent_review.py
python architecture_lane/verify_sensor_audit.py
python physics_lane/independent_physics_review.py
```

These checkers write fresh verification receipts, so run in a copy when preserving the exact published package hashes. `MANIFEST.json` describes the saved artifacts. `PORTABILITY_CHECK.json` records a clean-copy execution of all four checkers. A new timestamp in a fresh receipt is expected; it is not a scientific-result difference.

To regenerate a lane's computed results, run its producer: `restricted_diagnosis.py`, `closed_macro.py`, `sensor_audit.py`, `chi_followthrough.py`, or `hra_cyclic_action.py`. Read the corresponding frozen specification first. The first three source models are included and pinned by hash. The historical full archives are not distributed; `chi_followthrough.py --source-dir PATH` can add checksums from a locally supplied copy, but its declared equations can be recomputed without that archive. Refer to `physics_lane/SOURCE_COVERAGE.json` for source identity and literal-LF passage ranges.

## Evidence boundaries

1. Original designs/results remain unchanged; follow-ups and the observer noise illustration correction are explicitly retained.
2. Independent verification means a separate implementation in this research session, not outside replication.
3. Exact finite counts are exhaustive model certificates, not biological sample sizes or empirical success probabilities.
4. The HRA clock at N=28 is not Notebook 25's doubled-value recurrence. Its result must not be substituted for the notebook's closure result.
5. Context, memory, sampling, actions and environment are part of each closure claim. Material restoration alone does not validate the context prior.

## Navigation

- [Integrated assessment and simple breakdown](REPORT.md)
- [Context diagnosis](diagnosis_lane/REPORT.md)
- [Robust restoring pairs](robust_lane/REPORT.md) and [independent review](robust_lane/REVIEW.md)
- [Observer requirements](architecture_lane/REPORT.md)
- [Later field/algebra repairs](physics_lane/REPORT.md) and [independent review](physics_lane/INDEPENDENT_REVIEW.md)
- `CLAIMS.jsonl`: typed claims added by this pass.
- `MANIFEST.json`: file identities, sizes and SHA-256 hashes.
- `PUBLIC_SOURCE_SELECTION.json`: provenance and exclusions for the packaged evidence.

The branch is research-only. Existing operational handoff and release authority remain governed by their own documents.
