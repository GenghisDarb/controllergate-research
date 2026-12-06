# Biology / AI external-audit lane

Read `REPORT.md` for the scientific result, `STUDY_LEDGER.json` for 26 individually scoped external source records (including one official-documentation family), and `INDEPENDENT_VERIFICATION.json` for the completed finite-model check.

## Verify the saved scientific result

From this directory, run:

```bash
python verify_observer_dynamics.py
```

This uses the standard library. It reconstructs the reaction generators independently from the contract and checks all saved subset classifications and counterexamples. It writes a fresh verification timestamp; it does not alter scientific results or source inputs.

## Reproduce the producer in a new directory

Copy `observer_dynamics.py`, `FROZEN_DESIGN.json`, `DESIGN_SEAL.json`, and the three JSON files in `inputs/` into a new folder with the same relative structure. Then run:

```bash
python observer_dynamics.py
```

NumPy and SciPy are required. The producer refuses to overwrite an existing `RESULTS.json`. Source/specification hashes must match the existing seal. New output timestamps differ; compare scientific values rather than complete result-file hashes.

## Root observer-inference review

`verify_root_observer.py` independently reviews the adjacent `observer_inference_lane/` result using positive Poisson uniformization, scalar moment identities and exact Fraction arithmetic. It does not import the producer or use SciPy matrix exponentiation. `ROOT_OBSERVER_VERIFICATION.json` records the completed cross-lane review. It requires the adjacent lane under the same parent directory.

The receipt separates 1,438 numerical comparisons belonging to the locally predeclared ring, lift and latency design from 52 comparisons for supplemental exploratory harmonic aliases. The aliases were not explicit in the original frozen design; later independent verification does not change their exploratory status.

## Source handling

`build_study_ledger.py` is a provenance aid for assembling the source ledger. It expects the separately recovered catalogue extraction at `../corpus_lane/private/WORKBOOK_ROWS.json`; that private input is not needed to verify the scientific computations. The generated ledger is included directly. The full uploaded Nature article extraction and private chat texts are deliberately excluded from the public-safe file list.

All results are conditional on declared illustrative models. Neither checker establishes biological rates, the novelty of the general mathematics, a performance advantage for ControllerGate, or universal fourteen-layer selection.
