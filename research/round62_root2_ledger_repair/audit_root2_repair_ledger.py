#!/usr/bin/env python3
"""Reconcile the 720 zero-exit R21 rows with a root-2 finite row repair."""
import copy, hashlib, json, sys, time
from functools import lru_cache
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "round62_one_column"))
import r62_t10_independent_fixed_point as core

# source_stats is pure in its complete directed (Q, matching, retained-even) arguments.
# Memoization preserves the exact production calculation while reusing repeated inverse slots.
core.source_stats = lru_cache(maxsize=200000)(core.source_stats)

FIXED_SHA = "21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
STRUCT_SHA = "9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb"
PRODUCTION_BLOB = "8414f6f64cd8aa2edad910a9a8df6fc457db40c4"

def need(ok, message):
    if not ok:
        raise ValueError(message)


def edge_identity(edge):
    op = edge["operation"]
    return (edge["source_id"], core.physical_key(edge["target_key"]),
            op["root"], repr(op["borrowed_pair"]),
            op["endpoint_order"], op["directed_output_direction"])

def verify_joint_repair(new_edges, old_edges, fixed, source_rows, zero_ids,
                        candidates, source_candidate_keys, old_by_source,
                        old_by_target, candidate_base_load, production_lookup):
    """Single positive/negative verifier for source rows, directed edges and columns."""
    need(len(old_edges) == 46080, "old R52 table edge count changed")
    old_mass = sum((Q(x["per_exit_restore"]) for x in old_edges), Q(0))
    need(old_mass == Q(fixed["mass_reconciliation"]["actual_recovery_mass"]),
         "old R52 table mass changed")
    need(all(old_by_source[sid] == Q(source_rows[sid]["source_loss"])
             for sid in set(source_rows) - zero_ids),
         "old source row restoration changed")
    need(all(old_by_source[sid] == 0 for sid in zero_ids),
         "zero-exit source already has old recovery mass")
    need(all(old_by_target[k] == 0 for k in candidates),
         "candidate key already has old recovery flow")

    identities = [edge_identity(x) for x in new_edges]
    need(len(identities) == len(set(identities)),
         "duplicate repair edge booking")

    source_increment = defaultdict(Q)
    target_increment = defaultdict(Q)
    target_sources = defaultdict(set)
    target_edge_count = Counter()
    source_edge_count = Counter()

    for edge in new_edges:
        sid = edge["source_id"]
        need(sid in zero_ids, f"repair edge source {sid} is not a zero-exit source")
        source = source_rows[sid]
        op = edge["operation"]
        need(edge["source_key"] == source["source_key"],
             f"repair edge source-key receipt mismatch for {sid}")
        q = tuple(map(core.freeze, source["source_key"]["Q"]))
        matching = tuple(tuple(map(core.freeze, p)) for p in source["source_key"]["matching"])
        retained_even = tuple(tuple(map(core.freeze, c)) for c in source["source_key"]["retained_even"])
        rooted_q = tuple(map(core.freeze, op["rooted_Q"]))
        need(rooted_q[0] == 2 and rooted_q in
             {q[i:] + q[:i] for i in range(len(q))},
             f"repair edge root/rotation mismatch for {sid}")
        borrowed = tuple(tuple(map(core.freeze, p)) for p in [op["borrowed_pair"]])[0]
        need(core.pair_key(borrowed) in {core.pair_key(p) for p in matching},
             f"repair edge borrowed pair is not in source matching for {sid}")
        ep = op["endpoint_order"]
        dr = op["directed_output_direction"]
        need(ep in (0, 1) and dr in (0, 1),
             f"repair edge endpoint/direction code invalid for {sid}")
        lookup_key = (sid, 2, core.pair_key(borrowed), ep, dr)
        need(lookup_key in production_lookup,
             f"repair edge has no regenerated production output identity for {sid}")
        actual_key, directed = production_lookup[lookup_key]
        supplied_key = core.physical_key(edge["target_key"])
        need(actual_key == supplied_key,
             f"repair edge directed output does not match complete target key for {sid}")
        need(all(core.F(directed[j], directed[(j+1) % len(directed)])
                 for j in range(len(directed))),
             f"repair edge has a non-F directed cycle for {sid}")
        need(all(all(core.F(c[j], c[(j+1) % len(c)]) for j in range(len(c)))
                 for c in core.SATELLITES),
             f"repair edge retained satellite is not F-legal for {sid}")
        need(all(core.F(a, b) for a, b in matching
                 if core.pair_key((a, b)) != core.pair_key(borrowed)),
             f"repair edge residual matching is not F-legal for {sid}")
        need(supplied_key in candidates,
             f"repair edge target is not one of the 1,440 complete candidate keys")
        need(Q(edge["baseline_edge_weight"]) == Q(1, 86),
             f"repair edge baseline weight changed for {sid}")
        increment = Q(edge["repair_increment"])
        need(increment > 0, f"repair edge has nonpositive increment for {sid}")
        need(Q(edge["final_same_source_edge_weight"]) ==
             Q(edge["baseline_edge_weight"]) + increment,
             f"repair edge final same-source weight receipt mismatch for {sid}")
        source_increment[sid] += increment
        target_increment[supplied_key] += increment
        target_sources[supplied_key].add(sid)
        target_edge_count[supplied_key] += 1
        source_edge_count[sid] += 1

    # Check target capacities before exact edge-weight assertions so the
    # over-capacity mutation exercises the actual column guard.
    for key, target_row in candidates.items():
        need(target_sources[key] == set(target_row["source_ids"])
             and len(target_sources[key]) == 2,
             "candidate target does not receive exactly its two manifest source rows")
        need(target_edge_count[key] == 2,
             "candidate target repair edge count is not two")
        final_load = candidate_base_load[key] + target_increment[key]
        need(final_load <= 1,
             f"candidate column over capacity: {final_load}")
        need(target_increment[key] == Q(1, 43),
             "candidate column repair increment is not 1/43")

    for sid in zero_ids:
        need(source_edge_count[sid] == 4,
             f"repair source row {sid} does not have four distinct outputs")
        need(source_increment[sid] == Q(source_rows[sid]["source_loss"]) == Q(2, 43),
             f"repair source row {sid} does not receive exactly its withdrawn loss")
        need(Q(82, 86) + source_increment[sid] == 1,
             f"repair source row {sid} is not conserved to one")

    need(len(new_edges) == 2880, "root-2 repair edge count changed")
    need(len(target_increment) == 1440, "root-2 repair misses candidate columns")
    need(sum(source_increment.values(), Q(0)) == Q(1440, 43),
         "root-2 repair total mass is not 1440/43")
    return {
        "verified_edges": len(new_edges),
        "verified_sources": len(source_increment),
        "verified_candidate_columns": len(target_increment),
        "repair_mass": str(sum(source_increment.values(), Q(0))),
        "all_source_rows_conserved": True,
        "all_candidate_columns_within_capacity": True,
    }

def run_same_entry_negative_controls(new_edges, old_edges, fixed, source_rows,
                                     zero_ids, candidates, source_candidate_keys,
                                     old_by_source, old_by_target, candidate_base_load,
                                     production_lookup):
    controls = {}
    def rejected(name, mutated, expected):
        try:
            verify_joint_repair(mutated, old_edges, fixed, source_rows, zero_ids,
                                candidates, source_candidate_keys, old_by_source,
                                old_by_target, candidate_base_load, production_lookup)
        except ValueError as exc:
            need(expected in str(exc),
                 f"{name} rejected for wrong reason: {exc}")
            controls[name] = {"rejected": True, "diagnostic": str(exc)}
            return
        raise ValueError(f"negative control {name} unexpectedly accepted")

    rejected("missing_edge", new_edges[:-1],
             "candidate target does not receive exactly its two manifest source rows")

    wrong_direction = copy.deepcopy(new_edges)
    wrong_direction[0]["operation"]["directed_output_direction"] = (
        1 - wrong_direction[0]["operation"]["directed_output_direction"])
    rejected("direction_mismatch", wrong_direction,
             "directed output does not match complete target key")

    duplicate_booking = copy.deepcopy(new_edges)
    duplicate_booking.append(copy.deepcopy(new_edges[0]))
    rejected("duplicate_booking", duplicate_booking, "duplicate repair edge booking")

    over_capacity = copy.deepcopy(new_edges)
    over_capacity[0]["repair_increment"] = str(Q(1, 86) + Q(1, 5))
    over_capacity[0]["final_same_source_edge_weight"] = str(Q(1, 86) + Q(1, 86) + Q(1, 5))
    rejected("over_capacity", over_capacity, "candidate column over capacity")
    return controls


def normalized_old_identity(edge):
    op = edge["operation"]
    return (
        edge["source_id"],
        core.physical_key(edge["receiver_key"]),
        op["kind"],
        core.freeze(op["root"]),
        core.matching_key([op["borrowed_pair"]]),
        op["endpoint_order"],
        op["directed_output_direction"],
    )

def regenerate_all_old_source_outputs(source_rows):
    """Rebuild each serialized source's actual R52 exits from production primitives."""
    expected = defaultdict(dict)
    counts = {}
    per_exit = {}
    for sid, row in source_rows.items():
        skey = row["source_key"]
        q = tuple(map(core.freeze, skey["Q"]))
        matching = tuple(tuple(map(core.freeze, p)) for p in skey["matching"])
        retained_even = tuple(tuple(map(core.freeze, c)) for c in skey["retained_even"])
        ell = Q(row["source_loss"])
        generated = []
        if len(q) == 3:
            core_pairs = [core.pair_key(p) for p in matching
                          if all(isinstance(v, int) and 0 <= v < 12 for v in p)]
            need(len(core_pairs) == 2,
                 f"source {sid}: production short-core matching rule failed")
            borrowed_key = min(core_pairs, key=lambda p: tuple(map(core.atom, p)))
            borrowed = next(p for p in matching if core.pair_key(p) == borrowed_key)
            outputs = core.forward_outputs(q, matching, core.SATELLITES,
                                            retained_even, borrowed)
            need(len(outputs) == 4,
                 f"source {sid}: production short-core exit count changed")
            for target, endpoint_order, direction, directed in outputs:
                generated.append(("short-core", q[0], borrowed, endpoint_order,
                                  direction, target, directed))
        elif len(q) == 13:
            roots = []
            for i, v in enumerate(q):
                if (isinstance(v, tuple) and v and v[0] == "o"
                    and isinstance(q[i-1], tuple) and q[i-1] and q[i-1][0] == "o"
                    and isinstance(q[(i+1) % len(q)], tuple)
                    and q[(i+1) % len(q)] and q[(i+1) % len(q)][0] == "o"):
                    roots.append((i, v))
            for i, root in roots:
                qrot = q[i:] + q[:i]
                for pair in matching:
                    outputs = core.forward_outputs(qrot, matching, core.SATELLITES,
                                                    retained_even, pair)
                    need(len(outputs) == 4,
                         f"source {sid}: production long-ordinary exit count changed")
                    for target, endpoint_order, direction, directed in outputs:
                        generated.append(("long-ordinary", root, pair, endpoint_order,
                                          direction, target, directed))
        else:
            raise ValueError(f"source {sid}: unsupported production Q length {len(q)}")
        keys = []
        for kind, root, pair, ep, dr, target, directed in generated:
            key = (
                sid, core.physical_key(core.key_json(target)), kind,
                core.freeze(root), core.matching_key([pair]), ep, dr,
            )
            need(key not in expected[sid], f"source {sid}: duplicate production output identity")
            expected[sid][key] = (ell / len(generated), target, directed)
            keys.append(key)
        counts[sid] = len(generated)
        need(counts[sid] > 0 or (len(q) == 13),
             f"source {sid}: no production exits outside the long zero-root branch")
        per_exit[sid] = ell / len(generated) if generated else Q(0)
    return expected, counts, per_exit

def main(fixed_path, structural_path, report_path, edge_path):
    stage_started = time.perf_counter()
    stage_last = stage_started
    stage_timings = {}
    def mark_stage(name):
        nonlocal stage_last
        now = time.perf_counter()
        stage_timings[name] = round(now - stage_last, 6)
        print(f"R62_STAGE {name} seconds={stage_timings[name]}", flush=True)
        stage_last = now

    fixed_raw = Path(fixed_path).read_bytes()
    structural_raw = Path(structural_path).read_bytes()
    fixed_sha = hashlib.sha256(fixed_raw).hexdigest()
    structural_sha = hashlib.sha256(structural_raw).hexdigest()
    need(fixed_sha == FIXED_SHA, "fixed-point input SHA mismatch")
    need(structural_sha == STRUCT_SHA, "candidate input SHA mismatch")
    fixed = json.loads(fixed_raw)
    structural = json.loads(structural_raw)

    candidates = {}
    source_ids_by_target = {}
    for row in structural["targets"]:
        key = core.physical_key(row["receiver_key"])
        need(key not in candidates, "duplicate complete candidate key")
        candidates[key] = row
        source_ids_by_target[key] = set(row["source_ids"])
    need(len(candidates) == 1440, "candidate target count changed")

    source_rows = {x["source_id"]: x for x in fixed["source_rows"]}
    pool_keys = {x["pool_id"]: core.physical_key(x["pool_key"])
                 for x in fixed["pool_keys"]}
    pool_rows = {core.physical_key(x["pool_key"]): x for x in fixed["pool_keys"]}
    zero_rows = fixed["zero_ordinary_root_long_rows"]["rows"]
    need(len(zero_rows) == 720, "zero-exit source count changed")
    zero_ids = {x["source_id"] for x in zero_rows}
    need(len(zero_ids) == 720, "zero-exit source IDs are not unique")
    signatures, _ = core.derive_positive_root_signatures()
    mark_stage("input_load_and_index")

    old_edges = fixed["actual_recovery_edges"]
    old_by_target = Counter(core.physical_key(x["receiver_key"]) for x in old_edges)
    old_receiver_key_set = set(old_by_target)
    old_delta_by_target = defaultdict(Q)
    old_by_source = defaultdict(Q)
    old_edge_signatures = set()
    old_mass = Q(0)
    old_edge_count_by_source = Counter()
    for edge in old_edges:
        sid = edge["source_id"]
        source = source_rows[sid]
        need(edge["source_key"] == source["source_key"],
             f"old R52 edge source-key receipt mismatch for {sid}")
        need(Q(edge["source_f_s"]) == Q(source["f_s"])
             and Q(edge["source_loss"]) == Q(source["source_loss"]),
             f"old R52 edge source-weight receipt mismatch for {sid}")
        old_by_source[sid] += Q(edge["per_exit_restore"])
        old_mass += Q(edge["per_exit_restore"])
        old_edge_count_by_source[sid] += 1
        old_delta_by_target[core.physical_key(edge["receiver_key"])] += Q(edge["per_exit_restore"])
        op = edge["operation"]
        sig = (sid, core.physical_key(edge["receiver_key"]), op["kind"],
               repr(op["root"]), repr(op["borrowed_pair"]),
               op["endpoint_order"], op["directed_output_direction"])
        need(sig not in old_edge_signatures, "duplicate old recovery edge identity")
        old_edge_signatures.add(sig)
    need(len(old_edges) == 46080, "old recovery edge count changed")
    receiver_by_key = {}
    for receiver in fixed["receiver_columns"]:
        key = core.physical_key(receiver["receiver_key"])
        need(key not in receiver_by_key, "duplicate old receiver column key")
        receiver_by_key[key] = receiver
    need(len(receiver_by_key) == 21600 and set(receiver_by_key) == set(old_delta_by_target),
         "old receiver columns do not equal the actual old-edge target set")
    old_columns_recomputed = 0
    for key, receiver in receiver_by_key.items():
        slots = core.inverse_slots(receiver["receiver_key"])
        qualified = [x for x in slots if x["K_W_qualified"]]
        H_old = sum((x["beta"] / x["W"] for x in qualified), Q(0))
        S0_old = sum((x["beta"] for x in slots if not x["endpoint_legal"]), Q(0))
        SK_old = sum((x["beta"] for x in slots
                      if x["endpoint_legal"] and not x["K_W_qualified"]), Q(0))
        SW_old = sum((x["beta"] * (1 - 1 / x["W"]) for x in qualified), Q(0))
        need(H_old + S0_old + SK_old + SW_old == 1,
             "recomputed old receiver inverse ledger does not sum to one")
        delta_old = old_delta_by_target[key]
        available_old = 1 - S0_old - SK_old
        final_old = H_old + delta_old
        margin_old = available_old - final_old
        need((H_old, S0_old, SK_old, SW_old, delta_old,
              available_old, final_old, margin_old) ==
             (Q(receiver["H_t"]), Q(receiver["S0"]), Q(receiver["SK"]),
              Q(receiver["SW"]), Q(receiver["Delta_t"]),
              Q(receiver["available_after_S0_SK"]), Q(receiver["final_load"]),
              Q(receiver["remaining_margin"])),
             "old receiver ledger differs from independently rebuilt inverse slots and edge sums")
        need(receiver["incoming_recovery_edges"] == old_by_target[key],
             "old receiver incoming edge count differs from actual edge records")
        need(receiver["capacity_pass"] == (margin_old >= 0) and margin_old >= 0,
             "recomputed old receiver column exceeds capacity")
        old_columns_recomputed += 1
    need(old_columns_recomputed == 21600,
         "not all 21,600 old receiver columns were independently rebuilt")
    mark_stage("old_21600_receiver_inverse_ledgers")
    # Serialized source_rows intentionally omit in-memory recovery_edge_count
    # and per_exit_restore. Regenerate both from the exact production rules.
    expected_old_by_source, expected_old_counts, expected_old_per_exit = (
        regenerate_all_old_source_outputs(source_rows))
    actual_old_by_source = defaultdict(dict)
    actual_old_indices = defaultdict(set)
    for edge in old_edges:
        sid = edge["source_id"]
        identity = normalized_old_identity(edge)
        need(identity not in actual_old_by_source[sid],
             f"duplicate actual old edge identity for source {sid}")
        actual_old_by_source[sid][identity] = Q(edge["per_exit_restore"])
        actual_old_indices[sid].add(edge["edge_index_within_source"])
        need(Q(edge["per_exit_restore"]) == expected_old_per_exit[sid],
             f"old R52 per-exit weight differs from regenerated production weight for {sid}")
        need(edge["edge_index_within_source"] < expected_old_counts[sid],
             f"old R52 edge index exceeds regenerated source exits for {sid}")
    for sid in source_rows:
        actual = actual_old_by_source.get(sid, {})
        expected = expected_old_by_source[sid]
        if sid in zero_ids:
            need(not actual and expected == {},
                 f"zero-exit source {sid} unexpectedly has actual or regenerated R52 edges")
        else:
            need(set(actual) == set(expected),
                 f"old R52 full edge identities differ from regenerated production outputs for {sid}")
            need(len(actual) == expected_old_counts[sid],
                 f"old R52 edge count differs from regenerated production outputs for {sid}")
            need(actual_old_indices[sid] == set(range(expected_old_counts[sid])),
                 f"old R52 edge indices are not a complete production enumeration for {sid}")
            need(set(actual.values()) == {expected_old_per_exit[sid]},
                 f"old R52 per-exit weights are not uniform production weights for {sid}")
            need(old_by_source[sid] == Q(source_rows[sid]["source_loss"]),
                 f"old R52 regenerated source row {sid} does not conserve its loss")
    need(old_mass == Q(fixed["mass_reconciliation"]["actual_recovery_mass"]),
         "old recovery mass differs from fixed-point receipt")
    mark_stage("old_5040_source_output_replay")

    need(len(zero_ids) == 720 and not (zero_ids & set(old_by_source)),
         "a zero-exit row already has old recovery flow")
    all_sources = set(source_rows)
    need(all_sources == set(old_by_source) | zero_ids,
         "source rows are not partitioned into already-restored and zero-exit cohorts")
    for sid in all_sources - zero_ids:
        need(old_by_source[sid] == Q(source_rows[sid]["source_loss"]),
             f"already-restored source {sid} does not have exactly one old recovery allocation")
    for sid in zero_ids:
        need(old_by_source[sid] == 0, "zero-exit source has an old recovery allocation")

    new_edges = []
    source_candidate_keys = {}
    production_lookup = {}
    source_pool_keys = {}
    source_output_keys = {}
    source_final_row_mass = {}
    pool_withdrawal = defaultdict(Q)
    candidate_increment = defaultdict(Q)
    candidate_base_load = {}

    for zero in zero_rows:
        sid = zero["source_id"]
        row = source_rows[sid]
        source = row["source_key"]
        q = tuple(map(core.freeze, source["Q"]))
        matching = tuple(tuple(map(core.freeze, p)) for p in source["matching"])
        retained_even = tuple(tuple(map(core.freeze, c)) for c in source["retained_even"])
        need(len(q) == 13 and row["D_I"] == 86, f"source {sid}: wrong long-row degree")
        need(Q(row["f_s"]) == Q(1, 86), f"source {sid}: f_st changed")
        need(Q(row["beta"]) / Q(row["W"]) == Q(1, 86),
             f"source {sid}: beta/W differs from f_st")
        need(Q(row["K"]) >= 1 and Q(row["W"]) >= 1,
             f"source {sid}: original R21 qualification failed")
        need(all(core.F(q[i], q[(i + 1) % len(q)]) for i in range(len(q))),
             f"source {sid}: source Q has a non-F directed edge")
        need(all(core.F(a, b) for a, b in matching),
             f"source {sid}: source matching has a non-F edge")
        need(all(all(core.F(c[j], c[(j + 1) % len(c)]) for j in range(len(c)))
                 for c in retained_even),
             f"source {sid}: retained even cycle has a non-F edge")
        need(Q(row["source_loss"]) == Q(2, 43) and row["P_s_count"] == 4,
             f"source {sid}: withdrawal loss changed")
        need(zero["actual_recovery_edges"] == 0,
             f"source {sid}: stored old recovery edge count is nonzero")

        # Rebuild all 86 F-legal directed I outputs, not just the four repair outputs.
        outputs = []
        for i in range(len(q)):
            rooted_q = q[i:] + q[:i]
            for pair in matching:
                for target, endpoint_order, direction, directed in core.forward_outputs(
                        rooted_q, matching, core.SATELLITES, retained_even, pair):
                    outputs.append({
                        "key": target, "rooted_Q": rooted_q, "borrowed_pair": pair,
                        "endpoint_order": endpoint_order, "direction": direction,
                        "directed_even": directed,
                    })
        need(len(outputs) == 86, f"source {sid}: expected 86 actual I outputs")
        need(Q(len(outputs)) * Q(row["f_s"]) == 1,
             f"source {sid}: original normalized I row does not sum to one")
        output_keys = [x["key"] for x in outputs]
        need(len(set(output_keys)) == 86, f"source {sid}: duplicate full directed I output")
        source_output_keys[sid] = set(output_keys)
        for x in outputs:
            lookup_key = (sid, x["rooted_Q"][0], core.pair_key(x["borrowed_pair"]),
                          x["endpoint_order"], x["direction"])
            need(lookup_key not in production_lookup,
                 f"source {sid}: duplicate regenerated production output identity")
            production_lookup[lookup_key] = (x["key"], x["directed_even"])

        # Verify the four already-withdrawn R25 pool keys from the actual selector.
        actual_pool_hits, selected_roots = core.positive_pool_outputs(
            q, matching, core.SATELLITES, retained_even, signatures)
        recorded_pool_keys = {pool_keys[i] for i in row["P_s_pool_ids"]}
        need(len(recorded_pool_keys) == 4 and set(actual_pool_hits) == recorded_pool_keys,
             f"source {sid}: R25 P_s does not equal the recomputed positive-root outputs")
        need(len(selected_roots) == 1 and selected_roots[0]["root"] == 10
             and selected_roots[0]["support"] == "T"
             and Q(selected_roots[0]["per_direction_weight"]) == Q(1, 2),
             f"source {sid}: selected T10 R25 signature changed")
        selected_pair = core.pair_key(selected_roots[0]["borrowed_pair"])
        need(recorded_pool_keys.issubset(set(output_keys)),
             f"source {sid}: a withdrawn P_s key is not an actual F-legal I output")

        # The candidate targets are actual root-2 outputs of the same full directed source row.
        repair_hits = [x for x in outputs if x["key"] in candidates]
        repair_keys = {x["key"] for x in repair_hits}
        need(len(repair_hits) == 4 and len(repair_keys) == 4,
             f"source {sid}: root-2 repair does not have four distinct candidate outputs")
        need(all(x["rooted_Q"][0] == 2 for x in repair_hits),
             f"source {sid}: candidate output was not produced at root 2")
        need(all(core.pair_key(x["borrowed_pair"]) == selected_pair for x in repair_hits),
             f"source {sid}: root-2 repair does not use the selected T10 domino")
        need(not (repair_keys & recorded_pool_keys),
             f"source {sid}: repair outputs overlap the already-withdrawn R25 pool keys")
        need({(x["endpoint_order"], x["direction"]) for x in repair_hits} ==
             {(0, 0), (0, 1), (1, 0), (1, 1)},
             f"source {sid}: root-2 repair does not contain both endpoint orders and both directions")
        source_candidate_keys[sid] = repair_keys
        source_pool_keys[sid] = recorded_pool_keys

        # Check each complete directed output's F edges and the complete target key.
        for x in repair_hits:
            target_json = core.key_json(x["key"])
            directed = x["directed_even"]
            need(all(core.F(directed[j], directed[(j + 1) % len(directed)])
                     for j in range(len(directed))),
                 f"source {sid}: candidate even cycle contains a non-F edge")
            need(all(all(core.F(c[j], c[(j + 1) % len(c)]) for j in range(len(c)))
                     for c in core.SATELLITES),
                 f"source {sid}: retained satellite cycle contains a non-F edge")
            need(all(core.F(a, b) for a, b in matching
                     if core.pair_key((a, b)) != core.pair_key(x["borrowed_pair"])),
                 f"source {sid}: residual matching contains a non-F edge")
            need(target_json["root"] == 2, f"source {sid}: full target root is not 2")
            need(core.physical_key(target_json) == x["key"],
                 f"source {sid}: serialized full directed target key changed")

            # The old candidate edge of this same row already contributes 1/86 to H.
            # The new repair adds exactly one further 1/86 to that same legal directed key.
            new_edges.append({
                "source_id": sid,
                "source_key": source,
                "target_key": target_json,
                "operation": {
                    "kind": "root2-long-I-repair",
                    "root": 2,
                    "rooted_Q": [list(v) if isinstance(v, tuple) else v for v in x["rooted_Q"]],
                    "borrowed_pair": [list(v) if isinstance(v, tuple) else v
                                      for v in x["borrowed_pair"]],
                    "endpoint_order": x["endpoint_order"],
                    "directed_output_direction": x["direction"],
                    "directed_even": [list(v) if isinstance(v, tuple) else v
                                      for v in directed],
                },
                "baseline_edge_weight": "1/86",
                "repair_increment": "1/86",
                "final_same_source_edge_weight": "1/43",
                "source_loss": "2/43",
            })
            candidate_increment[x["key"]] += Q(1, 86)

        # The four P_s edges were already removed by the R25 pool withdrawal (rho=1).
        # Do not subtract them a second time. Their loss is exactly the row deficit.
        source_loss_from_pools = Q(0)
        for pkey in recorded_pool_keys:
            pool = pool_rows[pkey]
            need(Q(pool["rho_t"]) == 1 and Q(pool["h_t"]) == 1
                 and Q(pool["post_withdrawal_load"]) == 1,
                 f"source {sid}: P_s pool is not already closed by its R25 replacement")
            need(Q(pool["H_t"]) + Q(pool["S0"]) + Q(pool["SK"]) + Q(pool["SW"]) == 1,
                 f"source {sid}: P_s pool original column ledger does not sum to one")
            source_loss_from_pools += Q(pool["rho_t"]) * Q(row["f_s"])
            pool_withdrawal[pkey] += Q(1, 86)
        need(source_loss_from_pools == Q(row["source_loss"]) == Q(2, 43),
             f"source {sid}: pool withdrawal does not equal its row deficit")

        need(len(outputs) - len(recorded_pool_keys) == 82,
             f"source {sid}: post-pool row has wrong number of surviving old edges")
        final_mass = Q(82, 86) + Q(4, 86)
        need(final_mass == 1, f"source {sid}: row is not restored to one")
        source_final_row_mass[sid] = final_mass
    mark_stage("720_root2_source_rebuild_and_edge_generation")

    need(len(new_edges) == 2880, "new root-2 repair edge count changed")
    need(len(source_candidate_keys) == 720, "not all zero-exit rows were repaired")
    need(len(candidate_increment) == 1440, "repair did not cover all 1,440 candidate keys")
    need(all(v == Q(1, 43) for v in candidate_increment.values()),
         "candidate repair increment is not exactly 1/43 per key")

    # Every candidate target is reached by exactly the two source IDs in its manifest.
    candidate_sources_by_key = defaultdict(set)
    for sid, keys in source_candidate_keys.items():
        for key in keys:
            candidate_sources_by_key[key].add(sid)
    need(len(candidate_sources_by_key) == 1440,
         "reverse candidate-source incidence does not cover all target keys")
    for key, target_row in candidates.items():
        hits = candidate_sources_by_key[key]
        need(hits == set(target_row["source_ids"]) and len(hits) == 2,
             "candidate key source incidence differs from the complete manifest")
        need(old_by_target[key] == 0,
             "candidate key already has an old R52 recovery edge")
        need(key not in old_receiver_key_set,
             "candidate key collides with an old recovery target")
        slots = core.inverse_slots(target_row["receiver_key"])
        qualified = [x for x in slots if x["K_W_qualified"]]
        H_calc = sum((x["beta"] / x["W"] for x in qualified), Q(0))
        S0_calc = sum((x["beta"] for x in slots if not x["endpoint_legal"]), Q(0))
        SK_calc = sum((x["beta"] for x in slots
                       if x["endpoint_legal"] and not x["K_W_qualified"]), Q(0))
        SW_calc = sum((x["beta"] * (1 - 1 / x["W"])
                       for x in qualified), Q(0))
        short_slots = [x for x in qualified if len(x["Q"]) == 3]
        long_slots = [x for x in qualified if len(x["Q"]) == 13]
        H_short = sum((x["f_s"] for x in short_slots), Q(0))
        H_long = sum((x["f_s"] for x in long_slots), Q(0))
        need((len(slots), len(qualified), len(short_slots), len(long_slots)) ==
             (36, 10, 8, 2), "candidate inverse-slot profile changed")
        need((H_calc, S0_calc, SK_calc, SW_calc) ==
             (Q(91, 215), Q(12, 47), Q(15, 94), Q(3271, 20210)),
             "recomputed candidate H/S0/SK/SW ledger changed")
        need((H_calc, S0_calc, SK_calc, SW_calc) ==
             (Q(target_row["H"]), Q(target_row["S0"]),
              Q(target_row["SK"]), Q(target_row["SW"])),
             "stored candidate ledger differs from recomputed inverse slots")
        long_slot_keys = set()
        for slot in long_slots:
            q_long = tuple(map(core.freeze, slot["Q"]))
            need(10 in q_long, "long inverse source does not contain the selected R25 root 10")
            q10_index = q_long.index(10)
            q10 = q_long[q10_index:] + q_long[:q10_index]
            long_slot_keys.add(core.source_key(q10, slot["matching"], slot["retained_even"]))
        manifest_long_keys = {
            core.source_key(
                tuple(map(core.freeze, source_rows[sid]["source_key"]["Q"])),
                tuple(tuple(map(core.freeze, p)) for p in source_rows[sid]["source_key"]["matching"]),
                tuple(tuple(map(core.freeze, c)) for c in source_rows[sid]["source_key"]["retained_even"])
            )
            for sid in target_row["source_ids"]
        }
        need(long_slot_keys == manifest_long_keys,
             "the two frozen-long H contributions are not exactly the manifest source rows")
        need(H_short == Q(2, 5) and H_long == Q(1, 43)
             and H_short + H_long == H_calc,
             "candidate original H does not include short and long rows exactly once")
        # H_long remains in the original baseline. It is not removed or re-added.
        baseline = Q(target_row["H"]) + Q(target_row["S0"]) + Q(target_row["SK"])
        candidate_base_load[key] = baseline
        final = baseline + candidate_increment[key]
        need(final == Q(17409, 20210) and final <= 1,
             "candidate final load after root-2 repair exceeds capacity")
        need(Q(1) - final == Q(2801, 20210),
             "candidate post-repair residual is not 2801/20210")
    mark_stage("1440_candidate_inverse_ledgers")

    # The same verifier validates the positive ledger and all four negative controls.
    joint_verification = verify_joint_repair(
        new_edges, old_edges, fixed, source_rows, zero_ids, candidates,
        source_candidate_keys, old_by_source, old_by_target, candidate_base_load,
        production_lookup)
    negative_controls = run_same_entry_negative_controls(
        new_edges, old_edges, fixed, source_rows, zero_ids, candidates,
        source_candidate_keys, old_by_source, old_by_target, candidate_base_load,
        production_lookup)
    mark_stage("joint_verifier_and_four_negative_controls")

    # Existing R52 recovery table is preserved verbatim; it is not counted again.
    old_mass = sum((Q(x["per_exit_restore"]) for x in old_edges), Q(0))
    new_mass = sum((Q(x["repair_increment"]) for x in new_edges), Q(0))
    total_loss = sum((Q(x["source_loss"]) for x in fixed["source_rows"]), Q(0))
    need(old_mass == Q(fixed["mass_reconciliation"]["actual_recovery_mass"]),
         "old R52 recovery mass receipt mismatch")
    need(new_mass == Q(1440, 43), "new repair mass is not 1440/43")
    need(old_mass + new_mass == total_loss,
         "old R52 restoration plus root-2 repair does not close the full generated source cohort")
    need(total_loss == Q(fixed["mass_reconciliation"]["total_source_loss"]),
         "source loss total differs from fixed-point receipt")
    need(all(old_by_source[sid] == Q(source_rows[sid]["source_loss"])
             for sid in set(source_rows) - zero_ids),
         "an already-restored source row has an incomplete old R52 allocation")
    need(all(old_by_source[sid] == 0 for sid in zero_ids),
         "a zero-exit source was restored twice")

    # Candidate and P_s keys are disjoint from the old R52 receiver table.
    receiver_keys = {core.physical_key(x["receiver_key"]) for x in fixed["receiver_columns"]}
    need(not (set(candidates) & receiver_keys),
         "candidate key unexpectedly occurs in old R52 receiver table")
    all_pool_keys = set(pool_rows)
    need(not (set(pool_withdrawal) & receiver_keys),
         "an already-withdrawn P_s pool key unexpectedly has an old R52 recovery receiver")
    need(len(pool_withdrawal) == 1440,
         "P_s pool withdrawal key count changed")
    need(all(v == Q(2, 86) for v in pool_withdrawal.values()),
         "each already-closed P_s pool key must contain two cohort withdrawals")
    need(all(old_by_target[k] == 0 for k in candidates),
         "old recovery table has a candidate target hit")

    # Source grouping: 360 opposite-direction pairs, same complete candidate set.
    groups = defaultdict(list)
    for sid, keys in source_candidate_keys.items():
        groups[tuple(sorted(repr(k) for k in keys))].append(sid)
    need(len(groups) == 360 and all(len(v) == 2 for v in groups.values()),
         "720 source rows do not form 360 opposite-direction groups")
    for ids in groups.values():
        a, b = (source_rows[sid] for sid in ids)
        qa = tuple(map(core.freeze, a["source_key"]["Q"]))
        qb = tuple(map(core.freeze, b["source_key"]["Q"]))
        reverse_a = (qa[0],) + tuple(reversed(qa[1:]))
        reverse_b = (qb[0],) + tuple(reversed(qb[1:]))
        need(qa[0] == qb[0] and (qa == reverse_b or qb == reverse_a),
             "paired source Qs are not opposite directed orientations")
        need(core.matching_key(a["source_key"]["matching"]) ==
             core.matching_key(b["source_key"]["matching"]),
             "paired source matchings differ")
        need(core.cycle_family(a["source_key"]["retained_even"]) ==
             core.cycle_family(b["source_key"]["retained_even"]),
             "paired source retained even cycles differ")

    # New repair edge identities are unique and disjoint from the old recovery table.
    new_sigs = set()
    for edge in new_edges:
        op = edge["operation"]
        sig = (edge["source_id"], core.physical_key(edge["target_key"]),
               op["root"], repr(op["borrowed_pair"]),
               op["endpoint_order"], op["directed_output_direction"])
        need(sig not in new_sigs, "duplicate new repair edge identity")
        new_sigs.add(sig)
        need(sig not in old_edge_signatures, "new repair edge duplicates an old recovery edge")

    # Final finite cohort row balance: 5,040 old rows already restored + 720 repaired rows.
    need(len(all_sources - zero_ids) == 5040, "already-restored source count changed")
    need(sum((Q(x["source_loss"]) for x in zero_rows), Q(0)) == Q(1440, 43),
         "720-row missing mass does not equal 1440/43")
    combined_restoration = old_mass + new_mass
    need(combined_restoration == Q(1800720, 3311),
         "combined finite-cohort restoration total changed")

    report = {
        "status": "ROOT2_REPAIR_RECONCILED_WITH_ORIGINAL_R21_R25_R52_LEDGER",
        "inputs": {
            "fixed_point_json_sha256": fixed_sha,
            "candidate_json_sha256": structural_sha,
            "production_allocator_blob": PRODUCTION_BLOB,
        },
        "old_r52_table": {
            "unchanged_old_edges": len(old_edges),
            "independently_recomputed_old_receiver_columns": old_columns_recomputed,
            "old_restored_mass": str(old_mass),
            "already_restored_source_rows": 5040,
            "regenerated_old_source_exit_counts": dict(Counter(str(v) for sid, v in expected_old_counts.items() if sid not in zero_ids)),
            "old_source_rows_rebuilt_from_production": len(source_rows),
            "old_edges_to_candidate_keys": 0,
        },
        "repaired_720_source_rows": {
            "rows": 720,
            "D_I_each": 86,
            "original_f_st": "1/86",
            "P_s_pool_edges_withdrawn_before_repair": 4,
            "P_s_pool_edge_weight_each": "1/86",
            "post_pool_source_row_mass": "82/86=41/43",
            "root2_candidate_edges_added": 4,
            "new_edge_weight_each": "1/86",
            "source_final_row_mass": "82/86+4/86=1",
            "source_loss_each": "2/43",
            "source_loss_total": "1440/43",
            "P_s_keys_are_already_rho1_replaced": True,
            "P_s_keys_are_not_withdrawn_a_second_time": True,
        },
        "same_entry_joint_verification": joint_verification,
        "same_entry_negative_controls": negative_controls,
        "performance": {
            "stage_seconds": stage_timings,
            "total_seconds_before_serialization": round(time.perf_counter() - stage_started, 6),
            "source_stats_cache": core.source_stats.cache_info()._asdict(),
            "old_receiver_key_set_precomputed_once": True,
            "candidate_source_incidence_reversed_once": True,
            "production_forward_outputs_regenerated_once_per_source": True,
            "negative_controls_reuse_exact_regenerated_output_map": True
        },
        "root2_repair_edges": {
            "count": len(new_edges),
            "unique_complete_directed_candidate_keys": len(candidates),
            "sources_per_candidate": 2,
            "candidate_increment_each": "1/43",
            "candidate_original_H": "91/215",
            "candidate_H_short": "2/5",
            "candidate_H_long_kept_once": "1/43",
            "candidate_S0": "12/47",
            "candidate_SK": "15/94",
            "candidate_SW": "3271/20210",
            "candidate_final_load": "17409/20210",
            "candidate_remaining_capacity": "2801/20210",
            "old_R52_edges_at_candidate_keys": 0,
            "full_F_edges_direction_matching_key_checked": True,
        },
        "finite_generated_population_reconciliation": {
            "source_rows": 5760,
            "already_restored_by_old_R52": 5040,
            "restored_by_new_root2_repair": 720,
            "total_source_loss": str(total_loss),
            "old_R52_restoration": str(old_mass),
            "new_root2_restoration": str(new_mass),
            "combined_restoration": str(combined_restoration),
            "all_5760_source_rows_restored_exactly_once": True,
            "scope": "the pinned 5,760-row reachable fixed-point population only; not the historical 11,520 external rows or arbitrary-n theorem",
        },
        "new_edges": new_edges,
        "not_proved": [
            "No coverage theorem for source families outside the pinned 5,760-row reachable fixed-point population.",
            "No bound for unknown non-I external operations outside this explicit root-2 I repair.",
            "No historical global 1440/43 theorem beyond the exact 720-row cohort.",
            "No arbitrary-n Narayanan inequality.",
            "No Lean formalization or Lean execution.",
        ],
    }
    Path(report_path).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    Path(edge_path).write_text("".join(
        json.dumps(x, sort_keys=True, separators=(",", ":")) + "\n" for x in new_edges
    ))
    mark_stage("report_and_2880_edge_serialization")
    print(json.dumps({k: v for k, v in report.items() if k != "new_edges"},
                     indent=2, sort_keys=True))

if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit("usage: audit_root2_repair_ledger.py fixed.json structural.json report.json repair_edges.jsonl")
    try:
        main(*sys.argv[1:])
    except Exception as exc:
        print("R62_ROOT2_LEDGER_REPAIR_REJECT: " + str(exc), file=sys.stderr)
        raise SystemExit(1)
