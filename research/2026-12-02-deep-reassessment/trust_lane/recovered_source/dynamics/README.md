# Corrected dynamics case studies

This package repairs the three computational examples reviewed on 19 November 2026. It contains working producers, explicit model and serialization contracts, independently coded numerical checks, failure tests, historical evidence, and numerical results. It does not publish or overwrite any original Zenodo record.

## What is established

| Case | New result | Scientific boundary |
|---|---|---|
| Bicycle | Meijaard's physical benchmark parameters generate the primary matrices and continuous transition speeds; the different historical pinned model is separately identified. | Linearized benchmark reproduction, not a new stability law. |
| Three-body | Four specified rounded initial-value problems have one sampling contract. A known figure-eight seed is numerically refined and checked with a separately coded integrator. | Conservation, numerical agreement and orbit closure are different tests. No new orbit or rigorous periodicity proof. |
| Arrow | A reflecting conservative finite-volume solver remains nonnegative without clipping, preserves mass without step normalization, and decreases relative entropy to its own equilibrium. Matched alpha=0 and alpha=0.5 controls have measured time/grid convergence. | A declared dissipative drift/diffusion model; no fundamental-time or cosmological validation. |

The observed numerical and failure-test results are in `results/verification.json` and `results/test_receipt.json`. Complete methods, including the stationary-density and discrete-entropy derivations, are in `METHODS.md`. Known remaining limitations and how to detect a recurrence are in `PLAYBOOK.md`.

## Run locally

Tested environment: Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, mpmath 1.3.0. Paths are relative to this directory. This package was exercised on Linux; execution on Brad's live Windows PC has not been observed.

```bash
python -m pip install -r requirements.txt
python run_all.py
python verify_cases.py --output results/verification.json
python -m unittest discover -s tests -v
python validate_schemas.py
```

`run_all.py` writes new results only inside this package's `results/` directory. It performs the explicit historical replay as well as the corrected producers. To inspect the already delivered artifacts without regenerating them, run only `verify_cases.py` and `validate_schemas.py`. The verification CLI returns **0 for PASS, 1 for FAIL**. It does not print a failed check and exit successfully.

Individual producers are `bicycle.py`, `threebody.py` and `arrow.py`. `replay_historical.py` checks the frozen original notebook's SHA256 before executing only the previously reviewed computational cells; it never executes its file-writing cells. A changed notebook is rejected.

## Integrity and numerical agreement

Case artifact SHA256 values refer to **complete raw file bytes**. Three-body trajectory files include model, initial conditions, sampling rule, times and states. A states-only digest is not labeled as the digest of a trajectory file. The historical arrow export and its broader diagnostic payload remain explicitly separate hash domains.

The manifest specification can be included in the parent Trust-core manifest. A manifest must be authenticated by an independently retained expected digest to establish provenance; a digest stored beside an untrusted file does not authenticate its author. Fresh runs on a different numerical stack may produce different bytes while still passing the declared numerical comparisons. Hash equality is an integrity fact, not a physical error bound.

## Evidence preserved

`historical/source_ledger.json` records byte-identical copies of the audited original notebook/summary/CSV files and their provider provenance. The original arrow export is regenerated into `results/historical_replay/` and matches the published raw-file SHA256 and provider MD5 in the tested environment. Its old central-difference, clipping, normalization and boundary defects are documented rather than hidden by this replay.

Source links and exact paper/table/equation locations are in `provenance/sources.json`. No external accounts, remote repository changes, live-PC access or publication are required by these scripts.
