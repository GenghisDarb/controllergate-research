# Task-dependent observer requirements in the ten-coordinate ControllerGate model

## Result and scope

The strongest new result is an exact distinction between **reconstructing a material snapshot**, **monitoring whether a known command took effect**, and **identifying which successful command occurred**. The same source-defined system needs different measurements for these different questions. This provides a concrete, reproducible form of the TORUS/TLD claim that observer requirements and closure judgments depend on the retained view and history. It does not establish a unique fourteen-layer physical architecture.

We froze the targets, state domains, comparison rules, error grid and failure witnesses before execution. The `H_c` candidate was identified by inspecting the source stoichiometry, and is explicitly described as an informed candidate, not a blind prediction. A second implementation verified all results without importing the producer. [F, R, V]

| Inference target and supplied information | Minimum named material coordinates | Number of minimum subsets |
|---|---:|---:|
| Snapshot on the full stoichiometric displacement span, conservation class known | 3 | 70 |
| PASS/BLOCK of one known command, adjacent before/after readings | 1 | 1 |
| Which of six successful single commands occurred, or no material change | 2 | 3 |
| Snapshot on the complete all-one reachable graph, class known | 3 | 70 |
| Snapshot on the complete recycling-seed reachable graph, class known | 2 | 3 |
| Snapshot on the union of both complete graphs, seed class unknown | 3 | 5 |

All 1,024 subsets of the ten named coordinates were enumerated. These are exact domain-specific counts, not sampled success rates. The unique single coordinate for known-command monitoring is `H_c`. [R: summaries]

## 1. The architecture interpretation was preserved

The later source specification gives a functional interpretation, rather than merely adding counts:

| Role | Implemented meaning in the prior specification |
|---|---|
| Ten-part engine | Ten metabolite inventory components |
| One coupling boundary | One atomic commit boundary |
| Three shell services | Propose an action; reconcile availability and resources; certify the source transition |
| Catalyst context | Three independent active-catalyst assertions supplied to the engine |

The source explicitly distinguishes catalyst permissions from shell services. Their shared count of three does not make them identical. This audit retains those typed roles. It also does not replace the broader TORUS observer terms with these software services. [S2: `engine`, `coupling`, `shell_roles`, `catalyst_boundary`]

What the present model lets us test is which material records make a proposed/certified event distinguishable, and which contextual uncertainty remains after closure. What is still missing for a stronger architecture claim is a source-defined additional dynamics or resource advantage that an equally informed generic controller cannot reproduce. A service decomposition can be useful and correct without yielding extra predictive information merely from its names.

## 2. Why three snapshot coordinates can become one monitored coordinate

Let the three forward reaction extent increments be the columns of the ten-by-three stoichiometric matrix `S`. Reverse commands use the negative columns. A known material conservation class has the form

\[
x=x_0+S\xi,\qquad \operatorname{rank}(S)=3.
\]

For coordinate selection matrix `P`, a snapshot determines every material displacement on this span exactly when

\[
\operatorname{rank}(PS)=3.
\]

If the rank is lower, a nonzero extent difference `z` satisfies `PSz=0`, while `Sz` is nonzero. The two material states then have the same measured coordinates. The audit exports an integral extent difference and two nonnegative integer states for every one of the 143 rejected subsets. Those witnesses concern the whole displacement span; they are not all claimed to be reachable from either particular seed. [R, W]

Known-command monitoring asks a different question. For a single commanded update `a`, the source model is

\[
x'=x+b\nu_a,\qquad b\in\{0,1\}.
\]

Here `b=1` means the command passed its catalyst and material checks. The measured change is

\[
\Delta y=bP\nu_a.
\]

The exact necessary-and-sufficient condition for uniformly distinguishing PASS from BLOCK, for each possible known command, is therefore

\[
P\nu_a\ne0 \quad\text{for every command }a.
\]

The monitor is not supplied the hidden catalyst permissions. If both the complete current material state and all permissions were known and the deterministic contract trusted, the commanded outcome could instead be computed without a new measurement. The single-coordinate result is an observation certificate under the stated information boundary, not an unconditional lower bound for every possible observer.

This is weaker than rank-three snapshot reconstruction. The source `H_c` coordinate changes by one token in one direction or the other for every successful command. It remains unchanged for every blocked command. Thus a known command plus adjacent `H_c` measurements identifies its status. No other single material coordinate participates with a nonzero displacement in all six commands. [S1, R]

With exact initial inventory and the commanded action sequence supplied, induction gives

\[
x_t=x_0+\sum_{k<t} b_k\nu_{a_k}.
\]

The full material history can therefore be reconstructed from this one observed coordinate and the known commands. The program verified all command words through length four, both seeds and all eight fixed catalyst contexts: **24,880 words and 94,560 action steps**, with exact reconstruction at every step. It inferred statuses from `H_c` changes; it did not read the source status labels to perform reconstruction. [R: history_reconstruction; V]

This is known-initial-state monitoring. It is not a claim that one instantaneous reading reveals an unknown ten-component initial state.

## 3. Removing command identity changes the answer

If the action identity is unavailable, a nonzero increment only reveals that something happened. For example, LDH-forward and MCT-forward both decrease `H_c` by one token. Their effects cannot be distinguished by that coordinate alone.

For one unknown successful command, the exact test is that the seven vectors

\[
\{0,P\nu_0,P\nu_1,\ldots,P\nu_5\}
\]

are all different. Three two-coordinate sets pass:

- `LACT_c` and `NAD_c`;
- `H_c` and `LACT_c`;
- `NADH_c` and `LACT_c`.

The zero signature means no material change. It cannot identify which blocked command was attempted. The audit exports colliding signatures for all 139 failed subsets. [R, W]

A separately declared linear aggregate, using the fixed weights 1 through 10 in source-resource order, gives the six distinct nonzero successful signatures `3, -3, 6, -6, -7, 7`. One numerical output then separates the seven outcomes. This is a different measurement class: computing that aggregate might require acquiring all ten physical readings. It does not establish a one-sensor hardware implementation. [M, R: weighted_aggregate]

## 4. Domain and conservation-class knowledge matter

The all-one seed reaches exactly 18 material states with 58 enabled directed edges. The recycling seed reaches exactly six material states with ten enabled directed edges. The latter finite set can be identified from two coordinates even though the whole stoichiometric span has rank three. Its minimum pairs are `LACT_c` together with one of `BPG13_c`, `Pi_c`, or `GA3P_c`. [R: graphs and summaries]

There is no contradiction: injectivity on six discrete states is a weaker requirement than injectivity on a whole three-dimensional displacement span. Earlier failure of pairs drawn from the three selected observer readouts does not prove that every possible pair fails on the smaller finite graph.

When the observer is not told which of these two conservation classes applies, the complete union has 24 distinct material states. Only five three-coordinate sets identify every state in that union. They all contain `H_c` and `LACT_c`, plus one of `BPG13_c`, `Pi_c`, `GA3P_c`, `LACT_e`, or `H_e`. Thus knowing the initial class changes which sensors suffice, even when the minimum count stays three. [R]

## 5. Closure can erase endpoint evidence while preserving history evidence

At either seed, all eight catalyst masks have the same full material snapshot. Passive material measurements at that initial instant cannot distinguish those contexts, even if every metabolite is measured.

At the all-one seed, execute each forward reaction immediately followed by its reverse. In every fixed catalyst context the material inventory returns exactly to the seed. Accordingly, the final material state supplies one common endpoint class. Yet the seven `H_c` samples, one initial sample and one after every command, give eight distinct records, one for each catalyst mask. [R: fixed_schedule_aliasing]

The endpoint is closed in material coordinates, while the retained record distinguishes what happened within that cycle. This makes the difference between endpoint closure and history-sensitive closure precise. The record does not physically cause the reactions in this model. It changes the observer's information.

The atomic commit boundary also has an operational consequence: sampling one discrete event at a time supports the single-event inference rule. Batching an event with its inverse can erase its material displacement. A controller or experiment must specify its sampling boundary as part of its observation contract.

## 6. Noise results and an explicit review correction

The noise exercise uses deterministic token-count error bounds, not calibrated biological noise. There are two different decoders:

- If each of two adjacent readings has error at most `epsilon`, and the decoder retains only their difference, the increment error is at most `2 epsilon`. Unit event increments are uniformly distinguishable from zero when `epsilon < 1/4`.
- If the current baseline is exactly known, only the successor reading is uncertain. The corresponding uniform condition is `epsilon < 1/2`.

Both follow by keeping the admissible intervals around zero and the unit increment disjoint. Equality permits ambiguity. The producer and verifier checked 720 exact rational error-grid cases. No ambiguous sample was converted into a false definite answer. [R: noise; V]

The first illustrative paired-error boundary used fractional latent counts, outside the integer source contract. We preserved that earlier script and result in `pre_review/`, corrected the example, and recorded the cause and fix in `REVIEW_CORRECTION.json`. The valid integer examples have different raw reading pairs but the same retained difference. This is deliberately a difference-only ambiguity; retaining an exact baseline supplies stronger information. The correction changes no sensor counts or noise-grid outcomes. [C]

## 7. What the controls establish

The independent verifier used integer minors instead of rational elimination, a set-closure graph builder instead of breadth-first search, and a dictionary transition interpreter instead of the producer's tuple implementation. It checked all 1,024 classifications, all 381 exported failure witnesses, the entire history enumeration and all 720 noise cases. [V]

Coordinate permutation and nonzero coordinate rescaling preserve the three structural criteria on all 1,024 subsets. These controls make the boundary clear: the predictive information is in the transition map, command identity, measurements and retained records. Renaming coordinates or assigning layer names does not supply additional information. A copied-signature mutant that removes `H_c`'s displacement from one event correctly loses the one-coordinate monitoring certificate.

These results are compatible with a functional 10/1/3 interpretation. They do not select that interpretation over an equally informed generic controller, and do not establish that the catalytic triad is the shell triad. The specific structure matters; the arithmetic total fourteen has not become a discriminating invariant.

## 8. Prior art and publication judgment

Observability and target-dependent sensor selection are established research areas. Liu, Slotine and Barabasi's primary study defines state reconstruction from inputs and outputs, studies biochemical sensor selection, and gives a ten-species glycolytic example whose unknown state can be reconstructed from a suitable output history under its kinetic model. Our bounded command model and known-initial-state monitoring question differ. This prior art supports using explicit observer contracts; it prevents claiming that one-output biochemical reconstruction is itself newly discovered here. [P]

The publication-worthy contribution of this lane is as a **verified component of an integrated study**: specify the inference target, retained record, state domain, source semantics and restoration condition; then provide exact certificates and failure witnesses. The change from three snapshot coordinates to one monitored coordinate is a useful concrete result, particularly alongside the separate context-diagnosis and restoration results. It is not, by itself, a major new biological law or sufficient grounds for a fourteen-dimensional physics paper.

The unresolved step is now precise: a stronger TORUS/ControllerGate validation needs a source-defined architectural constraint, dynamics or measurable resource benefit whose predictions differ from a generic controller given the same information and costs. This lane neither supplies that missing rule nor rules out its future existence.

## Evidence references

- **[S1]** `source/source_token_contract.json`, ten material resources and six reaction definitions; source SHA-256 `67eb24b895bc139d4364383ef2f96ef23e65d0599db3421041f627ea5335fb6c`.
- **[S2]** `source/source_prior_seed_spec.json`, later functional role definitions and both seeds; source SHA-256 `76818ba30807ce19de2a5bdad56093aef37140eba5a532ed126c6fbe200a1056`.
- **[S3]** `source/source_causal_history.py`, prior independent transition interpreter; source SHA-256 `9cef3f96795ebf72b261cd2f4f65b4a5997775b8df5633a8d0999f8d92f82ccc`.
- **[F]** `FROZEN_SPEC.json`; SHA-256 `4032987b9badeec656daea902daec7601a46a341282f8be44fa7d64e25ba9f62`.
- **[M]** `MEASUREMENT_CLASS_NOTE.json`, fixed aggregate and acquisition-cost distinction, declared before producer execution.
- **[R]** `SENSOR_RESULTS.json`, exhaustive classifications, graphs, histories, noise and fixed-cycle records.
- **[W]** `FAILURE_WITNESSES.json`, explicit counterexamples for failed structural criteria.
- **[V]** `INDEPENDENT_VERIFICATION.json` and `verify_sensor_audit.py`.
- **[C]** `REVIEW_CORRECTION.json`, with preserved prior bytes under `pre_review/`.
- **[P]** Yang-Yu Liu, Jean-Jacques Slotine and Albert-Laszlo Barabasi, *Observability of complex systems*, PNAS 110(7), 2460–2465 (2013), DOI [10.1073/pnas.1215508110](https://doi.org/10.1073/pnas.1215508110). [Primary full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC3574950/), especially observability definition and “Small Biochemical Networks.”

## Simple breakdown

1. **Three measurements** can identify an arbitrary snapshot within the known material class.
2. **One measurement plus known commands and a known start** can track this model's whole material history.
3. **Two measurements** can tell which successful single reaction occurred when the command is unknown.
4. **A completed material loop can hide all context at its endpoint**, while its intermediate record reveals the context.
5. **The observer's question, sampling and prior information change what can be proved.** This now has exact source-based evidence.
6. **The functional architecture remains a viable interpretation.** Its unique predictive advantage and physical fourteen-layer necessity remain unproved.
