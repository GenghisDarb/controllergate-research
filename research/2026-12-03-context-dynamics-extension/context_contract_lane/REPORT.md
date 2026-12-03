# Maximal justified diagnosis with material restoration

## Finding

The prior failure can be repaired by changing what the controller certifies. It need not choose between an unsupported exact answer and giving up. Keep all eight source contexts possible until the observed record excludes them, then return the **complete behaviorally indistinguishable class** if a single raw context cannot be identified.

The implemented controller now does this from the original recycling inventory with **no added material** and an optimal worst-case cost of **eight primitive commands**. It distinguishes every context difference that any permitted experiment could reveal from that inventory and restores the exact material state. It leaves genuinely unobservable differences explicit rather than manufacturing certainty. [R, V]

| Starting inventory | Complete behavioral classes | Full raw-mask identification | Optimal restoring class identification |
|---|---:|---:|---:|
| One of every metabolite | 8 singletons | 6 commands worst case | 6 commands worst case |
| Original recycling seed | 4 classes, sizes 4/2/1/1 | Impossible for all eight contexts | **8 commands worst case** |
| Recycling plus one H_c and one LACT_c | 8 singletons | 6 commands worst case | 6 commands worst case |

The prepared row includes explicitly added resources. Its return condition is return to that prepared starting state; it does not remove or reverse the external preparation. The original recycling row uses only its original inventory. [S, F]

This is a constructive controller and information-contract result within the pinned untimed token model. It does not validate biological kinetics, completeness of the eight-context domain, unknown physical pathways, changing catalysts, noisy status records, or a unique TLD dimensional architecture.

## 1. Scope and preserved source

The source contains ten compartment-qualified metabolite coordinates and six commands: forward and reverse LDH, monocarboxylate transport, and GAPDH. Three independent catalyst assertions stay fixed during a run. A command passes exactly when its catalytic assertion is active and its input resources are present. A blocked command changes no resources. The exact reverse uses the same fixed assertion.

The observer knows its initial inventory, issued command identities, and correct PASS/BLOCK statuses. It does not receive the actual catalyst setting or a new inventory sensor. After each status, it calculates the corresponding material update from the source contract. The synthetic evaluation runner alone has access to the planted context and actual transition state.

The scientific source was already public in the previous extension at commit `ffc48168da3714ffc61018e2cdf164d633ee0372`, preserved by parent `37ab526faec9c1f16c2b1203f6b2f5ffa8a57668`. This lane copies only the pinned contract, seed specification, and earlier prior-violation results. It makes no changes to earlier source or results. [S]

`FROZEN_SPECIFICATION.json` was written before the new controller and solvers were executed. It states the candidate class partition, the hypothesized eight-command bound, comparison seeds, exact synthesis method, receipt contract and negative controls. It is a local frozen design, not external preregistration. [F]

## 2. What “maximal justified diagnosis” means

Let M denote the unknown fixed context, x_0 the known initial material, and W a finite sequence of commands. Define M ~ M' when **every finite command word W produces the same status word** from x_0 in contexts M and M'.

An adaptive policy cannot distinguish equivalent contexts: if their histories agree so far, the policy chooses the same next command, whose observed result also agrees. This holds inductively for every finite history. Independent controller randomness does not help; condition on the same random choices and the histories still agree.

Therefore any context property that can be guaranteed exactly identifiable must be constant within these equivalence classes. A claim naming one member of a non-singleton class exceeds the information available under the declared actions and observations.

Conversely, each pair of different classes has a finite distinguishing command word. Exact reversal supplies the reset lemma from the prior pass: invert successful commands in reverse order, retaining the record. The material returns to x_0 and at least one candidate class has been excluded. Repeat until one class remains. With finitely many contexts, this procedure terminates.

**Conditional theorem:** In this fixed-context, reversible, correctly observed model, the behavioral class is the finest context distinction that can always be identified while restoring material. A deterministic context property is exactly learnable with restoration if and only if it is constant on those classes.

The theorem is a statement about the allowed experimental interface. Adding a new sensor, intervention, preparation resource or environmental guarantee can refine its classes. The underlying unobserved contexts are not claimed to be physically identical.

## 3. The exact recycling controller

Masks below are written in the order **LDH / MCT / GAPDH**. From the original recycling seed, the complete classes are:

| Returned class | What the permitted experiments establish | Commands used by the optimal policy |
|---|---|---:|
| `{000,010,100,110}` | GAPDH inactive; LDH and transport cannot be resolved from these resources | 1 |
| `{001,011}` | GAPDH active and LDH inactive; transport remains unresolved | 3 |
| `{101}` | LDH and GAPDH active, transport inactive | 7 |
| `{111}` | All three active | 8 |

The policy is explicit:

1. Issue GAPDH forward. If it blocks, return the four-context class. Nothing changed, so material is already restored.
2. If GAPDH passes, issue LDH forward. If LDH blocks, reverse GAPDH and return the two-context class.
3. If LDH passes, issue GAPDH forward again. This produces a proton alongside the lactate made by LDH.
4. Issue transport forward. If it blocks, reverse GAPDH, LDH and GAPDH, then return 101.
5. If transport passes, reverse transport and then GAPDH, LDH and GAPDH, then return 111.

The second GAPDH success is forced by the known fixed active gate and available resources on that branch; the implementation still records and checks the command. All eight actual contexts were executed, with complete evidence records and exact material return. A generic interpreter given the same model and information produces identical results. [R]

### Why eight is optimal

Any correct class-identification policy must distinguish 101 from 111. Their only different gate is transport. From the recycling start, an informative transport command needs lactate and a proton simultaneously. At least one GAPDH command is needed to provide reducing equivalents, one LDH command to make lactate, and a second GAPDH command to provide the proton that LDH consumed. A forward transport probe therefore requires at least three successful preparation commands.

The source reaction-pair stoichiometric increments are linearly independent. Exact material return requires each net reaction-pair extent to cancel. If transport succeeds, the three preparation increments and the transport increment require four cancelling reverse increments. The lower bound on that branch is thus 3 preparation + 1 probe + 4 reversals = 8 commands. The displayed policy attains it.

The exhaustive AND/OR certificate independently establishes the same optimum over **all six-command primitive policies**, not just the displayed preparation/reversal pattern. [R, V]

## 4. Resources change the amount of context that can be learned

Under the explicitly chosen uniform distribution over the eight masks, the recycling class probabilities are 1/2, 1/4, 1/8 and 1/8. Their Shannon entropy is

\[
H(C)=-\tfrac12\log_2\tfrac12-\tfrac14\log_2\tfrac14
      -2\left(\tfrac18\log_2\tfrac18\right)=1.75\text{ bits}.
\]

The prior context entropy is three bits. The unresolved conditional entropy is

\[
H(M\mid C)=\tfrac12\log_2 4+\tfrac14\log_2 2=1.25\text{ bits}.
\]

Any allowed policy transcript has the same conditional distribution for contexts within one class, so it cannot carry more context information than H(C). The executed classifier identifies the whole class and attains this ceiling. Thus **1.75 bits is an exact accessible-context-information limit for this seed, interface and uniform prior**. It is not a universal information constant or thermodynamic entropy measurement.

Adding one H_c and one LACT_c token makes all eight contexts distinguishable and raises the achievable value to three bits. The gain is 1.25 bits under the same uniform context distribution. The prepared system still has the same ten named metabolite coordinates and three catalyst assertions; what changed is which experiments can be made informative from the environment. [R]

The worst-case classification cost falls from eight to six commands with preparation. Under uniform masks the average counts are 3.125 unprepared and 4.5 prepared, because the unprepared controller often stops early with a coarser class. Those averages do **not** compare equal diagnostic targets and must not be advertised as evidence that the less informative controller is more efficient at full diagnosis.

## 5. A concrete evidence contract prevents false certainty

Each controller result now separates:

| Record field | Meaning |
|---|---|
| `full_domain_compatible_contexts` | Every source context consistent with the complete command/status trace, starting from all eight |
| `identified_behavioral_class` | The complete equivalence class established, or null if the record has not resolved one class |
| `raw_context_exact` | True only if the full-domain compatible set is a singleton |
| `material_restoration` | Return verified by replay under the declared source contract; not an independent biological measurement |
| `supplied_prior` | The contextual restriction somebody supplied, kept separate from the evidence belief |
| `supplied_prior_status` | Entailed within the model, refuted by the trace, or undetermined |
| `model_completeness` | Explicitly assumed; the trace does not prove that the model includes every physical possibility |

No unverified prior silently deletes a context from the evidence belief. For a possible-context set B and a supplied prior P:

- B contained in P entails prior membership **within the declared model**.
- B disjoint from P refutes that membership from the trace.
- Otherwise, membership is undetermined.

The last case is not a failure to be hidden. It is the exact distinction between an unsupported assumption and a refuted one.

### Auditing the earlier wrong-prior policy

The previous experiment used the prior `{000,111}` and a short one-probe restoring policy. It generated four correct and twelve wrong raw-mask answers over two seeds and all eight contexts. Every case restored material.

The new full-domain auditor replays all sixteen frozen traces. It flags **all sixteen raw-mask certainty claims as unsupported**, including the twelve actually wrong answers. The other four happen to be correct, but the short traces do not justify that certainty without the prior.

Crucially, **none of those sixteen short traces refutes the supplied prior**. Every trace is also compatible with at least one in-prior context. The audit reports all sixteen as `undetermined`. It does not claim to detect twelve prior violations from observations that cannot reveal them. [L, R, V]

### What the complete classifier adds

After full restoring classification on the recycling seed, prior `{000,111}` has:

| Actual contexts, for evaluation only | Certified class | Prior status from evidence |
|---|---|---|
| 000, 010, 100, 110 | `{000,010,100,110}` | Undetermined |
| 001, 011 | `{001,011}` | Refuted |
| 101 | `{101}` | Refuted |
| 111 | `{111}` | Entailed within the model |

Thus the completed experiment actually refutes three of the six out-of-prior contexts. The other three out-of-prior contexts remain behaviorally indistinguishable from 000; no permitted experiment from this seed can decide their prior membership. The all-one and prepared seeds can identify all eight raw masks, so they refute all six out-of-prior settings. [V]

This is the useful repair for Trust: provide the strongest supported answer, identify exactly which assumptions remain, and distinguish ambiguity from detected contradiction. It is not sufficient to attach a successful restoration flag to a single asserted explanation.

## 6. Verification and controls

The producer builds material graphs by breadth-first search, computes context equivalence by partition refinement, and obtains exact minimal worst-case policies by synchronous AND/OR reachability. The independent checker imports none of that code. It uses dictionary transitions, paired-state distinguishing-word searches, and a priority queue over reverse action dependencies to recompute the optimal ranks.

Across the three seeds and both targets, the independent checker validated:

- **18,360 belief certificates**, including the complete finite computational superspaces.
- **77,130 feasible observation branches** and **221,184 individual context transitions**.
- **84 context-pair checks**, each with either an exact equivalence result or a distinguishing command word.
- **24 complete new policy traces**, totaling **97 commands**.
- All **16 earlier prior-policy records**.

The 18,360 beliefs are not independent physical experiments. They include inventory/context combinations needed for complete Bellman and losing-trap checks. The main executed controller comparison is three seeds times eight actual contexts.

A same-information generic interpreter matched all **1,728 source transitions** across the 36 material states, eight masks and six actions. This result does not establish extra predictive power from TORUS naming or the 10/1/3 factorization.

Four deliberate corruptions were correctly rejected:

1. Merging two distinguishable classes.
2. Understating the optimum command count.
3. Promoting an ambiguous class to a raw singleton.
4. Promoting an undetermined prior to a validated prior.

The checker is a separate implementation within this research session, not an external replication. Its receipt binds the frozen design, producer, saved results and checker by SHA-256. [V]

## 7. Connection to TORUS/TLD and prior work

This supplies a precise version of “what an observer can determine depends on the allowed view and environment.” The observer’s strongest answer can be a class of contexts rather than a unique underlying label. Internal preparation and external resource preparation change which questions can be resolved. Material closure preserves the opportunity to run another experiment while the retained record accumulates information.

The observer does not cause physical collapse in this model. Equivalence under an experimental interface does not establish identity of the underlying contexts, non-orientable spacetime, anti-time, a unique fourteen-layer count or a new biological law.

Equivalence, distinguishing experiments and adaptive observation strategies have an established automata-learning literature. Vaandrager, Garhewal, Rot and Wißmann's primary TACAS 2022 paper uses constructive distinguishability and integrates adaptive distinguishing sequences in active Mealy-machine learning. Our task assumes a known source model and asks for restoration and exact context classification costs; it does not learn a whole unknown machine or demonstrate a performance advantage over that algorithm. [P]

The contribution of this lane is the **specific constructive repair and its certified source-model consequences**: maximal justified class output, optimal resource-dependent restoring policy, exact information ceiling and an executable record contract that does not turn a false prior into apparent proof. These strengthen the integrated methods white-paper argument. Their underlying equivalence-class mathematics should not be advertised as newly invented or as a major standalone physics discovery.

## 8. Simple breakdown

1. The recycling model cannot always reveal the exact three-bit context, but it **can always reveal the strongest distinguishable class and restore itself**.
2. The best worst-case policy takes **eight commands** and requires **no added material** for that class target.
3. Under a uniform eight-context prior, the accessible information is exactly **1.75 bits**; **1.25 bits remain unobservable** with that seed and interface.
4. Two explicitly added resource tokens unlock full **three-bit diagnosis** in six worst-case commands.
5. The old short traces support neither their exact raw-context claims nor a claim that the prior was refuted. The new records express that uncertainty correctly.
6. This is a stronger implemented controller contract. Its guarantees still depend on fixed contexts, correct records and the declared source model.

## Evidence references

- **[S]** `inputs/source_token_contract.json`, `inputs/source_prior_seed_spec.json`, and `SOURCE_MANIFEST.json`; original source hashes retained.
- **[F]** `FROZEN_SPECIFICATION.json`; SHA-256 `4fc3da18f9b93427cd0dff0e5bac67c3e5d60a5b67fc8e5651be429fd5dfd762`.
- **[R]** `context_controller.py`, `RESULTS.json`, and `SUMMARY.json`.
- **[L]** `inputs/source_prior_violation_results.json`, preserved earlier sixteen-case experiment.
- **[V]** `independent_verify.py`, `INDEPENDENT_VERIFICATION.json`, and `PAIRWISE_CERTIFICATES.json`.
- **[P]** Frits Vaandrager, Bharat Garhewal, Jurriaan Rot and Thorsten Wißmann, “A New Approach for Active Automata Learning Based on Apartness,” TACAS 2022, pp. 223–243. DOI: [10.1007/978-3-030-99524-9_12](https://doi.org/10.1007/978-3-030-99524-9_12). Primary preprint: https://arxiv.org/abs/2107.05419 . Used as prior-art context; no direct benchmark against L# is claimed.
