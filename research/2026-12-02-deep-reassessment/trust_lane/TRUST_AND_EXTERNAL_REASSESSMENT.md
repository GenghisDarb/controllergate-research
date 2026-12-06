# Trust, dynamics and outside-study reassessment

## Findings that change the assessment

The November 20 repair package materially changes the assessment of Trust. It contains a corrected local v2 candidate, working code, explicit mathematical limits and independent dynamics checks. Treating the original refinement/hash error as the project's last word would miss completed work. A fresh replay of the unchanged Trust core passed all 42 test methods, with no failures, errors or skipped tests. The tests establish the specified implementation behavior; they do not establish physical validity.

The external-study review also changes the record in both directions. Brad's memory of six-branched metallic snowflakes has an identifiable 2022 source. The separate 2025 gold-alloy paper linked in the supplied Outside Studies document is pentagonal. Three other URLs had been assigned summaries of substantially different research. Correcting those identities preserves useful experiments while removing support they never supplied.

This pass also completed a new, bounded calculation: an exact classification of every positive speed for both declared finite-decimal bicycle models. An independently written verifier reconstructs the characteristic polynomials and checks all root counts and interval signs using only Python's exact rational arithmetic. This strengthens the reproducibility example. The stability phenomenon and mathematics are established; this is not a new physical discovery.

## 1. Recovered later work, with its actual endpoint

The source is `TORUS_TLD_Trust_Repair_Package_2026-11-20.zip`, recovered from Brad's supplied file entry. Paths below are relative to that package. Selected source hashes are recorded in `SOURCE_MANIFEST.json`.

| Topic | Completed later result | Remaining boundary |
|---|---|---|
| Trust identity and hashing | `trust_core/FRAMEWORK_REVISION.md` separates raw bytes, selected JSON payloads, serializers, semantic assertions and trusted reference digests. Hashes are no longer treated as signatures. | A digest requires a trusted reference and cannot establish accuracy, provenance independence or physical truth. |
| Refinement | The repair replaces universal hash monotonicity with a rounding-cell enclosure certificate and eventual stability away from quantizer boundaries. | Error enclosures are premises. A solver tolerance alone does not provide a rigorous enclosure. |
| Numerical agreement | Fixed-reference numerical comparison is separate from canonical byte equality; approximate closeness is explicitly not transitive. | A matching reference can itself be wrong. |
| Bicycle | Two matrix models were separately identified; canonical benchmark roots are approximately 4.29238 and 6.02426 m/s, legacy roots 3.60550 and 5.31440 m/s. Numeric quartic/Hurwitz checks already existed. | The old 3.65–5.30 grid interval belongs to the historical matrix set, whose physical parameters were not identified. |
| Three-body | Known figure-eight shooting was refined from a full-state endpoint residual of 7.54×10⁻⁸ to 5.86×10⁻¹⁴; a separately coded RK45 run gave 1.45×10⁻¹². | This is a recovered numerical refinement of a known orbit, not an 80-digit accuracy result or a new existence proof. Rounded Butterfly, Moth and Yin-Yang seeds were not similarly promoted to exact periodic orbits. |
| Entropy/arrow example | Positivity-preserving conservative evolution replaced clipping/renormalization. Both runs dissipate relative entropy to their respective stationary distributions, and common observables were added. | Different stationary laws prevent direct comparison of their absolute KL values as a shared relaxation target. No fundamental arrow of time was established. |

The three-body and entropy numbers in this table are inspected historical results, not fresh numerical replications in this lane. These are completed repairs in the recovered local package. The original public [Trust support record](https://zenodo.org/records/17766243) is a separate release. Record 17764320 could not be independently opened/identified this pass, so it is not silently treated as the same document or version.

### What the corrected refinement statement actually proves

For a fixed nearest-even quantizer Q with spacing Δ, let a nonempty closed interval J contain every admitted computed value. Since Q is monotone,

\[
Q(\inf J)=Q(\sup J)=q\quad\Longrightarrow\quad Q(x)=q\ \text{for every }x\in J.
\]

With fixed schema and serialization, this certifies identical serialized output. If valid enclosures are nested, a successful certificate persists when the enclosure shrinks. When the endpoints round differently, the conclusion is unresolved; the numerical model is not thereby false. This narrower positive result was already in the November 20 repair.

This distinction matters for observation too. Under a fixed target, probability law and loss, the best expected decision risk cannot increase when more information becomes available: the old decision rule remains an available option. That is an elementary conditional statement, not a new TORUS theorem. Confidence can still decrease on a particular observed branch, and an intervention that changes the system is a different comparison. Changing the target, quantizer, observation map or physical dynamics cannot inherit a fixed-target monotonicity guarantee.

## 2. New exact bicycle certificate

### Definition and calculation

The declared model is

\[
M\ddot q+vC_1\dot q+(gK_0+v^2K_2)q=0,
\qquad
p(\lambda,v)=\det(\lambda^2M+\lambda vC_1+gK_0+v^2K_2).
\]

Every numeric literal in `MATRIX_INPUTS.json` is interpreted as an exact finite decimal. This makes a precise mathematical model; it does not remove measurement uncertainty or certify the full nonlinear bicycle. The underlying benchmark is [Meijaard et al. (2007)](https://arendschwab.com/assets/pdf/meijaard2007linearized.pdf).

Write $p=a_4\lambda^4+a_3\lambda^3+a_2\lambda^2+a_1\lambda+a_0$, with $a_4>0$. The quartic Hurwitz conditions used here are

\[
a_3>0,\qquad
\Delta_2=a_3a_2-a_4a_1>0,\qquad
\Delta_3=a_3a_2a_1-a_4a_1^2-a_3^2a_0>0,\qquad
a_0>0.
\]

The first column of the Routh array is $a_4,a_3,\Delta_2/a_3,\Delta_3/\Delta_2,a_0$, so these signs are exactly the strict stability conditions in the nondegenerate regions. For $v>0$, dividing $a_3$ and $\Delta_2$ by $v$ and $\Delta_3$ by $v^2$ preserves their signs. Substituting $u=v^2$ gives polynomials of degree at most 2. Rational root isolation partitions the entire positive-speed domain, and a rational sample in each root-free interval fixes every sign there. Equality at a boundary is excluded from strict asymptotic stability.

| Declared finite-decimal model | Only stable interval at $g=9.81$ | Positive roots of the reduced Hurwitz expressions |
|---|---:|---:|
| `PRINTED` canonical benchmark coefficients | 4.29238253634113 < v < 6.02426201538843 m/s | 3 |
| `LEGACY` historical pinned coefficients | 3.60549588550375 < v < 5.31440485500645 m/s | 4 |

Decimal endpoints are summaries. Exact rational isolators in the result file are the certificate. No additional stable interval is missed between grid samples or beyond 10 m/s because the sign analysis covers all $v>0$. The difference from the prior parameter-derived benchmark's last decimal places comes from certifying the explicitly printed matrix coefficients.

### Independent verification and controls

`exact_bicycle_certificate.py` uses SymPy for exact algebra/root isolation and checks state-space eigenvalues at 201 speeds per case. `verify_bicycle_fraction.py` imports neither that producer nor SymPy/NumPy. It reconstructs coefficients from the 2×2 matrix formulas, computes its own Sturm sequences, verifies root counts on $(0,\infty)$, checks each rational isolator and verifies all interval signs.

Across two matrices and two gravity settings, the independent verifier checked 14 root isolators and 72 signs. All checks passed, and a deliberately corrupted polynomial coefficient was rejected. The producer also checked the exact $g=1$ versus $g=9.81$ scaling identity; the 804 numerical grid classifications had no disagreement. The scaling comes directly from the matrix pencil, not a new gravity law.

The new result upgrades a finite-grid/numerical-root check into a checkable whole-domain certificate for these models. It belongs in a methods appendix or demonstration corpus. On its own it does not meet Brad's threshold of a major new scientific white paper.

## 3. Outside-study coverage and constructive relevance

All 11 URLs in the supplied Outside Studies DOCX were matched to primary-source identities and checked at the level recorded in `EXTERNAL_SOURCE_LEDGER.json`. Some checks used primary abstracts and publication metadata; the original experiments and datasets were not replicated. The locators below are derived plain-text line ranges, not Word page numbers.

| Source and archive locator | What survives the check | Consequence for TORUS/TLD |
|---|---|---|
| [Twisted polaritons](https://www.nature.com/articles/s41567-025-03115-0), lines 1–44 | Controlled geometry, gain/loss and boundaries jointly affect an optical response. | Useful mechanism template for signed operators and reversal controls; no selection of 14. |
| [Pentagonal metal structures](https://onlinelibrary.wiley.com/doi/abs/10.1002/smll.202506539), 45–221 | The specific linked gold-alloy structures are pseudo-pentagonal. | Correct the sixfold summary. Composition and growth conditions belong in any symmetry prediction. |
| [Low-loss photonic integration](https://authors.library.caltech.edu/records/qjefa-5v877), 222–367 | Actual paper concerns an optical materials/platform advance. | The generic many-body/collective-closure summary was attached to the wrong study; possible instrumentation relevance remains. |
| [NANOGrav](https://authors.library.caltech.edu/records/mrtaw-spj56), 368–497 | Joint angular correlations carry the discriminating evidence. | Preserve relationships and covariance when defining observables and nulls. |
| [Quantum-critical topology](https://www.nature.com/articles/s41567-025-03135-w), 498–579 | A concrete example of topology beyond a simple quasiparticle description. | Supports exploring invariants at a different descriptive level; a phase dome does not establish TLD closure. |
| [Second sound](https://arxiv.org/abs/2212.13752), 580–690 | The underlying 2024 study images heat transport across a known transition. | Coupled channels and regime boundaries are testable; the two-fluid description is not time/anti-time. |
| [Boltzmann-brain analysis](https://www.mdpi.com/1099-4300/27/12/1227), 691–866 | Conditioning and record-reliability assumptions must be explicit. | It does not prove that causal recursion dynamically suppresses Boltzmann brains or confirms TORUS. |
| [Charge-pair imaging](https://journals.aps.org/prl/abstract/10.1103/kny2-gf5x), 867–1060 | A measurement method accesses coupled electronic/nuclear dynamics. | Strong reason to retain joint observables; no evidence that observation creates the underlying causal history. |
| [Temporal reflection](https://arxiv.org/abs/2208.07236), 1061–1261 | This link concerns externally switched photonic time interfaces. | Replace the unrelated quasiparticle summary; waveform reversal is not reversal of universal causal time. |
| [Orbital Seebeck effect](https://www.nature.com/articles/s41567-025-03134-x), 1262–1472 | The supplied link is commentary about chiral-phonon orbital transport. | Use the underlying research and concrete cross-channel observable, not generic claims about all microscopic descriptions failing. |
| [Recursive Language Models](https://arxiv.org/abs/2512.24601), 1473 onward | External context is inspected programmatically and recursively. | A real architectural comparison. It is not merely recursive summary compression, and performance on its tasks does not validate physical dimensions. |

### Two recovered connections deserve particular care

The [2022 zinc/gallium work](https://pubmed.ncbi.nlm.nih.gov/36480610/) is distinct from the pentagonal paper. Its [author-institution account](https://www.auckland.ac.nz/en/news/2022/12/09/nano-structures.html) explicitly describes six-branched zinc forms and other shapes for other metals. Brad's recollection therefore should not be dismissed. The constructive challenge is to predict which symmetry follows from which dynamics and conditions. Matching the numeral 6 across unrelated descriptions does not supply that mapping.

The [Blue Brain study](https://www.frontiersin.org/journals/computational-neuroscience/articles/10.3389/fncom.2017.00048/full) provides a useful analysis pattern: directed connectivity, simplicial structure, activity and biologically informed null models are evaluated together. Its clique dimensions count relations in a mathematical complex. They are not additional spatial coordinates. The paper distinguishes reconstructed high-dimensional structures from smaller experimentally sampled ones; that evidential distinction should carry into TORUS comparisons.

The strongest common thread is operational: determine what the observer measures, retain the relationships needed to identify the proposed structure, and compare against mechanisms that can produce the same observation. This is a defensible research synthesis. It is not independent confirmation that all these systems instantiate one specific 14-layer theory.

## 4. Publication judgment

**Recovered Trust is a useful working verification component.** Its corrected distinctions protect later TORUS/ControllerGate results from being overstated. That work should be preserved and cited rather than repeatedly rediscovered.

**A major standalone Trust novelty claim is not yet established.** Formal reproducibility/provenance frameworks already exist, including [Pritchard and Wicenec](https://arxiv.org/abs/2406.01146). Passing these bounded tests and exact bicycle checks does not establish superiority over them. The source audit supplies a concrete repair corpus, not a new general law of scientific truth.

**The outside studies supply better mechanisms, controls and measurement targets.** Their corrections narrow the claimed evidential support. They also improve the research direction: joint responses, boundary conditions, chirality, causal records and observation maps can be written as exact tests. Any significant publication should lead with an implemented theorem, discriminating result or new externally verified prediction from that program, not a count of sympathetic studies.

No new unified-field validation, new biological result, universal N6 threshold, privileged N14 selection or cosmological time reversal was established by this lane. Its completed contributions are the restored later-development record, the independently checked stability certificate, the fresh Trust replay and the corrected external-source map.

## 5. Reproduce and audit

Run from this directory with Python, SymPy and NumPy available:

```sh
python exact_bicycle_certificate.py
python verify_bicycle_fraction.py
```

`FROZEN_SPEC.json` states the declared scope and controls before execution. `EXACT_BICYCLE_RESULTS.json` records exact coefficients, isolators and signs. `FRACTION_VERIFICATION.json` binds the independent check to its inputs. `TRUST_REPLAY_RECEIPT.json` records the unchanged historical core replay and source hashes. `SOURCE_MANIFEST.json` identifies the recovered files used in this assessment. These receipts are evidence of the specified computations, not independent authentication of authorship or scientific truth.
