# Cross-review: maximal justified restoring diagnosis

## Verdict

**PASS WITH SCOPE NOTES. No blocking scientific or implementation conflict found.** The eight-command class-identification policy, prior-refutation labels, and 1.75-bit information statement are correct for the stated fixed-context source model and explicit uniform context prior.

This review read the report, frozen specification, principal results/summary, source reaction contract, controller implementation and independent verification receipt. It imports neither producer nor checker. A separate dictionary replay verified the complete compatibility set and supplied-prior status for all 24 new records and all 16 preserved legacy records:968 candidate command transitions. It did not repeat the full 18,360-state certificate calculation, which the lane's independent verifier already covers.

## Eight-command policy

The source recycling inventory initially permits only the forward GAPDH test. If that gate is off, the four GAPDH-off masks remain equivalent. If it is on, the resulting material enables LDH. If LDH is off, transport cannot be supplied with lactate and the two masks 001/011 remain equivalent. If LDH is on, a second GAPDH event supplies a proton alongside lactate, making the transport test informative.

The successful transport branch requires three preparation commands plus transport. The independent source extent markers (-PYR_c, LACT_e, BPG 13_c) show that each successful forward extent needs a cancelling reverse extent for material return. Four successes therefore require four reverse commands. The lower bound is eight, and the displayed policy attains it. Branch lengths 1,3,7,8 and class sizes 4,2,1,1 agree with the saved traces. The maximum is eight; their uniform-mask mean is 25/8.

The report correctly distinguishes class identification from impossible full raw-mask identification at the original seed. The prepared seed's six-command worst case targets a finer eight-singleton partition and includes externally added H_c/LACT_c. Its return is to that prepared state, not to the original unprepared inventory.

## Prior membership: refuted is not the same as unjustified

For full-domain compatible set B and supplied prior P, the implementation uses the correct set logic: B subset P entails membership within the model; disjointness refutes membership; partial overlap is undetermined. The phrase refers to whether the true context belongs to P, not proof of a complete probability model.

Every legacy short trace is compatible with four raw contexts. Each compatibility set intersects prior {000,111} but is not contained in it. Consequently all 16 exact-singleton assertions lack full-domain support, while all 16 prior memberships remain undetermined. The code does not claim that observations detected the 12 known out-of-prior cases. The true-mask fields are used only for evaluation assertions and are not read to select controller actions or construct the evidence belief.

The full recycling classifier refutes the prior for classes {001,011} and{101}, leaves the four-context class undetermined, and entails membership for{111}. This agrees with the three refuted/four undetermined/one entailed count over uniform raw masks.

## Entropy statement

Under the declared uniform distribution on eight raw masks, the class probabilities are 1/2,1/4,1/8,1/8. Direct exact rational arithmetic gives H(C)=7/4 bits and H(M|C)=5/4 bits. These add to the three-bit raw-context entropy.

Every permitted transcript has the same conditional distribution for contexts in one behavioral class. Hence M to C to transcript is a Markov relation, and the context mutual information cannot exceed H(C). The complete class classifier attains that value. Independent controller randomness cannot reveal distinctions inside a class because it is independent of the hidden mask.

The report correctly ties 1.75 bits to the seed, action/observation interface and uniform raw-mask prior. It is not the unrestricted capacity over arbitrary chosen priors: assigning equal total probability to the four classes would give a two-bit class entropy. It is not a physical or thermodynamic entropy measurement. The prepared comparison's 1.25-bit gain uses the same uniform raw-mask prior, so that difference is correctly scoped.

## Integration with the changing-context result

There is no contradiction between the lanes. This classifier requires a single fixed context for the whole record. The changing-context lane shows that separately closed pairs can collect observations from different epochs and, with two changes, assemble a mask that never existed globally.

A per-pair material reservation alone therefore does not justify importing this class theorem or its entropy ceiling into a changing-context run. A whole-experiment common context reservation restores the fixed-context premise, provided its environmental guarantee is actually enforced. The resulting diagnosis describes the acquired epoch; it must not be relabeled current after pending changes apply on release.

For root's publication prose, keep that dependency explicit. The safe composition is an acquired-snapshot class result under a shared epoch, with model completeness and record integrity still declared assumptions.

## Small wording suggestion

The report says the certificate proves optimality over “all six-command primitive policies.” Context makes its intended meaning clear, but “all policies formed from the six permitted primitive commands” avoids a possible reading that the policies themselves have length six. This is editorial, not a scientific defect.

The compact JSON receipt records the reviewed file hashes and execution counts. No source-lane files were modified.
