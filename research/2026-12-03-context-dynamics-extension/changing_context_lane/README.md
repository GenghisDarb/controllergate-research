# Changing context lane

Start with [REPORT.md](REPORT.md). This extends the prior fixed-context restoration study with an exact no-go theorem, explicit coordinated-update reservation models and versioned diagnostic claims.

Key receipts:

- `FROZEN_SPEC.json`: original pre-execution design.
- `NO_GO_CERTIFICATES.json`:28 source-specific reachability obstructions.
- `COMPARISON_CASES.json`:1,056 complete immediate/pair/batch event histories.
- `RESULTS.json`: scope and exact count summaries.
- `WITNESSES.json`: initial/current ambiguity, fractured rolling context, bypassed reservation and stale-current claim.
- `INDEPENDENT_VERIFICATION.json`: separate dictionary-interpreter and graph-closure checks.
- `WITNESS_CORRECTION.json` and `pre_review/`: a failed illustrative witness and its disclosed correction.

Run `python verify_changing_context.py` with Python3; no external package or network is required. The original source inputs are included by hash. No earlier source/result or operational release was modified.

The named `lease` modes are untimed logical reservations. They do not implement timed lease expiry or physically guarantee catalyst activity. Complete epoch and reservation guarantees are part of the model, not empirical discoveries.
