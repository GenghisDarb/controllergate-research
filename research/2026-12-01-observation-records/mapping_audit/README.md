# Functional mapping acceptance audit

**Research demonstration. Non-authorizing. No measured predictive gain.**

This implements the useful, testable part of a proposed functional correspondence:
given a declared state bijection `M` and action bijection `tau`, require

    M(F_source(x, a)) == F_target(M(x), tau(a))

and require the corresponding PASS/BLOCK result to agree. The optional selected
readout and the designated initial state must also be preserved.

The independent scalar calculation and the finite-model audit answer different
questions. This audit does not convert Shannon uncertainty into thermodynamic
entropy, and does not infer a physical observer, black hole, or fourteen layers.

## Three outcomes

| Outcome | Meaning |
| --- | --- |
| PASS | All supplied state/action cells, the initial state, and the optional requested readout agree under complete declared bijections in the same context. |
| FAIL | A well-defined mapping comparison produces a counterexample. |
| UNRESOLVED | The schema, domain, transition/status information or mapping is incomplete/unsupported, the context differs, or the requested mapping is not bijective. |

The validator checks the completeness of the **declared** Cartesian product. It
does not prove that the input tables describe reality or include every physical
possibility. `domain_known` and `domain_complete` are explicit declarations; they
are not a substitute for source validation. An unknown input is not silently
treated as a blocked action or as evidence of equivalence.

`coordinates` are optional descriptive metadata and are not used to infer any
transition law. A many-to-one state map may be a useful abstraction; this
validator returns UNRESOLVED because an abstraction/lumpability audit is a
different mathematical question. It does not reject such models universally.

## Reproduce

Python 3, standard library only. With this directory beside `project_extension`:

```bash
python mapping_audit/audit_mapping.py
```

The default paths resolve relative to the script, independent of working
directory. A different layout can be used with:

```bash
python audit_mapping.py --extension-dir /path/to/project_extension --output-dir /path/to/output
```

To audit other declared finite tables, import `audit_mapping(source, target,
request)`. Model and request schema strings are `finite_command_model.v1` and
`finite_command_bijection.v1`. `FINITE_MODELS.json` provides complete examples of
the model schema. `identity_request(model)` provides an example request; replace
its `state_map` and `action_map` with the actual proposed bijections.

PASS concerns the supplied mapping. The checker does not search for an alternative
mapping after a failure. That separation prevents a post hoc relabeling from being
misrepresented as validation of the original correspondence.

## Provenance and reconstruction

Inputs are the actual rebuilt state lists in
`../project_extension/ENTROPY_EXTENSION_RESULTS.json`, the source reaction contract
`../project_extension/source_token_contract.json`, and
`../project_extension/SOURCE_MANIFEST_SUBSET.json`.

The contract is verified against its pinned source manifest SHA-256
`67eb24b895bc139d4364383ef2f96ef23e65d0599db3421041f627ea5335fb6c`
and byte length 6600. The pinned source repository is
`GenghisDarb/controllergate-research`, commit
`705bd3a62c91af15b6ccb01adf27cca6bfae53e1`, with source contract path
`research/2026-11-23-resonance-causality/causal/model/token_contract.json`.

This script independently implements all-input enabling, reusable active
catalysts, stoichiometric updates, and unchanged state on BLOCK, then checks
reachability from each supplied initial state. The resulting closures must equal
the supplied lists: 18 states with 58 enabled edges, and 6 states with 10 enabled
edges. All six commands at every state are represented, including blocked commands:
108 plus 36, or 144 state/action cells.

All three aggregate catalytic roles are fixed active; the model is untimed and
closed to external resource injection. The source contract is a curated reaction
abstraction, explicitly **not a byte-faithful SBML conversion**. Its limitations
are retained in the result provenance.

## Validation performed

For each model, the demonstration audits identity and an explicit state/action
relabeling. These four positive examples are **correct by construction**; they
check validator behavior and do not discover a new correspondence.

For every one of the 144 cells, three separate mutations are tested:

1. Change the successor while leaving the state coordinates identical: FAIL.
2. Flip PASS to BLOCK or BLOCK to PASS: FAIL.
3. Omit the transition: UNRESOLVED.

Additional checks cover a missing status, many-to-one state map, incomplete action
map, changed environment context, incomplete domain, missing or changed readout,
unsupported schemas, malformed initial state, unknown status, and a successor
outside the declared domain. Results record the exact first counterexample and
all expected outcomes. The counts are software-validation bookkeeping, not
independent scientific replications or a significance estimate.

The executable emits `FINITE_MODELS.json` and `MAPPING_AUDIT_RESULTS.json`. The
latter includes input hashes, script hash, source commit, individual outcomes and
scope limits. No production code, branch, environment or authorization behavior
is modified.
