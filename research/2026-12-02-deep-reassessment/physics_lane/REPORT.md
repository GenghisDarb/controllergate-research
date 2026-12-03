# TORUS physics and constants reassessment

## Outcome and scope

The strongest development found here is a more precise account of **what a measured closure can establish, what transport information it omits, and what additional measurements recover**. Later project work already made substantial computational repairs. This sweep followed those repairs and executed a remaining step: a two-direction orientation certificate with explicit uncertainty and abstention. It also extended the corrected genus-two ghost model beyond its small-coupling neighborhood and repaired a coordinate-dependence in its magnitude.

These are reproducible internal mathematical results. They do not establish that physical space is fourteen-dimensional, that fourteen is uniquely selected, or that an observer creates a black hole. The field equations and constants derivation need separate repairs; improving an orientation assay does not automatically repair them.

This lane indexed the same 23 research files as the parent corpus inventory, with focused reading of the passages recorded in `SOURCE_COVERAGE.json`. It also read the latest retrieved ControllerGate continuity/interpretation records and the later Field Studio phase branch. It did not directly read the unavailable raw Archive 9, perform an exhaustive theorem audit of every historical paragraph, rerun historical million-chain simulations, or examine the two unrelated programming books. Other lanes cover the scalar notebooks, Trust framework, external studies, and retained event records.

Source identifiers P01–P25 refer to the numbered attached research files. Physical LF line numbers and hashes are recorded in the source ledger. Branch and commit pins identify the later public sources.

## 1. Preserve what was actually repaired later

At ControllerGate research head `bc297d65ab238020c5239aa889a32f7b8bf90b98`, the continuity and interpretation documents preserve the 10/1/3 functional interpretation, multiple closure predicates, the corrected observer ancilla, repaired ghost arithmetic, and distinctions between exploratory development and validation. The source summaries do not justify calling all torus-of-tori work merely conceptual.

Field Studio's later branch `agent/v0.4.0-phase-orientation-tld`, pinned to `f80caf8bfb02a0ed607577975ad0de26f9873c78`, contains implemented O(2) transport, independently supplied connection links, sampled winding, cross-spectrum/coherence and uncertainty machinery. Its reviewed mathematics explicitly says that two independent frame directions could remove the scalar orientation ambiguity. Its final report still marks `TLD_DERIVED` blocked and reports no held-out physical result. Both facts matter: real computational development exists, and its validation boundary remains explicit.

The November 20 repair package already distinguishes a scalar sign flip from orientation reversal and constructs observed L-step return with full 2L-step return for several supplied L values. That is earlier repaired work, not a discovery of this sweep. Likewise the November 23 corrections to eta(i), the separating value of chi10, and the partition formula are preserved rather than rediscovered as though no repair existed.

The formal lexicon P22:9–16 also matters: `winner_N` is a closure-mode label, not automatically a physical scale or a number of spatial dimensions. P23:27–32 distinguishes the existing TORUS-BROT dual from the higher-order interlocked ToT-BROT extension.

## 2. New executed result: recover orientation with sufficient information

### The exact conditional statement

Assume the same invertible real linear transport A maps two input directions to two output directions, expressed in registered endpoint frames. Put the directions into columns:

\[
X=[x_1,x_2],\qquad Y=[y_1,y_2]=AX.
\]

Then

\[
\det Y=\det A\det X,
\qquad \operatorname{sgn}(\det A)
=\operatorname{sgn}(\det Y)\operatorname{sgn}(\det X).
\]

One direction is insufficient: identity and reflection about that direction have the same output. Two independent directions remove that degeneracy under the stated transport model. This is elementary linear algebra applied to an actual missing acquisition requirement in the later project pipeline, not a new general theorem.

`orientation_certificate.py` turns that statement into an uncertainty-aware decision. Every measured coordinate has a declared absolute deterministic error bound. The signed area

\[
D(v,w)=v_xw_y-v_yw_x
\]

has an exact interval range over the coordinate box, computed with rational arithmetic. Since the two products use disjoint coordinates, the interval extrema equal the box extrema. Orientation is certified only if both determinant intervals exclude zero. Otherwise the output is unresolved. Missing registration, a missing second direction, missing bounds, and standard deviations supplied as though they were absolute bounds all cause abstention.

The code certifies **orientation under the declared invertible linear model**. It does not infer that the map is orthogonal, infer a full O(2) rotation angle, or establish physical manifold topology.

### What was executed

The frozen design used rational rotation/reflection maps, five input conditioning levels, five error bounds, ten rotations, both parities, and 32 noise realizations per cell.

| Check | Executed outcome |
|---|---:|
| In-contract noisy cases | 16,000 |
| Certified orientation | 7,947 |
| Correctly withheld or unresolved | 8,053 |
| Incorrect in-contract certificates | 0 |
| Registered loops, lengths 3/12/13/14/15/28 | 192 |
| Loop parity agreements with pinned PHASE_V2 transport | 192 |
| Separate exact box-corner evaluations | 4,096 |

The independent computational route enumerated all 16 corners in each of 256 rational coordinate boxes and agreed exactly with the interval construction. It is a separate verification route in this session, not an outside replication. The script includes a deliberately false uncertainty declaration that produces a wrong conclusion, demonstrating why measured calibration bounds are part of the premise.

Closed-loop orientation parity is invariant under independent changes of local O(2) frame: endpoint frame signs cancel in the product around the loop. Individual edge signs can change. The *availability of a certificate* need not be invariant if transforming a rectangular error enclosure makes it looser; that is a separate conditioning issue.

Zero mistakes in these synthetic examples is not an experimental error probability. The guarantee comes from the proof plus valid model and bound assumptions. A real experiment still needs two independent excitations or frame references, a stable common transport map, acquisition calibration, and an agreed operational target.

### Physical information versus coordinate redundancy

A global phase of an isolated quantum state is not an extra observable. A phase relative to a separately registered reference can be observable: for a two-path state, recombination gives a probability `(1+cos(phi))/2`. This distinction prevents a software sign from being mistaken for an extra physical quantity.

Similarly, multiplying a complex scalar by -1 is a rotation with real determinant +1. Complex conjugation has determinant -1 on its two real coordinates. A physical reflection, a chart convention, an antiunitary quantum operation, and time reversal are different objects; a generic quantum complex-conjugation gate has not been constructed here. The two-frame assay is a classical linear-transport statement until a physical realization is supplied.

A reflection-type O(2) loop squares to identity. A rotation's return depends on its angle. Choosing to place a reflection at step 14 creates a 14/28 construction; the choice does not derive fourteen. These distinctions were already present in the later reviewed mathematics and are retained.

## 3. New executed result: extend and normalize the repaired ghost model

The corrected toy family is

\[
\Omega(z)=\begin{pmatrix}i&z\\z&i\end{pmatrix},\qquad
P_{10}(\Omega)=\prod_{\text{ten even characteristics}}\theta(0,\Omega)^2,
\qquad z\in\mathbb R.
\]

Its known separating value is exactly zero at z=0, and the earlier local coupling result is preserved:

\[
|P_{10}(\Omega(z))|=Cz^2+O(z^4),\quad
C=2^{14}\pi^2\eta(i)^{48}
\approx0.5154375783354417766240155375.
\]

The new global sweep used 70-decimal-digit arithmetic and 14 declared z values. It found, and the modular transformations explain,

\[
P_{10}(\Omega(-z))=P_{10}(\Omega(z)),\qquad
P_{10}(\Omega(z+1))=P_{10}(\Omega(z)).
\]

For the first equality use the basis change `diag(1,-1)`; for the second use an integral symmetric off-diagonal translation. Thus every integer z is equivalent to the separating point. The exact zeros follow analytically; tiny floating-point residuals are not used as their proof.

| z | Magnitude |
|---:|---:|
| 0.25 | 0.02649020746841550 |
| 0.50 | 0.05371277023375755 |
| 0.75 | 0.02649020746841550 |
| 1 | 0, exactly by modular equivalence |

This preserves a genuine local interlock diagnostic but rules out interpreting raw z as globally increasing coupling strength. The sign and integer aliases here are basis redundancies, not hidden physical chirality.

### Constructive normalization

A separately frozen follow-up implemented the standard invariant magnitude

\[
\boxed{I(\Omega)=(\det\operatorname{Im}\Omega)^5|P_{10}(\Omega)|.}
\]

Under a symplectic modular transformation, P10 gains a weight-ten determinant factor while `det(Im Omega)` gains the inverse squared modulus. The fifth power cancels the magnitude change. This is the conventional modular normalization, applied to the project's corrected model; it introduces no new fundamental constant. NIST's theta-transformation formulas and Vandermeulen's genus-two treatment give the relevant primary mathematical context.[1,2]

It also preserves every previous example with `Im Omega=I` exactly. At z=0.5, the equivalent representation `Omega'=-Omega^-1` increases the raw magnitude by **9.31322574615478515625**, from about 0.053713 to 0.500239. The normalized magnitude stays the same. Three 80-digit inversion checks had relative discrepancies below 2.4e-80. These are numerical checks of a known transformation identity, not new physical measurements.

The stronger defensible statement is now: **this corrected mathematical diagnostic can distinguish some interlocked configurations without changing merely because an equivalent modular coordinate system was chosen**. It still needs a measured physical object and a predictive map from that object to Omega before it supports TORUS physics.

## 4. Broader framework reassessment

| Claim family | Later state and honest assessment |
|---|---|
| Dimensions and 10/1/3 | The 10/1/3 engine/interface/shell interpretation is legitimate project architecture. A match of counts alone does not establish a dynamical isomorphism. A measured system needs declared state variables, transition correspondences, conservation constraints and timing. The three observer constraints psi/beta/chi, three catalyst assertions, and three software controllers are not interchangeable merely because all are triads. |
| Gravity at 9 | The detailed physical ladder in P03:192–206 places G at 9 after bulk thermodynamics; P03:798–809 explains the intended balancing role. Earlier summaries and other ladders differ. This is a meaningful ordering hypothesis with a historical rationale, not a measured uniqueness theorem. |
| Independent constants | Planck time/length/mass already contain G, hbar and c; `R=N_A k_B`; Planck temperature is `hbar/(k_B t_P)`. Their appearances are interdependent coordinates, not fourteen independent confirmations. Changing units changes numerical dimensionful constants, so predictions must specify dimensionless combinations or physical observables. |
| Stable observer states | `Omega=psi intersect beta intersect chi` expresses simultaneous constraints. It does not alone specify a map or prove attraction, uniqueness, consciousness, or a quantitative human/AI resonance score. The later recorded/unrecorded measurement and feedback-memory models are concrete progress toward dynamics. |
| OSQN and signalling | The repaired coupled ancilla can change coherence through an actual interaction. It does not demonstrate that choosing a remote local trace-preserving operation changes another subsystem's marginal. Conditioning on an outcome uses a record and must not be confused with the unread marginal. The acronym itself has several historical expansions; retain the operator/model definition in each claim. |
| Prime Observer | P14:21777–21780,22242–22243,22635 explicitly reserve this material for a philosophical companion. It must not be presented as a current experimentally proven physical component, nor used to dismiss the distinct computational work. |
| Topology and Chern claims | The later O(2)/orientation repair is computational. Earlier scalar phase/Chern arguments do not establish non-orientability, anomaly cancellation, coupling strength one, or a privileged fourteen-step scale. A one-loop parity result does not determine all topology. |

### The stationary-action family needs a separate repair

P02:18–124 gives an action-based uniqueness claim; the later detailed appendix P13:6659–6733 supplies explicit coefficients. Following that continuation does not resolve the problems:

1. A harmonic 2-form is declared integrated over a 3-manifold without a compatible integration object. A choice of a two-cycle or a suitable three-form/L2 construction is needed.
2. Integrals are fixed by normalization and subsequently varied as arbitrary quantities. The displayed action is linear in the integrated variables, or constant on the stated normalization constraint, rather than the claimed positive-Hessian functional.
3. The appendix's coefficients are approximately `sqrt(k+1)`, whose squared sum is 105, not the displayed 52. Its scalar stationarity equation and its matrix stationarity equation are different systems.
4. The actual demo at P02:326–342 uses `w dot omega` plus an omega-independent growth term. Its Hessian is zero and it is unbounded below on unconstrained real vectors. It cannot by itself reproduce a confining minimum or discover the specified secondary constants. The historical large Monte Carlo result tables are not executable evidence for that claim without matching code and outputs.

I repaired the finite-dimensional algebra, rather than silently changing the historical model. For fixed nonzero h, positive definite M and constraint `h^T w=c`, minimize

\[
E(w)=\tfrac12 w^T M w,
\qquad
w_*={cM^{-1}h\over h^TM^{-1}h}.
\]

For `M=I` this gives the intended weight formula. With `w=w_*+d` and `h^T d=0`, the cross term vanishes and

\[
E(w)-E(w_*)=\tfrac12 d^TMd>0\quad(d\ne0).
\]

`action_repair.py` verifies the constraint, stationarity and 100 tangent perturbations exactly across N=12,13,14,15 and two metrics. This is a standard constrained optimization repair, not a new physical constants derivation. The still-unspecified h and M determine the answer; changing M changes the weight ratios, and the construction works at every tested N. It should be supporting material, not a standalone breakthrough paper.

### The later field-equation extension is more explicit but still incomplete

P14:18288–18293 sketches a fourteen-dimensional Einstein–Hilbert sector, gauge fields, recursion fields and matter. P14:21794–21821 later supplies an attempted Maxwell derivation. In that particular derivation, the source explicitly declares the usual symmetric Einstein tensor and a split `Lambda_rec=S+F` with S symmetric and F antisymmetric. The displayed vacuum equation is `G+S+F=0`; taking its antisymmetric part gives **F=0**. Taking a divergence does not remove that algebraic condition.

This objection is conditional on those explicit tensors. Separate historical Einstein–Cartan/torsion possibilities in P02:659–660 are not ruled out by it. A separately defined gauge kinetic action and its symmetric stress tensor can give a consistent replacement, but would posit the gauge sector until a derivation from recursive structure is supplied. I did not find a later explicit nonsymmetric replacement that repairs this particular equation in the targeted corpus signatures. The audit therefore does not treat the source's claimed derivations of all standard forces, dark matter or dark energy as established.

## 5. What is worth developing into a white paper

The strongest integrated candidate is **an operational closure-and-transport methods paper**. It can combine the existing closure distinctions and retained-record models with this exact orientation certificate, acquisition requirements, degenerate cases, and modular invariance checks. Its useful claim is that two systems or descriptions can agree on a visible endpoint while differing in a specified operational target, and that a declared additional measurement or record can sometimes resolve the difference. It must identify where differences are physical or operational and where they are only gauge redundancy.

For a paper claiming a significant new empirical method, the present package still needs a real benchmark, calibrated uncertainty, a comparison against an equally informed conventional transport estimator, and a demonstrated task benefit. The mathematical certificate and standard normalization are not individually new scientific discoveries. They are concrete repairs and extensions that make the project's larger research claim testable. This lane does not justify a paper claiming proof of TORUS as a unified physical theory.

## Failure detection and prevention

| Failure | Root cause | Repair and recurrence check |
|---|---|---|
| Scalar data assigned orientation | Insufficient independent transport information | Two independent directions with registered frames; abstain when determinant intervals touch zero. Applies to scalar phase maps and any projected orientation inference. |
| Raw ghost magnitude changes under equivalent representation | Modular form weight omitted | Use I(Omega); require inversion/basis-change checks. Applies to any score built from unnormalized chi10 magnitude. |
| Stationary minimum claimed for linear action | Implemented objective differs from claimed functional | State a constrained quadratic model explicitly, verify gradient/Hessian and admissible space, and retain h/M as assumptions. |
| Local observer effect promoted to remote signal | Interaction, outcome selection and unread marginals conflated | Track full channel, interaction and record; check the remote partial trace under trace-preserving local operations. |
| Old error treated as final project state | Continuation and later repair not followed | Use the pinned continuity records and repair map before drawing a conclusion; keep unresolved field-action claims separate from repaired phase/ghost code. |

## Primary mathematical sources

1. NIST Digital Library of Mathematical Functions, theta modular transformations, §21.5: https://dlmf.nist.gov/21.5
2. J. Vandermeulen, *The Genus Two Free Boson in Arakelov Geometry*, arXiv:1902.02420, equations 3.4–3.5 and separating degeneration: https://arxiv.org/abs/1902.02420 ; full text https://arxiv.org/html/1902.02420v2

The external formulas are conventional context. New project evidence consists of the frozen-design executions and source-backed repairs in this directory.
