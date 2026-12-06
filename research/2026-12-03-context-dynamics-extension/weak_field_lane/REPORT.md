# Weak-field consequences of the proposed scalar completion

## Result and scope

The previous pass supplied a conventional scalar–tensor action as a possible mathematical completion of an archived curvature-coupled scalar equation. This pass derives its weak gravitational response and compares one clearly defined regime with a published Solar System measurement. The result is a real constraint on that candidate, not a confirmation of TORUS or a derivation of fourteen layers.

For a light, unscreened scalar whose range is long across the Cassini experiment, the published two-error-bar compatibility interval gives

\[
\left|\frac{\gamma_c}{M}\right|\leq \frac{1}{\sqrt{159992}}
=0.002500062502\ldots.
\]

Here \(\gamma_c\) is the curvature-coupling coefficient in the stated action and \(M\) is its gravitational mass scale. It is distinct from the measured post-Newtonian parameter \(\gamma_{\rm PPN}\). Large long-range couplings fail this comparison. Small or sufficiently short-range couplings are not thereby established as viable under every other experiment.

This is an analytic calculation, symbolic verification and comparison with a published interval. No Cassini raw data were obtained or fitted. The local design was frozen after the analytic derivation and source reading but before execution; it is a verification design, not a blinded empirical prediction.

## 1. The candidate and assumptions

In units with \(c=\hbar=1\), take the gravitational/scalar part of the previous completion:

\[
S=\int d^4x\sqrt{-g}\left[
\frac{M^2+2\gamma_c\chi}{2}R
-\frac12 (\nabla\chi)^2-\frac12 m^2\chi^2\right]+S_m[g,\psi].
\]

Matter couples minimally to this Jordan-frame metric. The Maxwell sector in the previous action is irrelevant for the static nonrelativistic source used here and has been suppressed in the displayed expression. Four spacetime coordinates are used in this effective action; they are not an identification of four TLD functional layers.

The calculation expands around a flat background with \(\chi_0=0\), \(F_0=M^2>0\), and \(m^2\geq0\). It assumes a weak, static, nonrelativistic source, decaying boundary conditions and no independent incoming or homogeneous scalar background. It adds no screening mechanism. The perturbative solution stays in the positive-\(F\) domain; this does not prove global positivity, cosmological stability or singularity avoidance.

Set \(b=\gamma_c/M\). The parameter \(b\) is dimensionless. The potential mass \(m\) and physical inverse range below differ because curvature mixing changes the scalar kinetic normalization.

## 2. Derivation from the field equations

The scalar equation is

\[
\Box\chi-m^2\chi+\gamma_c R=0.
\]

At linear order, tracing the metric equation gives

\[
M^2R=-T+6\gamma_c\Box\chi.
\]

Substitution yields

\[
Z\Box\chi-m^2\chi=\frac{\gamma_c}{M^2}T,
\qquad Z=1+6b^2.
\]

For a static nonrelativistic source \(T\simeq-\rho\), define

\[
\mu^2=\frac{m^2}{Z},\qquad
(\nabla^2-\mu^2)\chi=-\frac{\gamma_c}{M^2Z}\rho.
\]

For a point source of mass \(M_s\), the decaying solution outside the source is

\[
\chi(r)=\frac{\gamma_c M_s}{4\pi M^2Z}\frac{e^{-\mu r}}{r}.
\]

The source normalization and sign follow from the distributional identity for the Yukawa Green function. The executable producer checks its homogeneous radial equation away from the origin; the independent review separately reconstructs the field-equation normalization.

Write \(U=M_s/(8\pi M^2r)\) and

\[
a=\frac{2b^2}{1+6b^2}.
\]

Then the positive coefficients of the temporal and spatial metric potentials are respectively

\[
U_t=U(1+a e^{-\mu r}),\qquad
U_s=U(1-a e^{-\mu r}).
\]

The local ratio of these potentials is

\[
\gamma_{\rm metric}(r)=\frac{1-a e^{-\mu r}}{1+a e^{-\mu r}}.
\]

In the long-range limit this is the usual constant post-Newtonian parameter for the approximation:

\[
\gamma_{\rm PPN}=\frac{1+4b^2}{1+8b^2},\qquad
\gamma_{\rm PPN}-1=-\frac{4b^2}{1+8b^2}.
\]

The normalization was also checked through Einstein-frame canonical normalization and the general primary scalar–tensor expressions [P2]. A separate review uses the Brans–Dicke form \(\omega_0=1/(4b^2)\) as another route to the long-range result; the zero-coupling case is its continuous GR limit.

### Potential, force and measured gravitational strength are different

Differentiating the potential gives an extra radial force, relative to the tensor contribution, of

\[
\frac{F_{\rm extra}}{F_{\rm tensor}}
=a(1+\mu r)e^{-\mu r}.
\]

The factor \(1+\mu r\) must not be dropped when translating a potential amplitude into a force. Similarly, the tensor scale \(G_\infty=1/(8\pi M^2)\) and the gravitational strength inferred in the long-range regime differ: \(G_{\rm measured}=G_\infty(1+a)\). Treating them as identical would conceal a calibration step.

## 3. The published comparison and exact bound

Bertotti, Iess and Tortora report the Cassini result [P1]

\[
\gamma_{\rm PPN}-1=(2.1\pm2.3)\times10^{-5}.
\]

We use the published lower two-error-bar compatibility endpoint, also stated explicitly in the primary scalar–tensor comparison [P2]:

\[
\gamma_{\rm PPN}\geq1+(2.1-2\times2.3)10^{-5}
=0.999975=\frac{39999}{40000}.
\]

This candidate always has \(\gamma_{\rm PPN}\leq1\), so the upper endpoint adds no further restriction here. Solve the lower inequality:

\[
\frac{4b^2}{1+8b^2}\leq\frac1{40000}
\quad\Longrightarrow\quad
160000b^2\leq1+8b^2
\quad\Longrightarrow\quad
b^2\leq\frac1{159992}.
\]

The corresponding maximum potential strength is \(a\leq1/79999\). This is interval compatibility under the stated approximation, not a new likelihood, posterior probability or claim to have applied the latest and strongest collection of gravity constraints.

| Declared \(|b|\) | Long-range \(\gamma_{\rm PPN}-1\) | Published interval comparison |
|---:|---:|---|
| 0 | 0 | Inside |
| 0.0001 | −0.0000000400 | Inside |
| 0.001 | −0.0000040000 | Inside |
| 0.0025 | −0.0000249988 | Inside, near lower edge |
| 0.003 | −0.0000359974 | Outside |
| 0.01 | −0.0003996803 | Outside |
| 0.2 | −0.1212121212 | Outside |
| 1 | −0.4444444444 | Outside |

The earlier illustrative coupling value 0.2 is excluded **if it is also long range under these assumptions**. That earlier dimensionless illustration did not specify a physical mass scale, so this table must not be used to claim that its actual range was already known.

For a finite-range scalar, the radius-dependent metric ratio cannot simply be inserted at an arbitrary radius and called a complete Cassini prediction. One must calculate the observational geometry, propagation and mass calibration. The 32-point finite-range grid included here is a response calculation, not an experimental fit.

## 4. Exact limitations on what this observable identifies

The response depends on \(b^2\), so its sign cannot be recovered by these observables. That is a demonstrated parameter degeneracy, not evidence of two flows of time or a chirality inversion.

A single local metric ratio also identifies only \(q=a e^{-\mu r}\), not amplitude and range separately. For example, fixing \(q=0.001\), all three choices

| \(a\) | \(\mu r\) | \(b^2=a/(2-6a)\) |
|---:|---:|---:|
| 0.001 | 0 | 1/1994 |
| 0.01 | \(\log 10\) | 1/194 |
| 0.1 | \(\log 100\) | 1/14 |

give \(\gamma_{\rm metric}=999/1001\). These are exact analytic examples, not alternative Cassini fits. Additional independent distance-dependent observables can in principle help resolve amplitude and range; the displayed response cannot do so alone.

## 5. Verification and scientific significance

`weak_field_check.py` checks canonical normalization, agreement with the primary action normalization, the Yukawa equation, metric potentials, differentiated force, GR and large-coupling limits, the exact interval endpoint, eight long-range examples, 32 local-response points and three parameter-alias examples. It rejects three deliberately wrong formulas: a missing amplitude factor of two, confusing potential with force, and inverting the metric ratio. The sign degeneracy is retained as a correct limitation.

`independent_weak_field_review.py` and `INDEPENDENT_REVIEW.md` provide a separate derivation and checker without importing the producer. That checker additionally calculates the linearized Einstein tensor in Cartesian coordinates, verifies the delta-source flux, reproduces every saved row, and rejects six corrupted formulas or certificates. It supplies the explicit trace-elimination and point-source normalization checks that were described analytically but not implemented in the first producer. The review and receipt must be read with the producer results. Reproduction should be run in a copy because generated receipts bind the published source bytes.

The scientific advance for this project is the transition from an internally consistent candidate action to a quantitatively constrained one. This is a useful technical appendix to the research program. It is not a new scalar–tensor law, a new Cassini measurement, or independent empirical support for TORUS. The action's free parameters remain free, and nothing in this calculation selects fourteen layers, a Klein-bottle seam, observer-induced black holes or a particular cosmological history.

## Primary references

**P1.** B. Bertotti, L. Iess and P. Tortora, *A test of general relativity using radio links with the Cassini spacecraft*, Nature 425, 374–376 (2003), DOI [10.1038/nature01997](https://doi.org/10.1038/nature01997). Primary abstract and measurement: https://pubmed.ncbi.nlm.nih.gov/14508481/ .

**P2.** Xing Zhang, Bo Wang and Rui Niu, *Constraining the attractive fifth force in the general free scalar–tensor gravity with solar system experiments*, European Physical Journal C 84, 381 (2024), DOI [10.1140/epjc/s10052-024-12723-8](https://doi.org/10.1140/epjc/s10052-024-12723-8). Equations 24, 26, 27, 30 and 58 supply the general normalization and published comparison endpoint. https://link.springer.com/article/10.1140/epjc/s10052-024-12723-8 .

**Project source.** `source/previous_candidate_spec.json`, copied from the prior scalar-completion design at scientific commit `ffc48168da3714ffc61018e2cdf164d633ee0372`, preserved by baseline `37ab526faec9c1f16c2b1203f6b2f5ffa8a57668`. This pass extends that explicit candidate and does not merge every archived use of the symbol χ into one validated theory.
