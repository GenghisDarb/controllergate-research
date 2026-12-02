# Independent review of material-restoring catalyst diagnosis

## Verdict

The proposed diagnosis and command-cost propositions are correct under their stated finite, deterministic assumptions. An independently written integer-vector simulator reproduced the material traces, action/status records, seed graphs, environmental preparation result, information values and all 2,448 recording-error cases without importing any producer functions. The general proof needs the explicit restrictions below. This is a meaningful advance for the project's functional observer/closure interpretation; it is not evidence of a unique fourteen-layer architecture or of new biological kinetics.

The final reviewed `closed_probe.py` SHA256 is `0577ccf2b6a14ad95ac527d858d5b5ed1bdff769f89608896716be0a7d253485`. The full reviewed input, script and output identities appear in `INDEPENDENT_RECORD_REVIEW.json`. This review is outcome-aware independent verification; it was not a preregistered discovery exercise.

## Assumptions required by the proof

There are m disjoint command pairs. Each pair consists of exactly inverse, deterministic integer-stoichiometric transitions, and both directions have the same hidden binary gate. The m gates are independent unknowns in the sense that all `2^m` assignments are admitted. They remain fixed within a run. A command succeeds precisely when its gate is on and its listed material inputs are available. Success/failure is correctly observable in the initial theorem. A blocked command leaves material unchanged. The initial material inventory is fully known. There are no additional commands, hidden reactions, replenishment during a run, or gate-dependent side observations.

For the command lower bound, additionally require the m chosen forward stoichiometric columns to be linearly independent. These conditions are assumptions of the model, not conclusions about a real cell. The theorem concerns restoring the material inventory, while observer memory and command records may remain changed.

## Necessity and sufficiency of preparation

**Necessity.** Suppose pair j has neither direction resource-eligible at the initial inventory. Compare the all-off gate assignment with the assignment in which only gate j is on. Under both assignments every command blocks and material remains at its initial state. Repeating or adaptively choosing commands cannot change that fact: every finite or infinite transcript is the same. Thus no command-only protocol can distinguish these two allowed assignments, so it cannot guarantee identification of the entire mask.

**Sufficiency.** If every pair has an initially eligible direction, choose one such direction using only the known initial inventory. For a fixed pair, success identifies its gate as on, and its exact reverse then succeeds and returns to the initial inventory. Failure identifies its gate as off and leaves the inventory unchanged. Repeating for each pair restores the same initial inventory after every pair while revealing all gate bits. This gives a constructive protocol. A fixed variant may issue the inverse even after a failure: both commands then block, so it also restores material.

This proves the stated iff result for guaranteed identification of all gate masks. A prior that excludes some masks, a measurement that directly reads gates, outside resource injection, additional side reactions, or a different observation channel can invalidate the necessity argument. Those are changed models and should not silently be included in the claim.

## Optimal adaptive command cost

For a particular mask with k on-gates, any protocol correct for all masks must gain information about each gate. If an off-gate is never queried in a resource-eligible direction, changing only that gate to on would leave the observed path unchanged. Therefore at least one command is needed for each of the `m−k` off-gates. Similarly, each on-gate must have at least one successful command; otherwise switching it off is indistinguishable along that path.

Let n_j be the signed net count of successful forward minus reverse commands in pair j. Restoration requires `S n = 0`, where S contains the m forward stoichiometric columns. Full column rank implies every n_j is zero. Once an on-gate has one successful command, it therefore needs at least one success in the opposite direction. At least two commands are required for each of the k on-gates. Total commands are at least

\[
(m-k)+2k=m+k.
\]

The probe-and-reverse-on-success protocol attains this for every mask. The lower bound is for commands under the specified model; it is not a bound on physical work, energy, experiment duration, or noisy-protocol cost. For a randomized protocol with a guarantee for every random realization, the same path argument applies; a probabilistic or prior-dependent success target would need a separate statement.

The source model's rank certificate is particularly transparent. Restrict the three forward columns to rows `PYR_c`, `H_e`, and `GA3P_c`. The resulting matrix is `diag(−1,1,−1)`, with determinant 1. Thus rank is exactly three; numerical tolerance does not enter.

The proposed three-pair cycle counterexample correctly demonstrates why full rank matters. Transfers `A→B`, `B→C`, `C→A` have dependent columns summing to zero. With all three gates on and initial inventory `(1,1,1)`, all three forward commands succeed, identify all three bits, and already restore inventory in three commands. Reversing successes for the other masks yields a protocol that is correct on all eight masks. Therefore a universal `m+k` claim without the rank restriction would be false.

## Independent numerical checks

The reviewer implementation uses material tuples, explicit prerequisite vectors and signed integer updates. It does not call the producer transition, planning, protocol, graph, rank or decoder functions.

| Check | Independent result |
|---|---|
| All-metabolites-one reachable graph | 18 states and 58 enabled directed edges |
| Recycling-seed reachable graph | 6 states and 10 enabled directed edges |
| Original fixed/adaptive mask cases plus prepared cases | 40 trace/preparation-verdict checks matched |
| Nonnegative additions of total 0, 1 or 2 tokens | All 66 candidates matched |
| Minimum preparation | Two tokens, uniquely one `H_c` and one `LACT_c` |
| Prepared adaptive diagnosis | All eight masks identified with all ten material coordinates restored |
| Ineligible recycling witness | Four masks give the same all-block fixed point |
| Adaptive command counts | `3 + number of on-gates`, range 3–6 |
| Missing inverse execution or disabling a gate after success | Material restoration fails in both declared witnesses |

The two-token minimum is global within the allowed class of nonnegative token additions because no zero- or one-token addition works and a two-token addition does. Uniqueness applies at that minimum under the ten-resource contract. It does not imply that adding those chemicals to a biological preparation will have the modeled effect; concentrations, pH, transport energetics and enzyme rates are absent.

## Information and observational closure

Every successful protocol ends at the same material inventory for all masks. Endpoint-only material observations therefore contain zero mask information for any prior, not only the uniform prior. The full adaptive action sequence contains three bits under a uniform prior because the optional inverse command identifies each successful gate, even when PASS/BLOCK text is removed. Its total command count depends only on the number of on-gates. The count fibers have sizes `1,3,3,1`, giving

\[
H(\mathrm{count})=-2(1/8)\log_2(1/8)-2(3/8)\log_2(3/8)
=1.811278124459133\text{ bits}.
\]

A fixed six-command sequence without statuses has one fiber of size eight and carries zero bits. These are direct examples of why “the observer record was erased” cannot be concluded from erasing one record field: action choices can preserve the same information. They also show why material closure does not imply total observer-plus-system closure. The information amounts depend on the declared channels and uniform gate prior; no Shannon entropy here is automatically thermodynamic entropy.

## Recording-error follow-up

In a fixed schedule each pair yields two identical status bits because its forward and reverse share a fixed gate and are resource-valid whenever they must execute. Repeating the entire fixed schedule t times encodes each gate bit `2t` times. Distinct masks differ in at least one gate, so minimum Hamming distance is `2t`. A bounded-distance decoder can correct up to `t−1` recorded bit flips.

The independent decoder grouped records by gate and used majority plus total minority count; it did not reuse the producer's nearest-codeword search. The results match exactly:

| Schedule | Error count | Correct | Unresolved | Wrong |
|---|---:|---:|---:|---:|
| One fixed run | 0 | 8 | 0 | 0 |
| One fixed run | 1 | 0 | 48 | 0 |
| Two fixed runs | 0 | 8 | 0 | 0 |
| Two fixed runs | 1 | 96 | 0 | 0 |
| Two fixed runs | 2 | 0 | 528 | 0 |
| Two fixed runs | 3 | 0 | 1,664 | 96 |

There are 2,448 total cases. The 96 wrong three-flip cases are expected outside the guarantee: flipping three of the four copies of one gate places the record within distance one of the wrong mask. They must remain in the report. The code is a standard repetition code applied to the material-restoring protocol, not a new general error-correction invention.

A fixed command schedule remains materially closed under any corruption confined to the written status record, because command execution is independent of that record. The adaptive schedule can fail materially after one false BLOCK: it skips a necessary inverse. The independent simulator reproduces that exact witness. This is a useful distinction between observation errors that only affect inference and errors fed back into control. It assumes actual transitions remain reliable and gates fixed; noisy execution or changing chemistry is outside the guarantee.

The follow-up does not prove the fixed schedule is the most economical error-tolerant protocol. It establishes one explicit tradeoff: the adaptive schedule saves commands under clean observations, whereas a fixed schedule decouples material rollback from status errors. Repeating twice costs twelve commands and corrects one record flip in this design.

## Review-triggered repair and final validator check

The initial loader checked exact inverse stoichiometry and a shared catalyst within each pair but did not explicitly require reciprocal reverse links or a bijection between pairs and gates. A model with duplicated gates could therefore be admitted even though the theorem assumes independent gate coordinates. The parent agent added these checks and additional source-contract checks before the final run.

The reviewer then called the actual final validator with nine independently specified corruptions: missing inverse, nonreciprocal inverse, duplicate gate across pairs, unequal inverse stoichiometry, mismatched reverse gate, unknown gate, noninteger coefficient, duplicate reaction identifier, and self-inverse link. All nine were rejected; the unchanged valid source was accepted. This targeted validator test is intentionally distinct from the independent numerical replica. Its script and receipt are `check_record_validator.py` and `RECORD_VALIDATOR_REVIEW.json`.

## Publication scope

The strongest defensible contribution is a fully specified and checked example of diagnosis while restoring a modeled material state, including necessary preparation, exact command cost, observer-record leakage, and the difference between adaptive and fixed control under corrupted records. It links the project's functional correspondence and observation-relative closure ideas to actual executable mathematics. The preparation theorem and lower bound apply to an explicit class of reversible gated systems, so they have value beyond one trace demonstration.

External novelty has not been established by this review. Active diagnosis, reversible transitions, stoichiometric nullspaces, side-channel information and repetition codes are established subjects. A white paper should clearly identify the new synthesis/application and test results and compare them with those literatures. This review supports a rigorous methods-paper candidate, not a claim that a new physical law, whole-cell theory, unique fourteen-dimensional universe, or mechanism for observer-created black holes has been demonstrated.
