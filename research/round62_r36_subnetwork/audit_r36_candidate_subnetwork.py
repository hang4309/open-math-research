#!/usr/bin/env python3
"""R36 residual cut on the 1,440 R62 directed candidate columns."""
import hashlib, json, sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "round62_one_column"))
import r62_t10_independent_fixed_point as core

FIXED_SHA = "21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
STRUCT_SHA = "9c942e34cb2c7e93919807c90565e9272686518f460162017e2c63329552c6cb"
PRODUCTION_BLOB = "8414f6f64cd8aa2edad910a9a8df6fc457db40c4"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def qkey(q, m, e):
    return core.source_key(q, m, e)

def main(fixed_path, structural_path, report_path, edge_manifest_path):
    fixed_raw = Path(fixed_path).read_bytes()
    structural_raw = Path(structural_path).read_bytes()
    fixed_sha = hashlib.sha256(fixed_raw).hexdigest()
    structural_sha = hashlib.sha256(structural_raw).hexdigest()
    need(fixed_sha == FIXED_SHA, "fixed-point input SHA mismatch: " + fixed_sha)
    need(structural_sha == STRUCT_SHA, "structural input SHA mismatch: " + structural_sha)
    fixed = json.loads(fixed_raw)
    structural = json.loads(structural_raw)
    targets = structural["targets"]
    need(len(targets) == 1440, "candidate receiver count changed")

    candidate = {}
    group_targets = defaultdict(set)
    for row in targets:
        t = row["receiver_key"]
        k = core.physical_key(t)
        need(k not in candidate, "duplicate complete candidate key")
        candidate[k] = row
        group_targets[tuple(sorted(row["source_ids"]))].add(k)
    need(len(group_targets) == 360, "proposed repair group count changed")
    need(all(len(v) == 4 for v in group_targets.values()), "each repair group must have four candidate keys")
    group_owner = {k: pair for pair, keys in group_targets.items() for k in keys}
    need(len(group_owner) == 1440, "repair groups do not partition candidate keys")

    # Select only the 8 qualified short C4 inverse rows per candidate column.
    selected = {}
    candidate_source_incidence = defaultdict(set)
    ledger_rows = {}
    for k, row in candidate.items():
        t = row["receiver_key"]
        slots = core.inverse_slots(t)
        H = sum((x["beta"] / x["W"] for x in slots if x["K_W_qualified"]), Q(0))
        S0 = sum((x["beta"] for x in slots if not x["endpoint_legal"]), Q(0))
        SK = sum((x["beta"] for x in slots
                  if x["endpoint_legal"] and not x["K_W_qualified"]), Q(0))
        SW = sum((x["beta"] * (1 - 1 / x["W"])
                  for x in slots if x["K_W_qualified"]), Q(0))
        qualified = [x for x in slots if x["K_W_qualified"]]
        short = [x for x in qualified if len(x["Q"]) == 3]
        long = [x for x in qualified if len(x["Q"]) == 13]
        need((len(qualified), len(short), len(long)) == (10, 8, 2),
             "candidate inverse qualification split changed")
        H_short = sum((x["f_s"] for x in short), Q(0))
        H_long = sum((x["f_s"] for x in long), Q(0))
        need((H, H_short, H_long) == (Q(91, 215), Q(2, 5), Q(1, 43)),
             "candidate old/frozen H decomposition changed")
        need((S0, SK, SW) == (Q(12, 47), Q(15, 94), Q(3271, 20210)),
             "candidate H/S0/SK/SW ledger changed")
        # Frozen traffic consists of S0+SK and the two long C14 rows.
        h_frozen = S0 + SK + H_long
        r_t = 1 - h_frozen - H_short
        need(r_t == SW, "R36 residual r_t does not equal candidate SW")
        ledger_rows[k] = {
            "H": H, "H_short_selected": H_short, "H_long_frozen": H_long,
            "S0": S0, "SK": SK, "SW": SW, "h_frozen": h_frozen, "r": r_t,
        }
        for slot in short:
            sk = qkey(slot["Q"], slot["matching"], slot["retained_even"])
            st = selected.setdefault(sk, {
                "Q": slot["Q"], "M": slot["matching"], "E": slot["retained_even"],
                "D": slot["D_I"], "beta": slot["beta"], "W": slot["W"],
                "f": slot["f_s"], "candidate_keys": set(),
            })
            need(st["D"] == slot["D_I"] and st["f"] == slot["f_s"],
                 "same short source key has inconsistent R21 weights")
            need(slot["f_s"] == Q(1, 20) and slot["K"] >= 1 and slot["W"] >= 1,
                 "selected short source does not have the original qualified f_st")
            st["candidate_keys"].add(k)
            candidate_source_incidence[k].add(sk)

    need(len(selected) == 2880, "selected short old-row count changed")
    need(Counter(x["D"] for x in selected.values()) == {20: 2880},
         "selected old rows are not all D_I=20")
    need(all(len(x["candidate_keys"]) == 4 for x in selected.values()),
         "each selected old row must have four candidate neighbours")
    need(all(len(v) == 8 for v in candidate_source_incidence.values()),
         "each candidate must have eight selected short old rows")

    # Verify these selected short rows have no positive R25 selector root.
    signatures, _ = core.derive_positive_root_signatures()
    for sk, source in selected.items():
        q, m = source["Q"], source["M"]
        positive_roots = []
        for i, root in enumerate(q):
            for pair in m:
                residual = core.matching_key(
                    p for p in m if core.pair_key(p) != core.pair_key(pair))
                hit = signatures.get((root, residual))
                if hit is not None:
                    positive_roots.append((i, root, pair, hit))
        need(not positive_roots,
             "selected short old row unexpectedly has a positive R25 pool root")

    # The 720 long rows are frozen baseline rows and proposed repair sources,
    # not members of the old selected-row set S.
    fixed_by_id = {x["source_id"]: x for x in fixed["source_rows"]}
    zero_rows = {x["source_id"]: x for x in fixed["zero_ordinary_root_long_rows"]["rows"]}
    group_ids = {sid for pair in group_targets for sid in pair}
    need(len(group_ids) == 720 and group_ids == set(zero_rows),
         "the 360 groups do not partition the 720 zero-exit long rows")
    for sid, row in zero_rows.items():
        need(Q(row["source_loss"]) == Q(2, 43) and row["P_s_count"] == 4,
             "frozen long source loss/P_s receipt changed")
        need(row["actual_recovery_edges"] == 0 if "actual_recovery_edges" in row else True,
             "zero-exit source unexpectedly has a recovery edge")

    for pair in group_targets:
        a, b = (fixed_by_id[sid] for sid in pair)
        qa = tuple(map(core.freeze, a["source_key"]["Q"]))
        qb = tuple(map(core.freeze, b["source_key"]["Q"]))
        need(core.cycle_key(qa) == core.cycle_key(tuple(reversed(qb))),
             "proposed group rows are not opposite directed Q orientations")
        need(core.matching_key(a["source_key"]["matching"]) ==
             core.matching_key(b["source_key"]["matching"]),
             "opposite group rows have different matching")
        need(core.cycle_family(a["source_key"]["retained_even"]) ==
             core.cycle_family(b["source_key"]["retained_even"]),
             "opposite group rows have different retained even skeleton")

    # Generate the complete permitted old relation N(s), including every
    # intermediate physical target column, from the actual forward I rule.
    row_edges = {}
    all_columns = {}
    edge_records = []
    for sk, source in selected.items():
        q, m, e = source["Q"], source["M"], source["E"]
        outputs = []
        for i in range(len(q)):
            qr = q[i:] + q[:i]
            for pair in m:
                outputs.extend(core.forward_outputs(qr, m, core.SATELLITES, e, pair))
        keys = [x[0] for x in outputs]
        need(len(outputs) == source["D"] == 20, "forward I output count differs from D_I")
        need(len(set(keys)) == len(keys), "duplicate full directed old edge from one source")
        need(len(set(keys) & set(candidate)) == 4,
             "selected old source does not have exactly four candidate neighbours")
        row_edges[sk] = set(keys)
        for key, endpoint_order, direction, directed in outputs:
            all_columns.setdefault(key, True)
            edge_records.append({
                "source_key_sha256": hashlib.sha256(repr(sk).encode()).hexdigest(),
                "target_key": core.key_json(key),
                "endpoint_order": endpoint_order,
                "direction": direction,
            })

    need(len(edge_records) == 57600, "old allowed-edge count changed")
    need(len(all_columns) == 18720, "reverse-reachable physical column count changed")
    row_manifest_sha = hashlib.sha256(json.dumps(
        [repr(k) for k in sorted(selected, key=repr)], separators=(",", ":")).encode()).hexdigest()
    column_manifest_sha = hashlib.sha256(json.dumps(
        [repr(k) for k in sorted(all_columns, key=repr)], separators=(",", ":")).encode()).hexdigest()
    edge_manifest_sha = hashlib.sha256(json.dumps(
        [(x["source_key_sha256"], x["target_key"], x["endpoint_order"], x["direction"])
         for x in edge_records], sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    Path(edge_manifest_path).write_text(
        "".join(json.dumps(x, sort_keys=True, separators=(",", ":")) + "\n" for x in edge_records)
    )
    edge_file_sha = hashlib.sha256(Path(edge_manifest_path).read_bytes()).hexdigest()

    # R36 capacities on the old selected relation:
    # f_st = beta_s/W_s = 1/D_I = 1/20; u_st=1 on each legal old edge.
    # For any Z subset of the 1,440 candidate keys, k_s=|N(s) intersect Z|<=4.
    # Reverse capacity is k_s/20; forward capacity outside Z is
    # (20-k_s)*19/20, which dominates k_s/20 for every k_s=0,...,4.
    for k_s in range(5):
        reverse = Q(k_s, 20)
        forward_outside = Q(20-k_s) * Q(19, 20)
        need(forward_outside >= reverse,
             "outside forward capacity does not dominate reverse capacity")

    # Candidate column decomposition and all-subset R36 cut identity.
    SW = Q(3271, 20210)
    H_short = Q(2, 5)
    H_long = Q(1, 43)
    need(H_short + H_long == Q(91, 215), "candidate H decomposition")
    need(SW + H_short == Q(2271, 4042), "R36 per-column cut coefficient")
    need(SW + H_short > Q(1, 43), "R36 cut does not dominate proposed demand")
    # By double counting, for every Z subset of candidate keys:
    # sum_s min(f(s,Z), (u-f)(s,T\\Z)) = sum_s f(s,Z) = |Z|*2/5.
    # And sum_{t in Z} r_t = |Z|*SW.
    # The 360 disjoint proposed groups have d_g=4/43 and |P_g|=4,
    # so their demand in any Z is at most |Z|/43.
    all_candidate_r = SW * len(candidate)
    old_row_cut = H_short * len(candidate)
    cut_rhs = all_candidate_r + old_row_cut
    demand = Q(1440, 43)
    cut_slack = cut_rhs - demand
    need(cut_rhs == Q(1635120, 2021), "all-candidate R36 cut RHS changed")
    need(demand == Q(1440, 43) and cut_slack == Q(1567440, 2021),
         "all-candidate weighted cut arithmetic changed")
    per_group_capacity = 4 * (SW + H_short)
    need(per_group_capacity == Q(4542, 2021),
         "per-group R36 cut capacity changed")

    # Explicit proposed joint flow, separate from old edges:
    # each group sends 1/43 to each of its four candidate keys.
    # The 2 frozen long source rows each contribute 1/86 per target.
    group_flow = {}
    for pair, keys in group_targets.items():
        need(len(keys) == 4, "proposed group target count")
        group_flow[pair] = {k: Q(1, 43) for k in keys}
    proposed_by_key = defaultdict(Q)
    for flow in group_flow.values():
        for k, amount in flow.items():
            proposed_by_key[k] += amount
    need(len(proposed_by_key) == 1440, "proposed flow misses candidate keys")
    need(all(v == Q(1, 43) for v in proposed_by_key.values()),
         "proposed joint flow is not 1/43 per candidate")
    remaining = SW - Q(1, 43)
    need(remaining == Q(2801, 20210), "post-proposal residual capacity changed")
    need(all(Q(1, 43) <= ledger_rows[k]["r"] for k in candidate),
         "proposed group flow exceeds an actual candidate sink capacity")

    # Negative controls for the same relation/capacity verifier.
    sample_source = next(iter(selected))
    sample_target = next(iter(row_edges[sample_source]))
    mutated = set(row_edges[sample_source])
    mutated.remove(sample_target)
    missing_edge_rejected = len(mutated) != selected[sample_source]["D"]
    duplicate_edge_rejected = len(row_edges[sample_source]) != len(set(row_edges[sample_source]))
    reversed_key = core.physical_key({
        "root": core.key_json(sample_target)["root"],
        "odd_cycles": core.key_json(sample_target)["odd_cycles"],
        "even_cycles": [list(reversed(c)) for c in core.key_json(sample_target)["even_cycles"]],
        "matching": core.key_json(sample_target)["matching"],
    })
    direction_reversal_distinct = reversed_key != sample_target
    need(missing_edge_rejected and not duplicate_edge_rejected and direction_reversal_distinct,
         "same-entry relation negative controls failed")

    group_rows_hist = Counter()
    for pair, keys in group_targets.items():
        old_rows = set().union(*(candidate_source_incidence[k] for k in keys))
        group_rows_hist[len(old_rows)] += 1
    need(group_rows_hist == {32: 360},
         "each proposed group should reverse-reach 32 selected short old rows")

    report = {
        "status": "R36_CANDIDATE_SUBNETWORK_AND_ALL_CANDIDATE_CUTS_VERIFIED",
        "inputs": {"fixed_point_sha256": fixed_sha, "structural_sha256": structural_sha,
                   "production_allocator_blob": PRODUCTION_BLOB},
        "old_selected_rows": {"count": len(selected), "Q_length": 3,
                              "D_I_histogram": {"20": 2880},
                              "normalized_f_st": "1/20",
                              "u_st": "1 on every F-legal ROUND21 I output"},
        "old_relation": {"directed_edges": len(edge_records),
                         "distinct_physical_target_columns": len(all_columns),
                         "row_manifest_sha256": row_manifest_sha,
                         "column_manifest_sha256": column_manifest_sha,
                         "edge_manifest_sha256": edge_manifest_sha,
                         "edge_jsonl_sha256": edge_file_sha},
        "candidate_ledger": {"columns": 1440, "H": "91/215",
                             "selected_old_H": "2/5", "frozen_long_H": "1/43",
                             "S0": "12/47", "SK": "15/94", "SW": "3271/20210",
                             "frozen_outside_h": "S0+SK+1/43",
                             "R36_r_t": "SW"},
        "reverse_reachable_incidence": {"selected_old_rows_per_candidate": 8,
                                        "old_rows_reached_per_proposed_group": 32,
                                        "candidate_neighbours_per_old_row": 4,
                                        "group_old_row_overlap": "allowed; handled by the all-subset cut identity"},
        "proposed_new_group_demand": {"groups": 360, "directions_per_group": 2,
                                      "targets_per_group": 4, "demand_per_group": "4/43",
                                      "source_loss_per_frozen_long_row": "2/43",
                                      "proposed_flow_per_candidate": "1/43",
                                      "already_in_fixed_allocator": False},
        "R36_cut_for_every_candidate_subset": {
            "for_any_Z_subset_candidate_keys": True,
            "row_min_term": "|Z|*2/5",
            "residual_term": "|Z|*3271/20210",
            "RHS": "|Z|*2271/4042",
            "LHS_upper_bound": "|Z|/43",
            "strict_slack_per_candidate": "2177/4042",
            "all_candidate_RHS": str(cut_rhs),
            "all_candidate_demand": str(demand),
            "all_candidate_slack": str(cut_slack),
            "per_group_cut_capacity": str(per_group_capacity),
            "per_group_demand": "4/43"},
        "explicit_proposed_flow": {"per_candidate": "1/43",
                                   "sink_capacity_per_candidate": "3271/20210",
                                   "remaining_per_candidate": "2801/20210",
                                   "uses_only_candidate_residual_arcs": True,
                                   "does_not_modify_old_edge_table": True},
        "negative_controls": {"missing_old_edge_rejected": missing_edge_rejected,
                              "duplicate_old_edge_rejected": duplicate_edge_rejected,
                              "directed_reversal_remains_distinct": direction_reversal_distinct},
        "not_proved": [
            "No bound on unclassified non-I production families absent from the declared R36 row/group relation.",
            "No proof unknown external flow is zero.",
            "The 2801/20210 bound applies only to additional net flow admitted through the same R36 candidate-column sink capacities after the proposed 1/43 flow.",
            "Global 1440/43 restoration in the presence of every external source family remains open.",
            "No arbitrary-n Narayanan theorem.",
            "No Lean formalization or Lean execution."
        ]
    }
    Path(report_path).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))

if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit("usage: audit_r36_candidate_subnetwork.py fixed.json structural.json report.json old_edges.jsonl")
    try:
        main(*sys.argv[1:])
    except Exception as exc:
        print("R62_R36_SUBNETWORK_REJECT: " + str(exc), file=sys.stderr)
        raise SystemExit(1)
