# Proposed corrected framework text

Status: local replacement text for a reviewed v2 candidate. This text does not retroactively amend a published record, claim new physical results, or establish novelty over numerical verification/validation and workflow provenance literature.

## Purpose and scope

A reproducible computational result comprises a declared mathematical model, inputs, execution protocol, observation map, output object, and evidence about a specific claim. Different checks establish different properties. An unchanged output file establishes an identity relationship with a reference; it does not by itself establish numerical accuracy or physical validity.

The revised framework therefore records separate outcomes for artifact integrity, execution replay, numerical agreement or error certification, model validation, and claim-specific evidence. Every outcome includes its object/claim identity, assumptions, scope, reasons and a status of PASS, FAIL or UNRESOLVED. These statuses refer to the stated check, not to an unrestricted notion of scientific truth.

## Objects and hash domains

An object contract identifies a versioned object, a relative artifact path, a hash domain, a serializer, a schema and any semantic assertions needed to bind it to a model or observation. A raw-file object hashes the final file bytes. An internal JSON object hashes the explicitly selected value under a named serializer. These digests are different objects and must not be interchanged. Exported data, time/state payloads and diagnostic summaries receive distinct identities where their content differs.

A manifest binds these contracts to their observed object digests and sizes. Its own final bytes receive a detached reference digest. The verifier cannot authenticate the source of that reference merely by reading the same untrusted package. Independent distribution, repository provenance or a suitable authentication mechanism is a separate trust premise. The verifier reports that premise rather than claiming an unkeyed digest is a digital signature.

The included serializer is an explicit exact-decimal JSON profile. It is not RFC8785. Reproducibility across serializer implementations requires conformance to this precise profile and its resource limits; using a different valid JSON representation need not preserve raw-file identity.

## Deterministic replay proposition

Let F be a completely specified deterministic machine-state transition, s₀ the exact initial machine state, m the prescribed number of transitions or deterministic stopping rule, and Z the specified output mapping and serializer. If two implementations compute precisely these same operations, induction gives equal machine states at each step, and therefore equal output bytes Z(s_m).

This elementary proposition is conditional on the specified arithmetic semantics and execution behavior. A solver name, nominal precision and a tolerance do not in general specify evaluation order, adaptive control, library functions, event handling, random generator streams or parallel reduction order. Matching output bytes provides evidence of replay of the declared output; independent execution and implementation provenance must also be documented when those are claimed. Neither induction nor a hash proves that the discretization approximates the continuous model accurately.

## Numerical agreement

Numerical agreement is evaluated separately from byte identity. One supported check uses a fixed reference and componentwise tolerance:

\[
|x_j-r_j|\le a_j+b_j|r_j|.
\]

The implementation presently accepts common scalar absolute and relative tolerances; separate coordinate scales can be represented by explicit normalization in a declared observation map or by separate checks. The reference, units, output grid and tolerance rationale must be recorded. A passing comparison does not validate the reference itself. Approximate closeness is generally not transitive and must not be called the same equivalence relation as equality of canonical byte objects.

## Corrected serialization-stability proposition

Let Q be the fixed nearest/ties-to-even scalar quantizer with quantum Δ>0. For each output coordinate j, suppose a closed interval J_j is established to contain every admitted computed value at that coordinate. If Q takes the same value at both endpoints of J_j, its monotonicity implies that Q is constant on J_j. Thus every admitted output vector has the same quantized coordinates. A common complete schema and serializer then produce the same bytes.

The enclosure must cover computed values, not only the exact solution. If an interval encloses the exact model value and numerical deviations are bounded by e_j, enlarge the interval outward by e_j before applying the proposition. The validity of that enclosure and numerical bound is an explicit premise requiring numerical analysis or independently justified evidence.

If endpoints round differently, the interval does not certify unique serialization. The correct outcome is unresolved canonical serialization or a separate numerical comparison, not automatic numerical falsification. This is a sufficient certification procedure. It does not prove that a particular pair of solver outputs actually differs merely because the enclosure permits different values.

Small errors alone are insufficient. With Δ=.01, values .0049 and .0051 are close but round differently. For the smooth initial-value problem y′=t², y(0)=−1967/6000, forward Euler at h=.002 and h=.001 produces terminal values .004500666… and .005000166…. Both approximate the exact .0055 to better than Δ/2, and the refined result to better than Δ/4, yet the rounded outputs differ. Refinement can therefore improve accuracy while changing a digest without any violation of an allowed-method accuracy contract.

On a fixed finite output grid, convergent approximations whose exact limits have a positive minimum distance from every quantizer boundary eventually serialize stably. At a boundary, convergence alone gives no such guarantee: values approaching alternately from opposite sides can retain alternating rounded outputs. A finite plateau of matching hashes is an observation about tested settings, not a universal refinement theorem.

## Stability and uncertainty

Input uncertainty and output tolerance are different quantities. For a finite-horizon flow with a justified amplification bound G and a bound E on accumulated numerical error, an initial uncertainty radius δ gives the sufficient estimate

\[
\|\Delta x(T)\|\le G\delta+E.
\]

The norms, physical units, time horizon and source of both bounds must be stated. The core checks the exact arithmetic of this inequality; it does not derive G from a nominal solver tolerance. A bound above the target is insufficient to certify it, but does not alone prove that the actual error exceeds the target. Higher arithmetic precision can reduce numerical error; it cannot remove genuine initial-condition uncertainty or unstable dynamics. For x′=x at T=ln2, an exact initial difference .75 becomes1.5 without any rounding error.

## Claim-specific evidence and failure

A claim contract declares the required checks and binds their receipts to the intended model, data, protocol and claim. A failed required check blocks the claim; missing or unresolved evidence leaves it unresolved. At least one check must directly address the category of conclusion being sought. Artifact identity cannot manufacture model-validation or claim-specific evidence.

A checklist PASS means its declared requirements passed, conditional on their adequacy and evidence provenance. It is not an independent proof that those requirements are sufficient. A physical claim additionally needs a suitable model-to-observation connection, uncertainty treatment, controls, competing explanations and empirical evidence as appropriate. A topology or structural claim needs an observation map capable of identifying the asserted property; preserving a digest or scalar summary cannot restore information erased by that map.

## Implementation and validation status

The local reference implementation includes strict parsing, explicit file/payload domains, rooted path checks, semantic model assertions, nonzero failure exits, exact interval quantization, separate numerical comparison, uncertainty-bound arithmetic and typed claim-check aggregation. Its bounded tests exercise the historical failures, legitimate representation changes and adversarial inputs. These tests establish the listed implementation behaviors, not a universal empirical error rate or physical theory.

Existing contributions in verification/validation, canonical serialization and workflow signatures must be credited. The potentially useful contribution of this project is the concrete tested artifact and a future observation-to-claim benchmark. General superiority or novelty requires an evaluation against competent established workflows on heldout valid and invalid cases.

## Primary references and audit basis

* Original framework and support record: https://zenodo.org/records/17766243
* November19 core audit: `audit_work/whitepaper_review_2026_11_19/trust_core/TRUST_CORE_REVIEW.md`, with source ledger and counterexample receipts.
* Pritchard, N. J., and Wicenec, A. (2024), *Formal Definition and Implementation of Reproducibility Tenets for Computational Workflows*: https://arxiv.org/abs/2406.01146 ; published DOI10.1016/j.future.2024.107684. Corrects the original manuscript's author attribution.
* Stodden, V., Krafczyk, M. S., and Bhaskar, A. (2018), *Enabling the Verification of Computational Results*: https://stodden.net/papers/P-RECS-2018-SKB-DOI.pdf
* RFC8785, JSON Canonicalization Scheme: https://www.rfc-editor.org/rfc/rfc8785
* NIST FIPS180-4, Secure Hash Standard: https://csrc.nist.gov/pubs/fips/180-4/upd1/final
* NIST FIPS186-5, Digital Signature Standard: https://csrc.nist.gov/pubs/fips/186-5/final

These primary sources were checked during the preceding audit; no new independent literature-novelty claim is made in this implementation.
