# Restricted contexts and resource bootstrapping in restoring diagnosis

## Finding

The previous all-eight-context impossibility result has a useful, exact extension. In this fixed-catalyst, reversible token model, a supplied context set permits guaranteed identification with material restoration **if and only if it contains no two behaviorally equivalent contexts**. The environmental seed determines these equivalence classes. Prior knowledge can remove an obstruction and permit internal production of missing probe resources, but this is a conditional result: the prior must include the true context.

We solved all 255 nonempty context sets for each of the two original seeds. Every set is identifiable from the all-one seed. Exactly 59 are identifiable from the recycling seed; the other 196 are impossible under the specified commands and observations. A particularly useful case knows that LDH and GAPDH remain active but leaves transport activity unknown: the recycling seed then supports exact diagnosis and restoration in an optimal worst-case eight commands, with no added material. Knowing GAPDH alone does not suffice for all remaining contexts.

These are proved properties of the pinned model. They do not establish biological rates, a physical dimension count, or empirical superiority of ControllerGate.

## Model and evidence

The local design was frozen in `FROZEN_SPECIFICATION.json` before execution. It is an auditable local freeze, not an external preregistration. Inputs copied from source commit `21c6bbb8dcb4769e7002ec68d7b72f549474dacf` are identified in `SOURCE_MANIFEST.json`. No previous source or result was changed.

The ten material coordinates are PYR_c, NADH_c, H_c, LACT_c, NAD_c, H_e, LACT_e, GA3P_c, Pi_c, and BPG13_c. Three catalyst assertions remain fixed during a run. A mask is written in the order **LDH, MCT, GAPDH**; thus 101 means LDH and GAPDH active, MCT inactive. The six allowed commands are the two directions of each of these three reactions:

| Pair | Forward token transformation | Forward / reverse source IDs |
|---|---|---|
| LDH | PYR_c + NADH_c + H_c → LACT_c + NAD_c | R-HSA-71849 / R-HSA-70510 |
| MCT | H_c + LACT_c → H_e + LACT_e | R-HSA-373875 / R-HSA-373867 |
| GAPDH | GA3P_c + NAD_c + Pi_c → BPG13_c + H_c + NADH_c | R-HSA-70449 / R-HSA-70482 |

A command passes exactly when its gate is active and every required token exists. A blocked command changes nothing. Its exact reverse uses the same fixed gate. The observer sees command identities and correct PASS/BLOCK statuses. The initial inventory is known; there is no inventory sensor, catalyst measurement, hidden reaction, rate, or timed dynamics.

The all-one seed has one of every material token. The recycling seed has PYR_c=2, NAD_c=1, GA3P_c=2, Pi_c=2, and zero of all other tokens. Commands do not change catalyst bits. The target is to identify those **initial fixed bits**, while ending at precisely the initial inventory.

## Why the search is complete

For each seed, we enumerated the all-gates-on material graph: 18 inventories for all-one and six for recycling. Deactivating gates removes transitions, so every possible material path with any fixed mask remains inside that graph. We then considered every nonempty context subset at every inventory.

A useful simplification is proved directly from the command semantics. For a shared history, every surviving context has the same inventory: a reported PASS applies the same stoichiometric increment, and BLOCK applies none. This does not add a sensor. The observer computes inventory from the known start and correct statuses. Different observation branches can have different inventories, and those inventories are tracked separately.

Write a belief as `(x, P)`, where `x` is this common inventory and `P` is the remaining nonempty mask set. A terminal belief has the original inventory and a singleton `P`. Starting with terminal beliefs at rank zero, the least AND/OR fixed point adds a belief at rank

\[
V(x,P)=1+\min_a\max_{o\text{ feasible}}V(T((x,P),a,o))
\]

when an action has only already-winning successors. Its first rank is the minimum worst-case number of primitive commands. Iteration continues until no new belief is added. It does not stop because a chosen depth or policy failed.

For every belief outside this fixed point, every command has at least one feasible successor also outside it. These successor choices form a checkable losing trap. Along an infinite adverse path the candidate sets are nested, finite, and nonempty, so at least one **fixed** context remains compatible with the entire path. This rules out the concern that the adverse choices silently change the true catalyst mask. A policy cannot guarantee termination for all admitted contexts.

The complete computational superspace has 6,120 beliefs. Some noninitial inventory/context combinations are unreachable from the seed and are included solely to close the Bellman calculation. The scientific comparison comprises **510 initial diagnosis problems**, not 6,120 independent experiments.

## Reset lemma and exact context criterion

**Reset lemma.** After any finite command history, issue the inverses of its successful commands, in reverse order, skipping the commands that were blocked. This restores the initial material inventory for every context consistent with the history.

To prove this, take the last successful command. Its products exist in the current inventory because all later commands were blocked. Its gate remains active because it was active when the command succeeded and gates are fixed. Its inverse therefore succeeds and restores the preceding inventory. Repeat this argument backward through the success list. Every reset step succeeds, and the record of previous observations remains available.

Define two contexts to be behaviorally equivalent from the seed when **every finite command word produces the same status word** under the two contexts. This is a claim about every possible future probe, not just a chosen testing sequence.

**Restoring-diagnosis criterion.** A finite prior set permits guaranteed restoring identification exactly when its distinct members are pairwise behaviorally distinguishable from the seed.

*Necessity:* equivalent contexts give the same status at every node of any adaptive strategy, so the strategy cannot correctly name both.

*Sufficiency:* while more than one candidate remains, select two and a finite command word distinguishing them. Execute the word. Whatever the true admitted context is, at least one of that selected pair is inconsistent with the observed status word. Apply the reset lemma. Retain the smaller candidate set and repeat. There are finitely many contexts, each round removes at least one, and each round returns to the same seed. Eventually one remains, with material restored.

The proof requires fixed contexts, exact reverses, and correct observed statuses. It does not apply to arbitrary irreversible systems or to hidden origins erased by a transformation. The separate robust-status study treats a different observation contract.

## Exact results for all initial priors

| Original seed | Nonempty priors examined | Identifiable with restoration | Impossible | Largest finite optimum |
|---|---:|---:|---:|---:|
| All metabolites one | 255 | 255 | 0 | 6 commands |
| Recycling seed | 255 | 59 | 196 | 8 commands |

The minimum worst-case command distributions are:

| Optimum commands | All-one priors | Recycling priors |
|---:|---:|---:|
| 0 | 8 | 8 |
| 2 | 28 | 16 |
| 3 | 46 | 0 |
| 4 | 107 | 20 |
| 5 | 50 | 0 |
| 6 | 16 | 0 |
| 8 | 0 | 15 |
| Impossible | 0 | 196 |

The zero-cost cases are singleton priors: the context is already supplied and inventory already restored. They are not discoveries from an observation. The distribution counts distinct logical context sets, not measured biological frequencies.

Every all-one context is behaviorally distinct. The recycling seed has four equivalence classes:

| Class | Masks | Why these contexts cannot be distinguished internally |
|---|---|---|
| GAPDH inactive | 000, 010, 100, 110 | Initially every command blocks, so no resource can be produced to reveal LDH or MCT. |
| GAPDH active, LDH inactive | 001, 011 | GAPDH can cycle, but lactate cannot be produced; both transport directions remain unavailable. MCT activity is invisible. |
| LDH and GAPDH active, MCT inactive | 101 | Internal resource preparation permits a transport probe that blocks. |
| All active | 111 | The same preparation permits a transport probe that passes. |

A diagnosable prior selects either zero or one member from each class. Therefore

\[
N_{\rm winning}=(4+1)(2+1)(1+1)(1+1)-1=59,
\]

where the minus one removes the empty prior. There are `2^8−1=255` nonempty priors in total, so

\[
N_{\rm losing}=255-59=196.
\]

The appearance of **196=14²** must be reported with this derivation. Here it comes from the class sizes 4, 2, 1, 1 and an enumeration of eight masks. Changing only the seed to all-one changes the losing count to zero. This calculation supplies no independent preference for 14 dimensions.

## The useful bootstrapping case

Suppose independent information restricts the context to `{101,111}`. We know LDH and GAPDH are active but do not know MCT. The recycling seed initially lacks transport substrate. Nevertheless:

1. GAPDH forward produces H_c and NADH_c.
2. LDH forward consumes that H_c/NADH_c and produces LACT_c and NAD_c.
3. GAPDH forward again produces H_c while LACT_c remains available.
4. MCT forward now measures the unknown transport gate.

If transport blocks, undo GAPDH, LDH, GAPDH: seven commands in all. If transport passes, undo MCT and then GAPDH, LDH, GAPDH: eight commands in all. Every inverse is known to succeed. Both paths exactly restore the original inventory and identify the initial context.

This is also optimal. Before any informative transport command, at least three successful preparation commands are necessary: one GAPDH to supply reducing equivalents, one LDH to make lactate, and a second GAPDH to supply a proton alongside lactate. The preparation has forward counts LDH=1 and GAPDH=2. The three stoichiometric pair vectors are linearly independent: PYR_c changes only under LDH, H_e only under MCT, and GA3P_c only under GAPDH. Exact material return therefore requires cancelling each net pair count. A blocked transport probe needs at least `3+1+3=7` commands; a successful probe needs its own reverse as well, for at least `3+1+4=8`. The exhaustive Bellman certificate independently verifies the worst-case optimum of eight among **all** allowed primitive-command policies.

The associated failure case matters: a prior that knows only GAPDH active is `{001,011,101,111}`. Contexts 001 and 011 remain equivalent, so guaranteed full diagnosis is impossible. This is a precise limit on what one piece of context can supply.

## Restricted priors change lower bounds

The earlier `m+k` bound assumed all combinations of `m` independent unknown gate bits were possible, with `k` active bits in the true mask. It cannot be carried over unchanged when context sets impose correlations.

For the two-context prior `{000,111}`, one eligible gate probe distinguishes the entire mask. If it passes, undo it; if it blocks, stop. Both seeds admit such a probe. Worst-case cost is two commands even though three catalyst bits are named and the active context has three active gates. The prior supplied the relation between the bits; the experiment did not independently measure three gates. This is a counterexample to an overbroad extension of the bound, not a contradiction of its original independent-bit premise.

Conversely, the `{101,111}` example has only one unknown bit but needs eight worst-case commands from the recycling seed, because preparing and restoring probe resources has a cost. Thus context size alone also fails to determine experimental cost. Both the allowed context relations and material reachability matter.

## A negative control on contextual overconfidence

After the primary results, we froze a separate follow-up in `PRIOR_VIOLATION_FOLLOWUP.json`. We took the existing `{000,111}` policies, without refitting, and ran them against all eight actual contexts for each seed.

All four in-prior seed/context cases were correctly identified. All 12 out-of-prior cases were incorrectly assigned to 000 or 111. **All 16 restored material exactly.** The reports looked perfectly consistent with the assumed prior.

This demonstrates a practical boundary: a successful restoring experiment cannot certify that its supplied context assumptions were true. A prior needs independent evidence or an explicit out-of-prior detection mechanism. The negative control is a disclosed post-result extension and does not retroactively modify the frozen primary study.

## Verification and reproducibility

`restricted_diagnosis.py` produced integer-tuple material transitions, a synchronous reachability fixed point, optimal policies, and behavioral classes by partition refinement. `verify_restricted_certificate.py` imports none of that code. It uses dictionary-valued material transitions, verifies every Bellman minimum and losing trap, replays every winning trace, and checks pairwise distinguishability by independent product-state exploration.

The independent checker validated 6,120 beliefs, 36,720 action checks, 147,456 mask transitions, 1,172 complete winning traces, and all 56 pairwise context checks. It rejected each deliberately malformed certificate: an understated optimum, a wrong successor inventory, and a wrong policy action. `INDEPENDENT_VERIFICATION.json` records exact counts and hashes.

The checker is a separate implementation in the same research session. It is not an outside laboratory replication. Both implementations necessarily share the pinned model definition. No empirical parameter fitting, biological data validation, or paper-level novelty determination is implied.

To verify the saved primary result, run `python verify_restricted_certificate.py` from this directory. To reproduce synthesis, run `python restricted_diagnosis.py`; this regenerates result files and their run metadata. To reproduce the disclosed prior-violation follow-up, run `python prior_violation_followup.py`. The scripts require only Python's standard library.

## What this adds to ControllerGate and TORUS/TLD

The substantive addition is an exact separation among three possible explanations for a blocked diagnostic attempt: an inactive gate, a resource state that prevents the relevant question being asked, and an admitted context set whose members remain indistinguishable under every possible allowed experiment. The criterion identifies which situation can be repaired by known context and reversible preparation, and the optimal policies quantify its command cost.

This is a suitable technical component of a methods white paper on reversible diagnosis and context-dependent controllability. It earns that role through explicit assumptions, a general reset argument, exhaustive model-specific classifications, exact optimal policies, and counterexamples to overbroad claims. It is not yet evidence that the model matches a living cell closely enough to predict an untested intervention, or that these mathematics uniquely validate TORUS dimensional architecture. Establishing novelty relative to automata testing and active diagnosis requires the separate literature review.

The immediately supported statement is concrete: **valid context information and reversible internal resource production can make a previously impossible restoring diagnosis possible, while false context can produce a confidently wrong answer despite perfect material closure.**
