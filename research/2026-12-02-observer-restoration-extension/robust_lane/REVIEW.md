# Independent review: restoring macros with bounded report errors

## Verdict

The declared certificate results pass an independent implementation check. The general analytical bounds are sound for **m≥1 independent binary gates, all 2^m masks admitted, a global budget of at most e individual reported-bit flips, and atomic two-command probe/inverse macros**:

\[
Q^*(m,0)=m,\qquad Q^*(m,1)=m+1,\qquad Q^*(m,2)=2m+1.
\]

Here Q counts macros. Primitive command counts are twice these values. The proof establishes worst-case optimality only within this macro class. It does not establish optimality among arbitrary interleavings of individual commands, time-dependent catalysts, action faults, or biological dynamics.

For m=3, the exact worst-case counts are 6, 8, and 14 primitive commands for error budgets 0, 1, and 2. The last 14 follows from `2(2m+1)` at m=3. It supplies no independent dimensional selection for TORUS/TLD.

## The mechanical premise

Choose a resource-eligible direction of an exact reversible reaction pair. Both directions share the same fixed binary gate. Always execute the probe and then its inverse, regardless of recorded statuses.

If the gate is off, both commands block and material stays unchanged; the two true status bits are 00. If the gate is on, the eligible probe passes. Its exact inverse is then eligible and passes, undoing precisely the material increment; the two true bits are 11. Errors confined to the report do not affect these transitions. Thus every complete macro returns the same material inventory and reports two possibly corrupted copies of one fixed gate bit.

The independent source checker verified the reciprocal inverse declarations, exact input/output reversal, and identical catalyst assertions. A separately implemented dictionary transition function checked all 48 combinations of two selected seeds, eight masks, and three pairs. They all restored material and produced the repeated true gate bit.

The second selected seed is **recycling_seed_prepared**, formed by adding one H_c and one LACT_c to the original recycling inventory. This preparation is part of the declared macro premise, not a result that the untouched recycling seed supports every macro. The restricted-context study separately handles internal resource production without additions.

## Lower bounds

### No errors

Each of m independent bits must be queried at least once; otherwise two masks differing only in an unqueried bit remain possible. One macro per bit achieves m.

### One individual bit flip

Follow a policy along the all-00 transcript. Every gate must eventually be queried. If this already takes more than m macros, the lower bound m+1 is established. Otherwise each gate is queried once in the first m macros. On the last previously unqueried gate, return 01 instead of 00. Both the all-zero mask and the mask with only that gate set to one explain this transcript using one corrupted report bit. They require different answers, so another macro is necessary. The two explanatory masks are fixed throughout their respective runs.

### Two individual bit flips

Along the all-00 transcript, every bit must be queried at least twice: a bit queried zero times could have either value, and a bit queried once could actually be one with both report bits flipped. If the policy already uses more than 2m macros, the desired lower bound holds. Otherwise the last required second query occurs at macro 2m. Change its reported pair from 00 to 11.

The all-zero mask explains the transcript with two errors in that last pair. A second mask, with only this queried bit equal to one, explains it with two errors in the first 00 pair for the same bit and none in the final 11 pair. Both are feasible within the global budget, so at least one further macro is required. Therefore Q≥2m+1.

This argument is valid for adaptive policies: before the final changed response both possible executions share the same history and take the same commands. It does not assume independent error budgets for different gates.

## Matching constructions

### Error budget one

Query every bit once. Any unanimous pair is correct because reversing both reports would need two errors. At most one pair can be mixed (01 or 10). If there is a mixed pair, it consumes the entire one-error budget, so repeating that bit produces a clean pair and resolves it. Cost is at most m+1.

### Error budget two

First query every bit once and count the mixed pairs.

**No mixed pairs:** The initial answers are all correct, or exactly one entire unanimous pair was wrong and used both errors. Re-query bits. If the new pair agrees unanimously with the first, that bit is certain: four erroneous reports would be needed to make both pairs wrong. If a new pair is mixed, at least one error occurred during this re-query, which rules out a wrong initial unanimous pair anywhere; all initial answers are then known correct. If a new pair is unanimously opposite, the two candidate values each require two errors across those two pairs. A third query of that bit is clean and resolves it; because either candidate has already spent the whole budget, all other initial unanimous answers are correct. At most m initial queries, m re-queries, and one final query are needed: 2m+1.

**One mixed pair:** That pair uses at least one error, so every other initial unanimous answer is correct. Re-query the mixed bit. If its new pair is unanimous, the opposite interpretation would require three errors across these two pairs, so the new unanimous value is correct. If it is again mixed, the two errors are spent; one more clean macro resolves the bit. Cost is at most m+2≤2m+1.

**Two mixed pairs:** They use the whole budget. Re-query each mixed bit once for a clean answer. Cost is m+2≤2m+1; this case requires m≥2. More than two mixed pairs cannot occur within the model.

These constructions and the lower bounds establish the formulas for every m≥1. Computation was confined to the ten declared finite cases; the general-m statement is analytical, not an assertion that additional cases were executed. No e>2 formula is claimed.

## Independent computational verification

`independent_review.py` imports none of `closed_macro.py` or its source-model parser. The producer stores capped cost vectors and evaluates states in a monotone sum order. The checker instead uses sparse dictionaries of still-feasible masks, independently rebuilds every transition, checks complete reachability, and computes ranks by a synchronous least fixed point. It verifies each declared Bellman minimum, the selected action, and the specified lowest-index tie break.

| m | e | Belief nodes | Exact worst-case macros | Correct completed traces |
|---:|---:|---:|---:|---:|
| 1 | 0 | 3 | 1 | 2 |
| 1 | 1 | 6 | 2 | 6 |
| 1 | 2 | 11 | 3 | 22 |
| 2 | 0 | 9 | 2 | 4 |
| 2 | 1 | 18 | 3 | 20 |
| 2 | 2 | 43 | 5 | 116 |
| 3 | 0 | 27 | 3 | 8 |
| 3 | 1 | 54 | 4 | 56 |
| 3 | 2 | 179 | 7 | 440 |
| 4 | 1 | 162 | 5 | 144 |
| **Total** | | **512** | | **818** |

The checker validated 1,256 action choices, 5,024 action/response combinations, 818 complete truth-consistent policy traces, and 2,336 visited policy prefixes. Different ordered mixed pairs remain distinct observation histories even when they lead to the same belief. Counts stop when the saved policy stops; no fictitious errors are appended after diagnosis.

Three deliberate certificate mutations were rejected: an understated rank, a wrong successor branch, and an incorrect terminal context. The original specification, producer, results, inputs, and certificates were not changed. `VERIFICATION.json` includes hashes binding the review to those exact files.

## Boundary controls

The independent replay confirms the saved m=3, e=1 policy succeeds on all 56 within-budget terminating words. When the actual budget is enlarged to two while retaining the same policy, the replay yields 56 correct terminations, **24 wrong terminations**, and **192 observation branches with no response admitted by the declared one-error model**. The latter are outside-model interruptions, not successful diagnoses. These counts are combinatorial trace counts, not error probabilities.

A fixed-gate violation also breaks the mechanical guarantee: an active probe succeeds, the gate is then disabled, and its inverse blocks. Material does not return. This failure is an action/model fault, not an erroneous report.

Finally, if a controller issues an inverse only after a recorded PASS, a single false BLOCK after a real PASS can leave the changed inventory unreversed. Always completing the exact pair removes this particular dependence on the report. It does not make arbitrary actuators or changing catalysts reliable.

## Interpretation

This lane gives an exact design rule: in this model, completing material restoration before using the report for the next decision can preserve closure under bounded record corruption, and adaptive querying uses fewer worst-case commands than uniformly repeating every gate e+1 times. For m=3 the comparisons are 8 versus 12 commands at e=1 and 14 versus 18 at e=2. The comparator is the declared uniform repetition schedule, not a claim against every conceivable competing controller.

The result is rigorous within the stated class and is useful alongside the restricted-context and resource-access results. A separate literature comparison must determine novelty; this review does not claim that bounded-lie diagnosis or repetition coding is new. Independent checking here means a separate implementation and proof review in the same session, not independent experimental replication.
