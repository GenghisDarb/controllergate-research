# Physics and constants reassessment package

Read `REPORT.md` for conclusions, then `CLAIM_LEDGER.json` and `SOURCE_COVERAGE.json` for scope and provenance. This is a local research extension, with no remote changes and no physical experimental validation claim.

## Executed studies

| Script | Saved result | Purpose |
|---|---|---|
| `orientation_certificate.py` | `ORIENTATION_RESULTS.json` | Exact interval certificate for two-direction linear transport; 16,000 cases and 192 loop checks. |
| `independent_interval_review.py` | `INDEPENDENT_INTERVAL_REVIEW.json` | Separate exact enumeration of 4,096 box corners. |
| `ghost_modular_extension.py` | `GHOST_MODULAR_RESULTS.json` | Global extension of the corrected genus-two toy family; sign/period aliases and local coupling preserved. |
| `ghost_invariant_norm.py` | `GHOST_INVARIANT_RESULTS.json` | Standard modular normalization applied to the corrected toy model. |
| `action_repair.py` | `ACTION_REPAIR_RESULTS.json` | Exact finite-dimensional constrained quadratic repair; no physical constant derivation. |

The original `FROZEN_DESIGN.json` preceded the orientation and modular sweep. `FOLLOWUP_GHOST_NORM_DESIGN.json` and `FOLLOWUP_ACTION_DESIGN.json` were separately frozen after the earlier results motivated those follow-ups, and before their respective executions. They are exploratory follow-ups, not retroactively preregistered parts of the first experiment.

`LINE_NUMBER_ERRATA.json` preserves a transparent correction: early action references used Python `splitlines()` display positions, which also count embedded Unicode separators. Final report/source ledger references use physical LF newlines. The frozen design was not rewritten.

## Reproduce

Executed environment: Python 3.12.16, NumPy 2.3.5, mpmath 1.3.0. The interval certificate and finite-dimensional optimization use standard-library `fractions.Fraction`; NumPy is used by the retained phase reference and mpmath by the ghost computations.

From this directory run:

```bash
python orientation_certificate.py
python independent_interval_review.py
python ghost_modular_extension.py
python ghost_invariant_norm.py
python action_repair.py
```

The scripts write their result JSON files beside themselves. They read no private conversation files. `source_phase_v2.py` is an unmodified retained reference from the MIT-licensed Field Studio branch, pinned in the source ledger; its license is supplied in `LICENSE.source_phase_v2`. The orientation script compares against the already implemented O(2) transport algebra. It does not rerun or promote the whole phase instrument.

## Publication boundary

`PUBLIC_SAFE_FILES.json` is an explicit allowlist of the derived report, code, results, designs, provenance and required licensed reference. It omits the full `source_cache/`, unavailable archives and raw private project sources. No remote publication was performed by this lane.

The source ledger discloses which files were reviewed in focused passages, which were indexed/searched, and which were delegated. No full-corpus validation claim is made. Parent integration may have additional evidence from other lanes.

The leading research candidate is an integrated operational closure-and-transport methods paper. The interval algebra, modular normalization and constrained quadratic formula are standard mathematics applied constructively to project weaknesses. They should not be advertised as separate fundamental discoveries. An empirical superiority or unified-physics claim needs evidence beyond this package.
