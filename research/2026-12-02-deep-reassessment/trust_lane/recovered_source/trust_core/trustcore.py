"""Portable, standard-library Trust core. Version 2.0.0 local candidate.

This module checks explicitly declared objects and evidence contracts. It does
not authenticate an anchor's publisher, prove an external evidence assertion,
or infer physical validity from matching bytes. See API.md for trust limits.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from enum import Enum
from fractions import Fraction
import hashlib
import json
import math
import os
from pathlib import Path
import re
import stat
import sys
import unicodedata
from typing import Any, Mapping, Sequence

__version__ = "2.0.0-local-candidate"
FORMAT = "trustcore-manifest-v2"
SERIALIZER = "trustcore-exact-decimal-json-v1"
MAX_BYTES = 64 * 1024 * 1024
MAX_TOTAL_BYTES = 256 * 1024 * 1024
MAX_DEPTH = 64
MAX_NODES = 1_000_000
MAX_DIGITS = 1000
MAX_EXPONENT = 1000
DIGEST_RE = re.compile(r"[0-9a-f]{64}\Z")
ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}\Z")
NUMBER_RE = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?\Z", re.ASCII)
SPEC_KEYS = {"object_id", "path", "media_type", "hash_domain", "serializer", "pointer", "schema", "assertions"}
CATEGORIES = {"byte_integrity", "execution_replay", "numerical_agreement",
              "model_validation", "claim_validity", "rounding_certificate",
              "uncertainty_propagation", "schema_validation"}


class TrustError(ValueError):
    def __init__(self, code: str, message: str):
        self.code = code
        super().__init__(message)


class Status(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNRESOLVED = "UNRESOLVED"


@dataclass(frozen=True)
class Result:
    status: Status
    claim: str
    reasons: tuple[str, ...]
    evidence: dict[str, Any] = field(default_factory=dict)
    category: str = "claim_validity"

    def __post_init__(self) -> None:
        object.__setattr__(self, "status", Status(self.status))
        if not isinstance(self.category, str) or self.category not in CATEGORIES:
            raise TrustError("CATEGORY", "Unknown evidence category.")
        if not isinstance(self.claim, str) or not self.claim:
            raise TrustError("CLAIM", "A nonempty, specific claim is required.")
        if not isinstance(self.reasons, (list, tuple)) or not self.reasons or any(not isinstance(s, str) or not s for s in self.reasons):
            raise TrustError("REASONS", "At least one nonempty reason is required.")
        object.__setattr__(self, "reasons", tuple(self.reasons))
        if not isinstance(self.evidence, dict):
            raise TrustError("EVIDENCE_JSON", "Evidence must be a JSON-compatible object.")
        object.__setattr__(self, "evidence", self.to_dict()["evidence"])

    @property
    def exit_code(self) -> int:
        return {Status.PASS: 0, Status.FAIL: 1, Status.UNRESOLVED: 2}[self.status]

    def __bool__(self) -> bool:
        raise TypeError("Result has no truth value; inspect .status or .exit_code explicitly.")

    def to_dict(self) -> dict[str, Any]:
        # JSON round-trip rejects nonfinite floating evidence and gives callers
        # a detached snapshot. Evidence Decimal/Fraction values remain strings.
        raw = {"status": self.status.value, "category": self.category,
               "claim": self.claim, "reasons": list(self.reasons), "evidence": self.evidence}
        count = 0
        def convert(x: Any, depth: int = 0) -> Any:
            nonlocal count
            count += 1
            if count > MAX_NODES or depth > MAX_DEPTH:
                raise TrustError("EVIDENCE_JSON", "Evidence exceeds nesting or node limits.")
            if isinstance(x, (Decimal, Fraction)):
                if isinstance(x, Decimal) and not x.is_finite():
                    raise TrustError("NONFINITE", "Nonfinite evidence is not allowed.")
                return str(x)
            if isinstance(x, Status):
                return x.value
            if x is None or isinstance(x, (bool, int)):
                return x
            if isinstance(x, float):
                if not math.isfinite(x):
                    raise TrustError("NONFINITE", "Nonfinite evidence is not allowed.")
                return x
            if isinstance(x, str):
                if any(0xD800 <= ord(c) <= 0xDFFF for c in x):
                    raise TrustError("UNICODE", "Evidence contains an unpaired surrogate.")
                return x
            if isinstance(x, (list, tuple)):
                return [convert(v, depth + 1) for v in x]
            if isinstance(x, dict):
                if any(not isinstance(k, str) for k in x):
                    raise TrustError("JSON_KEY", "Evidence object keys must be strings.")
                return {convert(k, depth + 1): convert(v, depth + 1) for k, v in x.items()}
            raise TypeError(f"Unsupported evidence type: {type(x).__name__}")
        try:
            return json.loads(json.dumps(convert(raw), ensure_ascii=True, allow_nan=False))
        except (ValueError, TypeError, RecursionError) as exc:
            raise TrustError("EVIDENCE_JSON", "Evidence is not finite JSON-compatible data.") from exc


def failed(claim: str, category: str, exc: Exception) -> Result:
    code = exc.code if isinstance(exc, TrustError) else type(exc).__name__
    return Result(Status.FAIL, claim, (f"{code}: {exc}",), {}, category)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _decimal(token: str) -> Decimal:
    if not isinstance(token, str) or len(token) > MAX_DIGITS + 32:
        raise TrustError("NUMBER_LIMIT", "Numeric literal exceeds the configured limit.")
    try:
        value = Decimal(token)
    except InvalidOperation as exc:
        raise TrustError("NUMBER", "Invalid decimal number.") from exc
    if not value.is_finite():
        raise TrustError("NONFINITE", "NaN and infinity are forbidden.")
    parts = value.as_tuple()
    if len(parts.digits) > MAX_DIGITS or abs(parts.exponent) > MAX_EXPONENT:
        raise TrustError("NUMBER_LIMIT", "Decimal precision or exponent exceeds the configured limit.")
    return value


def _validate_json_tree(value: Any) -> None:
    stack = [(value, 0)]
    count = 0
    while stack:
        x, depth = stack.pop()
        count += 1
        if count > MAX_NODES or depth > MAX_DEPTH:
            raise TrustError("JSON_LIMIT", "JSON node or nesting limit exceeded.")
        if x is None or isinstance(x, bool):
            continue
        if isinstance(x, str):
            if len(x) > MAX_BYTES or any(0xD800 <= ord(c) <= 0xDFFF for c in x):
                raise TrustError("UNICODE", "Strings must contain Unicode scalar values within limits.")
        elif isinstance(x, int):
            if len(str(abs(x))) > MAX_DIGITS:
                raise TrustError("NUMBER_LIMIT", "Integer exceeds the digit limit.")
        elif isinstance(x, Decimal):
            _decimal(str(x))
        elif isinstance(x, list):
            stack.extend((v, depth + 1) for v in x)
        elif isinstance(x, dict):
            if any(not isinstance(k, str) for k in x):
                raise TrustError("JSON_KEY", "JSON object keys must be strings.")
            stack.extend((v, depth + 1) for v in x.values())
            stack.extend((k, depth + 1) for k in x)
        else:
            raise TrustError("JSON_TYPE", f"Unsupported JSON value type: {type(x).__name__}; convert binary floats explicitly.")


def strict_loads(data: bytes | str, *, max_bytes: int = MAX_BYTES) -> Any:
    if isinstance(data, bytes):
        if len(data) > max_bytes:
            raise TrustError("SIZE_LIMIT", "JSON input exceeds the byte limit.")
        try:
            text = data.decode("utf-8", errors="strict")
        except UnicodeDecodeError as exc:
            raise TrustError("UTF8", "JSON must be valid UTF-8.") from exc
    elif isinstance(data, str):
        text = data
        try:
            if len(text.encode("utf-8", errors="strict")) > max_bytes:
                raise TrustError("SIZE_LIMIT", "JSON input exceeds the byte limit.")
        except UnicodeEncodeError as exc:
            raise TrustError("UNICODE", "JSON text contains a surrogate.") from exc
    else:
        raise TrustError("JSON_INPUT", "JSON input must be bytes or text.")
    if text.startswith("\ufeff"):
        raise TrustError("BOM", "A UTF-8 BOM is not permitted by this contract.")
    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        obj = {}
        for key, value in items:
            if key in obj:
                raise TrustError("DUPLICATE_KEY", f"Duplicate JSON key: {key!r}")
            obj[key] = value
        return obj
    def constant(_: str) -> Any:
        raise TrustError("NONFINITE", "NaN and infinity are forbidden.")
    try:
        value = json.loads(text, object_pairs_hook=pairs, parse_int=_decimal,
                           parse_float=_decimal, parse_constant=constant)
    except (json.JSONDecodeError, RecursionError) as exc:
        raise TrustError("JSON_SYNTAX", "Invalid JSON or excessive nesting.") from exc
    _validate_json_tree(value)
    return value


def canonical_json(value: Any) -> bytes:
    """Custom exact-decimal JSON; explicitly not RFC8785/JCS.

    Sort keys by Unicode code point; no Unicode normalization; preserve array
    order; use UTF-8, no BOM/whitespace/final newline; normalize finite decimal
    numbers to exponent-free notation, trim fractional zeros, and map -0 to 0.
    Python floats are rejected to avoid silently redefining numeric values.
    """
    _validate_json_tree(value)
    def encode(x: Any) -> str:
        if x is None:
            return "null"
        if isinstance(x, bool):
            return "true" if x else "false"
        if isinstance(x, str):
            return json.dumps(x, ensure_ascii=False)
        if isinstance(x, int):
            return str(x)
        if isinstance(x, Decimal):
            if x == 0:
                return "0"
            s = format(x, "f")
            return s.rstrip("0").rstrip(".") if "." in s else s
        if isinstance(x, list):
            return "[" + ",".join(encode(v) for v in x) + "]"
        return "{" + ",".join(encode(k) + ":" + encode(x[k]) for k in sorted(x)) + "}"
    result = encode(value).encode("utf-8")
    if len(result) > MAX_BYTES:
        raise TrustError("SIZE_LIMIT", "Canonical JSON exceeds the byte limit.")
    return result


def validate_path(path: str) -> tuple[str, ...]:
    if not isinstance(path, str) or not path or len(path) > 4096:
        raise TrustError("PATH", "A bounded, nonempty relative path is required.")
    if path != unicodedata.normalize("NFC", path):
        raise TrustError("PATH", "Portable paths must use NFC Unicode.")
    if path.startswith("/") or "\\" in path or ":" in path or any(ord(c) < 32 or ord(c) == 127 for c in path):
        raise TrustError("PATH", "Absolute, drive, backslash or control-character paths are forbidden.")
    parts = path.split("/")
    reserved = {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$",
                *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10)),
                *(f"COM{i}" for i in "¹²³"), *(f"LPT{i}" for i in "¹²³")}
    for p in parts:
        if p in {"", ".", ".."} or p[-1] in {".", " "} or any(c in p for c in '<>"|?*'):
            raise TrustError("PATH", "Nonportable or traversal path component.")
        if p.split(".", 1)[0].upper() in reserved:
            raise TrustError("PATH", "Reserved device path component.")
    return tuple(parts)


def _read_rooted(root: Path, relative: str, max_bytes: int) -> bytes:
    """Read a regular file without following a declared path's symlinks.

    POSIX uses descriptor-relative O_NOFOLLOW traversal. Other platforms use
    symlink/reparse checks and inode/stat consistency, under a stable-root
    assumption; hostile concurrent namespace changes are outside that fallback.
    """
    if isinstance(max_bytes, bool) or not isinstance(max_bytes, int) or not 1 <= max_bytes <= MAX_BYTES:
        raise TrustError("SIZE_LIMIT", "max_bytes must be an integer between1 and64MiB.")
    parts = validate_path(relative)
    root = Path(root).absolute()
    if root.is_symlink() or not root.is_dir():
        raise TrustError("ROOT", "Root must be an existing nonsymlink directory.")
    use_fd = (os.open in os.supports_dir_fd and hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY"))
    fd = None
    dirs: list[int] = []
    try:
        if use_fd:
            dirs.append(os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW))
            for part in parts[:-1]:
                dirs.append(os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=dirs[-1]))
            fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_NONBLOCK", 0), dir_fd=dirs[-1])
        else:
            p = root
            for part in parts:
                p = p / part
                info = p.lstat()
                if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
                    raise TrustError("SYMLINK", "Symlinks/reparse points are not admitted.")
            resolved = p.resolve(strict=True)
            if not resolved.is_relative_to(root.resolve(strict=True)):
                raise TrustError("PATH_ESCAPE", "Resolved path escapes the root.")
            fd = os.open(p, os.O_RDONLY | getattr(os, "O_BINARY", 0))
        before = os.fstat(fd)
        if not use_fd and (before.st_dev, before.st_ino) != (info.st_dev, info.st_ino):
            raise TrustError("FILE_CHANGED", "Artifact identity changed before opening.")
        if not stat.S_ISREG(before.st_mode):
            raise TrustError("FILE_TYPE", "Only regular files may be hashed.")
        if before.st_size > max_bytes:
            raise TrustError("SIZE_LIMIT", "Artifact exceeds the configured byte limit.")
        chunks = []
        length = 0
        while True:
            chunk = os.read(fd, min(1024 * 1024, max_bytes + 1 - length))
            if not chunk:
                break
            chunks.append(chunk)
            length += len(chunk)
            if length > max_bytes:
                raise TrustError("SIZE_LIMIT", "Artifact grew beyond the byte limit.")
        after = os.fstat(fd)
        fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
        if any(getattr(before, k) != getattr(after, k) for k in fields) or length != after.st_size:
            raise TrustError("FILE_CHANGED", "Artifact changed while being read.")
        return b"".join(chunks)
    except OSError as exc:
        raise TrustError("FILE_ACCESS", f"Cannot safely read declared artifact {relative!r}: {exc.strerror}") from exc
    finally:
        if fd is not None:
            os.close(fd)
        for directory in reversed(dirs):
            os.close(directory)


def json_pointer(value: Any, pointer: str) -> Any:
    if not isinstance(pointer, str) or len(pointer) > 4096 or (pointer and not pointer.startswith("/")):
        raise TrustError("POINTER", "Use an empty pointer or an absolute JSON pointer beginning with '/'.")
    if not pointer:
        return value
    for escaped in pointer[1:].split("/"):
        if re.search(r"~(?![01])", escaped):
            raise TrustError("POINTER", "Only ~0 and ~1 pointer escapes are allowed.")
        token = escaped.replace("~1", "/").replace("~0", "~")
        if isinstance(value, dict):
            if token not in value:
                raise TrustError("POINTER_MISSING", f"Missing pointer token {token!r}.")
            value = value[token]
        elif isinstance(value, list):
            if not re.fullmatch(r"0|[1-9][0-9]*", token) or len(token) > 12 or int(token) >= len(value):
                raise TrustError("POINTER_INDEX", "Array pointer index is invalid or out of range.")
            value = value[int(token)]
        else:
            raise TrustError("POINTER_TYPE", "Pointer traverses a scalar.")
    return value


def exact_number(x: Any) -> Fraction:
    if isinstance(x, bool) or isinstance(x, float):
        raise TrustError("NUMBER_TYPE", "Use int, Decimal, Fraction or explicit decimal text, not bool/binary float.")
    if isinstance(x, Fraction):
        if len(str(abs(x.numerator))) > 2 * MAX_DIGITS or len(str(x.denominator)) > 2 * MAX_DIGITS:
            raise TrustError("NUMBER_LIMIT", "Rational exceeds the configured digit limit.")
        return x
    if isinstance(x, int):
        return Fraction(_decimal(str(x)))
    if isinstance(x, Decimal):
        return Fraction(_decimal(str(x)))
    if isinstance(x, str) and NUMBER_RE.fullmatch(x):
        return Fraction(_decimal(x))
    raise TrustError("NUMBER_TYPE", "An exact finite numeric value is required.")


def _schema_check(payload: Any, name: str) -> None:
    if name == "bytes-v1":
        return
    if name == "json-any-v1":
        return
    if not isinstance(payload, dict):
        raise TrustError("SCHEMA", "The selected payload must be a JSON object.")
    if name == "json-object-v1":
        return
    if name != "numeric-series-v1":
        raise TrustError("SCHEMA", "Unknown schema identifier.")
    if not {"times", "states"} <= payload.keys():
        raise TrustError("SCHEMA", "Numeric series requires times and states.")
    ts, xs = payload["times"], payload["states"]
    if not isinstance(ts, list) or not isinstance(xs, list) or not ts or len(ts) != len(xs):
        raise TrustError("SCHEMA", "Series times/states must be equally long nonempty arrays.")
    times = [exact_number(t) for t in ts]
    if any(b <= a for a, b in zip(times, times[1:])):
        raise TrustError("SCHEMA", "Series times must be strictly increasing.")
    width = None
    for row in xs:
        if not isinstance(row, list) or not row or (width is not None and len(row) != width):
            raise TrustError("SCHEMA", "States must form a nonempty rectangular numeric array.")
        width = len(row)
        for x in row:
            exact_number(x)


def object_spec(object_id: str, path: str, *, hash_domain: str = "raw-file-bytes",
                schema: str = "bytes-v1", pointer: str = "", assertions: list[dict] | None = None,
                media_type: str | None = None) -> dict[str, Any]:
    spec = {"object_id": object_id, "path": path, "media_type": media_type or
            ("application/octet-stream" if schema == "bytes-v1" else "application/json"),
            "hash_domain": hash_domain, "serializer": "identity-v1" if hash_domain == "raw-file-bytes" else SERIALIZER,
            "pointer": pointer, "schema": schema, "assertions": [] if assertions is None else assertions}
    _validate_spec(spec)
    return spec


def _validate_spec(spec: Any) -> None:
    if not isinstance(spec, dict) or set(spec) != SPEC_KEYS:
        raise TrustError("SPEC_SCHEMA", "Object spec keys must match the documented schema exactly.")
    if not isinstance(spec["object_id"], str) or not ID_RE.fullmatch(spec["object_id"]):
        raise TrustError("OBJECT_ID", "Invalid object identifier.")
    validate_path(spec["path"])
    if not isinstance(spec["hash_domain"], str) or spec["hash_domain"] not in {"raw-file-bytes", "json-value"}:
        raise TrustError("HASH_DOMAIN", "Unknown hash domain.")
    expected = "identity-v1" if spec["hash_domain"] == "raw-file-bytes" else SERIALIZER
    if spec["serializer"] != expected:
        raise TrustError("SERIALIZER", "Serializer does not match the declared hash domain.")
    if not isinstance(spec["schema"], str) or spec["schema"] not in {"bytes-v1", "json-any-v1", "json-object-v1", "numeric-series-v1"}:
        raise TrustError("SCHEMA", "Unknown schema identifier.")
    if not isinstance(spec["media_type"], str) or not spec["media_type"] or len(spec["media_type"]) > 128:
        raise TrustError("MEDIA_TYPE", "A bounded media type string is required.")
    if not isinstance(spec["pointer"], str) or len(spec["pointer"]) > 4096:
        raise TrustError("POINTER", "Invalid pointer.")
    if spec["hash_domain"] == "raw-file-bytes" and spec["pointer"]:
        raise TrustError("HASH_DOMAIN", "A raw-file entry cannot select an internal payload.")
    if spec["schema"] == "bytes-v1" and (spec["hash_domain"] != "raw-file-bytes" or spec["assertions"]):
        raise TrustError("SCHEMA", "Raw bytes schema cannot apply JSON selection/assertions.")
    if spec["schema"] != "bytes-v1" and spec["media_type"] != "application/json":
        raise TrustError("MEDIA_TYPE", "JSON schemas require application/json.")
    if not isinstance(spec["assertions"], list) or len(spec["assertions"]) > 1000:
        raise TrustError("ASSERTIONS", "Assertions must be a bounded list.")
    for assertion in spec["assertions"]:
        if not isinstance(assertion, dict) or set(assertion) != {"pointer", "equals"}:
            raise TrustError("ASSERTION_SCHEMA", "Assertions require exactly pointer and equals.")
        if not isinstance(assertion["pointer"], str):
            raise TrustError("POINTER", "Assertion pointer must be text.")
        _validate_json_tree(assertion["equals"])


def _specs(specs: Any) -> list[dict[str, Any]]:
    if not isinstance(specs, list) or not specs or len(specs) > 10000:
        raise TrustError("OBJECTS", "Supply a nonempty bounded list of object specs.")
    ids, paths = set(), {}
    for spec in specs:
        _validate_spec(spec)
        if spec["object_id"] in ids:
            raise TrustError("DUPLICATE_OBJECT", "Object identifiers must be unique.")
        ids.add(spec["object_id"])
        folded = spec["path"].casefold()
        if folded in paths and paths[folded] != spec["path"]:
            raise TrustError("PATH_ALIAS", "Case-folded path aliases are not portable.")
        paths[folded] = spec["path"]
    return specs


def _object_bytes(raw: bytes, spec: dict) -> bytes:
    if spec["schema"] == "bytes-v1":
        return raw
    document = strict_loads(raw)
    payload = json_pointer(document, spec["pointer"])
    _schema_check(payload, spec["schema"])
    for assertion in spec["assertions"]:
        value = json_pointer(document, assertion["pointer"])
        # Canonical equality avoids Python's True == 1 coercion.
        if canonical_json(value) != canonical_json(assertion["equals"]):
            raise TrustError("SEMANTIC_BINDING", f"Assertion failed at {assertion['pointer']!r}.")
    return raw if spec["hash_domain"] == "raw-file-bytes" else canonical_json(payload)


def build_manifest(root: str | Path, specs: list[dict], *, max_bytes: int = MAX_BYTES,
                   manifest_relative_path: str | None = None) -> bytes:
    """Hash final observed object bytes. Returns bytes; never edits artifacts.

    Freeze/snapshot the producer directory before this call, then independently
    verify the packaged bytes. A detached anchor must be distributed separately.
    """
    _specs(specs)
    if manifest_relative_path is not None:
        validate_path(manifest_relative_path)
        if any(s["path"].casefold() == manifest_relative_path.casefold() for s in specs):
            raise TrustError("SELF_REFERENCE", "A manifest must not include itself as an object.")
    cache, objects = {}, []
    for spec in sorted(specs, key=lambda x: x["object_id"]):
        if spec["path"] not in cache:
            remaining = MAX_TOTAL_BYTES - sum(map(len, cache.values()))
            if remaining <= 0:
                raise TrustError("TOTAL_SIZE_LIMIT", "The selected files exceed the256MiB snapshot limit.")
            cache[spec["path"]] = _read_rooted(Path(root), spec["path"], min(max_bytes, remaining))
        data = _object_bytes(cache[spec["path"]], spec)
        objects.append({**spec, "sha256": sha256(data), "size_bytes": len(data)})
    return canonical_json({"format": FORMAT, "hash_algorithm": "sha256", "objects": objects})


def _manifest(data: bytes) -> tuple[dict, list[dict]]:
    value = strict_loads(data)
    if not isinstance(value, dict) or set(value) != {"format", "hash_algorithm", "objects"}:
        raise TrustError("MANIFEST_SCHEMA", "Unexpected manifest schema.")
    if value["format"] != FORMAT or value["hash_algorithm"] != "sha256":
        raise TrustError("MANIFEST_SCHEMA", "Unsupported manifest format/hash algorithm.")
    objects = value["objects"]
    if not isinstance(objects, list):
        raise TrustError("MANIFEST_SCHEMA", "Objects must be an array.")
    specs = []
    for item in objects:
        if not isinstance(item, dict) or set(item) != SPEC_KEYS | {"sha256", "size_bytes"}:
            raise TrustError("MANIFEST_SCHEMA", "Unexpected object entry schema.")
        if not isinstance(item["sha256"], str) or not DIGEST_RE.fullmatch(item["sha256"]):
            raise TrustError("DIGEST", "SHA256 must be 64 lowercase hexadecimal characters.")
        size = exact_number(item["size_bytes"])
        if size.denominator != 1 or not 0 <= size <= MAX_BYTES:
            raise TrustError("SIZE", "Invalid hashed-object size.")
        specs.append({k: item[k] for k in SPEC_KEYS})
    _specs(specs)
    return value, specs


def verify_manifest(root: str | Path, manifest_bytes: bytes, *, expected_manifest_sha256: str | None = None,
                    expected_specs: list[dict] | None = None, require_anchor: bool = True,
                    max_bytes: int = MAX_BYTES) -> Result:
    claim = "anchored artifact integrity" if require_anchor else "manifest/object internal consistency"
    try:
        if not isinstance(manifest_bytes, bytes):
            raise TrustError("MANIFEST_BYTES", "Verify the exact manifest bytes, not a reserialized object.")
        actual_anchor = sha256(manifest_bytes)
        if expected_manifest_sha256 is not None:
            if not isinstance(expected_manifest_sha256, str) or not DIGEST_RE.fullmatch(expected_manifest_sha256):
                raise TrustError("ANCHOR", "Invalid detached expected manifest SHA256.")
            if actual_anchor != expected_manifest_sha256:
                raise TrustError("ANCHOR_MISMATCH", "Manifest bytes differ from the caller-supplied anchor.")
        manifest, specs = _manifest(manifest_bytes)
        if expected_specs is not None:
            _specs(expected_specs)
            sort = lambda xs: sorted(xs, key=lambda x: x["object_id"])
            if canonical_json(sort(specs)) != canonical_json(sort(expected_specs)):
                raise TrustError("CONTRACT_MISMATCH", "Manifest labels/domains/contracts differ from the caller's expected specs.")
        cache, checked, errors = {}, [], []
        for item, spec in zip(manifest["objects"], specs):
            try:
                if spec["path"] not in cache:
                    remaining = MAX_TOTAL_BYTES - sum(map(len, cache.values()))
                    if remaining <= 0:
                        raise TrustError("TOTAL_SIZE_LIMIT", "The selected files exceed the256MiB snapshot limit.")
                    cache[spec["path"]] = _read_rooted(Path(root), spec["path"], min(max_bytes, remaining))
                domain_bytes = _object_bytes(cache[spec["path"]], spec)
                actual = sha256(domain_bytes)
                if actual != item["sha256"] or len(domain_bytes) != int(item["size_bytes"]):
                    raise TrustError("OBJECT_MISMATCH", "Digest or size differs in the declared hash domain.")
                checked.append({"object_id": spec["object_id"], "status": "PASS", "hash_domain": spec["hash_domain"],
                                "serializer": spec["serializer"], "sha256": actual, "size_bytes": len(domain_bytes)})
            except (TrustError, OSError) as exc:
                errors.append(f"{spec['object_id']}: {exc}")
                checked.append({"object_id": spec["object_id"], "status": "FAIL", "reason": str(exc)})
        evidence = {"manifest_sha256": actual_anchor, "objects": checked,
                    "anchor_supplied": expected_manifest_sha256 is not None,
                    "anchor_publisher_authenticated_by_library": False,
                    "scope": "Only named objects, selected payloads and declared assertions are checked; no equation or physical validation is implied."}
        if errors:
            return Result(Status.FAIL, claim, tuple(errors), evidence, "byte_integrity")
        if require_anchor and expected_manifest_sha256 is None:
            return Result(Status.UNRESOLVED, claim, ("Objects match this manifest, but no detached caller-trusted anchor was supplied.",), evidence, "byte_integrity")
        return Result(Status.PASS, claim, ("All declared objects and assertions match the selected contract.",
                      "The caller remains responsible for trusting the anchor; this library does not authenticate its source."), evidence, "byte_integrity")
    except (TrustError, OSError, TypeError, ValueError) as exc:
        return failed(claim, "byte_integrity", exc)


def compare_numeric(actual: Any, reference: Any, *, atol: Any, rtol: Any = 0) -> Result:
    """Componentwise |actual-reference| <= atol + rtol*|reference|, exact rationals.

    Shape must match and contain at least one scalar. This directed comparison
    against a named reference is not a transitive equivalence relation.
    """
    try:
        a_tol, r_tol = exact_number(atol), exact_number(rtol)
        if a_tol < 0 or r_tol < 0:
            raise TrustError("TOLERANCE", "Tolerances must be nonnegative.")
        entries = []
        stack = [(actual, reference, "", 0)]
        nodes = 0
        while stack:
            a, b, path, depth = stack.pop()
            nodes += 1
            if nodes > MAX_NODES or depth > MAX_DEPTH:
                raise TrustError("NUMERIC_LIMIT", "Comparison exceeds nesting or node limits.")
            if isinstance(a, (list, tuple)) or isinstance(b, (list, tuple)):
                if not isinstance(a, (list, tuple)) or not isinstance(b, (list, tuple)) or len(a) != len(b):
                    raise TrustError("SHAPE", f"Array shape mismatch at {path or '/'}.")
                stack.extend((x, y, f"{path}/{i}", depth + 1) for i, (x, y) in enumerate(zip(a, b)))
            else:
                av, bv = exact_number(a), exact_number(b)
                error, bound = abs(av - bv), a_tol + r_tol * abs(bv)
                entries.append({"path": path or "/", "error": str(error), "bound": str(bound), "passed": error <= bound})
            if len(stack) + len(entries) > MAX_NODES:
                raise TrustError("NUMERIC_LIMIT", "Comparison exceeds the component limit.")
        if not entries:
            return Result(Status.UNRESOLVED, "numerical agreement with reference", ("No numeric observations were supplied.",), {}, "numerical_agreement")
        mismatches = [e for e in entries if not e["passed"]]
        return Result(Status.FAIL if mismatches else Status.PASS, "numerical agreement with reference",
                      ("At least one component exceeds the declared tolerance." if mismatches else "Every component is within the declared tolerance.",),
                      {"comparison": "abs(actual-reference)<=atol+rtol*abs(reference)", "components": len(entries),
                       "atol": str(a_tol), "rtol": str(r_tol), "mismatch_count": len(mismatches), "mismatches": mismatches[:100],
                       "hash_equality_required": False, "reference_correctness_proved": False}, "numerical_agreement")
    except (TrustError, TypeError, ValueError) as exc:
        return failed("numerical agreement with reference", "numerical_agreement", exc)


def _nearest_index(value: Fraction, quantum: Fraction) -> int:
    x = value / quantum
    k, rem = divmod(x.numerator, x.denominator)
    if 2 * rem > x.denominator or (2 * rem == x.denominator and k % 2):
        k += 1
    return k


def certify_rounding_cell(interval: Sequence[Any], quantum: Any, *, numerical_radius: Any = 0) -> Result:
    """Certify a CLOSED interval under exact nearest/ties-to-even rounding.

    The supplied interval must enclose all admitted computed values. If it only
    encloses the exact model output, numerical_radius must bound the numerical
    deviation and is added outward. Validity of the enclosure is an input premise.
    """
    try:
        if not isinstance(interval, (list, tuple)) or len(interval) != 2:
            raise TrustError("INTERVAL", "Supply exactly two interval endpoints.")
        lo, hi = map(exact_number, interval)
        q, r = exact_number(quantum), exact_number(numerical_radius)
        if lo > hi or q <= 0 or r < 0:
            raise TrustError("INTERVAL", "Require lo<=hi, quantum>0 and radius>=0.")
        lo, hi = lo - r, hi + r
        left, right = _nearest_index(lo, q), _nearest_index(hi, q)
        ev = {"closed_enclosure": [str(lo), str(hi)], "quantum": str(q), "rounding": "nearest-ties-to-even",
              "endpoint_indices": [left, right], "enclosure_validity_is_caller_premise": True}
        if left != right:
            return Result(Status.UNRESOLVED, "serialization stable over supplied enclosure",
                          ("The enclosure contains values that round to different cells; this does not show that a solver is wrong.",), ev, "rounding_certificate")
        ev["rounded_value"] = str(left * q)
        return Result(Status.PASS, "serialization stable over supplied enclosure",
                      ("Nearest-even rounding is monotone, and both closed endpoints round to the same value; every enclosed value does too.",), ev, "rounding_certificate")
    except (TrustError, TypeError, ValueError) as exc:
        return failed("serialization stable over supplied enclosure", "rounding_certificate", exc)


def propagate_linear_uncertainty(*, initial_radius: Any, amplification: Any,
                                 accumulated_numerical_radius: Any = 0, output_tolerance: Any) -> Result:
    """Check the bound amplification*initial_radius + numerical_radius <= tolerance.

    This does not derive or certify the amplification factor. All radii are
    nonnegative bounds in the same declared norm/units and at a fixed horizon.
    Exceeding a bound is UNRESOLVED, not proof the actual error exceeds tolerance.
    """
    try:
        d, a, n, e = map(exact_number, [initial_radius, amplification, accumulated_numerical_radius, output_tolerance])
        if min(d, a, n, e) < 0:
            raise TrustError("UNCERTAINTY", "Bounds and amplification must be nonnegative.")
        bound = a * d + n
        return Result(Status.PASS if bound <= e else Status.UNRESOLVED, "output tolerance certified by supplied uncertainty bounds",
                      ("Supplied bounds certify the requested tolerance." if bound <= e else "The supplied upper bound cannot certify this tolerance; tightening arithmetic alone need not reduce input sensitivity.",),
                      {"initial_radius": str(d), "amplification": str(a), "numerical_radius": str(n),
                       "output_bound": str(bound), "output_tolerance": str(e), "bound_validity_is_caller_premise": True}, "uncertainty_propagation")
    except (TrustError, TypeError, ValueError) as exc:
        return failed("output tolerance certified by supplied uncertainty bounds", "uncertainty_propagation", exc)


def evaluate_claim(claim: str, required_evidence: Mapping[str, str], evidence: Mapping[str, Result | None],
                   *, category: str = "claim_validity", expected_claims: Mapping[str, str] | None = None,
                   expected_context: Mapping[str, Mapping[str, Any]] | None = None) -> Result:
    """Aggregate a declared typed checklist, never manufacture domain evidence.

    Numerical/model/claim categories each require a check of their own category;
    byte evidence cannot be promoted by aggregation. PASS means the declared
    checklist passed, conditional on its adequacy and the evidence's provenance.
    """
    try:
        if not isinstance(claim, str) or not claim:
            raise TrustError("CLAIM_CONTRACT", "A nonempty claim identifier is required.")
        if not isinstance(category, str) or category not in CATEGORIES or not isinstance(required_evidence, Mapping) or not required_evidence or not isinstance(evidence, Mapping):
            raise TrustError("CLAIM_CONTRACT", "A nonempty typed evidence contract is required.")
        if any(not isinstance(k, str) or not k or v not in CATEGORIES for k, v in required_evidence.items()):
            raise TrustError("CLAIM_CONTRACT", "Every required check needs a name and known category.")
        if expected_claims is not None:
            if not isinstance(expected_claims, Mapping) or set(expected_claims) != set(required_evidence) or any(not isinstance(v, str) or not v for v in expected_claims.values()):
                raise TrustError("CLAIM_BINDING", "expected_claims must bind every required name to one exact check claim.")
        if expected_context is not None:
            if not isinstance(expected_context, Mapping) or not set(expected_context) <= set(required_evidence):
                raise TrustError("CONTEXT_BINDING", "Context bindings must name declared required checks.")
            for context in expected_context.values():
                if not isinstance(context, dict) or not context:
                    raise TrustError("CONTEXT_BINDING", "Each context binding must be a nonempty JSON object.")
                _validate_json_tree(context)
        if category not in set(required_evidence.values()):
            return Result(Status.UNRESOLVED, claim, (f"No required check directly addresses {category}; weaker evidence cannot authorize it.",), {}, category)
        missing, failing, unresolved, receipts = [], [], [], {}
        for name, expected_category in required_evidence.items():
            item = evidence.get(name)
            if item is None:
                missing.append(name)
                continue
            if not isinstance(item, Result) or item.category != expected_category:
                raise TrustError("EVIDENCE_TYPE", f"Check {name!r} does not have its declared category.")
            if expected_claims is not None and item.claim != expected_claims[name]:
                raise TrustError("CLAIM_BINDING", f"Check {name!r} addresses a different claim than the expected binding.")
            if expected_context is not None and name in expected_context:
                for key, value in expected_context[name].items():
                    if key not in item.evidence or canonical_json(item.evidence[key]) != canonical_json(value):
                        raise TrustError("CONTEXT_BINDING", f"Check {name!r} has a missing or different {key!r} binding.")
            receipts[name] = item.to_dict()
            if item.status == Status.FAIL:
                failing.append(name)
            elif item.status == Status.UNRESOLVED:
                unresolved.append(name)
        ev = {"required": dict(required_evidence), "checks": receipts, "missing": missing,
              "unresolved": unresolved, "failed": failing,
              "check_claim_bindings": dict(expected_claims) if expected_claims is not None else None,
              "check_context_bindings": dict(expected_context) if expected_context is not None else None,
              "scope": "Declared checklist adjudication only. Neither the adequacy of this checklist nor the authenticity/independence of external evidence is proved."}
        if failing:
            return Result(Status.FAIL, claim, ("Required checks failed: " + ", ".join(failing),), ev, category)
        if missing or unresolved:
            return Result(Status.UNRESOLVED, claim, ("Required evidence is missing or unresolved.",), ev, category)
        return Result(Status.PASS, claim, ("All explicitly required typed checks passed; the result is conditional on the declared evidence contract.",), ev, category)
    except (TrustError, TypeError, ValueError) as exc:
        return failed(claim if isinstance(claim, str) and claim else "claim contract", category if isinstance(category, str) and category in CATEGORIES else "claim_validity", exc)


def _print_result(result: Result) -> int:
    print(json.dumps(result.to_dict(), ensure_ascii=True, sort_keys=True, allow_nan=False))
    return result.exit_code


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create", help="Write exact manifest bytes to stdout; never append a newline.")
    create.add_argument("--root", required=True)
    create.add_argument("--specs", required=True)
    create.add_argument("--manifest-relative-path")
    verify = sub.add_parser("verify")
    verify.add_argument("--root", required=True)
    verify.add_argument("--manifest", required=True)
    verify.add_argument("--expected-sha256")
    verify.add_argument("--expected-specs")
    verify.add_argument("--consistency-only", action="store_true")
    compare = sub.add_parser("compare")
    compare.add_argument("--actual", required=True)
    compare.add_argument("--reference", required=True)
    compare.add_argument("--atol", required=True)
    compare.add_argument("--rtol", default="0")
    interval = sub.add_parser("rounding-cell")
    interval.add_argument("--lo", required=True)
    interval.add_argument("--hi", required=True)
    interval.add_argument("--quantum", required=True)
    interval.add_argument("--numerical-radius", default="0")
    args = parser.parse_args(argv)
    try:
        def load_cli(path: str) -> bytes:
            p = Path(path)
            if p.stat().st_size > MAX_BYTES:
                raise TrustError("SIZE_LIMIT", "CLI input exceeds the size limit.")
            return p.read_bytes()
        if args.command == "create":
            specs = strict_loads(load_cli(args.specs))
            data = build_manifest(args.root, specs, manifest_relative_path=args.manifest_relative_path)
            sys.stdout.buffer.write(data)
            return 0
        if args.command == "verify":
            expected_specs = strict_loads(load_cli(args.expected_specs)) if args.expected_specs else None
            return _print_result(verify_manifest(args.root, load_cli(args.manifest),
                  expected_manifest_sha256=args.expected_sha256, expected_specs=expected_specs,
                  require_anchor=not args.consistency_only))
        if args.command == "compare":
            return _print_result(compare_numeric(strict_loads(load_cli(args.actual)), strict_loads(load_cli(args.reference)),
                                                 atol=args.atol, rtol=args.rtol))
        return _print_result(certify_rounding_cell([args.lo, args.hi], args.quantum, numerical_radius=args.numerical_radius))
    except (TrustError, OSError, TypeError, ValueError) as exc:
        # A failed create emits its receipt on stderr, never a fake manifest.
        result = failed("CLI operation", "schema_validation", exc)
        if args.command == "create":
            print(json.dumps(result.to_dict(), sort_keys=True), file=sys.stderr)
            return result.exit_code
        return _print_result(result)


if __name__ == "__main__":
    raise SystemExit(main())
