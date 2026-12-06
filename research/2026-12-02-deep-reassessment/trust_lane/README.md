# Trust/external reassessment evidence

Read `TRUST_AND_EXTERNAL_REASSESSMENT.md` for findings, scope and the distinction between recovered November 20 work and fresh computations.

## Fresh calculations

```sh
python exact_bicycle_certificate.py
python verify_bicycle_fraction.py
```

The producer requires SymPy and NumPy. The independent verifier uses only Python's standard library. Re-execution updates result timestamps and hashes; this need not indicate changed mathematical findings. `FROZEN_SPEC.json` and `MATRIX_INPUTS.json` define the model and controls.

The independent verifier reconstructs the polynomial expressions from matrix inputs rather than importing the producer. It verifies complete positive-root counts, rational isolators and signs. It checks the reported finite-decimal model, not a measured or nonlinear bicycle.

## Recovered Trust replay

The unchanged source snapshots are in `recovered_source/trust_core/`. To repeat the 42 test methods without altering the preserved snapshots, copy that directory elsewhere and run `python run_tests.py` in the copy. `TRUST_REPLAY_RECEIPT.json` is the fresh replay receipt; its source hashes identify the original inputs.

`recovered_source/` is a selected snapshot, not the complete prior package. In particular, the historical dynamics scripts may refer to other original-package files. The original package filename and inspected-file hashes are in `SOURCE_MANIFEST.json`. The new bicycle producer and verifier are self-contained within this directory.

## External sources

`EXTERNAL_SOURCE_LEDGER.json` covers all 11 links in the supplied Outside Studies DOCX and five supplemental/method sources. It separates source findings, our suggested uses and limits. Primary-source identities were checked, but the outside experiments were not replicated. No whole-archive or complete prior-art review is claimed.

Only this `clean/` directory is prepared for inclusion in the combined deliverable. Transfer helpers, transient authenticated URLs, full prior archives and interpreter caches are excluded.
