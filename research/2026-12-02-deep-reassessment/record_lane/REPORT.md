# Material-restoring diagnosis and observer records

## Result and scope

This is a new, executed analysis of the pinned ControllerGate six-reaction model. It proves a necessary-and-sufficient preparation condition for diagnosing every hidden catalytic permission while restoring material inventory, and a sharp command-count bound when the reversible reaction directions are linearly independent. It also quantifies information retained in records and control choices, and tests a concrete tradeoff between adaptive efficiency and resilience to erroneous records.

The model has ten nonnegative integer metabolite coordinates and three fixed binary active-catalyst assertions. The commands are three exactly reversible reaction pairs, derived from the project's curated Reactome contract. They represent LDH, lactate/proton transport and GAPDH operations. A command succeeds precisely when its inputs are available and its catalyst assertion is on. Otherwise it is blocked without changing material. There are no hidden reactions, kinetic rates, time-dependent gates, energetic costs or measurement uncertainty in the base model. This is not a whole-cell simulation or a claim about experimental biochemical yields.

The source contract and existing seeds are pinned to ControllerGate research commit `bc297d65ab238020c5239aa889a32f7b8bf90b98`. `SOURCE_MANIFEST.json` binds the three necessary source files to their Git blob and SHA-256 identities. The initial questions and allowed actions were recorded in `SPECIFICATION.json` before execution. A later recording-error and rank-dependence investigation is explicitly separate in `FOLLOWUP_SPECIFICATION.json`. Neither is described as externally preregistered.

## 1. Exact feasibility condition

Consider the general class with m independently gated reversible pairs. All 2^m masks are possible. The initial material inventory x is known, catalyst permissions remain fixed, and the only available interactions are the declared reaction commands and their PASS/BLOCK responses.

**Proposition.** Every mask can be identified with guaranteed return to the initial material inventory if and only if every pair has at least one resource-eligible direction at that inventory.

### Necessity

Suppose pair j has neither direction resource-eligible initially. Compare the all-off mask with the mask having only j on. Under the all-off mask, every command blocks. Under the second mask, all other pairs are off and both directions of j lack resources. Thus every command also blocks, and neither run leaves the initial inventory. Their complete interaction histories agree under any adaptive strategy. No algorithm restricted to these interactions can distinguish those two masks. This argument also shows that waiting or recursively analyzing the same record cannot remove this particular ambiguity.

### Sufficiency

Choose one initially eligible direction from each pair using only the known inventory. Issue that probe. A BLOCK establishes that its gate is off. A PASS establishes that its gate is on; immediately issue the exact inverse. The inverse is resource-eligible because the preceding command supplied its required outputs, and it uses the same fixed on-gate. It therefore restores the initial inventory. Repeat for each pair. Each probe starts from the same material inventory and reveals one permission.

The proposition is conditional. A restricted prior excluding some masks, direct catalyst readout, extra preparation actions, hidden reactions, changing environment or a different sensor can change the necessity result. Restoration here concerns the ten material coordinates. The observer's memory changes and is not part of that returned state.

## 2. Sharp command bound

Let the m forward stoichiometric columns form a matrix S with full column rank. On a run with k on-gates, any protocol correct for every mask needs at least

`m + k`

commands to identify the mask and restore material inventory.

For each off-gate, at least one resource-eligible query is necessary: otherwise changing only that bit would leave the observations unchanged. For each on-gate, at least one successful command is necessary by the same indistinguishability argument. Write the net forward-minus-reverse success count as n. Material closure requires S n=0. Full column rank gives n=0, so every on-gate that succeeds in one direction must also succeed in the opposite direction at least once. Therefore there are at least m-k blocked diagnostic queries and 2k successful commands, totaling m+k.

The probe-and-reverse procedure attains that bound for every mask. In the actual source model, a three-row minor of S is `diag(-1,1,-1)` and has determinant 1. Its rank is exactly three. The adaptive protocol therefore uses 3 to 6 commands, with mean 4.5 under the uniform distribution on all eight masks. A fixed probe-plus-inverse schedule always uses six commands.

The rank assumption matters. The follow-up constructs reversible A-to-B, B-to-C and C-to-A pairs, whose three columns have rank two. With all gates on, three forward commands close the material cycle and identify the three gates, beating the six-command expression. The eight-mask control is retained in `RECORD_NOISE_RESULTS.json`; it prevents promotion of the bound beyond its assumptions.

## 3. A concrete environment bottleneck and its exact repair

The existing all-metabolites-one seed is initially eligible for every pair. Both schedules identify all eight masks and restore every material coordinate.

The original recycling seed contains GA3P=2, Pi=2, NAD=1 and PYR=2, with the other modeled metabolites zero. With GAPDH off, four different settings of the LDH and transport gates yield an identical all-BLOCK fixed point. This is an information limitation created by resource readiness. A blocked command alone cannot distinguish an absent permission from an unavailable input.

The permitted preparation search adds nonnegative whole tokens to the ten material coordinates, leaving catalyst assertions unchanged. Exhausting all additions of zero, one and two tokens checks `1 + 10 + 55 = 66` candidates. The unique minimum preparation making all pairs initially diagnosable is:

**one H_c token and one LACT_c token.**

These enable LDH reverse, transport forward and the already eligible GAPDH direction. All eight prepared contexts then pass closed diagnosis. This is an exact fact of the chosen token model. It is not a physical concentration, acidity or treatment recommendation.

This is the constructive relevance to the project's functional-isomorphism hypothesis: environmental resources and transition logic materially affect identifiability. Counting entities or changing their names would not resolve the bottleneck. The proof does not by itself establish the full proposed 10/1/3 correspondence.

## 4. Material closure does not erase the history

Use a uniform prior over the eight masks, whose entropy is three bits. After a successful closed protocol, the final material inventory is identical under all masks. It therefore contains zero information about the mask. That zero-information statement also holds for any prior because the endpoint is constant.

| Retained observation | Adaptive schedule: information about the mask | Fixed schedule: information about the mask |
|---|---:|---:|
| Final material inventory | 0 bits | 0 bits |
| PASS/BLOCK record | 3 bits | 3 bits |
| Command identities, without statuses | 3 bits | 0 bits |
| Command count alone | 1.811278124459133 bits | 0 bits |
| Intermediate material trace | 3 bits | 3 bits |

For the adaptive schedule, choosing whether to reverse is itself a record of the probe outcome. Removing the status column does not remove this information. Command count discloses how many gates were on. Its classes have sizes 1,3,3,1, giving entropy `H(1/8,3/8,3/8,1/8)=1.811278124459133` bits. The remaining uncertainty is 1.188721875540867 bits.

There is no entropy-law violation. The material subsystem returns while the recorder changes. Nor does the example show that observing creates the catalyst state. It shows that chosen interactions and retained records identify a pre-existing fixed context under this model.

## 5. A tested control/record tradeoff

The adaptive strategy saves commands when gates are off. But if an actual PASS is recorded as BLOCK, it omits a necessary reverse command. An explicit witness fails material restoration. Repeating the fixed probe-plus-inverse schedule restores material independently of log-only status errors, provided the actual reactions and gates still satisfy the model.

Each fixed pair produces two copies of its gate bit. Repeating the fixed schedule t times gives minimum Hamming distance 2t between distinct mask records, so bounded-distance decoding corrects up to t-1 arbitrary record-bit flips. The error limit is a stated assumption; the record does not certify it by itself.

At t=2, the twelve-command scheme correctly decodes all eight clean cases and all 96 one-flip cases. All 528 two-flip cases abstain. Among the 1,760 three-flip cases outside the stated guarantee, 1,664 abstain and **96 return a wrong mask**. The one-repeat cases add eight clean and 48 one-flip cases. All 2,448 cases are retained and independently checked. This is an ordinary repetition-code construction applied to the control protocol, not a new coding theorem.

The fixed schedule does not protect against catalysts changing between a command and its inverse or unmodeled side reactions. Those model failures are separate from record corruption; negative controls deliberately demonstrate failed restoration after gate changes or omitted inverses.

## 6. Verification and a repaired implementation defect

The new dictionary-state implementation agrees with the existing tuple-state implementation on 1,152 transition cases spanning the two source graphs, every hidden mask and all six commands. The graphs have 18 states/58 enabled edges and 6 states/10 enabled edges. These are finite software checks, not independent experimental samples.

An independently written integer-vector review imports no producer transition functions. It verifies the graph sizes, protocol traces, all 66 preparation candidates, full-rank witness, information classes, noise cases, false-BLOCK witness and rank-deficient counterexample. The proof is in `closure_lane/RECORD_REVIEW.md`, with execution receipts alongside it.

Review found a real contract-validation gap: the first validator checked individual inverse stoichiometry but did not fully enforce reciprocal links and a bijection between reaction pairs and catalyst gates. The final validator now rejects duplicate identifiers, invalid roles or coefficients, missing or nonreciprocal inverse links, non-inverse stoichiometry, mismatched gates and repeated gate assignment. Nine independent malformed contracts were rejected; the valid source was accepted. This check should precede any future theorem application to a new pathway contract. The same issue can appear wherever locally plausible reaction pairs are assumed to define independent global permissions.

## 7. Publication assessment

The substantive candidate is one integrated technical contribution: **resource-aware, material-restoring diagnosis with explicit observer records and control/error tradeoffs**. The package supplies exact feasibility and cost statements, a complete worked model, a minimal preparation solution, preserved negative cases and independent computation.

Active diagnosis and distinguishing sequences in reversible finite-state machines are established areas. Relevant starting points include Haar, Haddad, Melliti and Schwoon, *Optimal constructions for active diagnosis*, JCSS 83(1), 101-120 (2017), and the ISMVL 2021 paper *On Distinguishing Sequences of Several Classes of Reversible Finite State Machines*, DOI 10.1109/ISMVL51352.2021.00028. Their existence prevents an unqualified novelty claim. The simple proofs here may be special cases of broader existing methods; the package is not a completed novelty search.

A technical white paper can accurately present this as a rigorously worked TORUS/ControllerGate research result. A claim of a major new scientific method requires a demonstrated distinction from that prior art and a useful benchmark beyond the chosen three-gate model. A biological or unified-physics paper requires additional measured evidence. The present result advances the program without establishing those stronger claims.
