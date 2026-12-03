# Changing contexts: restoration, reservation scope and versioned diagnosis

## Result

The fixed-catalyst assumption in the previous restoring-diagnosis results is essential. This pass replaces the earlier single failure example with an exact obstruction: if a gate can be permanently disabled immediately after its first successful command, no later sequence of the remaining source commands can restore the original material state. The source has a separate extent marker for each reversible pair, so the lost return path cannot be substituted by the other two pairs.

A useful conditional repair is to make context coordination an explicit operation. A reservation held across one probe/inverse pair protects that material return. A reservation held across the whole diagnostic experiment additionally preserves one common context snapshot. These are different guarantees. Per-pair material closure alone does not make multiple readings refer to the same global context.

All results concern the pinned untimed logical reaction model. The implemented reservations defer permission-change requests. They do not stop a physical enzyme from degrading, bypass an unavailable inverse reaction, or establish a biological mechanism for enforcing these permissions. Source and authority boundaries remain intact.

## 1. Preserved source and frozen design

The baseline is `37ab526faec9c1f16c2b1203f6b2f5ffa8a57668`. The input files are byte-identical copies of the already public source token contract and seed specification. The same ten material coordinates, three catalytic assertions and six directed source commands are retained.

`FROZEN_SPEC.json` was written before execution. It declares two studies:

1. For both **original** starting inventories, every catalyst mask and every initially successful directed command: disable that command's gate permanently and enumerate the entire remaining reachable set.
2. For two resource-ready inventories, compare immediate changes, per-pair reservations and full-batch reservations under every no-change or single-toggle schedule of the fixed six-command experiment.

The second inventory in the comparison is explicitly **prepared recycling**, with one H_c and one LACT_c added, as in the previous macro study. The no-go enumeration uses the untouched original recycling seed. These must not be conflated.

The freeze is local and auditable, not external preregistration. A failed illustrative two-switch witness was corrected transparently after execution; the original specification and failed script remain preserved. The primary single-switch design and success criteria did not change.

## 2. A source-specific impossibility theorem

For material state x define three signed markers:

\[
q(x)=(-x_{\mathrm{PYR_c}},\;x_{\mathrm{LACT_e}},\;x_{\mathrm{BPG13_c}}).
\]

The forward LDH command changes only the first marker, by +1. Forward transport changes only the second, by +1. Forward GAPDH changes only the third, by +1. Their inverses change the corresponding marker by -1. The resulting marker map on the three forward stoichiometric vectors is exactly the 3-by-3 identity.

Suppose the first successful command belongs to pair j. Its marker changes by +1 or -1. Permanently disabling gate j blocks both directions of that pair. Every remaining command leaves marker j unchanged. Therefore every future reachable state retains the nonzero marker difference from the original state. Exact material return is impossible.

This conclusion is independent of how clever the subsequent controller is, how much memory it retains, or how many times it retries. It follows from the allowed transition set. Adding a new physical pathway, external material exchange or an independent compensation mechanism changes the model and may remove the obstruction; none is silently assumed here.

There is a corresponding diagnostic no-go. If all eight masks are initially possible and the only gate observations arise through source commands, a guaranteed identifying policy must eventually perform an informative eligible command. In an admitted context where it succeeds, the permitted immediate-disable adversary can strand the marker. Consequently, no such policy can guarantee both full identification and material restoration against this adversary. A policy that never changes material avoids the failure but cannot identify every gate in this observation contract.

### Exact source checks

All 28 eligible first-success cases were executed: 24 from the all-one seed and four from the original recycling seed. The complete post-disable reachable closures contain 69 state occurrences and 96 enabled edges in total across these separate cases. None contains its original material state. An independent set-closure implementation checks 414 candidate command transitions and all marker certificates. These counts are exhaustive model cases, not empirical probabilities.

## 3. Explicit coordination repairs

The comparison uses the three source reaction pairs in LDH, transport and GAPDH order. For each pair it chooses an initially eligible direction, then always executes its inverse. There are 22 perturbation schedules: no change, or a toggle of one of three gates at one of seven command boundaries. Across eight masks and two ready seeds, this gives 352 cases per mode.

### Immediate changes

A requested toggle immediately changes the effective gate. A toggle between a successful probe and its inverse can block the return. Conversely, toggling an inactive gate on between commands can let the inverse run without a preceding forward success when its inputs already exist.

### Per-pair reservation

Before each pair, acquire that gate's current permission for the pair. Defer its change requests until both commands finish. Requests concerning other gates may still take effect immediately. Every pair is materially closed under this contract, but different pairs may observe different global epochs.

### Full-batch reservation

Atomically acquire all three permissions before the experiment, and defer every change request until the entire experiment ends. All probes then refer to the same acquired context. Release applies pending changes afterward. The diagnosis is valid for the acquired epoch, even if the released current context has changed.

The stored snapshot fields are ground-truth audit fields, not extra observations given to the diagnostic decoder. The decoder uses the paired status records. Reservation acquisition grants consistency; it does not reveal gate values directly to that decoder.

The code uses the word `lease` in mode names. Here it is an **untimed reservation**. It does not implement real-time expiration, clock synchronization, crash recovery or lease-renewal costs. It requires an authority that can mediate the modeled permission updates. A physical loss of catalytic ability that bypasses that authority is still the no-go case.

## 4. Results and the importance of the reported epoch

| Mode | Cases | Material restored | Decodable paired record | Record equals initial mask | Record equals current mask after release |
|---|---:|---:|---:|---:|---:|
| Immediate changes | 352 | 316 | 316 | 172 | 160 |
| Per-pair reservation | 352 | 352 | 352 | 256 | 112 |
| Full-batch reservation | 352 | 352 | 352 | 352 | 16 |

The final column is not a ranking of reservation quality. Full-batch mode intentionally reports the acquired context, while all 336 change-request cases apply a different context on release. Only the 16 no-change cases still match current state afterward. Calling all those historical diagnoses “current” would be a semantic error, not an arithmetic error.

The immediate mode loses material return in 36 cases. The reservations eliminate those failures under the declared coordinated-update contract. Every true status in this pass is observed without corruption so that context variation is isolated from the earlier record-noise question.

### Composition with the earlier noisy-record policy

If the full-batch reservation is held until an adaptive diagnostic run finishes, its effective gate mask remains fixed. The previous bounded-record-error proof then applies to that acquired snapshot. In particular, the earlier three-gate one-error eight-command bound remains a **conditional composition result**, excluding reservation overhead. This pass executes the six-command noiseless comparison, not a new noisy dynamic-gate benchmark. Releasing the reservation between adaptive repeats would lose the common-context premise.

## 5. Materially closed local cycles can produce a context that never existed

With only a single toggled gate, the collected per-pair tuple corresponds to either the pre-change or post-change context. The full enumeration confirms this. It may nevertheless be neither the initial target nor the final target chosen by a caller.

Two changes expose a stronger problem. Start with the mask 001 in LDH/transport/GAPDH order. The first pair observes LDH=0 and closes. While the second gate is reserved, turn LDH on and GAPDH off. The effective context sequence is

\[
001\;\longrightarrow\;101\;\longrightarrow\;100.
\]

The remaining pairs observe transport=0 and GAPDH=0. The collected tuple is 000, which **never existed as a global effective context**. Every material pair still closed.

This is a precise cross-level closure distinction: correct local restoration and individually valid observations do not imply that their assembled interpretation is a simultaneous global state. The repair is to report the individual epoch scope, or obtain a common snapshot contract when simultaneity is required.

The original predeclared example attempted to change the second gate at the boundary where its reservation had already been acquired. The implementation correctly deferred that change, and the proposed fractured-read assertion failed. We preserved this failed version and used the still-unread third gate in the corrected illustration. `WITNESS_CORRECTION.json` records the cause, fix and detection rule. No failed primary result was relabeled as successful.

## 6. Two separate identifiability limits

**Initial context:** a hidden gate change before its relevant observation can erase the distinction between two initial masks. The saved witness compares an initial 001 mask whose GAPDH gate switches off before it is queried with an initial 000 mask that never changes. Their status records and material endpoints match. There is no observation of the original differing value.

**Current-at-report context:** a gate can change after the last relevant observation. Two runs can have identical records and endpoints but different current contexts. No estimator based only on those records can correctly identify both. A versioned snapshot or atomic observation/report boundary is an added guarantee, not something an inference algorithm can manufacture.

These are information limits within the observation model. They do not claim all changing systems are unknowable. Additional change notifications, time-resolved sensors, known transition models or a different estimation target can provide additional information.

## 7. Independent verification and controls

The producer uses tuple states and breadth-first graph enumeration. The independent checker imports none of that code. It uses dictionary-valued reactions, monotone set closure, and a pair-oriented reservation interpreter. It independently checks the complete event history, material update, request deferral, release, epoch and decoded target for all saved cases.

It verifies 28 no-go cases, 414 no-go transition checks, 1,056 comparison cases, 6,336 primitive-command checks, and seven targeted witness runs. Three deliberately altered certificates are rejected: a missing reachable set, a false material-restoration flag and an acquired-epoch diagnosis falsely labeled current. An executed bypass mutation applies a supposedly deferred catalyst loss immediately and correctly breaks material return.

The same-session separate implementation is not an outside replication. No biological data or kinetic parameters were fitted. All source, design, producer, result and verifier hashes are retained.

## 8. Significance, prior art and the missing physical bridge

This gives the ControllerGate coupling boundary a concrete job: establish which permissions must remain available until a compensation or experiment finishes, and label the context epoch to which a diagnosis applies. The required scope depends on the claim. One pair's material return needs a narrower reservation than one globally consistent diagnostic snapshot.

Concurrency correctness and snapshot semantics are established computer-science topics. Herlihy and Wing's primary linearizability paper formalizes reasoning about operations as taking effect at a definite point within their invocation/response interval. That supplies relevant context for versioned claims and simultaneous-state semantics; this work does not claim to invent transaction isolation or linearizability. [P1]

The contribution here is the exact source-specific obstruction and its integration with restoring diagnostic experiments. It is a useful component of the methods paper, not a standalone major biological or fundamental-physics discovery. It does not select fourteen functional layers. The source's three independent reaction extents explain its three stranded markers.

A faithful biological extension must identify a real mechanism that supplies the required return-path availability, or else model the chance and consequences of its loss. A software reservation can regulate owned logical state. It cannot ensure that a protein remains active, that energy is available, or that no hidden pathway consumes the products. Those are the remaining physical questions this experiment makes explicit.

## Simple breakdown

1. If a required return path disappears permanently, a smarter controller cannot necessarily undo the change. This source has an exact proof of that obstruction.
2. Protecting a probe and its inverse together repairs material return when permission changes are controllable.
3. Protecting each pair separately does not guarantee that all readings describe one common global state.
4. A full experiment reservation preserves one acquired snapshot, which must still be labeled with its epoch after release.
5. The previous noisy-record result can be composed with that stronger reservation contract; its physical cost and feasibility are still separate questions.

## References and reproduction

**P1.** Maurice P. Herlihy and Jeannette M. Wing, *Linearizability: A Correctness Condition for Concurrent Objects*, ACM Transactions on Programming Languages and Systems 12(3), 463–492 (1990), DOI 10.1145/78969.78972. Primary author-hosted paper: https://www.cs.cmu.edu/~wing/publications/HerlihyWing90.pdf . Used for established concurrency context, not as independent validation of TORUS or these reaction semantics.

Run `python verify_changing_context.py` to check the saved certificates. Run `python changing_context.py` to regenerate the producer outputs. Both use only the Python standard library and resolve included inputs relative to their script. Verification writes a fresh receipt; use a copy when preserving published hashes.
