"""Independent review of closed-macro certificates; imports no producer code.

The producer uses full capped vectors. This checker uses dictionaries of only
live contexts, reconstructs transitions, and recomputes ranks by a synchronous
least fixed point. It also independently implements source token transitions.
"""
from collections import Counter, deque
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
RESPONSES = ("00", "01", "10", "11")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def key(state):
    return tuple(sorted(state.items()))


def bit(world, gate, m):
    return (world >> (m - 1 - gate)) & 1


def update(state, gate, response, m, budget):
    ones = response.count("1")
    out = {}
    for world, previous in state.items():
        current = previous + (2 - ones if bit(world, gate, m) else ones)
        if current <= budget:
            out[world] = current
    return out


def verify_graph(c):
    m, e = c["m"], c["e"]
    check(c["worlds"] == [[int(t) for t in format(w, f"0{m}b")]
                           for w in range(1 << m)], "world encoding")
    nodes = c["nodes"]
    states = []
    for n in nodes:
        check(len(n["costs"]) == 1 << m, "cost vector length")
        check(all(type(v) is int and 0 <= v <= e + 1 for v in n["costs"]),
              "invalid mismatch count")
        s = {w: v for w, v in enumerate(n["costs"]) if v <= e}
        check(bool(s), "empty live belief")
        states.append(s)
    ids = {key(s): i for i, s in enumerate(states)}
    check(len(ids) == len(nodes), "duplicate live belief")
    root = c["root"]
    check(states[root] == {w: 0 for w in range(1 << m)}, "incorrect root")

    rebuilt = []
    counters = Counter()
    for i, (s, n) in enumerate(zip(states, nodes)):
        counters["belief_nodes"] += 1
        if len(s) == 1:
            check(n["value"] == 0, "terminal rank")
            check(n["terminal_mask"] == next(iter(s)), "terminal context")
            check(n["gate"] is None and n["branches"] == [], "terminal action")
            rebuilt.append([])
            continue
        check(n["terminal_mask"] is None, "nonterminal mislabeled")
        check(len(n["branches"]) == m, "missing query")
        row = []
        for g in range(m):
            counters["action_checks"] += 1
            branches = {}
            for response in RESPONSES:
                counters["response_checks"] += 1
                s2 = update(s, g, response, m, e)
                if s2:
                    check(key(s2) in ids, "missing reachable belief")
                    branches[response] = ids[key(s2)]
            check(n["branches"][g] == branches, "incorrect branch transition")
            row.append(branches)
        rebuilt.append(row)

    reached = {root}
    queue = deque([root])
    while queue:
        i = queue.popleft()
        for branches in rebuilt[i]:
            for j in branches.values():
                if j not in reached:
                    reached.add(j)
                    queue.append(j)
    check(len(reached) == len(nodes), "unreachable certificate padding")

    # Independent rank construction, avoiding the producer's sum-ordered pass.
    values = {i: 0 for i, s in enumerate(states) if len(s) == 1}
    rounds = 0
    while True:
        additions = {}
        for i, row in enumerate(rebuilt):
            if i in values:
                continue
            candidates = [1 + max(values[j] for j in branches.values())
                          for branches in row
                          if all(j in values for j in branches.values())]
            if candidates:
                additions[i] = min(candidates)
        if not additions:
            break
        values.update(additions)
        rounds += 1
    check(len(values) == len(nodes), "certificate graph contains losing beliefs")
    for i, n in enumerate(nodes):
        check(n["value"] == values[i], "incorrect Bellman rank")
        if rebuilt[i]:
            candidates = [(1 + max(values[j] for j in branches.values()), g)
                          for g, branches in enumerate(rebuilt[i])]
            optimum, gate = min(candidates)
            check(values[i] == optimum, "Bellman minimum")
            check(n["gate"] == gate, "wrong optimal action or tie-break")
            check(all(values[j] < values[i] for j in rebuilt[i][gate].values()),
                  "nondecreasing selected policy")
    counters["fixed_point_rounds"] = rounds
    return states, rebuilt, dict(counters)


def replay(c, rebuilt, actual_budget):
    m, e = c["m"], c["e"]
    counts, lengths = Counter(), Counter()
    visited = 0
    for truth in range(1 << m):
        stack = [(c["root"], 0, 0)]
        while stack:
            i, spent, depth = stack.pop()
            visited += 1
            n = c["nodes"][i]
            if n["terminal_mask"] is not None:
                counts["CORRECT" if n["terminal_mask"] == truth else "WRONG"] += 1
                lengths[str(depth)] += 1
                continue
            g = n["gate"]
            for response in RESPONSES:
                ones = response.count("1")
                spent2 = spent + (2 - ones if bit(truth, g, m) else ones)
                if spent2 > actual_budget:
                    continue
                if response not in rebuilt[i][g]:
                    counts["UNRESOLVED_OUTSIDE_DECLARED_MODEL"] += 1
                else:
                    stack.append((rebuilt[i][g][response], spent2, depth + 1))
    return {"terminal_counts": dict(counts),
            "macro_count_distribution": dict(lengths),
            "visited_prefixes": visited}


def check_source():
    source = HERE / "source_inputs"
    contract = json.loads((source / "source_token_contract.json").read_text())
    spec = json.loads((source / "source_prior_seed_spec.json").read_text())
    metabolites = [r["key"] for r in contract["resources"] if r["role"] == "metabolite_count"]
    gates = [r["key"] for r in contract["resources"] if r["role"] == "asserted_active_catalytic_role"]
    events = {r["id"]: r for r in contract["reactions"]}
    pairs, used = [], set()
    for r in contract["reactions"]:
        if r["id"] in used:
            continue
        q = events[r["reverse_event"]]
        check(q["reverse_event"] == r["id"], "nonreciprocal inverse")
        check(r["inputs"] == q["outputs"] and r["outputs"] == q["inputs"], "not exact inverse")
        check(r["active_catalysts"] == q["active_catalysts"], "gate mismatch")
        pairs.append((r, q))
        used.update((r["id"], q["id"]))

    def execute(inventory, active, reaction):
        y = inventory.copy()
        if (not all(active[g] for g in reaction["active_catalysts"])
                or not all(y[k] >= v for k, v in reaction["inputs"].items())):
            return 0, y
        for k, v in reaction["inputs"].items():
            y[k] -= v
        for k, v in reaction["outputs"].items():
            y[k] += v
        return 1, y

    checked = 0
    seeds = []
    for row in spec["seeds"]:
        x = {k: row["overrides"].get(k, row["metabolite_default"]) for k in metabolites}
        name = row["id"]
        if name == "recycling_seed":
            x["H_c"] += 1
            x["LACT_c"] += 1
            name += "_prepared"
        seeds.append((name, x))
        for world in range(8):
            active = {g: bit(world, j, 3) for j, g in enumerate(gates)}
            for r, q in pairs:
                if not all(x[k] >= v for k, v in r["inputs"].items()):
                    r, q = q, r
                check(all(x[k] >= v for k, v in r["inputs"].items()), "ineligible probe")
                a, y = execute(x, active, r)
                b, z = execute(y, active, q)
                expected = int(all(active[g] for g in r["active_catalysts"]))
                check(a == b == expected and z == x, "macro premise failed")
                checked += 1

    x = seeds[0][1]
    on = {g: 1 for g in gates}
    r, q = pairs[0]
    a, y = execute(x, on, r)
    changed = dict(on)
    changed[r["active_catalysts"][0]] = 0
    b, z = execute(y, changed, q)
    check(a == 1 and b == 0 and z != x, "gate fault negative control")
    # A corrupted BLOCK after a true PASS would skip the inverse in a policy
    # that conditionally undoes only recorded successes; material stays at y.
    check(y != x, "status-dependent undo negative control")
    return {"seed_mask_pair_checks": checked, "exact_material_return": True,
            "true_output_is_repeated_gate_bit": True,
            "seeds": [{"id": n, "material": x} for n, x in seeds],
            "gate_change_breaks_restoration": True,
            "record_based_skipped_inverse_breaks_restoration": True,
            "scope_note": "The second seed is explicitly prepared by adding one H_c and one LACT_c; it is not the untouched recycling seed."}


def main():
    results = json.loads((HERE / "RESULTS.json").read_text())
    spec = json.loads((HERE / "SPECIFICATION.json").read_text())
    check(results["spec_sha256"] == digest(HERE / "SPECIFICATION.json"), "spec hash")
    check(results["code_sha256"] == digest(HERE / "closed_macro.py"), "producer hash")
    for name, expected in results["source_macro_checks"]["input_sha256"].items():
        check(digest(HERE / "source_inputs" / name) == expected, "source hash")
    check([(r["m"], r["e"]) for r in results["cases"]] ==
          [(r["m"], r["e"]) for r in spec["cases"]], "declared case inventory")
    rows = []
    totals = Counter()
    target = None
    for row in results["cases"]:
        p = HERE / row["certificate"]
        check(digest(p) == row["certificate_sha256"], "certificate hash")
        c = json.loads(p.read_text())
        check((c["m"], c["e"]) == (row["m"], row["e"]), "certificate case")
        states, rebuilt, checks = verify_graph(c)
        actual = replay(c, rebuilt, c["e"])
        for k, v in actual.items():
            check(v == row["policy_replay"][k], "within-budget replay mismatch")
        check(set(actual["terminal_counts"]) == {"CORRECT"}, "within-budget failure")
        check(len(states) == row["belief_states"], "node count")
        check(c["nodes"][c["root"]]["value"] == row["optimal_worst_case_macros"], "root optimum")
        check(row["optimal_worst_case_commands"] == 2 * row["optimal_worst_case_macros"], "command conversion")
        out = {"m": c["m"], "e": c["e"], "checks": checks,
               "optimum_macros": row["optimal_worst_case_macros"], "replay": actual}
        if "one_beyond_error_budget" in row:
            beyond = replay(c, rebuilt, c["e"] + 1)
            for k, v in beyond.items():
                check(v == row["one_beyond_error_budget"][k], "out-of-budget replay mismatch")
            out["beyond_budget_replay"] = beyond
        rows.append(out)
        for k, v in checks.items():
            if k != "fixed_point_rounds":
                totals[k] += v
        totals["correct_complete_traces"] += actual["terminal_counts"]["CORRECT"]
        totals["policy_prefixes"] += actual["visited_prefixes"]
        if c["m"] == 2 and c["e"] == 1:
            target = c

    malformed = []
    for mutation in ("understated_rank", "wrong_branch", "wrong_terminal_context"):
        bad = deepcopy(target)
        if mutation == "understated_rank":
            bad["nodes"][0]["value"] -= 1
        elif mutation == "wrong_branch":
            bad["nodes"][0]["branches"][0]["00"] = 0
        else:
            n = next(n for n in bad["nodes"] if n["terminal_mask"] is not None)
            n["terminal_mask"] ^= 1
        try:
            verify_graph(bad)
        except ValueError as error:
            malformed.append({"mutation": mutation, "rejected": True, "reason": str(error)})
        else:
            raise ValueError("malformed certificate accepted")
    source_checks = check_source()
    check(source_checks["seed_mask_pair_checks"] == results["source_macro_checks"]["checked_seed_mask_pair_cases"], "source count")
    output = {"schema": "independent_closed_macro_verification.v1",
              "all_checks_passed": True,
              "source_result_sha256": digest(HERE / "RESULTS.json"),
              "source_specification_sha256": digest(HERE / "SPECIFICATION.json"),
              "producer_sha256": digest(HERE / "closed_macro.py"),
              "verifier_sha256": digest(Path(__file__)),
              "totals": dict(totals), "cases": rows,
              "source_macro_checks": source_checks,
              "malformed_certificate_controls": malformed,
              "scope": "Separate implementation and analytical review in the same session; no producer imports, no new empirical data, no optimality claim outside atomic two-command macros."}
    (HERE / "VERIFICATION.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({"all_checks_passed": True, "totals": dict(totals), "source_cases": source_checks["seed_mask_pair_checks"]}))


if __name__ == "__main__":
    main()
