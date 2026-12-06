# Observer records and origin information: executed project extension

## Result

This continuation reconstructs the existing ControllerGate reaction-command model
from its pinned raw reaction contract and seed definitions. It adds explicit
Shannon-information accounting to a previously discovered loss-of-origin witness.
The earlier witness was known before this extension; the uniform prior and entropy
calculations are new analytical choices, not independent biological observations.

The independently implemented dictionary-based transition reconstructed both
reachable graphs: 18 states and 58 enabled edges; 6 states and 10 enabled edges.
All 144 state/command transitions agreed with the archived source implementation.
The five source files also matched the pinned public package manifest byte for byte.

## Exact five-origin example

Choose the six-state recycling family, all catalysts active, and the five states
whose external lactate is zero. Execute the curated forward LDH command
`R-HSA-71849`, which consumes one PYR, NADH and cytosolic H+, and produces one
cytosolic lactate and NAD+. The state IDs are lexicographic labels derived again
from the source-defined resource order; the full inventories are in the JSON.

| Initial state | Final state | Recorded status | External lactate afterward |
|---:|---:|---|---:|
| 0 | 0 | BLOCK | 0 |
| 1 | 1 | BLOCK | 0 |
| 3 | 0 | PASS | 0 |
| 4 | 4 | BLOCK | 0 |
| 5 | 1 | PASS | 0 |

An observer who sees only external lactate learns nothing from this command.
Even complete knowledge of the resulting material state does not establish which
origin led there. Recording whether the command actually ran resolves the two
merged pairs when combined with the final material state.

## Entropy calculation

For this calculation only, assign each of the five possible origins probability
1/5. Let X0 be the initial state, X1 the final state, R the PASS/BLOCK record, and
Y the external-lactate readout. The prior is an explicit modeling assumption.

The origin entropy is

\[
H(X_0)=\log_2 5=2.321928094887362\ \text{bits}.
\]

Final-state probabilities are 2/5, 2/5 and 1/5, so

\[
H(X_1)=-2(2/5)\log_2(2/5)-(1/5)\log_2(1/5)
=1.521928094887362\ \text{bits}.
\]

The two ambiguous final states each leave one bit of uncertainty. They occur
with total probability 4/5. Therefore

\[
H(X_0\mid X_1)=(2/5)(1)+(2/5)(1)+(1/5)(0)=4/5\ \text{bit}.
\]

Every (final state, status) pair in the table is distinct:

\[
H(X_0\mid X_1,R)=0.
\]

Thus **0.8 bit of origin information is absent from the material successor alone
and retained by the successor-plus-record description** under this prior.

The record alone is insufficient. PASS occurs with probability 2/5, BLOCK with
probability 3/5. Its entropy is 0.9709505944546686 bits, leaving

\[
H(X_0\mid R)=H(X_0\mid Y,R)=1.3509775004326936\ \text{bits}.
\]

Also, H(R | X1) = 0.8 bit. That quantity describes a conditional information
requirement. It is not a measurement of heat, work, memory-device capacity or
thermodynamic irreversibility in a biological cell.

## Why the record repair works across the declared command model

For a known command with fixed stoichiometric update vector nu,

\[
F_a(x)=\begin{cases}x+\nu_a,&\text{PASS},\\x,&\text{BLOCK}.
\end{cases}
\]

Given the full successor x' and the status, the previous state is recovered as
x = x' - nu_a for PASS and x = x' for BLOCK. Therefore the augmented map
x -> (x', status) is injective. The script verifies this property for every
command on both rebuilt reachable graphs, in addition to the algebraic argument.

This statement assumes known command identity, the specified single-step rule,
fixed catalyst context and a complete material-state description. Partial
observations can remain ambiguous; the earlier adaptive observer policies address
that separate problem. Hidden side reactions or an unreported environment change
are outside this guarantee.

The finding applies familiar reversible-record and finite-state reasoning to a
specific project model. It is not a claim of a new general information theorem.

## What this says about the videos' connection

The strongest direct TORUS/ControllerGate connection is that the choice of system
boundary changes what counts as lost information or sufficient state. A controller
that logs only the final acceptable state can lose causal history; extending the
state to include relevant records preserves the distinction in this example.

Here the state-changing operation is the reaction command. A passive readout is
a function of state; repeating that readout without any interaction or forgetting
does not create the predecessor collisions. More retained passive information
cannot reduce Shannon information about a fixed target. An intrusive probe,
feedback intervention, memory deletion or change of target distribution requires
a different model.

This extension includes no energy density, spacetime geometry, quantum amplitude,
thermal bath or physical clock. It cannot demonstrate black-hole formation,
gravitational limits on measurement, or literal heat dissipation. Adding those
words to a finite-state entropy calculation would not supply the missing physics.

## Reproduce

Run with the Python standard library:

```sh
python entropy_extension.py
```

`ENTROPY_EXTENSION_RESULTS.json` records all states, transitions, channel scores,
the checked source identities and the extension script hash. It is overwritten
when rerun, with a fresh execution timestamp. Original source inputs are unchanged.
The independent reconstruction does not call the archived transition to generate
states; it calls that source only for the separate 144-transition parity check.

## Provenance and scope

Pinned repository: `GenghisDarb/controllergate-research`, commit
`705bd3a62c91af15b6ccb01adf27cca6bfae53e1`.

Source package: `research/2026-11-23-resonance-causality/causal/`.
`SOURCE_MANIFEST_SUBSET.json` names the original public paths, byte sizes and
SHA-256 hashes. The source contract is a curated untimed abstraction and expressly
does not claim byte-faithful SBML transcription, measured concentrations,
kinetics, catalyst activation mechanisms or whole-cell behavior.

This is a source-grounded continuation of the existing model. It strengthens the
operational treatment of observer memory and causal records. It supplies no new
unique-fourteen result, empirical biology, physical entropy law or quantum-gravity
validation. No external repository or production system was modified here.
