# TORUS outside-study reassessment: physics, observation and closure

Audit date: 3 December 2026 UTC. This is the physics lane of the fourth reassessment. It supplements the corpus, biology/AI and control/thermodynamics reports.

## What this pass actually establishes

The outside literature contains substantial mechanisms relevant to the strongest version of TORUS: hidden state, history dependence, selective resonance, symmetry-constrained transfer, dark response channels, hierarchical topological structure and observer-dependent inference. Those connections should remain part of the research program. Several later TORUS discussions were already more careful than their early summaries, and those repairs are preserved below.

The new work in this lane makes three limitations precise and executable. A common rescaling of rates and clock can leave every retained trajectory unchanged. A phase signature at one optical detuning can be indistinguishable from a delay change. A finite observation region can return a different topological-charge verdict even though the global degree has not changed. These are useful results for designing a real validation assay, not new empirical discoveries about the universe.

None of the reviewed external findings uniquely identifies 14 TLD layers, rejects every 15-layer alternative, proves a cosmological Klein-bottle seam, or establishes two physical flows of time. Nor does that mean the functional 10/1+3 interpretation has no possible use. It means that the interpretation must supply a predictive map that survives the specific ambiguities demonstrated here.

### Coverage, without inflating the count

`PHYSICS_SOURCE_LEDGER.json` contains **31 primary-source records** with exact identifiers, URLs, project locators and explicit read depth:

| Read depth | Records | Meaning |
|---|---:|---|
| Substantive selected sections | 10 | Pertinent primary argument, methods or results actually read; not necessarily every proof or supplement |
| Primary abstract and identity | 16 | Useful identity/content check; not a full methodological audit |
| Limited indexed primary passages | 4 | Specific primary passages read, with incomplete direct access |
| Primary data-release metadata | 1 | Release and changelog examined; data not downloaded |

The 31 records include follow-up papers and releases, so they are not 31 independent confirmations of TORUS. The much larger recovered project catalogue is an inventory, not a count of fully reviewed papers. No raw NANOGrav, ZTF, ENZ, RIXS or optical Stokes-field experiment was replicated in this lane. The three calculations below use explicit analytic or synthetic models, with designs written before execution and a separate verification receipt.

## 1. Developmental continuity: what was already corrected

The recovered **ControllerGate Development Chats 3–5 plus Outside Study Assessments** materially changes the assessment of several threads:

| Earlier concern | Later development actually recovered | Assessment now |
|---|---|---|
| The 2025 metal-snowflake article was treated as sixfold support | Lines 1935–1945 correct it to pentagonal structure and propose constraint-dependent n-fold symmetry | Preserve the repair. The current useful hypothesis concerns selection by conditions; it is not “all emergence selects six.” |
| Kagome circular dichroism might have been taken as an unqualified symmetry proof | Lines 1742–1927 distinguish precursor order and require geometry, photon-energy and background controls | The later experimental direction is more careful. The claimed supplementary D6 mapping still needs the actual supplement. |
| Hidden phases might have been described only by loose analogy | Lines 1498–1723 and 1886 recover specific manganite response channels and distinguish driven hidden states from precursor hidden order | This mechanistic connection survives the primary abstract check; a predictive TORUS fit is still absent. |
| Supernova scatter might have been treated as a new cosmological effect | Lines 2357–2399 propose joint features, hosts and calibration-aware modeling | The useful continuation is a multifeature benchmark, with calibration and selection included. |

These are developmental improvements. They should not be repeatedly reported as though the project stopped at the first inaccurate gloss. Equally, a later conceptual repair is not automatically a completed independent test. Keeping those two points separate prevents both unfair dismissal and false promotion.

The 2022 gallium-solvent metallic-crystal study [P06] and the 2025 pentagonal nanocrystal study [P07] are different sources. Their combined implication is that symmetry depends on the material and growth mechanism. A proposed N6 role gains scientific content when it predicts which conditions select six and which select another symmetry.

## 2. A concrete advance: the observer’s window can alter the verdict

### Why the attached optical paper matters

Dev and Shen's attached **Freespace “twistronics”** article constructs hierarchical optical textures with C3, C4 and C6 starting symmetries. Its Stokes-field decomposition exposes different retained structures. Figure 3 reports an illustrative measured charge of 6.83 from seven internal skyrmions plus −0.81 from an enclosing texture, giving 6.02 against the ideal value 6. Other constructions produce different totals. The methods explicitly require an appropriate integration boundary when deformation makes a circular region misleading. [P23]

This is a direct operational connection to the project's insistence that a closure assessment depends on what is observed and at what depth. It does not require claiming that the paper discovered the TLD ladder.

### Exact demonstration performed here

Take a smooth normalized field

\[
\mathbf S_R(x,y)=\frac{(2Rx,\;2Ry,\;x^2+y^2-R^2)}{x^2+y^2+R^2},\qquad R>0.
\]

Its length is one because

\[
4R^2(x^2+y^2)+(x^2+y^2-R^2)^2=(x^2+y^2+R^2)^2.
\]

The origin maps to the south pole and spatial infinity maps to the north pole. Thus the plane can be compactified with an unchanged boundary value. Cartesian differentiation gives the charge density

\[
q_R(x,y)=\frac{1}{4\pi}\mathbf S_R\cdot
(\partial_x\mathbf S_R\times\partial_y\mathbf S_R)
=-\frac{R^2}{\pi(x^2+y^2+R^2)^2}.
\]

An observer retaining a disk of radius \(A\) measures

\[
\begin{aligned}
Q(A,R)&=\int_0^A 2\pi r q_R(r)\,dr\\
&=-2R^2\int_0^A\frac{r\,dr}{(r^2+R^2)^2}\\
&=-\frac{A^2}{A^2+R^2}.
\end{aligned}
\]

The whole-plane value is \(Q(\infty,R)=-1\) for every positive scale \(R\). No global topological transition occurs when the texture smoothly changes size.

| Texture scale R | Fixed observation radius A | Global degree | Magnitude retained in the observation region | Passes an illustrative 95% criterion? |
|---:|---:|---:|---:|---|
| 1 | 5 | −1 | 0.961538 | Yes |
| 2 | 5 | −1 | 0.862069 | No |
| 4 | 5 | −1 | 0.609756 | No |

The same numbers can be obtained with one unchanged texture and different observation apertures, since the result depends only on \(A/R\). A scale-tracking aperture \(A=5R\) preserves the retained fraction \(25/26\) in all three examples. This does not make a finite-window integral exactly integer; it makes the observation procedure comparable.

The minimum aperture needed to capture a fraction \(u\) is

\[
\frac{A}{R}\geq\sqrt{\frac{u}{1-u}}.
\]

For 90%, 95% and 99%, the required ratios are 3, 4.358899 and 9.949874. These thresholds are illustrative instrument decisions, not a redefinition of TLD closure.

Symbolic differentiation and numerical radial quadrature agree to **2.22×10⁻¹⁶** or better. A separate verifier obtains the result from the sphere's boundary solid angle, without importing the producer. The reproducible files are `APERTURE_DESIGN.json`, `aperture_check.py`, `APERTURE_RESULTS.json`, `APERTURE_WITNESS.png` and `PHYSICS_VERIFICATION_RECEIPT.json`.

**What this proves:** a reduced measured charge does not, by itself, identify a change of global topology. That is a genuine mathematical reason to preserve observer-qualified forms of closure.

**What it does not prove:** that every reported failure of TLD closure is an observation artifact, or that a specific 14/15 result can be repaired by changing the observation region. That requires the original measurement operator and data. Choosing the aperture after seeing the desired answer would destroy the value of the check.

## 3. A second concrete advance: expose the clock ambiguity

### The recovered CCC+TL source

The 2026 CCC+TL nucleosynthesis paper explicitly tests an early plateau in which expansion and reaction rates are reduced together while elapsed time is expanded. Its weak-process scaling is an ansatz within that test. The nearly unchanged abundances are a conditional consistency result. The paper also notes that a low-density lithium improvement worsens deuterium, so it does not claim a simultaneous solution to both. [P01]

### Exact derivation

For a system with state \(Y\) and a monotonic internal clock \(T\), write

\[
\frac{dY}{dt}=F(Y,T),\qquad \frac{dT}{dt}=G(Y,T).
\]

Multiply both right-hand sides by the same positive function \(\kappa(Y,T)\). Wherever \(G\neq0\),

\[
\frac{dY}{dT}=\frac{\kappa F}{\kappa G}=\frac{F}{G}.
\]

The path indexed by the internal clock is unchanged. For constant \(\kappa=1/f\), the familiar identity is \(Y_f(ft)=Y_1(t)\). In a linear Markov model it is exact:

\[
\exp[(Q/f)(ft)]p_0=\exp(Qt)p_0.
\]

Likewise, simultaneously slowing neutron decay and lengthening the elapsed time preserves the survival factor:

\[
\exp[-(\Gamma/f)(f\Delta t)]=\exp[-\Gamma\Delta t].
\]

This is elementary established mathematics, applied to a specific recovered source. It does not show that the entire CCC+TL cosmology is a choice of units or that all its predictions are degenerate.

### Executed discrimination check

A declared four-state continuous-time Markov model was evaluated at scaling factors 0.25, 0.5, 1, 3 and 10. Under paired scaling, maximum total-variation disagreement was **7.15×10⁻¹⁶**. Two deliberately discriminating changes give observable differences:

| Comparison | Maximum total-variation distance from the baseline |
|---|---:|
| All rates and clock rescaled together | ≤7.15×10⁻¹⁶ |
| One transition left unscaled while the other rates and clock are paired at f=3 | 0.376487 |
| Rates divided by 3 while an independent clock is held fixed | 0.401457 |

For a general rate law \(\Gamma_i'=\Gamma_i/f^{a_i}\) and expansion/clock rate \(H'=H/f^b\),

\[
\frac{\Gamma_i'}{H'}=\frac{\Gamma_i}{H}f^{b-a_i}.
\]

Only exponent differences \(b-a_i\) are identified by these ratios. For a fixed \(f>0\), \(f\neq1\), seven channels and eight exponents give a Jacobian of rank seven with null vector \((1,1,\ldots,1)\). An independent clock reference raises the rank to eight. At \(f=1\), the rescaling exponents are entirely invisible to these ratios. The separate verifier checks the common-shift invariance for channel counts 1, 7, 14, 15 and 28 using exact rational arithmetic.

**What this adds to TORUS:** a closure or resonance benchmark cannot validate an absolute rate structure if its time coordinate is changed in lockstep with every rate. It needs a relative-rate effect or independent reference. The constructive test is now specified and executable.

## 4. Optical phase claims: a real experiment, an overextended interpretation

Tirole and colleagues' temporal double-slit experiment measures spectral interference from time-varying ITO reflection. Its carrier is 230.2 THz, corresponding to

\[
T=1/\nu=4.34404865\ \mathrm{fs}.
\]

That explains the rounded 4.4 fs optical period in the TORUS discussion. The source does not make it a universal recursion limit. Its spectral model also separates amplitude and phase of the time-dependent reflection response. [P02]

For two identical scalar time apertures separated by \(\Delta\), with a relative phase \(\phi\),

\[
A(\nu)=G(\nu)\{1+e^{i(2\pi\nu\Delta+\phi)}\},\qquad
\frac{|A(\nu)|^2}{|G(\nu)|^2}=2+2\cos(2\pi\nu\Delta+\phi).
\]

At one reference detuning \(\nu_0\), a phase \(\pi\) is indistinguishable from increasing the delay by \(1/(2\nu_0)\). The executed example uses \(\nu_0=5\) THz: a 500 fs delay with phase \(\pi\) matches a 600 fs delay with phase zero at that detuning. Other detunings distinguish those particular models. General reconstruction of an arbitrary complex aperture still requires stronger phase-sensitive or independently registered information.

Thus a measured scalar \(\pi\) shift is not sufficient to infer orientation reversal. The previous project repair separating scalar phase, spinorial sign and a genuine orientation-reversing transport map remains necessary. A future nonorientability claim must demonstrate the relevant multi-direction transport operation, not just one shifted fringe.

The follow-through is scientifically useful. Later nonlinear-interface experiments add a second optical response channel [P03]; ITO/AZO comparisons show material-dependent timescales [P04]; and a 2026 microscopic theory makes progress while retaining unresolved amplitude/decay discrepancies [P05]. There is a genuine modeling challenge. A TORUS contribution would need to calculate the missing response and survive those cross-material comparisons.

Ordinary Talbot theory already produces rational self-imaging fractions [P31]. A denominator of 14 therefore requires a predicted excess, forbidden/allowed transition, or otherwise discriminating feature. The early archive's claimed 1/14 sideband data have not been recovered here as an independently usable dataset. An old placeholder is not a measurement receipt.

## 5. Where “resonance and interlock” gains concrete physical content

The most useful external connections specify what is coupled, what is conserved, what drive is applied and what is measured:

| Source family | Concrete connection | What a TORUS/ControllerGate extension would have to add |
|---|---|---|
| LCMO hidden phase [P12], TaS2 hidden-state dynamics [P18], FePS3 driven magnetization [P19] | Drive history, recovery time and multiple response channels distinguish physically different states | A state representation that predicts a held-out response or intervention better than the material-specific baseline |
| Kagome precursor order [P13] | A deeper symmetry-breaking signature need not appear at the same temperature as visible structural order | A preregistered mapping between the hidden state, visible readout and control changes |
| Tellurium phonon angular momentum [P14] | A directional thermal input produces a mechanical response with reversal and chirality controls | Correct sign, magnitude and control-case predictions |
| Angular-momentum transfer between lattice modes [P15] | Resonant nonlinear coupling is restricted by discrete rotational symmetry | A derived coupling/selection rule; a topology label alone is insufficient |
| WSe2 collective modes [P16] | Phase-like and amplitude-like responses can be separated experimentally | Joint timing and dispersion predictions, with the source's interpretation uncertainty retained |
| KPZ scaling [P17] | Different microscopic realizations can share controlled long-wavelength scaling | A quantitative universality or crossover claim, not resemblance of plotted shapes |
| Nuclear-spin dark state [P22] | Organized motion can suppress a particular response channel | An independent readout showing that silence reflects cancellation rather than absence |
| RIXS witnesses [P20–P21] | A response becomes a valid witness only under specified operators and auxiliary constraints | An explicit observation model and a valid witness bound |

For example, a hypothetical interaction \(g a^2b^*+\mathrm{c.c.}\) between modes with rotational labels \(\ell_a\) and \(\ell_b\) is invariant under a Cq rotation only if

\[
2\ell_a-\ell_b\equiv0\pmod q.
\]

A near-resonance condition such as \(\omega_b\approx2\omega_a\) is a separate dynamical requirement. Together they give an operational meaning to an allowed interlock: the coupling must both respect symmetry and operate in the relevant frequency/time window. This equation is a generic selection-rule example, not an independently replicated model of P15 or a TORUS derivation.

That distinction is productive. If a TORUS model independently derives a coupling graph, charges and frequencies, it can predict that a transition should disappear when one control is changed. That is much stronger than discovering a familiar number in the outcome. The outside literature supplies examples of what a serious discriminating prediction looks like; it does not supply the missing TORUS derivation for free.

The four-component topological charge in two-dimensional plasmonic quasicrystals [P24] is also relevant to terminology. A functional or embedding dimension can be physically informative without being an extra ordinary spatial axis. This supports taking the project's functional layer language seriously while still demanding an operational correspondence for each layer.

## 6. Observation, entropy, anti-time and Boltzmann brains

The gravitational-localization argument concerns the energy required to localize an event, not the number of times someone looks. The original Doplicher–Fredenhagen–Roberts framework gives anisotropic spacetime uncertainty constraints; it does not impose the same scalar limit independently on every coordinate. It is a mathematical model motivated by semiclassical gravitational stability, not a measured attention-induced black hole. [P08]

Quantum-coordinate work gives precise observer-relative event descriptions [P09]. That makes an explicit observation map useful. It does not establish that awareness changes physical dimension.

The opposing-arrows paper derives reduced open-system evolution relative to an uncorrelated reference preparation. Dissipation can point away from that origin in both directions under the stated construction. That is not an experiment showing two time fluids or a doubled TLD traversal. Its useful connection is to boundary preparation and what a reduced description retains. [P10]

The Boltzmann-brain paper distinguishes dynamics, conditioning events and assumptions about reliable records. Its authors explicitly do not argue for or against Boltzmann brains, the Past Hypothesis or the second law. It therefore does not provide a likelihood advantage for TORUS. [P11]

A constructive synthesis is possible: an observer-bearing cosmology should specify dynamics, preparation/boundary assumptions, a probability measure and a model of persistent records. These are separate mathematical ingredients. Repeating “observer-dependent” across several studies does not eliminate the need to specify them.

## 7. Cosmological follow-through rather than stopped-at-first-result evidence

NANOGrav's relevant evidence includes cross-pulsar angular correlations, not merely a red-noise spectrum [P25]. The public timing release has a later version with residual and noise products [P26]. Any TORUS alternative would need a likelihood over the same retained timing and sky information. No such fit is claimed here.

ZTF DR2 has a real calibration caveat for precision cosmology [P27]. Later official records show DR2.5 recalibration work continuing during 2026. This audit did not verify an accessible public DR2.5 release. It would be wrong either to pretend the calibration work never continued or to treat an unverified corrected release as already analyzed.

The echo chain was followed beyond the early tentative reports. GWTC-3 reports no evidence in its tested echo models [P28]. GWTC-4's primary indexed BayesWave result gives nonpositive log Bayes factors for all 42 O4a events in that search [P29]. GWTC-5 reports broader consistency with GR and improved combined ringdown consistency after GW250114, but explicitly omits new echo searches [P30]. Consequently GWTC-5 must not be described as a new echo-null analysis. Neither current echoes nor a specific TORUS echo waveform are established by this pass.

These constraints apply to defined searches. They do not exclude every imaginable new gravitational mechanism. Conversely, an unspecified mechanism cannot receive empirical credit merely because it has not been excluded.

## 8. What to preserve in the next model and in a publishable account

For every existing form of TLD closure, retain its own definition and attach:

1. The state variables and transition law being tested.
2. The observation operator and any physical intervention by the observer.
3. The spatial/time domain, resolution and filtering.
4. The reference clock, preparation and boundary conditions.
5. The invariant or recurrence statistic and its fixed tolerance.
6. An alternative model that agrees on simpler readouts but differs on the proposed witness.

This adds metadata to the project's closure forms; it does not replace them with one preferred definition. It also prevents rescuing a failed physical prediction simply by switching which closure is meant after seeing the result.

### Publication assessment

This lane alone does **not** justify announcing a new physical law, a proof of TORUS, a cosmological dimension selection, or a major biological discovery. Its three exact checks are applications of established mathematics. Presenting each as an independent breakthrough white paper would overstate novelty.

The useful contribution is a coherent, reproducible **validation method**: distinguish global dynamics from observer-qualified certificates; expose the equivalence classes that an assay cannot distinguish; then design an additional measurement that breaks the equivalence. The rate/clock, phase/delay and finite-aperture examples supply executed cases. Combined with a genuinely new formal result or a demonstrated improvement on an external held-out dataset, that could support a substantive methods paper. Until that additional contribution is shown, the appropriate deliverable is a rigorous technical research report and reproducible benchmark package.

### Simple final breakdown

- **Recovered and worth keeping:** real hidden-state, symmetry, resonance, dark-channel and hierarchical-topology mechanisms; several of the project's later corrections were sound.
- **Proved in explicit models now:** identical recorded trajectories can hide a common clock/rate change; one phase measurement can alias with a delay; a limited view can change a topological-charge verdict while global degree stays fixed.
- **Strengthened direction:** test the combined dynamics and observation map. A coupling must make a control-sensitive numerical prediction.
- **Still missing for a distinctive TORUS validation:** a derived physical mapping from the ladder to measurable couplings/observables, an alternative-model comparison, and external data that distinguish them.
- **Not established:** universal N14, universal failure of N15, physical anti-time from N28, cosmological proof from a scalar pi flip, Boltzmann-brain preference for TORUS, or a recovered anomalous 1/14 Talbot dataset.

## Reproduction and provenance

Run `identifiability_checks.py` and `aperture_check.py` with Python plus NumPy, SciPy, SymPy and Matplotlib. Then run `independent_verify.py`, which uses only the standard library and does not import either producer. The receipt records six meaningful check groups and hashes of the declared designs, code and outputs. It does not certify the external experiments or the physical extrapolations.

`PUBLIC_SAFE_FILES.json` lists the intended shareable files. Raw private excerpts, keyword dumps, full paper extraction and source-page renders are deliberately absent from that list. Source locators in the ledger allow the original project development to be recovered without distributing whole chats.

[P01]: https://www.mdpi.com/2218-1997/12/7/193
[P02]: https://arxiv.org/pdf/2206.04362
[P03]: https://www.nature.com/articles/s41467-024-51588-z
[P04]: https://pmc.ncbi.nlm.nih.gov/articles/PMC11501756/
[P05]: https://arxiv.org/pdf/2608.11756
[P06]: https://pubmed.ncbi.nlm.nih.gov/36480610/
[P07]: https://onlinelibrary.wiley.com/doi/10.1002/smll.202506539
[P08]: https://arxiv.org/pdf/hep-th/0303037
[P09]: https://arxiv.org/abs/2402.10267
[P10]: https://arxiv.org/pdf/2311.08486
[P11]: https://www.mdpi.com/1099-4300/27/12/1227
[P12]: https://journals.aps.org/prx/abstract/10.1103/24wn-q427
[P13]: https://www.nature.com/articles/s41567-026-03331-2
[P14]: https://arxiv.org/abs/2409.13462
[P15]: https://arxiv.org/abs/2503.11626
[P16]: https://arxiv.org/abs/2507.18770
[P17]: https://arxiv.org/pdf/2506.15521
[P18]: https://pmc.ncbi.nlm.nih.gov/articles/PMC9307249/
[P19]: https://www.nature.com/articles/s41586-024-08226-x
[P20]: https://arxiv.org/abs/2209.02283
[P21]: https://arxiv.org/abs/2404.05850
[P22]: https://arxiv.org/abs/2405.14922
[P23]: https://www.nature.com/articles/s41377-026-02533-w
[P24]: https://pubmed.ncbi.nlm.nih.gov/39913584/
[P25]: https://arxiv.org/abs/2306.16213
[P26]: https://zenodo.org/records/16051178
[P27]: https://authors.library.caltech.edu/records/qz82n-mwq18
[P28]: https://dcc.ligo-wa.caltech.edu/LIGO-P2100275-v12/public
[P29]: https://dcc-llo.ligo.org/public/0198/P2500067/007/paperIII.pdf
[P30]: https://dcc.ligo.org/public/0204/P2500781/017/paper.pdf
[P31]: https://www.tandfonline.com/doi/abs/10.1080/09500349608232876
