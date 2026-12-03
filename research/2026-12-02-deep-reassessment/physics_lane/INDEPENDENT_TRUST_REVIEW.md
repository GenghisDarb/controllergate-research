# Independent review of the exact bicycle certificate

## Verdict

**The whole-positive-speed classification is mathematically supported for the two declared fixed finite-decimal matrix models.** I found no missing denominator, boundary, or between-sample stability interval in the current artifacts. This review inspected the producer, separately written Fraction/Sturm verifier, existing verification receipt, exact results and final clean report. It did not rerun a speed grid or the full calculation.

## Why the proof covers every positive speed

1. The matrix pencil is a genuine quartic: the leading coefficient is the fixed positive `det(M)`, checked by both implementations. Thus M is invertible, and the zeros of the determinant pencil are exactly the eigenvalues of the associated four-state linear ODE. No singular-mass or degree-loss exception occurs in these inputs.
2. For a real quartic with positive leading coefficient, strict Hurwitz stability is equivalent to `a3>0`, `Delta2>0`, `Delta3>0`, and `a0>0`. These are the first three Hurwitz determinants together with the sign needed for the fourth determinant `a0*Delta3`. Separate explicit `a1`/`a2` tests are not missing requirements.
3. Dividing the first two nonconstant expressions by v and the third by v squared preserves signs on the stated domain `v>0`. Substitution `u=v^2` is a bijection of the positive domains. All other removed polynomial denominators/content factors are positive constants. There is no division by a speed-dependent factor that might vanish at an omitted positive speed.
4. The independent verifier reconstructs the four reduced polynomials from the input matrices using exact Fraction arithmetic. Sturm counts at zero and positive infinity equal the numbers of listed isolators. Each isolator contains exactly one simple root; endpoints are not roots; isolators are positive and mutually disjoint. Hence the listed roots are complete, not merely selected numerical roots.
5. Between consecutive actual algebraic roots, every tested polynomial is continuous and nonzero, so each has constant sign. A rational sample in that component therefore determines strict stability throughout it, including portions inside neighboring isolator boxes. The final sample beyond the last root certifies the entire unbounded tail.
6. At every listed boundary at least one necessary strict Hurwitz inequality is equality, so strict asymptotic stability is excluded there. The Routh-array divisions are used only away from those roots. This does not label every boundary as exponentially unstable; some can be marginal. Zero speed is outside the stated domain.

The precise endpoints are the unique algebraic roots identified by the rational isolators, followed by the positive square root. The displayed decimals are summaries. In particular, the proof does **not** consist of declaring each rational isolator an unclassified gap. The report's explanation is consistent with this distinction.

## Evidence and limitations

The existing independent receipt reports 14 verified isolators and 72 interval signs over two matrix models and two gravity settings, with rejection of a tampered coefficient. I checked that its verifier and result digests match the current bytes, and that the result's producer, matrix-input and frozen-spec digests also match. The current main cases use `g=981/100`, matching input 9.81, and controls use g=1.

Current strict stable intervals at g=9.81 are correctly reported as approximately:

- PRINTED: 4.29238253634113 < v < 6.02426201538843.
- LEGACY: 3.60549588550375 < v < 5.31440485500645.

This certifies fixed rounded coefficients, constant-speed linear dynamics and strict asymptotic stability. It does not cover coefficient uncertainty, nonlinear behavior, time-varying speed, rider/controller effects, or a measured physical bicycle. The report already states those limits and does not elevate the calculation into a new physical discovery.

**Minor future verifier hardening, not a defect in these results:** the Fraction audit reconstructs using the gravity value stored in each result case. A reusable hostile-input verifier should additionally assert that the `g_9p81` value equals the matrix input's g and that the control equals one. Those equalities hold in the reviewed files and are set correctly by the inspected producer. Similarly, explicit root ordinals would make boundary references less ambiguous when one polynomial has two roots, although ordered isolators and samples already make the present certificate determinate.

## Reviewed hashes

| Artifact in `trust_lane/clean` | SHA-256 |
|---|---|
| `exact_bicycle_certificate.py` | `b3381bccd4bec6f5b676a4cd1756d419a2338eeb4e82fd4babd5c628c711111f` |
| `verify_bicycle_fraction.py` | `bdfe2ec84a255471262a266388742596996007ecfbbd4b776191974ee4520f82` |
| `EXACT_BICYCLE_RESULTS.json` | `fb7ce4d7f5f7115fdf3df3586d52a636820085b0c7d57f2b836314d67661a5e4` |
| `FRACTION_VERIFICATION.json` | `c8ffcb24662492e421cfa7eb26486c9e4de207e28692be055fad5595e44591e3` |
| `MATRIX_INPUTS.json` | `3832b3825457af6627ba5a2121d5396413b69f4a2274574a7145dfa760275375` |
| `TRUST_AND_EXTERNAL_REASSESSMENT.md` | `85e6177a86085a040098a84ac5b474a9706da67e1d00db2cc2165cc3602e010b` |
