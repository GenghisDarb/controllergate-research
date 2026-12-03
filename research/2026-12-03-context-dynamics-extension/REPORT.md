# TORUS, TLD and ControllerGate: context, timing and testable limits

**Third continuation pass — 3 December 2026 UTC / 2 December in Las Vegas**

Prepared for Brad by Halcyon. Source baseline: `37ab526faec9c1f16c2b1203f6b2f5ffa8a57668`. This report continues the completed observer/restoration pass. Earlier frozen results remain preserved. The technical reports, code, exact certificates and independent checks accompany this report.

## Assessment

This pass strengthens the case for one integrated methods white paper. ControllerGate now has a constructive answer when exact diagnosis is impossible, an optimal resource-dependent policy, a precise treatment of changing contexts, and a record contract that separates observed evidence from supplied assumptions. The resonance investigation identifies the specific physical ingredients missing from the closed reaction model and supplies a separately declared driven comparator. The candidate gravitational completion now makes a quantitative prediction that can fail an existing measurement.

The strongest defensible result concerns **learning through interventions while restoring material, with an explicit account of what was learned and which context it describes**. That is an implemented and checked technical contribution to the project. A major field-wide discovery, a unique fourteen-layer architecture and independent biological predictive superiority remain unestablished. Publishing the verified methods together is more justified than presenting each established mathematical tool as a separate discovery.

This was a targeted extension of the unresolved boundaries identified in the previous corpus sweep. It was not a claim to reread every archive or repeat every historical notebook again. The earlier chronology, ghost-constant corrections, Notebook 25 interpretation and later closure repairs remain linked through the research index.

## 1. The model and its functional interpretation

The pinned source has ten compartment-qualified material coordinates and three reversible reaction pairs: LDH, monocarboxylate transport and GAPDH. Six directed commands implement the pairs and their inverses. A command succeeds when its catalyst permission is active and its input resources are available; otherwise it changes no material. The three permission bits are ordered **LDH / MCT / GAPDH** throughout this report.

The project’s functional interpretation remains ten engine coordinates, one coupling/commit boundary and three shell services: propose an action, reconcile availability and resources, and certify the source transition. The three catalyst permissions are a separate role. This pass gives the coupling and certification functions more precise duties without asserting that every occurrence of the number three is the same triad.

The original recycling seed contains two pyruvate, one NAD+, two GA3P and two phosphate tokens. The other six coordinates start at zero. The all-one seed contains one token of every coordinate. Whenever a prepared seed is used, its added proton and lactate are explicitly declared. Returning to a prepared state does not reverse the cost of that external preparation.

The main controller study assumes known commands, correct PASS/BLOCK records and fixed permissions throughout each experiment. Later sections deliberately change those assumptions rather than silently carrying the original guarantee into a different system.

## 2. A completed repair for incomplete observability

The earlier result established that the recycling inventory cannot identify every raw catalyst mask. This pass asks for the strongest answer that the allowed experiments can support. Two masks belong to the same behavioral class if every finite allowed command sequence produces the same observed status sequence from the starting inventory.

No adaptive controller can distinguish two masks in the same class: identical histories cause it to choose the same next command, whose observed result remains identical. Conversely, different classes have distinguishing experiments. Under the fixed-permission inverse contract, successful commands can be undone in reverse order while their records remain available. Thus distinguishing experiments can be combined without permanently changing the material.

This proves a conditional completeness result: **a context property is exactly learnable with material restoration if and only if it is constant within those behavioral classes**. The result identifies the information boundary and supplies a constructive way to reach it. Equivalence and adaptive distinguishing experiments are established topics in automata learning [P1]; the new project result is their exact integration with this resource-constrained restoring interface.

The implemented optimal recycling policy returns these classes:

| Certified class | What has been established | Primitive commands |
|---|---|---:|
| {000, 010, 100, 110} | GAPDH inactive; the remaining distinction is inaccessible from this seed | 1 |
| {001, 011} | GAPDH active and LDH inactive; transport remains unresolved | 3 |
| {101} | LDH and GAPDH active, transport inactive | 7 |
| {111} | All three active | 8 |

It begins with GAPDH. If that succeeds it tries LDH. If both succeed it uses GAPDH again, which produces the proton needed alongside the lactate for an informative transport probe. It then reverses the successful changes. Every branch returns the initial material exactly. No external material is added.

Eight commands are optimal in the worst case. Distinguishing 101 from 111 requires an informative transport event. Producing the required lactate and proton from this inventory requires three successful preparation events. A successful transport event then leaves four uncancelled forward reaction events: one LDH, one transport and two GAPDH. Independence of the three reaction-pair columns requires at least four cancelling inverse events. The bound is 3 + 1 + 4 = 8, and the policy attains it. An independent exact solver also establishes the optimum over all policies built from the six allowed primitive commands.

With one proton and one lactate added before the experiment, all eight raw masks become distinguishable and the optimal worst case becomes six commands. The environment changes what can be learned even though the list of named coordinates stays the same.

### An exact information limit with an explicit prior

Under a uniform distribution over the eight masks, the four class probabilities are 1/2, 1/4, 1/8 and 1/8. Therefore:

**H(class) = 1.75 bits; H(mask given class) = 1.25 bits.**

The initial mask uncertainty is three bits. The controller reaches the full 1.75-bit information ceiling available through this preparation and interface. The prepared seed exposes all three bits. These are Shannon-information calculations under an assumed distribution, not measured heat, gravitational entropy or universal TORUS constants.

The result is a precise operational version of observer dependence: an observer can determine a class of possible contexts, and resources or interventions can refine that class. It does not imply that observing makes the underlying physical states identical.

Evidence: `context_contract_lane/REPORT.md`, `RESULTS.json`, `PAIRWISE_CERTIFICATES.json` and `INDEPENDENT_VERIFICATION.json`.

## 3. The Trust repair distinguishes uncertainty from contradiction

The previous short policy assumed that only masks 000 and 111 were possible. When evaluated on all eight masks over two seeds, it gave twelve wrong raw answers while every one of the sixteen runs restored material. The new auditor replays those unchanged traces against the full eight-mask domain.

It finds **sixteen unsupported claims of an exact singleton**. Twelve happen to be wrong; four happen to name the true mask. However, all sixteen traces also remain compatible with at least one mask admitted by the supplied prior. Consequently, none of those short traces proves that the prior is false. Their correct prior status is **undetermined**.

That distinction prevents a new overclaim while repairing the old one. Knowing the simulator’s planted truth is not the same as detecting a prior violation from the observations available to the controller.

The completed recycling classifier does provide stronger evidence. It refutes prior membership for actual masks 001, 011 and 101, establishes membership within the declared model for 111, and leaves the four-member class undetermined. The other three out-of-prior masks are indistinguishable from 000 under this interface. No clever inference can extract a distinction that the allowed experiments never reveal.

The executable record now separates full-domain compatible contexts, identified class, raw-mask uniqueness, material restoration, supplied prior, prior status, and model-completeness assumptions. Given compatible set B and supplied prior P, membership is entailed when B is contained in P, refuted when the sets are disjoint, and otherwise undetermined. Restoration is checked under the declared transition model; it is not promoted into proof that the physical model is complete.

This gives the Trust work a concrete implementation principle: preserve the strongest supported answer and the assumptions still needed to strengthen it. A successful cycle alone cannot certify its explanation.

## 4. Changing contexts create a real restoration obstruction

The source contains a separate material marker for each reaction pair: negative pyruvate for LDH, extracellular lactate for transport, and BPG13 for GAPDH. A forward reaction changes its own marker by one and leaves the other two unchanged. Its inverse cancels that change.

If the gate is permanently disabled immediately after its first successful action, its changed marker is stranded. The remaining commands cannot change it. Therefore **no alternative sequence within this source model can restore the original material**, regardless of memory, search effort or retry count.

All 28 eligible first-success/disable cases across the two original seeds were enumerated. Their complete post-fault reachable sets contain 69 state occurrences and 96 enabled edges; none returns to its original material. This supports an exact source-specific obstruction, stronger than showing that one chosen rollback sequence fails.

The constructive repair requires a real coordination contract. A reservation across a probe and its inverse defers changes to that permission until the pair finishes. A reservation across the whole experiment defers all permission changes until the diagnostic run finishes. The implemented modes are untimed logical reservations, not clock-expiring leases or mechanisms that physically prevent an enzyme from degrading.

| Context-update policy | Declared schedule cases | Material restored | One common acquired snapshot guaranteed |
|---|---:|---:|---|
| Immediate changes | 352 | 316 | No |
| Reservation for each pair | 352 | 352 | No |
| Reservation for the whole experiment | 352 | 352 | Yes, until release |

The cases are two resource-ready seeds, eight masks and 22 no-change/single-toggle schedules. They are exhaustive schedules in a finite model, not measured success probabilities. The comparison uses accurate status records to isolate context change from the previous record-corruption problem.

After a whole-experiment reservation releases, pending changes can take effect. The correct diagnosis then describes the **acquired epoch**. Relabeling it as the current state would be an error. A physical loss that bypasses the update authority still breaks the restoration guarantee; an executed control demonstrates this.

### Local closure can coexist with a globally misleading interpretation

A separate, preserved two-change witness starts in context 001. The LDH pair observes zero and returns its material. Before the remaining observations complete, contexts change through 101 to 100. Transport and GAPDH are observed as zero. The combined readout is therefore **000**, although the actual global sequence was **001 → 101 → 100** and never contained 000.

Every local material pair closed. Every individual observation was valid when taken. Their assembled tuple nevertheless did not describe one simultaneous global state. This directly substantiates a distinction between local closure, observation history and closure of a global interpretation.

An independently replayed companion, developed during cross-review, makes the example stronger: start at 110 and change through 010 to 011. Each of the three queried gates is active during its own probe/inverse pair. **All six commands succeed and every pair materially returns, yet the combined reading is 111, which never existed globally.** This explicitly post-review example is preserved separately from the frozen primary enumeration. The earlier all-blocked example and its history remain available.

The first illustrative witness used an event boundary at which the relevant gate was already reserved. Its assertion failed because the implementation correctly deferred that change. The original script and failed assertion were retained. The corrected witness changes an already-read gate and a still-unread gate. Primary single-toggle tests were unchanged, and a correction record documents cause, repair and detection.

The class-identification theorem in section 2 still needs one fixed context throughout the run. A reservation around each local pair is insufficient. A common reservation spanning the complete experiment supplies the missing premise. The previous noisy-record policy can likewise compose with that premise, but this pass has not run a new combined noisy/dynamic benchmark or included reservation overhead in its command count.

Concurrency and snapshot correctness are established subjects [P2]. The project contribution is the exact reaction-model obstruction, checked repair and diagnosis semantics, not the invention of transaction isolation.

Evidence: `changing_context_lane/REPORT.md`, complete schedule histories, no-go certificates, witnesses and independent verification.

## 5. A kinetic test identifies what the closed model is missing

The earlier token controller schedules successful actions and their inverses. A material loop in that model does not by itself imply an autonomous biological oscillator. This pass adds a separately declared mass-action kinetic realization of the same three reversible pairs, with positive forward/reverse rates and fixed gates.

The three independent reaction extents produce an exact restriction: for every choice of positive rate constants, a positive concentration reference can balance each active pair. If r denotes a pair’s forward/reverse rate ratio, choose pyruvate = 1/r_LDH, extracellular lactate = r_MCT and BPG13 = r_GAPDH, with the other reference concentrations one. These three choices independently meet the three balance equations.

The associated relative free-energy function has derivative

**dG/dt = −Σ (v_forward − v_reverse) log(v_forward / v_reverse) ≤ 0.**

Each term is nonpositive. Away from equilibrium, the derivative is strictly negative in the positive interior. Hence this closed realization has **no sustained nonconstant interior periodic orbit**. Altering constant rate ratios alone does not create a nonzero cycle driving force in these three independent pairs.

The discrete stochastic calculation independently confirms detailed balance for 32 declared cases: two seeds, eight masks and two rate sets. It checks 138 state occurrences, 288 directed edges, product-form stationary weights, real nonpositive generator spectra and zero stationary entropy production. Standard chemical-reaction-network results supply the relevant prior art [P3]. These are model-specific applications of established mathematics.

This identifies a concrete missing physical bridge. An autonomous driven process requires explicit energy exchange and appropriate dynamics, such as maintained chemical potentials with a suitable cycle, externally driven control, or additional regulated pathways. Merely assigning faster rate constants to this closed realization cannot supply that missing driving.

The declared rate comparison also separates different meanings of improvement. For the all-active recycling model, raising forward rates from (1, 1, 1) to (2, 3, 5) while keeping reverse rates at one raises the equilibration spectral gap from 0.7639 to 1.4996. Yet mean return after the first departure increases from 5.5 to 55 normalized time units, and return probability by time ten falls from 80.8676% to 32.9858%. The modified dynamics settle toward their stationary distribution faster while that distribution makes the starting state much rarer. This is a change of relative rates, not uniform acceleration of every reaction.

The stochastic timing also changes the guarantee. With finite exponential waiting times, a nontrivial return event has a positive probability of not occurring before any chosen finite deadline. Eventual return with probability one in a finite irreducible class does not become a deterministic deadline guarantee. The earlier exact command counts remain valid in their untimed control contract.

This result addresses this particular autonomous kinetic realization. It leaves structural compatibility, externally forced response, transient behavior and other TORUS uses of “resonance” to their own definitions and tests.

## 6. A driven example makes the time-ordering connection measurable

Following the closed-model result, a separately frozen follow-up studies a uniform ring of N phase states with clockwise rate p and counterclockwise rate q. It explicitly supplies a total cycle affinity A = N log(p/q), representing non-equilibrium driving. The total hopping rate p + q is held at one. This is an illustrative phase process, not an undeclared replacement for the biochemical model.

At stationarity every phase has probability 1/N, for equilibrium, clockwise-driven and counterclockwise-driven cases alike. A snapshot histogram therefore cannot reveal whether current flows or which way it flows. The stationary current and entropy production do distinguish them: current is (p − q)/N, and entropy production in k_B units is that current multiplied by A.

Two observables, c = cos(phase) and s = sin(phase), expose information the histogram misses. For decay rate d and signed angular frequency w, the single-observable autocorrelation is 0.5 exp(−dt) cos(wt), which is unchanged when the direction reverses. The difference between the two time-ordered cross-correlations is exp(−dt) sin(wt), which changes sign. The separate observer follow-up compares these expressions with actual transition-matrix calculations.

The observer follow-up checks N = 14 with affinities −10, 0 and +10 at six declared time lags: 18 actual matrix exponentials and 108 independently checked correlation entries. The maximum discrepancy from the analytic formulas is 7.22 × 10^−16. At lag one, opposite drives have the same single-observable autocorrelation but ordered asymmetries −0.134174780 and +0.134174780.

The relevance is precise: **static occupancy, a single autocorrelation and an ordered pair of observations support different claims about the same dynamics**. A passive observer reads an already driven process in this example; the act of observation does not supply the energy or create its direction.

The short-time normalized asymmetry has magnitude 1.50144449. In the known uniform-ring model its inverse formula reconstructs the input affinity magnitude ten. More generally, the established bound implies that at least one cycle has absolute affinity of at least 2π times that asymmetry, here 9.433853958. This is a noiseless synthetic demonstration of an existing inference relation, not a fitted biological energy budget or an estimate of entropy-production rate from arbitrary observations.

![Synthetic observer comparison: opposite driving directions overlap in one autocorrelation and separate in ordered cross-correlations.](figures/observer_time_order.svg)

Ohga, Ito and Kolchinsky’s 2023 primary paper proves a relation between normalized cross-correlation asymmetry and cycle affinity for finite-state Markov jump systems. It also proves the affinity/topology oscillation bound that Barato and Seifert conjectured in 2017 [P4, P5]. The later proof must be retained when summarizing that history. This is an established external bridge for the proposed observable, not a new universal theorem established by this pass. Marsland, Cui and Horowitz’s biochemical-clock work likewise relates precision to free-energy driving and internal states [P6].

## 7. The new fair comparison does not select fourteen

The ring calculation includes N = 12, 13, 14, 15, 16 and 28, with total cycle affinity A = 0, 1 or 10 and the same total hopping rate. Holding total affinity fixed avoids giving a larger ring a larger energy budget merely because it has more steps.

Its exact coherence ratio is:

**R_N = tanh(A / 2N) cot(π / N).**

This is angular frequency divided by decay rate. The number of oscillation periods per exponential decay time is R_N / 2π; it must not be mislabeled as R_N itself. At A = 10, R_14 = 1.50144449 and R_15 = 1.51259851. Fifteen is slightly higher. For every positive fixed affinity, this expression increases with N > 2 and approaches A / 2π; there is no special maximum at fourteen. Increasing N also slows the oscillation under this rate normalization.

All finite nonstationary modes decay. The model has persistent stationary probability current and damped correlations, not an undamped ensemble limit cycle. Its N labels phase states; it has no established one-to-one mapping to TLD functional dimensions. This comparison therefore fails as a fourteen-selection mechanism, but it does not substitute for Notebook 25’s different values/uncertainties recurrence or erase that notebook’s historical purpose.

## 8. The scalar completion now faces an observational constraint

The previous pass proposed the conventional candidate action with curvature term (M² + 2γ_c χ)R/2, canonical scalar kinetic energy and potential m²χ²/2. This pass derives its static weak-field consequences around a flat χ = 0 background, with minimal matter coupling, positive M² and decaying boundary conditions. There is no added screening mechanism.

Writing b = γ_c/M gives kinetic normalization Z = 1 + 6b², inverse range squared μ² = m²/Z, and scalar potential amplitude a = 2b²/(1 + 6b²). The temporal and spatial gravitational potentials carry factors 1 + a exp(−μr) and 1 − a exp(−μr). In the long-range regime:

**γ_PPN = (1 + 4b²) / (1 + 8b²).**

The scalar coupling γ_c and measured post-Newtonian parameter γ_PPN are different quantities. The extra force fraction is a(1 + μr) exp(−μr), which differs from the potential fraction. Independent trace, metric-tensor, source-flux and Brans–Dicke calculations agree with the result and with the general primary scalar–tensor expressions [P7].

The original Cassini result reports γ_PPN − 1 = (2.1 ± 2.3) × 10^−5 [P8]. Using the published lower two-error-bar endpoint gives γ_PPN ≥ 0.999975. Therefore:

**4b²/(1 + 8b²) ≤ 1/40000 → b² ≤ 1/159992 → |b| ≤ 0.002500062502…**

This bound applies to an unscreened scalar long range across the experimental region. A coupling 0.003 fails that comparison; 0.001 is inside the interval. An illustrative 0.2 coupling fails if it is also long range. The earlier dimensionless candidate did not specify a physical mass scale, so that condition cannot be silently assigned to it.

The calculation compares a theoretical prediction with a published interval; it does not fit raw Cassini data. The 32-point finite-range grid is a local response calculation. A finite-range experimental prediction requires the actual propagation geometry and mass calibration. No single arbitrary radius is used to claim that fit.

The response is unchanged under b → −b, and one local ratio constrains only a exp(−μr). Three exact examples with different amplitudes and ranges reproduce the same local ratio. Thus even the new observable has an explicit identification limit. The candidate now has a constrained physical regime; it still has free parameters and no established derivation from the TLD layer structure.

Evidence: `weak_field_lane/REPORT.md`, `RESULTS.json`, `INDEPENDENT_REVIEW.md` and its executable verifier.

## 9. Publication decision

**One integrated methods white paper is justified by the completed technical core.** A suitable working title is *Resource-aware restoring diagnosis: maximal observable context, changing environments and evidence contracts*. The central problem is learning as much as an intervention interface allows while returning material and preserving a truthful account of what was learned.

Its substantive contribution is the combined structure: exact resource eligibility and optimal restoring policies from the preceding passes; maximal class diagnosis and its achieved information ceiling; bounded record-error policies; an exact obstruction when return paths disappear; local-versus-global context witnesses; and executable evidence records with independent certificate checks. This combination is relevant to reversible diagnostics, controlled experiments and stateful software agents because each addresses a different way an apparently successful intervention can be misinterpreted.

The new kinetic analysis gives the paper an especially useful boundary: logical reversibility alone does not establish autonomous physical recurrence, a bounded return time or thermodynamic neutrality. The ring and gravitational calculations are appropriate technical supplements or separate scoped notes. They do not presently justify standalone claims of new thermodynamics or a new gravitational law.

The strongest missing evidence for a broader claim is now specific: a demonstrated advantage on a realistic external task against an equally informed alternative; calibrated kinetic or biological validation of the proposed functional mapping; and a theory-fixed prediction that distinguishes the fourteen-layer architecture. The current generic interpreter still matches the source transitions. Functional resemblance remains a worthwhile hypothesis, with no measured predictive advantage established by these calculations.

The assessment is therefore stronger about what the controller can do, sharper about the assumptions needed for closure, and more restrictive about which physical claims survive. Progress includes exact impossibility and non-identifiability results. Continuing analysis cannot force a unique answer where the chosen interface provably cannot supply one.

## 10. Verification, corrections and continuity

Independent implementations checked the controller’s 18,360 belief certificates, 77,130 feasible branches, 221,184 context transitions and 24 complete policy traces. The changing-context verifier checked 1,056 schedule cases and 6,336 primitive steps, plus complete no-go closures and targeted epoch witnesses. The kinetic checker validated 32 saved cases with 1,174 exact rational balance checks. The scalar review checked 23 named symbolic/schema conditions, every saved numerical row and six deliberate corruptions.

These counts describe exact finite calculations and software checks, not independent physical experiments. Separate implementations in the same research session provide useful error detection but are not external replication. Pairwise cross-reviews check the scope where the controller, reservation and evidence claims are combined.

The source/specification/result identities and failed witness are preserved. The independent weak-field review supplies two previously implicit checks, trace elimination and point-source normalization, without changing the candidate or its saved results. The ring and time-ordering analyses are explicitly marked follow-ups to the closed-kinetic result. Such disclosed development is compatible with exploratory research; it must not be relabeled as an advance prediction after seeing the result.

The evidence package adds current entry points and claim records to the existing research branch. It does not merge a production release. The saved code and proof files allow another reviewer to inspect each claim without trusting the narrative or reconstructing the chat.

## 11. Simple final breakdown

| What we learned | What is established now |
|---|---|
| Incomplete observation need not force a guess | The controller returns the most informative justified class and restores material; eight commands suffice and are optimal for the recycling seed |
| Resources change what can be known | Accessible context information is 1.75 of three bits under the stated uniform prior; declared preparation makes all three bits accessible |
| A successful cycle does not prove its explanation | New records distinguish unsupported certainty, an actually refuted prior and an unresolved prior |
| Closure depends on the level and time being claimed | Local material cycles can all close while their combined context never existed globally |
| The return path needs a real guarantee | Permanent gate loss can make restoration mathematically impossible; scoped reservations repair controlled permission changes |
| Resonance needs specified dynamics | The closed mass-action source cannot sustain an interior periodic orbit; a separately driven ring has current and measurable time-order asymmetry |
| Fourteen is not selected by this new mechanism | The fair ring comparison slightly favors fifteen on coherence and has no special fourteen maximum |
| The candidate gravity model is testable | Its unscreened long-range coupling obeys the stated Cassini interval only below about 0.0025 |
| What deserves publication | One substantial, reproducible methods white paper; no demonstrated unified-physics or whole-cell breakthrough yet |

## Primary references and precise uses

**P1.** Vaandrager, Garhewal, Rot and Wißmann, *A New Approach for Active Automata Learning Based on Apartness*, TACAS 2022. Established active-learning/distinguishability context; no benchmark superiority claimed. https://arxiv.org/abs/2107.05419

**P2.** Herlihy and Wing, *Linearizability: A Correctness Condition for Concurrent Objects*, TOPLAS 12(3), 1990. Established concurrency correctness and operation-epoch context. https://www.cs.cmu.edu/~wing/publications/HerlihyWing90.pdf

**P3.** Anderson, Craciun and Kurtz, *Product-Form Stationary Distributions for Deficiency Zero Chemical Reaction Networks*, Bulletin of Mathematical Biology, 2010. Prior art for the stochastic stationary-distribution analysis. DOI 10.1007/s11538-010-9517-4. https://arxiv.org/abs/0803.3042

**P4.** Ohga, Ito and Kolchinsky, *Thermodynamic Bound on the Asymmetry of Cross-Correlations*, Physical Review Letters 131, 077101, 2023. Established finite-state correlation-asymmetry and oscillation bounds. https://doi.org/10.1103/PhysRevLett.131.077101

**P5.** Barato and Seifert, *Coherence of Biochemical Oscillations is Bounded by Driving Force and Network Topology*, Physical Review E 95, 062409, 2017. Historical ring/coherence result and conjecture, read with its later proof in P4. https://arxiv.org/abs/1701.05848

**P6.** Marsland, Cui and Horowitz, *The Thermodynamic Uncertainty Relation in Biochemical Oscillations*, Journal of the Royal Society Interface 16, 20190098, 2019. External mechanism linking clock precision, internal states and free-energy driving. https://arxiv.org/abs/1901.00548

**P7.** Zhang, Wang and Niu, *Constraining the attractive fifth force in the general free scalar–tensor gravity with solar system experiments*, EPJC 84, 381, 2024. Action normalization, metric potentials and published comparison endpoint. https://doi.org/10.1140/epjc/s10052-024-12723-8

**P8.** Bertotti, Iess and Tortora, *A test of general relativity using radio links with the Cassini spacecraft*, Nature 425, 374–376, 2003. Original reported measurement. https://pubmed.ncbi.nlm.nih.gov/14508481/
