# TORUS / TLD / ControllerGate: the next evidence pass

**Restoring diagnosis, observer history, contextual assumptions and later field repairs**  
Prepared for Brad by Halcyon • 2 December 2026 • Continuation of the preserved deep reassessment

## 1. Where this pass leaves the work

This pass strengthens a concrete part of the project: an observer can learn about a system while returning its material state to its starting point, and a controller can use context and carefully placed decision boundaries to make that process possible, cheaper and more reliable. We have proofs, exhaustive finite calculations, separate verification implementations and failure witnesses for those claims.

The strongest executed improvement is a restoring diagnosis policy that tolerates one corrupted status bit in **eight commands instead of twelve** in the three-gate model. A second result shows exactly when valid prior knowledge lets an initially resource-limited system produce the material needed to diagnose itself, then undo those changes. A third distinguishes the measurements needed for a snapshot from those needed to track a known intervention history.

The physics continuation also advanced. We followed actual later source material, recovered a numerical table that disagrees with its accompanying code, and supplied explicit repairs for a cyclic action ladder and a curvature-coupled scalar equation. Some intended structures survive in mathematically consistent forms. Their consistency does not yet select fourteen layers or establish a new law of nature.

The appropriate publication target is **one integrated methods white paper**, with the physics repairs as a separate technical appendix or development note. We have not established that these results are a major new discovery relative to all existing literature. Claiming that now would outrun both the experiments and the novelty review. The new work is substantial because it answers explicit questions and changes what the controller can guarantee; it is not a list of numerical coincidences.

## 2. What was carried forward correctly

The baseline is research branch commit `b215e7a84c70ee08abfa90cece57a004a1d5ea56`; the scientific source package it preserves is at `21c6bbb8dcb4769e7002ec68d7b72f549474dacf`. This pass leaves the earlier frozen results intact and adds scoped extensions. It does not repeat the entire earlier archive survey or claim that every unresolved historical artifact was recovered anew.

The later functional interpretation remains explicit:

| Project role | Meaning in the pinned ControllerGate specification |
|---|---|
| Ten-part engine | Ten compartment-qualified metabolite inventory coordinates |
| One coupling boundary | One atomic commit boundary |
| Three shell services | Propose an action, reconcile resources and permissions, certify the source transition |
| Three catalyst assertions | Separate contextual permissions for the three reversible reaction pairs |

This is a legitimate functional 10/1/3 interpretation. Catalyst assertions, observer sensors and shell services are different kinds of objects even when a particular count happens to be three. The tests ask what the specified transitions, observations and controls actually imply. They do not identify a software role count with physical spacetime dimension.

The source is an untimed integer-token model of LDH, monocarboxylate transport and GAPDH reaction pairs. Its catalyst assertions remain fixed during a run. A successful command applies a declared stoichiometric change; a blocked command leaves material unchanged. Exact reverse commands exist. Those assumptions permit strong mathematical results, but do not include biochemical kinetics, thermodynamic cost, hidden pathways or a living-cell intervention apparatus.

## 3. Advance one: context can unlock a previously impossible restoring experiment

The earlier resource-preparation result considered all eight possible settings of three independent catalyst bits. This pass asks the more precise question: what changes when some contextual information is already known?

We examined **all 255 nonempty subsets** of the eight contexts for each original seed, giving 510 initial diagnosis problems. A successful policy must identify the initial fixed catalyst setting and finish at exactly the initial material inventory. It may use only command identities and correct PASS/BLOCK records, with no extra inventory sensor.

| Starting material | Context sets permitting guaranteed restoring diagnosis | Context sets that cannot be distinguished |
|---|---:|---:|
| One of every metabolite | 255 | 0 |
| Original recycling seed | 59 | 196 |

The impossibility conclusions are exact for this model. The search computes a complete least fixed point and checks losing successor traps; it does not infer impossibility from a failed heuristic or an arbitrary search-depth cutoff. Full details and machine-checkable certificates are in `diagnosis_lane/`.

### The general reason

Two contexts are equivalent from a given seed if every finite sequence of allowed commands produces the same status sequence. No adaptive observer can distinguish such contexts under that observation contract.

Conversely, exact reversal supplies a useful reset lemma: record the successful commands, then execute their inverses in reverse order. Every inverse succeeds because the context is fixed and later changes are being undone in reverse. This restores the seed while retaining the information learned during the probe.

For a finite set of contexts, pairwise distinguishability is therefore sufficient as well as necessary for restoring identification. Choose a word distinguishing two surviving contexts, observe it, eliminate at least one, reset material, and repeat. Each round removes a candidate; the finite process ends with one candidate and restored material.

The recycling seed partitions the eight masks into four behavioral classes, of sizes 4, 2, 1 and 1. A distinguishable prior may choose at most one member from each class. Its exact count is therefore `(4+1)(2+1)(1+1)(1+1)-1 = 59`; the other `255-59 = 196` fail. The number 196 happens to equal 14 squared, but its complete explanation here is this context-class calculation. The other seed produces zero failures. It is not an independent dimensional selection.

### A useful internal preparation sequence

Write masks in LDH / transport / GAPDH order. Suppose independent evidence establishes LDH and GAPDH activity, leaving transport unknown: the possible masks are 101 and 111.

The original recycling seed initially lacks the resources for an informative transport probe. Nonetheless, GAPDH forward produces a proton and NADH; LDH forward uses those to make lactate; a second GAPDH command supplies another proton alongside that lactate. Transport can now be probed. Reverse every successful command afterward.

If transport blocks, the procedure uses seven commands. If transport passes, its reversal makes eight. Both paths restore the exact starting inventory. Eight is the optimal worst-case cost among all allowed primitive-command policies for this problem. The lower bound comes from the three necessary preparation commands, the informative transport command, and the independent stoichiometric changes that must be cancelled.

This is a real rescue of one earlier obstruction. It does not contradict the earlier all-context result: known active pathways remove contexts that would prevent preparation. Knowing only that GAPDH is active still leaves indistinguishable transport cases and is insufficient for full diagnosis.

### The Trust implication: closure cannot certify a prior

A correlated prior containing only 000 and 111 can be identified by one eligible probe and, if necessary, its inverse. But we also froze and executed a separate challenge: run that already-selected policy when the real context is outside its assumed prior.

All four in-prior seed/context cases were diagnosed correctly. All twelve out-of-prior cases were diagnosed incorrectly. **All sixteen cases restored material perfectly.** The observed outputs looked consistent with the incorrect assumptions.

Thus a verified transition, an honestly preserved record and successful restoration do not by themselves establish that the starting model covered reality. The Trust framework needs the context assumption, the evidence supporting it and the scope of any detection guarantee attached to the result. This pass proves that distinction in a small exact model; it does not certify the entire Trust framework or deploy a new production policy.

## 4. Advance two: safe adaptation after restoration reduces diagnostic cost

The earlier noisy-record failure occurred when a controller decided whether to undo a command using a possibly corrupted status. A false BLOCK could suppress a necessary inverse. The present repair changes the decision boundary: always complete a probe and its inverse before deciding what to probe next.

For a fixed binary gate, the true paired statuses are 00 if both commands block, or 11 if both pass. Either way the material returns to its starting inventory. Report corruption cannot alter the actions because both commands execute unconditionally. Every next diagnostic choice begins from restored material.

For m >= 1 independent unknown gates and a global allowance of e individual status-bit flips, we proved and separately checked the following exact worst-case bounds within this complete-pair policy class:

| Corrupt status bits allowed | Optimal complete pairs | Primitive commands |
|---|---:|---:|
| 0 | m | 2m |
| 1 | m+1 | 2m+2 |
| 2 | 2m+1 | 4m+2 |

For three gates:

| Error allowance | Uniform fixed repetition | Adaptive choice after restoration | Reduction in worst-case commands |
|---|---:|---:|---:|
| One bit | 12 | 8 | 33.3% |
| Two bits | 18 | 14 | 22.2% |

With one error, query each gate once. A unanimous pair must be correct because reversing both bits would cost two errors. At most one pair can be mixed. Repeat that gate; the error budget is already spent, so the repeat resolves it. Every gate must be queried and a mixed pair requires one extra query, proving optimality.

With two errors, a unanimous pair can be wrong. The upper-bound strategy rechecks and resolves conflicts. The lower bound follows from an all-zero record: every gate needs two queries to exclude a hidden one supported by two corrupted bits. An adversary can make the last required second query contradict its first. Both gate values then remain possible, forcing one further query. The full branch proof is in `robust_lane/REPORT.md`.

The exact solver covered ten frozen cases with 512 belief states. A separate implementation rebuilt the graph and verified 1,256 action choices, 5,024 response branches, 818 complete within-budget traces and the 48 source material-return cases. It rejected three deliberately corrupted certificates.

The model limits remain meaningful. The resource-ready condition is required at the beginning of each pair; the second source seed is explicitly prepared with one H_c and one LACT_c token. A catalyst that switches off between probe and inverse can break restoration, and the executed negative control demonstrates that. A one-error policy challenged with two errors can make a wrong diagnosis even though its material still returns. The results do not establish optimality over arbitrary interleaved commands or physical action faults.

The command count fourteen in the two-error example follows from `4m+2` at m=3. It is not evidence that fourteen functional layers are required.

## 5. Advance three: the observer's question changes the measurement requirement

The same ten-coordinate system supports different exact answers depending on what the observer knows, asks and retains. We enumerated all 1,024 subsets of its named material coordinates.

| Inference task | Minimum coordinates | Minimum choices |
|---|---:|---:|
| Reconstruct a snapshot across the whole stoichiometric span, known conservation class | 3 | 70 triples |
| Determine whether a known single command passed, using adjacent readings | 1 | H_c alone |
| Identify which successful single command occurred, or no change | 2 | 3 pairs |
| Identify a state on the six-state recycling graph | 2 | 3 pairs |
| Identify a state across both seed classes when the class is unknown | 3 | 5 triples |

These results preserve the earlier rank-three snapshot theorem while showing its scope. A restricted finite state set, a known command or a retained history supplies additional structure. There is no inconsistency in those tasks requiring different sensors.

If S is the ten-by-three stoichiometric matrix and P selects observed coordinates, arbitrary snapshot reconstruction on the known span needs `rank(PS)=3`. Monitoring a known command a only needs its measured increment to be nonzero: `P nu_a != 0`. In this source, every successful command changes H_c by one token, whereas a blocked command changes it by zero. H_c is the unique named single coordinate that works for every command.

Given the exact initial inventory and known commands, those measured increments reveal which updates occurred. Adding the successful stoichiometric increments reconstructs the full trajectory. All 24,880 command words through length four, across two seeds and eight contexts, were checked: 94,560 action steps reconstructed exactly. This assumes hidden catalyst permissions. If complete state and permissions were already known in this deterministic model, no new measurement would be needed to predict the outcome.

### One closed endpoint, eight distinguishable histories

Execute all three probe/inverse pairs from the all-one seed. Every one of the eight catalyst contexts returns the complete material inventory to the same endpoint. Even measuring all ten endpoint coordinates yields just one shared observation class.

Retain H_c after each individual command instead, and the eight contexts give eight different histories. The observer can distinguish all of them.

This is an exact realization of one important TORUS/TLD intuition: material closure and equality of observer records are different predicates. The record persists even when material returns. Sampling only after a probe and its inverse can erase evidence visible between them. This model establishes an informational distinction; it does not make passive observation physically cause collapse or a black hole.

The noise boundary was also checked. If only the difference of two readings is retained and each reading has error at most epsilon, unit changes are uniformly distinguishable from zero for `epsilon < 1/4`. With an exactly known baseline and only a noisy successor reading, the condition is instead `epsilon < 1/2`. A review caught and repaired an initial illustrative example that used fractional latent counts outside the integer model. The previous bytes and correction remain preserved; no headline classifications changed.

### Outside research gives this connection a precise meaning

Liu, Slotine and Barabasi's primary observability study includes a different ten-species glycolytic kinetic system whose state can be reconstructed from a suitable single-output history. Their problem includes unknown-state reconstruction and explicit kinetics; ours tracks commanded integer transitions from a known start. The connection is strong methodological grounding for studying observer histories and sensor selection. It also prevents claiming that one-output biochemical reconstruction is newly invented here. [E1]

Primary active-diagnosis research already treats Petri nets under sensor and actuator attacks. Our bounded model makes a particular material-reset and command-cost question exactly auditable; it does not replace that literature. Recovery-trace research likewise establishes why a restored public output can leave an informative execution history. These studies help identify the relevant comparison class and the practical use of the result. They do not independently validate TORUS. [E2, E3]

## 6. Following the later physics continuation produced repairs and a real mismatch

### The archived acceptance table does not follow from its code

The later Appendix H-B in TORUS Chat Archive 4 specifies `g(N)=exp(-0.008N)`, samples A uniformly from 0.1 to 1, sets the target to 0.75, and accepts when `(A-0.75)^2/g(N)^2 < 0.05`. Here N counts completed bundles. It is not the ladder dimension.

Taking square roots gives an accepted interval centered on 0.75 with width `2 sqrt(0.05) g(N)`. The interval stays inside the proposal range, so division by 0.9 gives the exact probability `p(N) = (2 sqrt(5)/9) exp(-N/125)`.

| Completed bundles | Exact probability from the archived rules | Archived table |
|---:|---:|---:|
| 0 | 49.6904% | 94.2% |
| 14 | 44.4254% | 92.3% |
| 70 | 28.3836% | 87.9% |
| 140 | 16.2130% | 79.2% |

Eight seeded runs totaling 80,000 samples agreed with the exact formula. The original raw random stream was not recovered; we can show the rules/table discrepancy, not reconstruct the unknown origin of the table. Following the continuation matters: this is the later supplied pseudocode and its own adjacent output table, rather than an early abandoned conceptual claim.

A constructive repair retains the shrinking tolerance but targets it: choose `A=0.75+g(N)Z`, with Z uniform from -0.25 to 0.25. The acceptance condition becomes `Z^2<0.05`, yielding a constant **89.4427%** probability. That is a conditional controller design, not newly tested biological behavior. It assumes exact target and scale knowledge; its absolute precision must improve as g shrinks. A fixed targeting error eventually destroys the benefit. Adding a nonzero coupling floor is a different repair and introduces a new parameter.

### A cyclic ladder needs a consistent action variable

The later HRA text proposes both a finite cyclic operator `U^N=I` and uniform additive action increments `[A,U]=hbar U`. Under ordinary operator equality on the same state, repeated use of the commutator rule gives `[A,U^N]=N hbar U^N`. The cyclic condition makes the left side zero and the right side `N hbar I`; they cannot both hold for nonzero hbar.

The intended idea can be repaired. With a real action label `A|j>=hbar j|j>` and cyclic shift `U|j>=|j+1 mod N>`, the exact relation includes a boundary reset: `[A,U]=hbar U - N hbar |0><N-1|`. Alternatively exponentiate the action into a phase and use the established finite Weyl clock-and-shift relation. A third interpretation keeps an unbounded winding count while only its residue modulo N is observed; the observation closes while the full count does not. [E4]

Exact integer/cyclotomic checks succeeded for N=12,13,14,15,16 and 28. This repairs the consistency problem but does not select fourteen. The 28-state clock model here is different from Notebook 25's doubled-value recurrence; its closure cannot overturn that separate notebook result. Also, endpoint closure alone does not imply stationary action: the appendix supplies an explicit periodic, fixed-endpoint path family with nonzero first variation.

### The curvature-coupled scalar idea has a consistent candidate

The archived sourced scalar equation can be obtained from a conventional nonminimally coupled scalar action with `F(chi)=M^(D-2)+2 gamma chi`, a positive canonical scalar kinetic term, mass term and independent Maxwell field. Varying one complete action supplies both the scalar equation and the necessary metric derivative/trace terms. The local conservation identity then follows consistently. This is a new scalar-tensor candidate, not a claim that every archived chi field was already the same object or that an Einstein-Cartan completion has been derived. [E5]

An explicit FLRW check gives zero conservation residual; deliberately dropping the required trace derivative term gives a nonzero residual of -24 in the chosen check. Eliminating the scalar with a specified inverse operator produces a leading positive R-squared action coefficient `gamma^2/(2m^2)` in the low-derivative regime. Thus that part of the intended curvature response can be retained honestly.

Positive action coefficient is not a general positive-energy or singularity-avoidance theorem. Boundary data, homogeneous modes, background, parameters and the validity of the derivative expansion remain essential. The candidate supplies a conditional extra scalar pole with mass squared `m^2/Z_D`; it supplies no parameter-free prediction or special ladder depth.

The resonance appendix similarly distinguishes static relaxation from frequency-dependent response in a coupled oscillator. The reactive correction changes sign across the auxiliary frequency, while a separate determinant condition controls positive quadratic energy. This gives the resonance intuition an operational calculation, but does not make resonance sufficient for stability or identify a generic oscillator coordinate with spacetime curvature.

## 7. Evidence quality and what remains missing

The new controller claims are exact statements about the pinned source model. Frozen designs record the original questions and assumptions; follow-ups are separately labeled. Independent here means separately written checkers in this research session, not external laboratory replication. Their diversity reduces implementation risk while leaving shared model assumptions visible.

| Evidence lane | Main independent checks |
|---|---|
| Context diagnosis | 6,120 belief certificates; 36,720 actions; 147,456 mask transitions; 1,172 winning traces; 56 context-pair checks |
| Robust restoring pairs | 512 belief states; 5,024 response branches; 818 complete traces; 48 source material-return cases |
| Observer requirements | 1,024 subsets; 94,560 history steps; 720 rational noise cases; 381 explicit failure witnesses |
| Physics follow-through | Exact acceptance oracle; source-line comparison; symbolic conservation and action identities; exact finite cyclic checks |

Some earlier remembered claims remain unrecovered as executable source, including the exact cosmic-midpoint figures and a specific area-rung weighting definition. This is a source boundary, not evidence against them. No new test in this pass promotes those claims, the gravity-order/ghost-constant claims, Boltzmann-brain arguments or the video's black-hole interpretation.

The strongest missing piece for broad TORUS validation is a distinctive prediction that follows from its defined mechanism and differs from an equally informed alternative. Adding a layer name to an already specified transition does not supply that extra constraint. A useful new constraint could concern available operations, timing, energy, memory, response spectrum or an independently fixed boundary rule. The record must show which constraint was specified before the decisive comparison.

For biology, the missing bridge is tested kinetic/intervention fidelity and out-of-model robustness. For fundamental physics, it is a complete consistent action or equivalent dynamics, independent parameter fixing, and discriminating observations. More exact toy-model successes cannot substitute for those bridges.

## 8. Publication decision

**The strongest white-paper core is: “Restoring experiments with context-dependent observability: exact diagnosis, resource bootstrapping and robust records.”** Its substantive content is the connection among a restoration theorem, exact prior-sensitive feasibility, optimal command policies, observer-history distinctions and checkable negative controls. It can tell another researcher exactly what is possible, impossible or unsafe under a declared model, and provides executable evidence.

The architecture observations belong in that same paper because they specify what information the controller needs. The Trust counterexample belongs there because it shows that closure and receipt integrity cannot validate omitted contexts. These are mutually relevant parts of one methods claim, not unrelated items collected to make a publication list look longer.

The HRA and scalar-action repairs should be presented as a transparent mathematical development appendix or separate technical note. They rescue usable interpretations and identify false inferences, but their underlying mathematics is established. Neither earns a claim of a new fundamental law by itself. The archived Monte Carlo mismatch is an erratum with a reproducible correction, not positive validation.

The methods core is defensible as a serious white paper now. Whether it is a major novel research contribution still depends on comparison against existing active-diagnosis, reversible-testing and control literature, and on a meaningful external benchmark. This pass does not manufacture that conclusion.

## 9. Simple final breakdown

| What we learned | Plain meaning | Present standing |
|---|---|---|
| Context can enable internal preparation | Known working pathways can make the materials needed for a probe, then undo the preparation | Proven in the declared model; exact eight-command example |
| Adapt after restoring | Finish the reversible pair before using a possibly wrong record to decide what comes next | Proven policy class; one-error cost reduced 12 to 8 |
| History changes what is visible | One observed quantity plus known commands can track changes that an endpoint hides | Exhaustively verified under stated information assumptions |
| Closed material does not mean a correct explanation | A false prior can give a wrong answer even when every material change is undone | Executed counterexample |
| A closure seam can be written consistently | Cyclic action needs a boundary reset, phase variable or explicit hidden winding | Exact repair; fourteen not uniquely selected |
| Some curvature-response ideas survive repair | A complete scalar action preserves the sourced equation and positive low-derivative R-squared term | Conditional standard-field-theory candidate |
| One historical numerical claim fails reproduction | The later table and code disagree substantially | Exact erratum; controlled alternative derived |
| Broad TORUS validation remains open | These successes do not yet choose fourteen or predict new physical observations | Stronger operational foundation; major empirical claims unproved |

The useful stance after this pass is specific: **we have a stronger, reproducible theory of how the modeled controller learns through restoring cycles, and several repaired mathematical candidates. We do not yet have a uniquely validated universal TORUS theory.** Each future pass can preserve that foundation while targeting a new finite question, rather than treating uncertainty itself as something repeated analysis must eventually eliminate.

## Evidence index and primary references

**Internal:** `diagnosis_lane/REPORT.md` and `INDEPENDENT_VERIFICATION.json`; `robust_lane/REPORT.md`, `REVIEW.md` and `VERIFICATION.json`; `architecture_lane/REPORT.md`, `INDEPENDENT_VERIFICATION.json` and `REVIEW_CORRECTION.json`; `physics_lane/REPORT.md`, `RESULTS.json`, `HRA_RESULTS.json`, source hashes and physical-LF references. All claims above resolve to these proofs or machine-readable results. The original full private archives are not required for rerunning the controller computations; they are identified for the historical field audit.

**E1.** Liu, Slotine and Barabasi, “Observability of complex systems,” PNAS 110(7), 2460–2465. DOI: 10.1073/pnas.1215508110. https://pmc.ncbi.nlm.nih.gov/articles/PMC3574950/ . Supports the established observability and biochemical sensor-selection context, not equivalence between the two models.

**E2.** Hu, Hu, Komenda and Li, “Supervisory Control for Active Diagnosis in Labeled Petri Nets Under Coordinated Sensor and Actuator Attacks,” IEEE Transactions on Automatic Control 71(5), 2873–2886. DOI: 10.1109/TAC.2025.3631540. https://ieeexplore.ieee.org/abstract/document/11239442 . Publisher abstract/metadata checked; no claim of a full algorithmic equivalence review.

**E3.** Chiu, “Recovery traces as quantitative information channels: Leakage-aware policy–interface selection for fault recovery,” Journal of Computer Security. DOI: 10.1177/0926227X261505351. https://journals.sagepub.com/doi/10.1177/0926227X261505351 . Supports the distinction between final-output and trace observations.

**E4.** Schwinger, “Unitary Operator Bases,” PNAS 46(4), 570–579 (1960). DOI: 10.1073/pnas.46.4.570. https://pmc.ncbi.nlm.nih.gov/articles/PMC222876/ . Historical primary context for finite unitary operator bases; the present seam and clock identities are derived explicitly in the appendix.

**E5.** De Felice, Mukohyama and Tsujikawa, “Density perturbations in general modified gravitational theories,” https://arxiv.org/abs/1006.0281 . Primary framework for nonminimally coupled scalar actions and separate perturbative viability conditions. The project's candidate is derived and scoped independently in the physics appendix.
