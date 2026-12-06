# Restricted-context diagnosis evidence

Read `REPORT.md` for assumptions, proofs, findings, and limits. `RESULT_SUMMARY.json` contains headline counts and selected complete policies. `RESTRICTED_CONTEXT_RESULTS.json` is the full finite certificate: material graphs, all ranks/actions, all 255 initial prior results per seed, and 1,172 winning traces. `PAIRWISE_DISTINGUISHABILITY_CERTIFICATES.json` supplies an independent witness or complete indistinguishability exploration for every context pair.

Run `python verify_restricted_certificate.py` to check saved certificates without importing the producer. `INDEPENDENT_VERIFICATION.json` records the independent check and malformed-certificate controls. Run `python restricted_diagnosis.py` only to regenerate primary outputs. All code uses Python's standard library and paths relative to the script.

`FROZEN_SPECIFICATION.json` predates execution. `SOURCE_MANIFEST.json` identifies immutable source copies in `inputs/`. `PRIOR_VIOLATION_FOLLOWUP.json` separately freezes the disclosed post-result test, implemented by `prior_violation_followup.py` with results in `PRIOR_VIOLATION_RESULTS.json`.

All results are conditional on the finite deterministic token model and fixed context during a run. No additional inventory sensor, biological rate model, or physical dimension selection is included.
