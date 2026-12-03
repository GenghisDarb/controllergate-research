# Cross-review: changing contexts and composed diagnosis

## Verdict

**The substantive no-go, restoration, snapshot and composition arguments pass this cross-review. One single-toggle sentence needs a wording correction.** No producer was rerun, and no source-lane file was edited. The review read the frozen specification, producer, independent verifier, source reactions, claims, saved witnesses and comparison cases, together with the fixed-context class-diagnosis and previous robust-macro reports.

## What is established

**Unique-marker obstruction.** Directly reading all six reaction dictionaries gives marker increments

\[
(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)
\]

for \(q=(-\mathrm{PYR_c},\mathrm{LACT_e},\mathrm{BPG13_c})\). A first success of pair \(j\) produces a nonzero offset in its marker. Permanent loss of both directions of that pair leaves every remaining command unable to change that offset. No sequence of the remaining source commands can restore the original inventory. This proof covers arbitrary controller memory and retry length, while relying on the stated absence of extra pathways, material exchange or independent compensation.

**Material return and common context are different guarantees.** A fixed permission during an eligible forward/inverse pair makes its true record either 00 or 11 and returns its input material. Preserving each pair separately does not make different pairs refer to the same context. The decoder reads statuses; the ground-truth snapshot fields are audit data, not free information supplied to it.

**The corrected counterexample is valid.** The first pair observes LDH=0 in 001. At boundary 2, the MCT permission is acquired before requests are processed; changing the already-read LDH bit and the still-unread GAPDH bit is therefore allowed immediately. The effective contexts are 001, 101, 100. The remaining readings are MCT=0 and GAPDH=0, so the collected tuple is 000, absent from that entire history. Material is unchanged. The original failed illustration and its correction are explicitly preserved; this is not a retroactively successful preregistered witness.

**Boundary ordering is material to the results.** Pair acquisition occurs before same-boundary requests. Pair release follows the second command, before the next boundary's acquisition. Full-batch acquisition occurs before boundary 0; boundary-6 requests are still deferred until final batch release. Reversing these orders can change the numeric table and the failed-versus-corrected witness. The stated specification and both implementations use the same order. The epoch-0 batch answer is valid for acquisition and can become historical after release; it must not be presented as current afterward.

## One wording correction

The reviewed report says that with one toggle the collected tuple can be “neither the initial target nor the final target.” Under this study's single-toggle per-pair contract, it must equal one of those endpoint masks. Reading all 352 saved per-pair cases gives 240 initial-only matches, 96 final-only matches, 16 matching both, and **zero matching neither**.

Replace that sentence with: **“It is not guaranteed to match whichever endpoint the caller chose as the target.”** The following two-toggle witness correctly demonstrates matching neither endpoint nor any intermediate effective context. The correction changes wording, not the primary results.

## Composition with the other lanes

To reuse the existing fixed-context results unchanged, preserve one context from acquisition through the entire diagnostic run, including preparation, adaptive choices or repeated probes, and final compensation/restoration. The class-diagnosis controller particularly needs this because its preparation and reversals are not a succession of isolated adjacent probe/inverse pairs. Its complete compatible-context set and class label then refer to the acquired context, not automatically the context after release.

For the previous noisy-macro result, the same reservation restores the fixed-mask premise, but the other assumptions remain: the seed must make the chosen pair probes eligible, actions and inverses execute exactly, status corruption is bounded over the whole run, and there are no hidden material transitions. The earlier three-gate, one-error eight-command bound is optimal in the stated complete-pair policy class and excludes reservation overhead. It does **not** become an eight-command noisy bound for the unprepared recycling class-diagnosis controller; that combined problem has not been solved here.

A full-run reservation is a sufficient way to supply the existing premise and is needed for the offered composition without further proof. This review does not claim it is the only possible concurrency-control design. An alternative must establish an equivalent invariant or formulate and prove a different target, rather than silently reusing the fixed-context theorem.

## Stronger supplemental illustration from this review

The original corrected witness has six blocked commands. To check that its message is not restricted to idle returns, this review separately evaluated its complement using the source dictionaries. Start with all-one material and context 110. Execute the successful LDH pair, then at boundary 2 change LDH off and GAPDH on while MCT remains reserved:

\[
110\longrightarrow010\longrightarrow011.
\]

All three pairs emit 11, and all six primitive commands succeed. Each pair restores its initial material, but the collected tuple is **111**, which never occurs globally. The supplemental six-step replay, including intermediate materials, is saved in the companion JSON. This is a post-review illustration, not an addition to the frozen single-toggle enumeration or its reported counts.

The separately named `POST_REVIEW_COMPANION_WITNESS.json` and `replay_post_review_companion.py` make this follow-up portable. The script independently interprets the source dictionaries and records all 16 start, acquisition, request, command, release and report events. It preserves the complete effective-context sequence, all six material updates, source baseline hashes, and the chronology after the primary freeze and original-witness correction. Run `python reviews/replay_post_review_companion.py` from the package root. It writes only that supplemental JSON and checks that the source-lane files remain unchanged.

## Scope

The code is a sequential interpreter of declared update schedules and reservation semantics. It does not implement or test a concurrent production service, distributed locking, crashes, timeouts, starvation, clock synchronization, physical enzyme preservation, kinetic control, or a biological experiment. The report explicitly acknowledges these boundaries. No false claim of actual concurrency testing or physical freezing was found. The completed cross-level result is a conditional logical statement: restored local material and correct local readings can coexist with an invalid claim of one contemporaneous global context.
