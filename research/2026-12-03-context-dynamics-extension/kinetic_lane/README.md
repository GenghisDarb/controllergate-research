# Kinetic and observer bridge: reproducible research lane

Start with `REPORT.md`. The computational inputs are the pinned, public source-token contract and two original material seeds. No prior source file was changed.

## What this package establishes

The declared closed mass-action realization is detailed-balanced for every positive forward/reverse rate ratio. Its deterministic positive-interior trajectories cannot form nonconstant periodic orbits. Its complete finite stochastic classes have exact reversible stationary weights and real spectra. Autonomous stochastic return is almost sure in a nonsingleton finite class but never certain by a fixed finite deadline.

A separately declared driven phase ring supplies an explicit constructive comparator. Keeping total hopping rate and total cycle affinity fixed reveals no special selection of N=14. Uniform phase marginals can conceal currents, dissipation and direction. The separately frozen two-observable followup verifies how temporal order reveals that direction and bounds cycle affinity under the stated Markov assumptions.

The report explains the proof, rates, counts, numerical results, known literature and limitations. `CLAIMS.json` records what may and may not be promoted. The findings are mathematical results in new declared models; they are not measured enzyme kinetics or a whole-theory empirical validation.

## Reproduce

Use Python 3 with `numpy`, `scipy`, `sympy` and `mpmath`. Recorded package versions are in `SOFTWARE.json`. The scripts use only local files and do not need a network or credentials. Run from this directory:

```bash
python kinetic_extension.py
python verify_kinetics.py
python driven_ring.py
python verify_driven_ring.py
python observer_correlations.py
python verify_observer_correlations.py
```

Each producer regenerates its result JSON. Each checker regenerates its timestamped receipt. The independent checkers do not import the producers. Receipt bytes and the overall manifest will change on a rerun because receipt timestamps change; input, design and producer hashes allow the substantive calculations to be compared separately.

Expected successful results:

| Lane | Scope | Independent verification |
|---|---|---|
| Source mass action | 32 rate/seed/mask cases | 138 state occurrences, 288 directed edges, 1,174 exact rational balance pairs, 56 hitting-successor checks, 3 corrupted certificates rejected |
| Driven ring | 18 size/affinity cases | 5,322 high-precision Fourier component equations, 2 corrupted certificates rejected |
| Ordered observations | 3 affinities at 6 time lags | 18 matrix exponentials, 108 correlation checks, 2 corrupted certificates rejected |

Each frozen design predates its associated result execution. These are transparent within-session declarations, not outside preregistrations. The observer followup was motivated by the prior ring result and the 2023 primary paper. `IMPLEMENTATION_NOTE.json` records implementation failures and the later correction to a literature-status statement.

## Files and provenance

- `inputs/` contains only the two pinned public model inputs.
- `SOURCE_MANIFEST.json` binds the input bytes to the earlier source commit.
- `FROZEN_DESIGN.json`, `DRIVEN_RING_DESIGN.json` and `OBSERVER_TEST_DESIGN.json` preserve the successive declared scopes.
- `RESULTS.json`, `DRIVEN_RING_RESULTS.json` and `OBSERVER_TEST_RESULTS.json` contain the complete outcomes.
- Their matching verification receipts record separate implementation checks and deliberate-failure controls.
- `REFERENCES.json` lists primary sources and the specific results used.
- `PUBLIC_SAFE_FILES.json` is the explicit publication allowlist. It excludes source chat archives, any private materials and temporary files.
- `MANIFEST.json` gives SHA-256 hashes and byte sizes for all listed files except itself.

The general affinity/topology coherence bound was conjectural in Barato and Seifert (2017) and was proved in the finite-state stationary Markov setting by Ohga, Ito and Kolchinsky (2023). The frozen ring design's cautious warning about possible conjectures is preserved; the final report records the later proof accurately.

## Limits

No TLD dimension count is inferred from the number of metabolites, phases or catalysts. The source's existing architecture interpretation is preserved separately. No empirical data are claimed, no 14-state optimum is fitted, and no observer-created force is assumed. A full biological bridge would require measured kinetics, explicit resource and regulatory states, intervention tests and fair architecture-specific comparisons. This package contributes a mechanism-level methods appendix and concrete constraints, not a stand-alone claim of a newly discovered law of nature.
