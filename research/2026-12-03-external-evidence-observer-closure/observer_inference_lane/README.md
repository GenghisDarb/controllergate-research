# Observer inference: executed mathematical extension

Run `python observer_inference.py` to regenerate the synthetic results (NumPy and SciPy required). Run `python ../bio_ai_lane/verify_root_observer.py` for a separate standard-library verification that uses positive Poisson uniformization, exact fractions and scalar identities. The verifier does not import the producer.

Read `REPORT.md`, the original `FROZEN_DESIGN.json`, and `FOLLOWUP_NOTE.json` together. The design was recorded before this execution but after prior ring results and source reading; it is not an external preregistration. The harmonic-alias calculation is an explicitly exploratory supplement.

The original design's `internal_clone_rate: 1` means a within-block resampling clock of rate one. With two equally weighted clones the actual off-diagonal clone-to-clone jump rate is one half. This wording clarification leaves the original declaration and all computed matrices unchanged.

All examples are mathematical models. No new biological or cosmological data were fitted, and no source's general theorem is claimed as original TORUS work.
