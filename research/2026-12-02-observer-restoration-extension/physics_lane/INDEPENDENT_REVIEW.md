# Independent physics-lane review

**Verdict: PASS WITH EXPLICIT SCOPE.** No blocking algebraic or sign error was found in the reviewed results. This review read both production scripts without importing them, inspected the identified archive passages, and used a separate short verification script. It did not broaden the experiments or rerun a new Monte Carlo study.

The executable receipt is `INDEPENDENT_REVIEW.json`; reproduce it with `python independent_physics_review.py`. That file records hashes of the exact reviewed producer, design, result and report bytes.

## 1. Archived acceptance rule and numerical table

The actual archived Appendix H-B code samples `A` uniformly on `[0.1,1]`, sets `g=exp(-0.008 N)`, and accepts when `(A-.75)^2/g^2 < .05`. These definitions give

\[
0.75-g\sqrt{0.05}<A<0.75+g\sqrt{0.05}.
\]

For every `N>=0`, this interval lies strictly inside the proposal support. Its length divided by the proposal width is therefore

\[
p(N)=\frac{2g\sqrt{0.05}}{0.9}
=\frac{2\sqrt5}{9}e^{-N/125}.
\]

The values at `N=0,14,70,140` are approximately `0.496904`, `0.444254`, `0.283836`, and `0.162130`. They disagree with the archive's `0.942`, `0.923`, `0.879`, and `0.792`. The listed coupling values at 70 and 140 also fail to reproduce the explicit exponential.

The simultaneous Hoeffding bound used by the producer is correctly calculated as

\[
\sqrt{\frac{\log(16/10^{-6})}{2(10,000)}}=0.02879939\ldots.
\]

All eight stored replication counts lie inside this bound; all four archive-table discrepancies lie far outside it. This review independently checked those count-to-rate and bound calculations, but did not redraw the producer's random streams.

**Wording boundary:** the table fails to reproduce the written model and is overwhelmingly inconsistent with ordinary Monte Carlo sampling error. A finite binomial sample does not have literally zero probability of an extreme count. This is not proof that no other unrecorded implementation ever produced the table, nor a finding about all TORUS research.

The original exponential tends to zero. The shifted exponential has the claimed `0.35` floor because that floor is explicitly inserted into its differential equation. The tracking proposal has acceptance `2 sqrt(5)/5` because its distribution narrows proportionally to `g`. Both repairs are algebraically correct and conditional changes to the model.

## 2. Scalar action, metric trace term and FLRW signs

For signature `(-,+,+,+)`, the scalar part of the homogeneous flat-FLRW action is

\[
L_\chi=a^3\left(\dot\chi^2/2-m^2\chi^2/2+\gamma\chi R\right).
\]

Direct Euler-Lagrange variation gives

\[
E_\chi=-\ddot\chi-3H\dot\chi-m^2\chi+\gamma R=0,
\]

which is the stated `Box chi-m^2 chi+gamma R=0`.

For `F=F0+2 gamma chi`, the metric equation contains `nabla_a nabla_b F-g_ab Box F`. The divergence check is also correct. On the other matter equations,

\[
\nabla^a(FG_{ab})=G_{ab}\nabla^aF,
\]

\[
\nabla^aT^{(\chi)}_{ab}=(\Box\chi-m^2\chi)\nabla_b\chi,
\]

\[
\nabla^a(\nabla_a\nabla_bF-g_{ab}\Box F)=R_{ba}\nabla^aF.
\]

Subtracting these terms leaves `-E_chi nabla_b chi`, with the reported sign. The independent script constructed FLRW components from the scalar Hessian, `Box F`, density, pressure and Einstein tensor. It obtained an exact zero for the continuity identity. Removing the metric trace derivative term leaves `d(Box F)/dt`; at `a=exp(t)`, `chi=t^2`, `gamma=2`, this is exactly **-24**, matching the producer's negative control.

At linear order about flat vacuum with scalar background zero, scalar stress is quadratic. The metric trace is

\[
-\frac{D-2}{2}F_0R=T-2\gamma(D-1)\Box\chi.
\]

Eliminating `R` gives

\[
\left(1+\frac{4\gamma^2(D-1)}{(D-2)F_0}\right)\Box\chi-m^2\chi
=\frac{2\gamma}{(D-2)F_0}T.
\]

Thus the stated `Z_D` and the flat-background scalar pole `m^2/Z_D` have the correct factors and signs. All seven stored dimension examples agree exactly.

The on-shell quadratic expression `-chi K chi/2+gamma R chi` gives `+gamma^2 R K^{-1}R/2`, with `K=m^2-Box`. Its low-derivative coefficient is correctly positive for `m^2>0`.

**Required scope:** bulk variations need controlled boundary terms or compactly supported variations. The scalar elimination needs a suitable inverse prescription and handling of homogeneous solutions. A retarded inverse is not automatically a symmetric ordinary action kernel. The positive local `R^2` action term does not establish positive curvature energy in every geometry, dissipation, singularity avoidance or global stability. The mass formula assumes the specified flat vacuum; it is not an arbitrary-background result. The candidate remains torsion-free scalar-tensor theory and does not establish that every archived use of `chi` denotes this real scalar.

## 3. Cyclic additive algebra and its repair

For `U|j>=|j+1 mod N>` and `A|j>=j hbar |j>`, direct action on a basis state gives an increment `hbar` except on the final rung, where it gives `(1-N) hbar`. Consequently,

\[
[A,U]=\hbar U-N\hbar|0\rangle\langle N-1|.
\]

The coefficient and rank-one boundary defect are correct. Applying the cyclic commutator identity to an uncorrected relation `[A,U]=hbar U` would instead give

\[
[A,U^N]=N\hbar U^N=N\hbar I,
\]

contradicting exact full-state cyclicity over characteristic zero with nonzero `hbar`. This argument requires the operators and products to share a suitable invariant domain. It does not prohibit projected closure or a lifted state with retained winding information.

For `z=exp(2 pi i/N)` and `V|j>=z^j|j>`, the phase exponents in `VU` and `zUV` differ only by multiples of `N`, including at the seam. Hence `VU=zUV` and `V^N=U^N=I`. An independent entrywise/index-based check confirms every stored case `N=12,13,14,15,16,28`. Every tested size works; this repair does not select fourteen.

For the periodic action counterexample, the independent calculation used the first-variation formula rather than the producer's full polynomial integration. With `q0=cos(t)` and the endpoint-preserving variation `eta=cos(t)-1`,

\[
\delta S=\int_0^{2\pi}(-\ddot q_0-4q_0)\eta\,dt=-3\pi.
\]

This verifies that endpoint closure alone does not imply stationarity of an independently specified action.

## Packaging recommendation

Accept the reviewed results with their conditional status and the boundaries above. Use statistical wording for the archive-table disagreement. Include this review, the JSON receipt and independent script with the package. No extra experimental sweep is needed to resolve the reviewed signs or algebra.
