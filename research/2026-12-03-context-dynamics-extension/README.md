# Context, timing and testable limits — third continuation

**Date:** 3 December 2026 UTC / 2 December Las Vegas.  
**Baseline:** `37ab526faec9c1f16c2b1203f6b2f5ffa8a57668`.  
**Status:** research evidence and implementation candidates; no production promotion.

Start with [REPORT.md](REPORT.md). It provides the integrated assessment, publication judgment, source references and simple breakdown. The four technical lanes preserve the mathematical derivations and full executable evidence.

| Lane | Main new result | Entry point |
|---|---|---|
| Context contract | Optimal maximal-class diagnosis with material restoration; explicit prior status | [Report](context_contract_lane/REPORT.md) |
| Changing contexts | Unique-marker no-go; reservation scope; local closure without a contemporaneous global context | [Report](changing_context_lane/REPORT.md) |
| Kinetic and observer dynamics | Detailed-balance obstruction, stochastic return, driven-ring comparison and ordered-correlation inference | [Report](kinetic_lane/REPORT.md) |
| Weak-field candidate | Independently checked scalar response and conditional published-interval coupling bound | [Report](weak_field_lane/REPORT.md) |

The maximal-class controller uses eight worst-case commands from the untouched recycling seed. This is a different target from full raw-mask diagnosis and a different guarantee from the earlier eight-command noisy complete-pair policy. Combining claims requires their original resources, information, context and error assumptions.

Read [FAILURE_PLAYBOOK.md](FAILURE_PLAYBOOK.md) for root causes, completed corrections, detection rules and adjacent applications. The `reviews/` directory preserves cross-reviews and a separately declared post-review all-PASS global-context witness. The initial failed witness and later single-toggle prose correction remain in `changing_context_lane/pre_review/` and its correction records.

## Reproduce the saved scientific checks

Use a **copy** of this directory. Checkers write fresh receipts, so running directly on a published copy changes its manifest. Python 3 is required. Context and reservation checks use only the standard library. The kinetic/scalar lanes additionally use NumPy, SciPy, SymPy and mpmath; the lane software-version files or integrated verification receipt record the versions used in this session.

```bash
python context_contract_lane/independent_verify.py
python changing_context_lane/verify_changing_context.py
python kinetic_lane/verify_kinetics.py
python kinetic_lane/verify_driven_ring.py
python kinetic_lane/verify_observer_correlations.py
python weak_field_lane/independent_weak_field_review.py
python reviews/replay_post_review_companion.py
```

These independently implemented checkers do not import their producers. They reconstruct source transitions or analytic consequences and inspect the preserved outputs. Producer regeneration instructions are in each lane. Same-session independent implementation is not outside replication, and no numerical test count represents a number of physical experiments.

## Rebuild the illustrated report

The repository preserves the figure as SVG plus its data and generating code. Regenerating the PNG supplies the PDF renderer's raster image.

```bash
python build_figures.py
python build_report.py
```

This additionally needs Matplotlib, ReportLab and pypdf. The PDF builder checks required content; final visual review receipts document the delivered layout. The technical reports retain full displayed mathematics. The integrated PDF uses readable Unicode formulas and links to those details.

## Evidence and scope

- `CLAIMS.jsonl`: typed findings, specific evidence and limits.
- `MANIFEST.json`: SHA-256 identities for this selected package, excluding the manifest itself.
- `PUBLIC_SOURCE_SELECTION.json`: publication boundary and exclusions.
- `verification/`: clean-copy execution receipt, cross-pass integration correction and final PDF checks.
- `figures/FIGURE_DATA.json`: analytic plot values bound to the checked observer result; plotting interpolation is not additional experimental sampling.

The core white-paper candidate concerns resource-aware restoring diagnosis and truthful evidence under contextual constraints. The kinetic and gravitational analyses supply explicit physical boundaries. Broad empirical TORUS validation, biological predictive superiority, unique fourteen selection and general cosmological claims are not established by this package.
