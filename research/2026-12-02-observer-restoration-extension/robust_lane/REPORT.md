# Adaptive diagnosis after material restoration

## Result and scope

The earlier safety objection to choosing an inverse command from a possibly corrupted PASS/BLOCK record does not rule out all adaptation. Execute the probe and its exact inverse unconditionally, and make the next decision only after that pair has finished. In the declared fixed-gate, exact-action model, each pair restores material regardless of the two recorded statuses. The records can then guide the choice of the next complete pair.

This is a new controller policy and a precise refinement of the earlier conclusion. It is not evidence that an actual biochemical reaction can be reversed on demand without energy, time, side reactions or an intervention apparatus.

For m independently unknown fixed binary gates and at most e corrupt individual status bits across the entire run, the exact minimum worst-case number of complete two-command pairs is:

| Error allowance | Optimal pairs | Primitive commands |
|---|---:|---:|
| e = 0 | m | 2m |
| e = 1 | m + 1 | 2m + 2 |
| e = 2 | 2m + 1 | 4m + 2 |

These are optimum bounds within the class that completes each restoring probe/inverse pair before choosing another pair. We do not claim optimality over arbitrary interleavings of primitive actions, different physical sensors, changing catalyst contexts or actuator faults.

For the source model's three gates, the one-error bound improves from 12 commands under uniform fixed repetition to 8, and the two-error bound improves from 18 to 14. The latter 14 is the arithmetic value 4m+2 with m=3; it does not select fourteen TLD layers.

## Model and material-return proof

The initial material inventory admits at least one direction of every chosen reversible reaction pair. The gate bit is fixed throughout a run and is shared by both directions. A blocked action leaves the inventory unchanged. A successful action applies the exact stoichiometric update; its inverse is available immediately afterward and cancels that update.

For a queried gate bit b, always issue the eligible direction followed by its inverse:

* If b=0, both commands block and the material remains at its starting value.
* If b=1, both commands pass and the second restores the first command's material change.

The true emitted pair is consequently bb, either 00 or 11. Status corruption changes recorded bits, not execution. Thus every completed pair returns the material state, irrespective of the diagnosis policy. This is a compositional restoration guarantee: a sequence of closed pairs is itself materially closed.

The source check executes every pair under every one of the eight catalyst masks for the all-metabolites-one seed and the recycling seed prepared with one H_c and one LACT_c token. All 48 seed/mask/pair cases return the exact complete source state and emit the predicted repeated bit. The abstract m=1,2,4 extensions are information models; only m=3 is instantiated against this source reaction contract.

## Proof of the optimal bounds

### No corrupt bits

Query each gate once, requiring m pairs. Any gate that is never queried can take either value without changing the record. Every correct policy must therefore query all m gates in the worst case.

### At most one corrupt bit

Query each gate once. A unanimous pair is correct, since making 00 look like 11 or conversely would require two corrupt bits. At most one pair is mixed. If a mixed pair occurs, the single allowed error has already been spent; repeating that gate gives its correct unanimous value. This uses at most m+1 pairs.

The lower bound follows because every gate must be queried. An adversary can produce one mixed pair, which by itself is compatible with either gate value at cost one error. An additional query of that gate is necessary. Thus m+1 is both sufficient and necessary.

### At most two corrupt bits

First query every gate once.

1. If no pair is mixed, at most one unanimous pair can be wrong. Requery gates until the result is certified. If a conflicting unanimous pair occurs, the two incompatible values have consumed two errors under either surviving explanation. Every other gate's first unanimous value is then correct. One third query of the conflicting gate resolves its value. If a re-query is mixed instead, its at least one spent error rules out a two-error corruption of any initial unanimous pair; every initial value is then correct. This needs at most 2m+1 pairs.
2. If exactly one pair is mixed, all other initial unanimous pairs are correct: making one of those wrong would require two additional errors. Repeat the mixed gate. A unanimous response gives the truth; another mixed response exhausts the budget and a third query gives the truth. This needs at most m+2 pairs.
3. If two pairs are mixed, the budget is exhausted. Requery those two gates once each. This needs m+2 pairs.

Since m+2 <= 2m+1 for m>=1, the upper bound is 2m+1.

For necessity, follow a putative policy along an all-00 history. Until every gate has been queried at least twice, a gate queried only once could actually be 1 with its two response bits corrupted, so identification cannot be complete. On the query that would give the last such gate its second 00 response, the adversary instead returns 11. The target gate is now compatible with truth 0 and two errors on its latest pair, or truth 1 and two errors on its earlier pair. At least one further query is required. There have already been at least 2m queries, so the worst case needs at least 2m+1.

## Exact computation and certificates

`SPECIFICATION.json` was written before this study was executed. It records all ten cases, the assumptions, analytical conjectures, negative controls and a state cap of 400,000. This is a local frozen design, not external preregistration.

The solver stores one capped cumulative mismatch count for every candidate gate mask. A response adds its Hamming distance from each candidate's true repeated bit. Candidates exceeding the error allowance are impossible. Every non-self transition strictly increases the sum of these capped counts, allowing an exact minimax dynamic program. A self-loop action cannot guarantee progress against the declared adversary and is excluded as a winning next action at that state.

The ten cases contain 512 reachable belief states in total:

| m | e | Belief states | Optimal pairs | Primitive commands | Uniform fixed-repetition commands |
|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 3 | 1 | 2 | 2 |
| 1 | 1 | 6 | 2 | 4 | 4 |
| 1 | 2 | 11 | 3 | 6 | 6 |
| 2 | 0 | 9 | 2 | 4 | 4 |
| 2 | 1 | 18 | 3 | 6 | 8 |
| 2 | 2 | 43 | 5 | 10 | 12 |
| 3 | 0 | 27 | 3 | 6 | 6 |
| 3 | 1 | 54 | 4 | 8 | 12 |
| 3 | 2 | 179 | 7 | 14 | 18 |
| 4 | 1 | 162 | 5 | 10 | 16 |

Every within-budget truth/response path was replayed to the policy's actual stopping point. All terminal diagnoses were correct. These paths are exhaustive symbolic error scenarios, not empirical trials or equally probable samples. The separate verifier imports no producer code: it uses sparse live-context costs, rebuilds the graph, and recomputes least-fixed-point ranks. It checked 512 belief nodes, 1,256 actions, 5,024 responses, 818 complete within-budget traces, 2,336 policy prefixes and all 48 source macro cases. Three deliberately malformed certificates were rejected. Its separate receipt records these checks.

## Failure controls and the boundary of the guarantee

The policy designed for one error was also deliberately exposed to two. Across the enumerated truth/response scenarios, it produced 24 wrong terminal diagnoses and 192 histories outside its admitted model, alongside 56 correct diagnoses. These are counts of finite response paths, not probabilities. One explicit failure is truth 000 with reports 00,00,11: two flips on the third pair make the one-error policy conclude 001.

Material restoration still holds under those status errors because the physical pair executes independently of the report. It can fail under an actuator/context change: disabling a catalyst after a successful forward action makes its inverse block. This negative control is executed and retained. Fixed gates and exact inverse actions are therefore substantive assumptions, not incidental implementation choices.

The prior study's single-status-dependent rollback failure remains valid for that earlier controller. The present correction is to move the adaptive decision boundary after restoration. It does not rewrite the prior failed experiment.

## Relevance to TORUS, TLD and ControllerGate

The useful connection is functional. The controller separates a local material cycle, a persistent observer record, and a decision about the next cycle. The endpoint may close while information accumulates. This supplies a concrete implementation of one multi-level closure idea and a measurable improvement in the specified diagnostic task.

The result supports a methods paper combining restored-state diagnosis, resource preparation, observer projections and auditable certificates. Active diagnosis, error-correcting queries and reversible control are established fields; no global novelty claim is made before a broader comparison. The frozen gate model does not yet show a biological advantage, a TLD-specific predictive advantage over an equally informed general controller, a physical collapse effect or a unique 10/1/3 architecture.

## Reproduction

Run `python closed_macro.py` from any directory; inputs resolve relative to this file. Run the separate `python independent_review.py` to verify the saved certificates. The producer writes deterministic policy/certificate content; elapsed-time metadata may vary. Preserve the frozen specification and source input hashes when extending the model.
