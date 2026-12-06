# Maximal justified context diagnosis

Read [REPORT.md](REPORT.md) for the proofs, limits and simple breakdown. The implemented policy retains all eight source contexts, distinguishes the complete behavioral class, and restores material. From the original recycling seed the optimum worst-case cost is eight commands; exact raw-mask identification remains impossible for the full context domain.

## Reproduce

Python's standard library is sufficient. Run from any directory:

```bash
python context_controller.py
python independent_verify.py
```

The producer resolves inputs relative to its own file. The separate verifier imports no producer code. Both write results or receipts beside their scripts; run in a copy to preserve published file hashes. Runtime timestamps may change on rerun.

## Files

- `FROZEN_SPECIFICATION.json`: design written before new computation.
- `inputs/`: pinned public contract, original seeds and legacy failure experiment.
- `RESULTS.json`: exact raw/class rank certificates, policies, traces and evidence records.
- `SUMMARY.json`: concise results.
- `INDEPENDENT_VERIFICATION.json`: independent method/count/mutation receipt.
- `PAIRWISE_CERTIFICATES.json`: distinguishing words or equivalence for each context pair.
- `EXAMPLE_RECORDS.json`: complete recycling outputs for representative contexts.
- `CLAIMS.json`: typed contribution and scope statements.
- `SOURCE_MANIFEST.json`: provenance of copied source files.
- `FILE_MANIFEST.json`: package hashes, excluding itself.

This is research evidence, not a production ControllerGate change. The model assumes known initial material, fixed catalyst assertions, correct statuses, exact inverses and no unmodeled reactions. A result distinguishes trace-supported facts from supplied priors and leaves model completeness explicitly assumed.
