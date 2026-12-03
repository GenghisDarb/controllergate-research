# Independent review of the weak-field candidate

## Verdict

**Pass within the stated assumptions.** The kinetic normalization, scalar source sign, attractive force sign, two metric potentials, long-range metric ratio, and exact published-interval endpoint are consistent. The result is a conditional prediction of the declared scalar–tensor action. It provides an actual way for an assumed parameter regime to fail an existing measurement. It does not confirm TORUS, infer these parameters from TLD, or establish that a surviving regime passes other gravitational tests.

The review leaves the producer, frozen specification, and results unchanged. Its executable is `independent_weak_field_review.py`; the recorded outcome is `INDEPENDENT_REVIEW.json`. The verifier never imports or executes the producer. It checks **23 named symbolic/schema conditions, all 8 long-range examples, all 32 local-response rows, and all 3 local parameter aliases**. Six deliberately corrupted versions are rejected, including a wrong factor of two, inverted metric ratio, rounded exact endpoint, wrong force, and two inappropriate empirical claims.

## Independent normalization and sign derivation

Use signature −+++ and the declared action

\[
S=\int\sqrt{-g}\left[\frac{F(\chi)R}{2}-\frac{(\nabla\chi)^2}{2}-\frac{m^2\chi^2}{2}\right]d^4x+S_m,
\qquad F=M^2+2\gamma_c\chi.
\]

To linear order around the stated flat background, the metric trace and scalar equation give

\[
-M^2R=T-6\gamma_c\Box\chi,
\qquad \Box\chi-m^2\chi+\gamma_cR=0.
\]

Eliminating the curvature produces

\[
Z\Box\chi-m^2\chi=\frac{\gamma_c}{M^2}T,
\qquad Z=1+6b^2,\quad b=\gamma_c/M.
\]

For a static nonrelativistic source, \(T\simeq-\rho\), so the source has the negative sign in the screened Poisson equation. The decaying Green function obeys

\[
(\nabla^2-\mu^2)\frac{e^{-\mu r}}r=-4\pi\delta^3(\mathbf r),
\qquad \mu^2=m^2/Z.
\]

The independent code checks both its differential equation away from the source and its \(-4\pi\) integrated flux at the origin. This fixes

\[
\chi(r)=\frac{\gamma_c M_s}{4\pi M^2Z}\frac{e^{-\mu r}}r.
\]

The code computes the linearized Einstein tensor from general Cartesian potentials, rather than inserting the proposed answer. With \(g_{00}=-1+2U_t\), \(g_{ij}=(1+2U_s)\delta_{ij}\), it obtains

\[
G_{00}^{(1)}=-2\nabla^2U_s,
\qquad G_{12}^{(1)}=\partial_1\partial_2(U_t-U_s).
\]

The metric equations and decaying boundary condition then give

\[
U_t=U_0+\frac{\delta F}{2M^2},\quad
U_s=U_0-\frac{\delta F}{2M^2},\quad
U_0=\frac{M_s}{8\pi M^2r}.
\]

Consequently

\[
U_{t,s}=U_0(1\pm ae^{-\mu r}),\qquad
a=\frac{2b^2}{1+6b^2},\qquad
\gamma_{\rm metric}(r)=\frac{1-ae^{-\mu r}}{1+ae^{-\mu r}}.
\]

A separate field change \(\phi=F\), valid for nonzero coupling, converts the kinetic term to Brans–Dicke form with \(\omega_0=1/(4b^2)\). Thus \(a=1/(2\omega_0+3)\) and

\[
\gamma_{\rm long}=\frac{\omega_0+1}{\omega_0+2}
=\frac{1+4b^2}{1+8b^2}.
\]

The zero-coupling limit is checked separately. This cross-check is independent of the producer's Einstein-frame normalization route. Differentiating the temporal potential also confirms that the extra force fraction is \(a(1+\mu r)e^{-\mu r}\), not the potential fraction \(ae^{-\mu r}\).

The normalized formulas agree with equations 24, 26, 27 and 30 of [the 2024 primary scalar–tensor analysis](https://link.springer.com/article/10.1140/epjc/s10052-024-12723-8). This agreement places the candidate in an existing conventional family; it is not a new empirical test by itself.

## Published interval calculation

[Bertotti, Iess and Tortora's original Cassini report](https://pubmed.ncbi.nlm.nih.gov/14508481/) gives \(\gamma-1=(2.1\pm2.3)\times10^{-5}\). Equation 58 of [the 2024 analysis](https://link.springer.com/article/10.1140/epjc/s10052-024-12723-8) explicitly uses the two-sigma lower endpoint \(\gamma\ge0.999975\). The chosen convention is therefore accurately described.

Let \(\delta=1-0.999975=1/40000\). The independent exact calculation is

\[
1-\gamma_{\rm long}=\frac{4b^2}{1+8b^2}\le\delta
\quad\Longrightarrow\quad
b^2\le\frac{\delta}{4-8\delta}=\frac1{159992}.
\]

Hence \(|b|\le1/\sqrt{159992}\approx0.00250006250234\), and \(a\le1/79999\). The observed upper endpoint does not bind because this candidate has \(\gamma\le1\). The illustrative \(b=0.2\) gives \(\gamma=29/33\) and fails this comparison in the **unscreened long-range regime**. That conclusion cannot be carried over to every finite mass or to mechanisms absent from this action.

## Scope and limitations retained

The local finite-range grid is a response calculation. Its ratio is not substituted at an arbitrary radius to obtain a new Cassini bound. A finite-range observational treatment would require the actual light path, source structure, dynamical mass calibration and measurement model. The three local aliases establish non-identifiability from one local ratio; they do not establish a data fit or a new universal degeneracy theorem.

The bare tensor constant is \(1/(8\pi M^2)\); a long-range Newtonian calibration includes \(1+a\). The reviewed formulas consistently retain this distinction. The predictions are invariant under \(b\to-b\), so this metric calculation cannot determine the sign of the coupling.

The calculation assumes the decaying sourced branch with no additional homogeneous scalar excitation. Positive \(F_0=M^2\) establishes the local background condition. A linear \(F\) is not thereby positive at every field value; this review proves no global stability or strong-field completion. Neither the number of TLD layers nor any observer-driven closure follows from the weak-field computation.

One verification detail was missing explicitly from the producer despite appearing in its specification: it did not derive the trace elimination or the delta-source flux directly. The independent script supplies both checks, and they support the existing result. This is a completed verification gap, not an unreported change to the model.

The strongest defensible conclusion is therefore concrete: **the declared candidate now has independently checked weak-field predictions and a conditional coupling restriction from a published measurement.** Its free parameters, relationship to TLD, finite-range observational status, and broader physical viability remain separate questions.
