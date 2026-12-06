# A kinetic bridge: closure, stochastic return and powered phase dynamics

## Outcome

This pass supplies a concrete missing-dynamics diagnosis. The pinned ten-species, three-reversible-pair network has a natural closed mass-action realization, but that realization is detailed-balanced for every positive choice of the three forward/reverse rate ratios. It therefore cannot generate a nonconstant sustained concentration cycle in its positive interior. Its finite stochastic version has real relaxation modes and equilibrium scalar-observable correlations made from decaying exponentials.

This does not invalidate earlier commanded probe/inverse closures, or every meaning of TORUS “resonance.” It shows that the six-command reaction structure, by itself, does not supply the powered oscillator dynamics that a stronger biological resonance interpretation would need.

A separate driven-ring comparator makes a constructive change explicit. A closed phase coordinate can carry directional probability current, path irreversibility and positive entropy production even while its stationary one-time distribution remains uniform. That is a precise example of why endpoint closure and observational history must be distinguished. The environment supplying the driving force does not close merely because the phase coordinate wraps.

A separately frozen observer followup makes that distinction measurable. Two ordered phase correlations identify the direction of driving even when the one-time histogram and either scalar autocorrelation cannot distinguish it. Their short-time asymmetry also gives a lower bound on cycle affinity under an established 2023 theorem. This is a concrete calculation inside the declared comparator, not newly discovered universal thermodynamics or an empirical TORUS validation.

The source kinetic extension and driven ring are both new, declared mathematical models. Their rates are not measured Reactome values, and the ring is not asserted to be a real missing reaction in this biochemical pathway. Neither model supplies a unique fourteen-state selection.

## 1. The model and what was frozen

The primary design `FROZEN_DESIGN.json` was written before execution. It preserves the source's ten metabolite coordinates and six reaction directions. It adds conventional dimensionless unit-volume mass-action rates, keeps catalyst assertions fixed, and allows all eight masks. Two rate choices were declared: all forward/reverse constants one, and forward constants (2,3,5) with reverse constants (1,1,1). Both original material seeds were retained. This makes 32 cases.

The extension is autonomous: reactions occur according to propensities, not commands issued by the earlier diagnostic controller. It includes no external inflow, clock, hidden reaction, force-generating apparatus, explicit enzyme-state dynamics or observer memory. The input token contract itself lists kinetics, concentration, pH, electrochemical potentials and enzyme assembly as unmodeled. Adding mass action is a clearly labeled realization, not recovery of those missing biological details.

We retained the earlier source input bytes by hash. An initial run passed scientific assertions but failed to serialize SymPy integer matrix elements; converting only output types fixed the implementation. The design and scientific conditions did not change. `IMPLEMENTATION_NOTE.json` records the failure and fix.

## 2. Why this source realization has no self-sustained concentration oscillation

Let the forward stoichiometric columns be the three columns of S. Direct exact elimination gives rank(S)=3. For positive concentrations x,

\[
\dot x=S(v^+-v^-),\qquad
v_j^+=k_j^+x^{\alpha_j},\quad v_j^-=k_j^-x^{\beta_j}.
\]

The reaction pairs have no nonzero linear combination of net extents that leaves all ten species unchanged: the three columns are independent. Therefore a stationary concentration requires every net pair flux to vanish. It cannot sustain a hidden steady circulation among these three net extents.

More strongly, a positive detailed-balanced reference exists for every positive rate ratio r_j=k_j^+/k_j^-. Set all reference concentrations to one except

\[
c_{\rm PYR_c}=1/r_{\rm LDH},\qquad
c_{\rm LACT_e}=r_{\rm MCT},\qquad
c_{\rm BPG13_c}=r_{\rm GAPDH}.
\]

Each pair then satisfies k_j^+c^{\alpha_j}=k_j^-c^{\beta_j}. Equivalently, S^T log(c)=log(r). This c need not belong to a particular seed's conservation class; it supplies a reference for the free-energy function and the conditioned stochastic weights.

Define the dimensionless relative free energy

\[
G(x)=\sum_i[x_i\log(x_i/c_i)-x_i+c_i].
\]

Using the detailed-balance relation gives

\[
\begin{aligned}
\dot G
&=\log(x/c)^T S(v^+-v^-)\\
&=-\sum_j(v_j^+-v_j^-)\log(v_j^+/v_j^-)\le0.
\end{aligned}
\]

For positive a,b, (a-b)log(a/b) is nonnegative and vanishes exactly when a=b. Thus the derivative is strictly negative away from stationary states in the positive interior. A nonconstant periodic trajectory would return G to its original value despite a strictly negative integral over its period, which is impossible. Fixed inactive gates remove their two directions; the same argument applies to the active subset.

This is a direct source-specific application of established chemical reaction network mathematics. The complete network has six distinct complexes, three linkage classes and rank three, hence deficiency 6-3-3=0. Product-form and Lyapunov theory provide useful external grounding, but the decisive balance construction and dissipation calculation are explicit here. [P1, P2]

The conclusion is carefully scoped. It does not rule out inertial equilibrium resonance in a model with momentum variables, externally forced response, different rate laws, added catalytic states, a powered feedback network, or information-processing cycles. It rules out sustained autonomous concentration cycles in this particular closed detailed-balanced mass-action realization.

### What a successful biochemical extension must change

Changing the six positive constants alone cannot evade this result: the explicit detailed-balanced reference exists for all of them. A stronger model must make an additional physical resource or mechanism explicit. Examples include maintained extracellular proton/lactate gradients with balanced reservoir exchanges; fuel turnover coupled to new regulator and catalyst states; or a time-dependent powered controller. These are model changes to test, not effects already present in the source contract. A new reaction or feedback loop that still obeys detailed balance does not, on its own, remove the free-energy obstruction.

For a biological isomorphism, the useful next mapping therefore connects actual functions: which species or reservoirs carry the gradient, which regulator states retain history, which reactions implement feedback, and how work changes along a completed cycle. Recording only a successful material reset omits those possible costs. The driven ring below illustrates the distinction with tractable equations; it does not identify those missing biological components for us.

## 3. Stochastic loops exist without an equilibrium clock

For low counts, the new stochastic model is a continuous-time Markov chain. A reaction with required reactant vector alpha has propensity k times the product of falling factorial counts. All source coefficients are one, so these reduce to products of the required counts. Fixed inactive catalysts remove their paired transitions.

Within a finite communicating class Gamma, the exact stationary distribution is

\[
\pi(x)=\frac1{Z_\Gamma}\prod_i\frac{c_i^{x_i}}{x_i!},\qquad x\in\Gamma.
\]

This is the product-Poisson law conditioned on the actual reachable class. Direct cancellation of factorials and the pair balance relation gives

\[
\pi(x)q(x,y)=\pi(y)q(y,x)
\]

on every edge. Consequently stationary pair currents and stationary entropy production vanish. This is detailed balance; a reaction may still occur often, and a sample path may repeatedly revisit an old state.

For row generator Q and D=diag(pi), the matrix D^(1/2) Q D^(-1/2) is real symmetric. Hence its eigenvalues, and those of Q, are real and nonpositive. For any real instantaneous state observable f, its stationary autocovariance is

\[
C_f(t)=\sum_{k>0}a_k^2e^{-\lambda_k t},\qquad\lambda_k>0.
\]

The covariance is a nonnegative sum of decays; its stationary power spectrum is a sum of zero-centered Lorentzians. There is no nonzero-frequency resonance peak of this particular state-observable equilibrium spectrum. Transition-event counters, measurement filters, nonstationary cross-correlations or added odd-under-time-reversal variables are different observation models and are not covered by this statement.

### Executed results

All 32 declared cases passed. Across them, the complete reachable graphs contain 138 state occurrences and 288 directed edges; ten cases are single-state classes. The all-active cases retain the earlier 18-state and six-state graphs.

| All-active case | States | Spectral gap, normalized inverse time | Stationary probability of the starting state | Mean return-cycle time |
|---|---:|---:|---:|---:|
| All-one seed, rates 1/1 | 18 | 2.194080300 | 288/865 | 865/1728 ≈ 0.500579 |
| Recycling seed, rates 1/1 | 6 | 0.763932023 | 1/23 | 23/4 = 5.75 |
| All-one seed, forward (2,3,5), reverse 1 | 18 | 3.552124922 | 17280/181237 | 181237/224640 ≈ 0.806789 |
| Recycling seed, forward (2,3,5), reverse 1 | 6 | 1.499574329 | 1/1101 | 1101/20 = 55.05 |

Time is in the arbitrary units set by the declared rates; these are not seconds or biological measurements. “Return cycle” includes the initial waiting time to leave the seed and the subsequent first return. The exact identity is E[T_cycle]=1/(pi(seed) times its exit rate).

There is a useful tradeoff here: increasing the three forward rates nearly doubles the recycling chain's spectral gap, yet increases its mean return-cycle time from 5.75 to 55.05. Relaxation toward equilibrium becomes faster while return to the original seed becomes less frequent, because that seed becomes much rarer in the new equilibrium. “Faster dynamics,” “faster equilibration” and “better closure rate” are distinct performance questions.

The separate checker imports no producer. It builds graphs by set closure and dictionary transitions, verifies 1,174 exact rational balance pairs, constructs the exact positive graph-Laplacian Dirichlet form, and checks 56 one-step-successor hitting calculations. Three altered probability, generator and gap certificates were all rejected. Uniform stationary weights fail in the 22 nonsingleton cases, as do incompatible one-edge rate changes tested against the original stationary law.

## 4. Eventual return and a finite-time guarantee are different

In a finite irreducible communicating class, the chain returns to a state almost surely. That is an eventual-return statement. It does not provide a deterministic deadline.

After displacement to a noninitial state y with finite exit rate lambda_y, the probability of making no further jump during time T is

\[
P\{\text{no jump by }T\mid y\}=e^{-\lambda_yT}>0
\]

for every finite T. On that event the state has not returned. Therefore no finite deadline has certain return under this autonomous kinetic model.

The exact generator yields concrete probabilities. Starting just after the first reaction from the all-active recycling seed:

| Rates | Mean time to hit the original seed | Probability of return by normalized time 10 |
|---|---:|---:|
| All forward/reverse constants 1 | 11/2 = 5.5 | 80.8676% |
| Forward (2,3,5), reverse 1 | 55 | 32.9858% |

The source controller's exact inverse command and finite command-count guarantee require an intervention contract absent from this autonomous model. The two results are compatible because their action and timing assumptions differ. A biological implementation needs measured event probabilities, time and energetic costs in addition to stoichiometric reversibility.

## 5. A separately declared constructive comparator: a driven phase ring

After the source result, `DRIVEN_RING_DESIGN.json` froze a separate comparison. Its N phase states are not claimed to be the ten source metabolites, the three catalysts, shell services or physical dimensions. The model supplies an explicit driving force and a cycle whose path statistics can be calculated exactly.

Nearest-neighbor clockwise and anticlockwise rates are p and q. To compare different N fairly, total hopping rate and total cycle affinity are fixed:

\[
p+q=1,\qquad A=N\log(p/q),
\]

\[
p=\frac1{1+e^{-A/N}},\qquad q=\frac1{1+e^{A/N}}.
\]

We executed N=12,13,14,15,16,28 at A=0,1,10: eighteen cases. The independently checked Fourier eigenvalues are

\[
\lambda_k=p(e^{2\pi ik/N}-1)+q(e^{-2\pi ik/N}-1).
\]

For the fundamental mode, the decay rate is 1-cos(2pi/N), the angular frequency is (p-q)sin(2pi/N), and their ratio is

\[
\boxed{R(N,A)=\frac{|\operatorname{Im}\lambda_1|}{-\operatorname{Re}\lambda_1}
=\tanh\!\left(\frac{A}{2N}\right)\cot\!\left(\frac\pi N\right).}
\]

R/(2pi) is the number of periods per e-fold decay of this mode. It should not be confused with a high-quality indefinitely running collective clock. The ensemble relaxes to a stationary distribution; the complex modes are damped. The driven model sustains a directional probability current, not an undamped ensemble oscillation.

| N | R at fixed A=10 | Fundamental mode period | Entropy-production rate in normalized units |
|---:|---:|---:|---:|
| 12 | 1.470870520 | 31.88474646 | 0.328432140 |
| 13 | 1.487796656 | 36.86922785 | 0.282083800 |
| 14 | 1.501444490 | 42.25701777 | 0.244782076 |
| 15 | 1.512598506 | 48.04723334 | 0.214341825 |
| 16 | 1.521824577 | 54.23926903 | 0.189193581 |
| 28 | 1.568231465 | 159.80089403 | 0.063106161 |

At fixed positive A, R increases strictly with N>2 and approaches A/(2pi). For a=A/2, b=pi and x=1/N,

\[
\frac{d}{dx}\log(\tanh(ax)\cot(bx))
=\frac{2a}{\sinh(2ax)}-\frac{2b}{\sin(2bx)}<0,
\]

because sinh(u)>u and sin(v)<v in the relevant range. Thus this ring model does not select fourteen: fifteen has a slightly larger coherence ratio, while also having a longer period. An additional independently justified cost or mechanism would be needed to select one size. No such cost was fitted here.

The ring producer initially used mpmath's default last-digit closeness, which rejected an algebraically identical N=28,A=10 evaluation differing by 2.33e-60 at 60-digit arithmetic. We made the internal identity tolerance explicit at 1e-50, still far stricter than the frozen matrix-check tolerance 1e-9. This numerical implementation correction did not alter any formula, rate, case or result criterion at scientific precision. The independent Fourier-vector checker verified 5,322 component equations and rejected two intentionally wrong N-factor certificates.

## 6. Same observed distribution, different path arrow and entropy

The ring's stationary distribution is uniform for every affinity A:

\[
\pi_j=1/N.
\]

Thus a one-time phase histogram cannot distinguish equilibrium A=0 from a driven A>0 ring of the same size. Yet the stationary current through each edge and the dimensionless entropy-production rate are

\[
J=\frac{p-q}{N},\qquad \sigma=AJ=\frac{A}{N}\tanh\!\left(\frac{A}{2N}\right).
\]

If local detailed balance supplies a physical thermal interpretation, k_B sigma is an entropy rate and k_B T A is the dissipated work associated with one net forward cycle. Without a physical calibration these remain normalized model quantities, not measured cell energetics.

A complete clockwise loop returns the phase to its starting point. Comparing that path with its time reverse gives a likelihood ratio (p/q)^N=exp(A); its log ratio is A. The phase has closed while the reservoir has supplied free energy and absorbed entropy. The full state including that reservoir has not been shown to close. Observation records reveal this path asymmetry; observing does not create the driving force in this model.

This is a concrete route for developing the user's context/entropy/closure connection: specify the phase, environment, driving budget and retained temporal record. It supports an operational distinction, not a claim that observation makes black holes or validates a cosmological topology.

## 7. An executed observer test: time ordering reveals the hidden driving

`OBSERVER_TEST_DESIGN.json` separately froze N=14, total affinities -10,0,+10, and lags 0,0.1,1,5,10,20 before the correlation calculations. At phase j define c(j)=cos(2pi j/N), s(j)=sin(2pi j/N). Our convention is C_ab(t)=E[a(X_0)b(X_t)]; the first label is the earlier observable. Let gamma=1-cos(2pi/N) and omega=(p-q)sin(2pi/N). Conditional expectations of the Fourier mode give

\[
C_{cc}(t)=C_{ss}(t)=\frac12 e^{-\gamma t}\cos(\omega t),
\]

\[
C_{cs}(t)=-C_{sc}(t)=\frac12 e^{-\gamma t}\sin(\omega t).
\]

Therefore the ordered asymmetry is

\[
\boxed{C_{cs}(t)-C_{sc}(t)=e^{-\gamma t}\sin(\omega t).}
\]

Reversing the drive, A to -A, reverses omega and the ordered asymmetry. It leaves each stationary marginal and each scalar autocorrelation unchanged. The scalar autocorrelation still distinguishes the magnitude of a nonzero drive from zero in this model; it is specifically blind to the direction. Taking the same observable twice gives zero antisymmetric correlation even with nonzero driving, so a null result from an uninformative observer does not establish equilibrium.

| Affinity | One-time phase distribution | C_cc at each lag versus reversed drive | Ordered asymmetry at t=1 |
|---:|---|---|---:|
| -10 | Uniform, 1/14 per state | Identical to +10 | -0.1341747801 |
| 0 | Uniform, 1/14 per state | Pure exponential decay | 0 |
| +10 | Uniform, 1/14 per state | Identical to -10 | +0.1341747801 |

The short-time normalized asymmetry is

\[
\chi=\lim_{t\to0}\frac{C_{cs}(t)-C_{sc}(t)}{2\sqrt{[C_{cc}(0)-C_{cc}(t)][C_{ss}(0)-C_{ss}(t)]}}
=\frac{\omega}{\gamma}.
\]

For this known uniform ring, the driving can be reconstructed exactly:

\[
A=2N\operatorname{artanh}[\chi\tan(\pi/N)].
\]

At A=+10, chi=1.501444489842; at A=-10, it has the opposite sign. Without assuming a uniform ring, a proven finite-state stationary Markov bound still gives max_cycle |A_cycle| >= 2pi |chi|. Applied to these exact model observations, the lower bound is 9.433853958120. This bounds a maximum cycle affinity, not an entropy-production rate or every individual pathway's cost. Physical interpretation as thermodynamic force requires the usual local-detailed-balance modeling assumptions. [P6]

The analytic producer uses 60-digit arithmetic. Its separate checker imports no producer and calculates the actual transition matrices exp(Q t), then the two observable correlations and generator slopes. All 18 matrices and 108 correlation comparisons passed; the largest absolute discrepancy was 7.22e-16. Wrong-sign and false-zero certificates were rejected.

This operationalizes a limited observer statement: retaining two appropriately chosen values and their temporal order exposes path asymmetry that a state histogram loses. It does not show that observing changes the trajectory, creates the force, or establishes a causal mechanism from correlation alone. General hidden dynamics and measurement distortions can require different inference methods. The formulas and inferred bounds here concern the explicitly stated finite Markov model.

## 8. What the external studies add

- **Anderson, Craciun and Kurtz** prove product-form stationary distributions under complex balance and discuss detailed balance/reversibility. Their machinery anchors the finite mass-action calculation; this is established mathematics applied to the pinned source, not a new product-Poisson theorem. [P1]
- **Anderson, Craciun, Gopalkrishnan and Wiuf** connect stochastic stationary distributions to the established deterministic Lyapunov function. This supports treating the stochastic and deterministic findings as compatible descriptions with different variables. [P2]
- **Marsland, Cui and Horowitz**, including an MIT Physics of Living Systems affiliation, study biochemical oscillator precision, energy supply and internal states. They distinguish emergent collective oscillations from cycles hard-wired into a model. This is more directly relevant to the missing ControllerGate kinetic bridge than a resemblance in component counts alone. [P3]
- **Barato and Seifert** proposed the affinity/topology coherence bound in 2017, then supported by numerical evidence. **Ohga, Ito and Kolchinsky** proved the relevant bound in 2023 for finite-state stationary Markov jump systems, including all modes rather than only the slowest mode. We therefore update the historical status rather than leaving the conjecture unresolved. Their cross-correlation theorem also grounds the observer inference above; the uniform ring saturates their tighter bound. This does not establish a bound for arbitrary memory-bearing dynamics or physical models with odd time-reversal variables. [P4, P6]
- **Cao, Wang, Ouyang and Tu** study energy consumption and phase diffusion in biochemical oscillator models and discuss ATP-powered cycles. Their result supplies a substantive external direction for adding an explicit power source and testing precision. It does not empirically confirm this source network or TORUS. [P5]

## 9. Honest publication judgment and simple breakdown

This lane supplies a useful mechanism-level appendix to the integrated methods paper. It shows exactly why commanded reversible closures do not automatically become autonomous physical oscillators, and which added assumptions could be meaningful. The deeper opportunity is an intervention model with measured kinetics, environment and cost, plus a falsifiable architecture-specific performance advantage. Those data and comparisons are still missing.

1. **The closed source network can revisit states without acting as a coherent clock.** Its declared mass-action realization has detailed balance and no sustained positive-interior concentration cycle.
2. **Fast reaction rates need not make return easier.** In the recycling example, faster equilibrium relaxation coincides with a much longer mean return to the original seed.
3. **Eventual return is not a guaranteed deadline.** The stochastic model has positive no-jump tails at every finite time.
4. **A powered phase ring is a constructive different model.** It has directional current and damped oscillatory modes, with an explicit cost.
5. **One-time state observations can hide the driving.** Uniform phase histograms coexist with different currents and entropy rates. The executed two-observable test reveals its direction and, under stated assumptions, bounds its strength.
6. **Fourteen is not selected by this ring calculation.** At the same total driving and hopping rate, fifteen has slightly greater mode coherence and a slower period.
7. **This identifies a concrete missing bridge, not a rejection of every TORUS resonance concept.** Mechanisms, environments and observation boundaries must be specified before their predictions can be compared.

## Primary references

**P1.** Anderson, Craciun and Kurtz, *Product-form stationary distributions for deficiency zero chemical reaction networks*, Bull. Math. Biol. 72, 1947–1970 (2010), DOI 10.1007/s11538-010-9517-4. https://arxiv.org/html/0803.3042v4 , especially section4 and section4.2.

**P2.** Anderson, Craciun, Gopalkrishnan and Wiuf, *Lyapunov functions, stationary distributions, and non-equilibrium potential for chemical reaction networks*. https://arxiv.org/abs/1410.4820 .

**P3.** Marsland, Cui and Horowitz, *The thermodynamic uncertainty relation in biochemical oscillations*, J. R. Soc. Interface16,20190098 (2019), DOI10.1098/rsif.2019.0098. https://pmc.ncbi.nlm.nih.gov/articles/PMC6544898/ .

**P4.** Barato and Seifert, *Coherence of biochemical oscillations is bounded by driving force and network topology*, Phys. Rev. E95,062409 (2017), DOI10.1103/PhysRevE.95.062409. https://journals.aps.org/pre/abstract/10.1103/PhysRevE.95.062409 . The affinity/topology spectral bound was conjectural in this 2017 source; see P6 for its later proof.

**P5.** Cao, Wang, Ouyang and Tu, *The free-energy cost of accurate biochemical oscillations*, Nature Physics11,772–778 (2015), DOI10.1038/nphys3412. https://www.nature.com/articles/nphys3412 .

**P6.** Ohga, Ito and Kolchinsky, *Thermodynamic Bound on the Asymmetry of Cross-Correlations*, Phys. Rev. Lett.131,077101 (2023), DOI10.1103/PhysRevLett.131.077101. https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.131.077101 ; author full text: https://artemyk.github.io/assets/pdf/papers/Ohga_Ito_Kolchinsky_2023_ThermodynamicBoundOnTheAsymmetryOfCrossCorrelations.pdf . Equations2–3 define and bound the short-time normalized cross-correlation asymmetry; equation10 and Application1 prove the previous affinity/topology coherence conjecture. A separate entropy-production-rate conjecture discussed in that paper is not claimed solved there.
