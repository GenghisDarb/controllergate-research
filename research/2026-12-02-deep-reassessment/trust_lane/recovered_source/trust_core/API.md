# API and data contracts

Module: `trustcore.py`; version `2.0.0-local-candidate`. All APIs use the Python standard library. Checks return `Result`; manifest creation and low-level parsing raise `TrustError` on invalid input. CLI errors are nonzero and never print a fake successful manifest.

## Result

`Result(status, claim, reasons, evidence={}, category="claim_validity")`

`status` is `Status.PASS`, `Status.FAIL` or `Status.UNRESOLVED`. Reasons must be a nonempty list/tuple of strings; evidence must be finite JSON-compatible data. Decimal and Fraction evidence are represented as strings. `to_dict()` returns a detached JSON-compatible receipt; `exit_code` returns0,1 or2. `bool(result)` raises to prevent a failure object being treated as truthy success.

| Category | What a passing check can say |
|---|---|
| `byte_integrity` | The declared byte/payload objects and assertions match the stated anchor contract. |
| `execution_replay` | An externally supplied replay check passed its declared execution contract. The core does not execute an independent solver. |
| `numerical_agreement` | Values agree with the named reference under the stated componentwise tolerance. The reference's correctness is a separate premise. |
| `model_validation` | A domain-specific validation check supplied by another component passed; hashing cannot create this evidence. |
| `claim_validity` | The explicitly declared claim-specific checks passed. Their adequacy, provenance and independence remain premises. |
| `rounding_certificate` | All values in the supplied enclosure have the same declared quantized output. |
| `uncertainty_propagation` | Supplied error bounds suffice for the requested tolerance. |
| `schema_validation` | The declared data/protocol schema is satisfied. |

These are typed categories, not an automatic ascending trust score. Model validation is not implied by replay or numerical agreement.

## Strict parsing and custom serialization

`strict_loads(data: bytes | str, max_bytes=64MiB)` requires UTF-8 without a BOM; rejects invalid syntax, duplicate keys (including escaped duplicates), NaN/Infinity numeric tokens, lone Unicode surrogates, excessive nesting, nodes, precision or exponents. Every JSON number is parsed exactly as a Decimal. The string `"NaN"` remains ordinary text; a numeric schema rejects it as a number.

Limits:64MiB per source/serialized object;256MiB total cached source files per manifest call; depth64;1,000,000 tree nodes;1,000 significant decimal digits; absolute decimal exponent at most1,000. Python floats are rejected by the custom canonical encoder and exact numeric APIs. Select `Decimal("0.1")` for an intended decimal or `Decimal.from_float(x)` when the exact stored binary value is intended; those choices mean different numbers.

`canonical_json(value) -> bytes` implements `trustcore-exact-decimal-json-v1`:

* Sort object keys by Unicode code point; preserve arrays and strings without Unicode normalization.
* Encode valid Unicode scalar strings as UTF-8 JSON strings, escaping JSON controls.
* Encode finite numbers without exponent notation; remove fractional trailing zeros and normalize signed zero to0.
* Write no spaces, BOM or terminal newline.

This is deliberately a custom profile, **not RFC8785**. RFC8785's number and key-ordering requirements differ. Do not relabel one serializer's digest as the other's.

## Object specs and manifests

```python
spec = object_spec(object_id, path,
    hash_domain="raw-file-bytes", schema="bytes-v1", pointer="",
    assertions=None, media_type=None)
manifest_bytes = build_manifest(root, [spec, ...],
    max_bytes=64*1024*1024, manifest_relative_path=None)
result = verify_manifest(root, manifest_bytes,
    expected_manifest_sha256=None, expected_specs=None,
    require_anchor=True, max_bytes=64*1024*1024)
```

Every object spec contains exactly:

| Field | Contract |
|---|---|
| `object_id` | Unique ASCII identifier, at most128 characters. Names a specific versioned object. |
| `path` | Relative POSIX-style path within the chosen root. No traversal, absolute/drive/backslash paths, symlinks, reserved device names or nonportable trailing dots/spaces. Unicode paths must be NFC; ambiguous case-folded aliases are rejected. |
| `media_type` | `application/json` for JSON schemas; explicit type or `application/octet-stream` for raw bytes. |
| `hash_domain` | `raw-file-bytes` or `json-value`. |
| `serializer` | `identity-v1` for raw bytes; `trustcore-exact-decimal-json-v1` for a JSON value. |
| `pointer` | Empty for the whole document; an absolute JSON pointer for a selected JSON value. `~0` and `~1` escapes supported. No URI-fragment or append syntax. Raw-file entries require an empty pointer. |
| `schema` | One of the named profiles below. Applies to the selected payload. |
| `assertions` | List of `{"pointer": "/model_id", "equals": "expected"}` checks. Assertion pointers apply to the **full document**, even when the digest selects an internal payload. Equality distinguishes booleans from numbers. |

Named schema profiles:

* `bytes-v1`: only raw bytes; no JSON assertions or payload selection. It makes no JSON-validity claim, even if the filename ends `.json`.
* `json-any-v1`: a strict finite JSON value.
* `json-object-v1`: a strict JSON object.
* `numeric-series-v1`: object with equally long nonempty `times` and `states`; strictly increasing times; nonempty rectangular state rows. Numbers or explicit finite decimal text are accepted; booleans are not numbers. Additional metadata fields may be present.

These are small versioned profiles, not a complete implementation of the JSON Schema standard. Domain-specific equations and units are not inferred from a profile name.

The manifest has exactly `format`, `hash_algorithm` and `objects`. Each object adds `sha256` and `size_bytes`. **Size counts the hashed domain bytes**. A JSON-payload entry therefore permits a different legitimate raw representation if the selected value and assertions remain unchanged. A separate raw-file entry is needed to pin the exact exported bytes. Multiple entries may name the same path with distinct object IDs/domains.

Creation sorts entries by object ID, does not mutate sources, and returns the final manifest bytes without a terminal newline. When the intended manifest path is supplied, direct self-inclusion is rejected. Freeze the producer directory before creating the manifest and verify the completed package afterward. The library cannot create an atomic snapshot of a concurrently changing multi-file dataset.

Verification checks a supplied detached manifest SHA against the actual bytes **before** interpreting its entries. `expected_specs` additionally binds the labels/domains/assertions to the caller's independent contract. Unknown keys, schemas, algorithms and serializers fail. With no detached anchor, internally matching files yield UNRESOLVED by default. `require_anchor=False` explicitly limits PASS to internal consistency. A caller-supplied digest is not authenticated by this library; copying it from the same untrusted download does not establish an independent anchor.

## Exact numeric checks

`compare_numeric(actual, reference, atol=..., rtol=0)` accepts matching scalar/list/tuple shapes. For every component it checks

`abs(actual-reference) <= atol + rtol*abs(reference)`.

This is a directed comparison with a reference, not a transitive equivalence relation. It does not compare digests. Empty observations are UNRESOLVED; shape, type or negative-tolerance errors FAIL. Supported exact numbers are int, Decimal, Fraction or explicit decimal text. Cyclic/deep Python containers are bounded and rejected.

`certify_rounding_cell([lower, upper], quantum, numerical_radius=0)` expands the **closed** interval by the numerical radius and uses exact rational nearest/ties-to-even rounding. PASS certifies one rounded result; differing endpoint results give UNRESOLVED; malformed intervals fail. The enclosure must cover all admitted computed values. If it covers only the continuum-model value, the numerical expansion must account for the allowed solver deviations. Enclosure validity is not independently proven here. Exact singleton ties can legitimately pass under the declared tie rule.

`propagate_linear_uncertainty(initial_radius=..., amplification=..., accumulated_numerical_radius=0, output_tolerance=...)` computes the upper bound

`amplification*initial_radius + accumulated_numerical_radius`.

The amplification and accumulated numerical error are caller-supplied bounds at a fixed horizon in compatible norms/units. A sufficient bound passes; an excessive bound is UNRESOLVED, because a loose upper bound does not prove actual failure. A separately known exact error may fail `compare_numeric`.

## Claim checklist aggregation

```python
evaluate_claim(claim, required_evidence, evidence, *, category="claim_validity",
               expected_claims=None, expected_context=None)
```

`required_evidence` maps each required check name to a category; `evidence` maps names to Result or None. Any failed required check gives FAIL. Missing or unresolved evidence gives UNRESOLVED. All required checks passing gives conditional checklist PASS. At least one required check must directly address the requested category; byte-integrity checks alone cannot authorize numerical, model or claim validity.

For reusable pipelines, supply both bindings:

* `expected_claims` must bind every required name to the exact expected `Result.claim` string.
* `expected_context` optionally binds named checks to a nonempty subset of exact evidence fields, for example `{"domain": {"model_id": "A", "manifest_sha256": "..."}}`. A stale or missing binding fails. Prefer explicit string identifiers and digests for these exact comparisons.

The resulting receipt records all checks and bindings. It does **not** prove that the checklist is sufficient, that domain evidence is truthful or independent, or that an observed relationship generalizes. This API provides no automatic physical/topological inference and no novelty claim.

## CLI

```sh
python trustcore.py create --root DATA --specs specs.json --manifest-relative-path manifest.json > manifest.json
python trustcore.py verify --root DATA --manifest manifest.json --expected-sha256 TRUSTED_DIGEST --expected-specs specs.json
python trustcore.py compare --actual actual.json --reference reference.json --atol .000001
python trustcore.py rounding-cell --lo .001 --hi .002 --quantum .01 --numerical-radius .001
```

`create` writes only exact manifest bytes on success, no extra newline; a failure receipt goes to stderr and stdout stays empty. Check its exit code before treating a redirected output file as a manifest. Verification/check commands print a JSON receipt. Process codes:0 PASS,1 FAIL,2 UNRESOLVED; ordinary argparse usage errors also use nonzero2. Explicit CLI input paths are caller-selected; manifest-controlled artifact paths receive the rooted path protections.
