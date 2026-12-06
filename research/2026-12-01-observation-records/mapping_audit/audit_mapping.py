"""Exact finite-model mapping audit; research demonstration, non-authorizing.

Python standard library only. A PASS verifies supplied tables within one declared
context. It is not empirical validation, production approval or a TORUS result.
"""
from collections import deque
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import argparse
import hashlib
import json


MODEL_SCHEMA = "finite_command_model.v1"
MAP_SCHEMA = "finite_command_bijection.v1"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verdict(status, reason, **detail):
    return {"status": status, "reason": reason, **detail}


def canonical(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def identifier_list(value):
    return (type(value) is list and bool(value)
            and all(type(x) is str and bool(x) for x in value)
            and len(value) == len(set(value)))


def validate_model(model):
    """Check schema and table completeness, not the truth of its provenance."""
    if type(model) is not dict or model.get("schema") != MODEL_SCHEMA:
        return "Unsupported or absent model schema"
    if model.get("domain_known") is not True or model.get("domain_complete") is not True:
        return "Domain is not declared known and complete"
    if type(model.get("context_id")) is not str or not model["context_id"]:
        return "Missing context identity"
    for key in ("states", "actions"):
        if not identifier_list(model.get(key)):
            return f"Invalid or duplicate {key} identifiers"
    states, actions = set(model["states"]), set(model["actions"])
    if type(model.get("initial_state")) is not str or model["initial_state"] not in states:
        return "Initial state is outside the declared domain"
    table = model.get("transitions")
    if type(table) is not dict or set(table) != states:
        return "Incomplete or excessive transition state domain"
    for state in model["states"]:
        rows = table[state]
        if type(rows) is not dict or set(rows) != actions:
            return f"Incomplete or excessive action domain at {state}"
        for action in model["actions"]:
            row = rows[action]
            if type(row) is not dict or set(row) != {"next", "status"}:
                return f"Invalid transition schema at {state}/{action}"
            if type(row["next"]) is not str or row["next"] not in states:
                return f"Successor outside declared domain at {state}/{action}"
            if row["status"] not in ("PASS", "BLOCK"):
                return f"Unknown action status at {state}/{action}"
    return None


def audit_mapping(source, target, request):
    """Verify a declared bijection exhaustively, returning three-valued evidence.

    Missing/unsupported structure gives UNRESOLVED. A well-defined counterexample
    gives FAIL. PASS needs every state/action, initial state and requested readout
    preserved. Many-to-one maps need a different abstraction/lumpability audit.
    """
    for name, model in (("source", source), ("target", target)):
        error = validate_model(model)
        if error:
            return verdict("UNRESOLVED", error, model=name, checked_cells=0)
    if type(request) is not dict or request.get("schema") != MAP_SCHEMA:
        return verdict("UNRESOLVED", "Unsupported or absent mapping schema", checked_cells=0)
    context = request.get("context_id")
    if context != source["context_id"] or context != target["context_id"]:
        return verdict("UNRESOLVED", "Changed or unspecified context requires separate validation", checked_cells=0)
    maps = {}
    for key, domain in (("state_map", "states"), ("action_map", "actions")):
        mapping = request.get(key)
        if type(mapping) is not dict or set(mapping) != set(source[domain]):
            return verdict("UNRESOLVED", f"Incomplete {key}", checked_cells=0)
        values = list(mapping.values())
        if not all(type(x) is str for x in values):
            return verdict("UNRESOLVED", f"Invalid {key} values", checked_cells=0)
        if len(set(values)) != len(values) or set(values) != set(target[domain]):
            return verdict("UNRESOLVED", f"Non-bijective {key}; abstraction/lumpability is outside this validator", checked_cells=0)
        maps[key] = mapping
    state_map, action_map = maps["state_map"], maps["action_map"]
    channel = request.get("readout_channel")
    if channel is not None:
        if type(channel) is not str or not channel:
            return verdict("UNRESOLVED", "Invalid readout channel", checked_cells=0)
        for name, model in (("source", source), ("target", target)):
            channels = model.get("readouts")
            values = channels.get(channel) if type(channels) is dict else None
            if type(values) is not dict or set(values) != set(model["states"]):
                return verdict("UNRESOLVED", "Requested readout is missing or incomplete", model=name, checked_cells=0)
            try:
                for value in values.values():
                    canonical(value)
            except (TypeError, ValueError):
                return verdict("UNRESOLVED", "Requested readout is not finite JSON data", model=name, checked_cells=0)
    failures, checked = [], 0
    if state_map[source["initial_state"]] != target["initial_state"]:
        failures.append({"kind": "initial_state", "source": source["initial_state"],
                         "mapped": state_map[source["initial_state"]], "target": target["initial_state"]})
    for state in source["states"]:
        mapped_state = state_map[state]
        if channel is not None:
            a, b = source["readouts"][channel][state], target["readouts"][channel][mapped_state]
            if canonical(a) != canonical(b):
                failures.append({"kind": "readout", "state": state, "source": a, "target": b})
        for action in source["actions"]:
            a = source["transitions"][state][action]
            b = target["transitions"][mapped_state][action_map[action]]
            expected = {"next": state_map[a["next"]], "status": a["status"]}
            checked += 1
            if b != expected:
                failures.append({"kind": "transition_or_status", "state": state, "action": action,
                                 "mapped_expected": expected, "target_actual": b})
    return verdict("FAIL" if failures else "PASS",
                   "Counterexample to declared mapping" if failures else "Complete declared finite model is preserved in this context",
                   checked_cells=checked, state_count=len(source["states"]),
                   action_count=len(source["actions"]), readout_channel=channel,
                   failure_count=len(failures), first_counterexample=failures[0] if failures else None)


def rebuild_models(extension_dir):
    """Build transitions independently from contract; verify exact seed closure."""
    paths = {name: extension_dir/name for name in
             ("ENTROPY_EXTENSION_RESULTS.json", "source_token_contract.json", "SOURCE_MANIFEST_SUBSET.json")}
    evidence, contract, manifest = [json.loads(paths[x].read_text()) for x in paths]
    pin = next(x for x in manifest["files"] if x["path"] == "causal/model/token_contract.json")
    if sha256(paths["source_token_contract.json"]) != pin["sha256"] or paths["source_token_contract.json"].stat().st_size != pin["bytes"]:
        raise ValueError("Source contract does not match pinned manifest")
    if evidence.get("schema") != "controllergate_origin_entropy_extension.v1" or evidence.get("source_commit") != manifest["commit"]:
        raise ValueError("Unsupported evidence schema or mismatched source commit")
    if contract.get("schema") != "reactome_token_contract.v1":
        raise ValueError("Unsupported token contract")
    resources = [r["key"] for r in contract["resources"]]
    if resources != evidence["resource_order"] or len(resources) != len(set(resources)):
        raise ValueError("Resource ordering mismatch")
    reactions = contract["reactions"]
    actions = [r["id"] for r in reactions]
    if not identifier_list(actions):
        raise ValueError("Invalid reaction identifiers")
    catalysts = [r["key"] for r in contract["resources"] if r["role"] == "asserted_active_catalytic_role"]

    def step(vector, reaction):
        counts = dict(zip(resources, vector))
        requirements = list(reaction["inputs"].items()) + [(c, 1) for c in reaction["active_catalysts"]]
        if any(counts[key] < count for key, count in requirements):
            return vector, "BLOCK"
        updated = counts.copy()
        for key, count in reaction["inputs"].items():
            updated[key] -= count
        for key, count in reaction["outputs"].items():
            updated[key] += count
        return tuple(updated[key] for key in resources), "PASS"

    models, closure_checks = {}, {}
    for name, graph in evidence["reconstructed_graphs"].items():
        states = [tuple(x) for x in graph["states"]]
        if len(states) != graph["state_count"] or len(states) != len(set(states)):
            raise ValueError("Graph state count or uniqueness mismatch")
        if not all(len(s) == len(resources) and all(type(x) is int and x >= 0 for x in s) for s in states):
            raise ValueError("Invalid state vectors")
        if not all(all(s[resources.index(c)] == 1 for c in catalysts) for s in states):
            raise ValueError("This demonstration is restricted to all catalysts active")
        initial = tuple(graph["initial_state"])
        if initial not in states:
            raise ValueError("Missing initial state")
        seen, pending = {initial}, deque([initial])
        while pending:
            vector = pending.popleft()
            for reaction in reactions:
                following, _ = step(vector, reaction)
                if following not in set(states):
                    raise ValueError("Declared graph omits a reachable successor")
                if following not in seen:
                    seen.add(following)
                    pending.append(following)
        if seen != set(states):
            raise ValueError("Declared graph differs from independently reconstructed seed closure")
        ids = {s: f"s{i}" for i, s in enumerate(states)}
        transitions, enabled = {}, 0
        for vector in states:
            transitions[ids[vector]] = {}
            for reaction in reactions:
                following, status = step(vector, reaction)
                transitions[ids[vector]][reaction["id"]] = {"next": ids[following], "status": status}
                enabled += status == "PASS"
        if enabled != graph["enabled_edges"]:
            raise ValueError("Enabled-edge count mismatch")
        models[name] = {"schema": MODEL_SCHEMA, "context_id": f"{manifest['commit']}:{name}:catalysts111:closed:untimed",
                        "domain_known": True, "domain_complete": True, "states": list(ids.values()),
                        "initial_state": ids[initial], "actions": actions, "transitions": transitions,
                        "coordinates": {ids[s]: list(s) for s in states},
                        "readouts": {"external_lactate": {ids[s]: s[resources.index("LACT_e")] for s in states}}}
        closure_checks[name] = {"states": len(states), "state_action_cells": len(states)*len(actions),
                                "enabled_edges": enabled, "independent_reachability_matches": True}
    provenance = {"source_repository": manifest["repository"], "source_commit": manifest["commit"],
                  "pinned_contract_sha256": pin["sha256"],
                  "input_sha256": {name: sha256(path) for name, path in paths.items()},
                  "source_contract_limit": contract["coefficient_source"], "closure_checks": closure_checks}
    return models, provenance


def identity_request(model):
    return {"schema": MAP_SCHEMA, "context_id": model["context_id"],
            "state_map": {s: s for s in model["states"]}, "action_map": {a: a for a in model["actions"]},
            "readout_channel": "external_lactate"}


def run_demonstrations(models):
    scenarios, mutations = [], []

    def check(name, source, target, request, expected, mutation=False):
        result = audit_mapping(source, target, request)
        if result["status"] != expected:
            raise RuntimeError(f"{name}: expected {expected}, obtained {result}")
        record = {"case": name, "expected": expected, "result": result}
        (mutations if mutation else scenarios).append(record)

    for name, source in models.items():
        request = identity_request(source)
        check(f"{name}:identity", source, source, request, "PASS")
        relabel = deepcopy(source)
        smap = {s: f"renamed_state_{len(source['states'])-i}" for i, s in enumerate(source["states"])}
        amap = {a: f"renamed_action_{len(source['actions'])-i}" for i, a in enumerate(source["actions"])}
        relabel["states"], relabel["actions"] = list(smap.values()), list(amap.values())
        relabel["initial_state"] = smap[source["initial_state"]]
        relabel["transitions"] = {smap[s]: {amap[a]: {"next": smap[r["next"]], "status": r["status"]}
                                                    for a, r in rows.items()} for s, rows in source["transitions"].items()}
        relabel["readouts"] = {k: {smap[s]: v for s, v in values.items()} for k, values in source["readouts"].items()}
        relabel["coordinates"] = {smap[s]: v for s, v in source["coordinates"].items()}
        rrequest = {**request, "state_map": smap, "action_map": amap}
        check(f"{name}:known_relabeling_by_construction", source, relabel, rrequest, "PASS")

        for state in source["states"]:
            for action in source["actions"]:
                row = source["transitions"][state][action]
                changed = deepcopy(source)
                changed["transitions"][state][action]["next"] = next(s for s in source["states"] if s != row["next"])
                if changed["coordinates"] != source["coordinates"]:
                    raise RuntimeError("Geometry changed unexpectedly")
                check(f"{name}:same_geometry_wrong_successor:{state}:{action}", source, changed, request, "FAIL", True)
                changed = deepcopy(source)
                changed["transitions"][state][action]["status"] = "BLOCK" if row["status"] == "PASS" else "PASS"
                check(f"{name}:wrong_PASS_BLOCK:{state}:{action}", source, changed, request, "FAIL", True)
                changed = deepcopy(source)
                del changed["transitions"][state][action]
                check(f"{name}:missing_transition:{state}:{action}", source, changed, request, "UNRESOLVED", True)

        first_state, second_state = source["states"][:2]
        first_action = source["actions"][0]
        changed = deepcopy(source)
        del changed["transitions"][first_state][first_action]["status"]
        check(f"{name}:missing_status", source, changed, request, "UNRESOLVED")
        changed = deepcopy(request)
        changed["state_map"][second_state] = first_state
        check(f"{name}:many_to_one_needs_abstraction", source, source, changed, "UNRESOLVED")
        changed = deepcopy(request)
        del changed["action_map"][first_action]
        check(f"{name}:incomplete_action_map", source, source, changed, "UNRESOLVED")
        changed = deepcopy(source)
        changed["context_id"] += ":external_resource_added"
        check(f"{name}:changed_environment", source, changed, request, "UNRESOLVED")
        changed = deepcopy(source)
        changed["domain_complete"] = False
        check(f"{name}:incomplete_domain", source, changed, request, "UNRESOLVED")
        changed = deepcopy(source)
        del changed["readouts"]
        check(f"{name}:requested_readout_missing", source, changed, request, "UNRESOLVED")
        changed = deepcopy(source)
        changed["readouts"]["external_lactate"][first_state] += 1
        check(f"{name}:readout_mismatch", source, changed, request, "FAIL")
        changed = deepcopy(source)
        changed["schema"] = "unknown_model.v99"
        check(f"{name}:unsupported_model_schema", source, changed, request, "UNRESOLVED")
        changed = deepcopy(request)
        changed["schema"] = "unknown_mapping.v99"
        check(f"{name}:unsupported_map_schema", source, source, changed, "UNRESOLVED")
        changed = deepcopy(source)
        changed["initial_state"] = [first_state]
        check(f"{name}:malformed_initial_state", source, changed, request, "UNRESOLVED")
        changed = deepcopy(source)
        changed["transitions"][first_state][first_action]["status"] = "UNKNOWN"
        check(f"{name}:unknown_action_status", source, changed, request, "UNRESOLVED")
        changed = deepcopy(source)
        changed["transitions"][first_state][first_action]["next"] = "outside_declared_domain"
        check(f"{name}:unknown_successor", source, changed, request, "UNRESOLVED")
    return scenarios, mutations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extension-dir", type=Path, default=Path(__file__).resolve().parent.parent/"project_extension")
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    models, provenance = rebuild_models(args.extension_dir)
    scenarios, mutations = run_demonstrations(models)
    counts = {s: sum(x["result"]["status"] == s for x in scenarios+mutations) for s in ("PASS", "FAIL", "UNRESOLVED")}
    report = {"schema": "finite_mapping_audit_demonstration.v1", "executed_utc": datetime.now(timezone.utc).isoformat(),
              "evidence_type": "Acceptance-checker semantics and controlled mutations in a supplied finite model",
              "authority": "research_non_authorizing", "source_provenance": provenance,
              "script_sha256": sha256(Path(__file__)), "all_expected_outcomes_obtained": True,
              "exhaustive_model_state_action_cells": sum(len(m['states'])*len(m['actions']) for m in models.values()),
              "scenario_count": len(scenarios), "mutation_count": len(mutations), "outcome_counts": counts,
              "scenarios": scenarios, "mutations": mutations,
              "scope": ["PASS only establishes preservation of the provided complete finite model under the declared bijections and unchanged context",
                        "Positive examples are identities/relabelings by construction, not discovered biological or TLD correspondences",
                        "The validator does not verify empirical truth of supplied tables or their domain declarations",
                        "Many-to-one abstractions and stochastic/kinetic/context-changing maps are not evaluated",
                        "No production authorization, predictive gain, special fourteen-layer result or physical entropy claim"]}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir/"MAPPING_AUDIT_RESULTS.json").write_text(json.dumps(report, indent=2)+"\n")
    (args.output_dir/"FINITE_MODELS.json").write_text(json.dumps(models, indent=2)+"\n")
    print(json.dumps({k: report[k] for k in ("all_expected_outcomes_obtained", "exhaustive_model_state_action_cells", "scenario_count", "mutation_count", "outcome_counts")}, indent=2))


if __name__ == "__main__":
    main()
