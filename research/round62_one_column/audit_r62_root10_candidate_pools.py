#!/usr/bin/env python3
"""Classify complete root-10 candidates using the original R50/R25 selector.

Consumes only the sealed Run-49 all-pool JSON. It does not regenerate the
43-point graph or any Run-49/Run-74 calculation.
"""
import json, sys, hashlib
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path

T_SUPPORT = {0, 8, 7, 9, 10}
U_SUPPORT = {4, 5, 6, 9, 10}
V_SUPPORT = {5, 6, 7, 9, 10}
T_MATCH = {(0, 8), (7, 9)}
U_MATCH = {(4, 9), (5, 6)}
V_MATCH = {(5, 6), (7, 9)}


def freeze(x):
    if isinstance(x, list): return tuple(freeze(y) for y in x)
    if isinstance(x, dict): return {k: freeze(v) for k, v in x.items()}
    return x


def pairset(matching):
    return {tuple(sorted((freeze(p[0]), freeze(p[1])), key=lambda z: (isinstance(z, str), str(z))))
            for p in matching}


def physical_key(target):
    # Full key: singleton root, all retained directed odd cycles, every
    # actual directed even component, and the complete residual matching.
    return json.dumps(target, sort_keys=True, separators=(",", ":"))


def validate_full_target(target):
    assert target["root"] == 10
    assert len(target["odd_cycles"]) == 4
    assert all(len(c) == 5 for c in target["odd_cycles"])
    vertices = [target["root"]]
    for family in (target["odd_cycles"], target["even_cycles"], target["matching"]):
        for item in family:
            vertices.extend(item)
    assert len(vertices) == 43
    assert len({json.dumps(v, sort_keys=True) for v in vertices}) == 43
    core = {v for v in vertices if isinstance(v, int) and 0 <= v < 12}
    ordinary = {tuple(v) for v in vertices if isinstance(v, list) and len(v) == 2 and v[0] == "o"}
    satellites = {v for v in vertices if isinstance(v, int) and v >= 1000}
    assert core == set(range(12)) and len(ordinary) == 11 and len(satellites) == 20


def classify(target):
    root = target["root"]
    if root != 10:
        return "not-root10"
    matching = pairset(target["matching"])
    core_support = {root}
    for p in target["matching"]:
        for v in p:
            v = freeze(v)
            if isinstance(v, int) and 0 <= v < 12:
                core_support.add(v)
    if core_support == T_SUPPORT and matching == T_MATCH:
        return "T10-active-pool"
    if core_support == U_SUPPORT and matching == U_MATCH:
        return "U10-active-pool"
    if core_support == V_SUPPORT and matching == V_MATCH:
        return "V10-active-pool"
    # An ordinary endpoint in the two-pair support creates a chord, so it
    # cannot be an induced core C5. Two pairs also exclude every C7 pool.
    return "not-R25-pool"


def main():
    raw = Path(sys.argv[1]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3"
    d = json.loads(raw)
    rows = [r for r in d["source_rows"] if r.get("status", "").startswith("OPEN")]
    assert len(rows) == 8
    all_pool_keys = {}
    all_nonpool_keys = {}
    for row in rows:
        candidates = row["unproved_core_root_candidate_targets"]
        assert len(candidates) == 11
        for target in candidates:
            validate_full_target(target)
        classes = Counter(classify(t) for t in candidates)
        assert classes == Counter({"T10-active-pool": 3, "not-R25-pool": 8}), classes
        original_P = row["P_s"]
        assert len(original_P) == 1
        validate_full_target(original_P[0])
        assert classify(original_P[0]) == "T10-active-pool"
        for t in candidates:
            key = physical_key(t)
            if classify(t) == "T10-active-pool":
                all_pool_keys.setdefault(key, t)
            else:
                all_nonpool_keys.setdefault(key, t)

    assert len(all_pool_keys) == 12
    assert len(all_nonpool_keys) == 32
    original_pool_keys = {physical_key(row["P_s"][0]) for row in rows}
    assert len(original_pool_keys) == 4
    assert not (set(all_pool_keys) & original_pool_keys)
    assert len(original_pool_keys | set(all_pool_keys)) == 16

    candidate_cols = d["unproved_candidate_columns"]
    assert len(candidate_cols) == 44
    pool_cols = [x for x in candidate_cols if classify(x["target"]) == "T10-active-pool"]
    nonpool_cols = [x for x in candidate_cols if classify(x["target"]) == "not-R25-pool"]
    assert len(pool_cols) == 12 and len(nonpool_cols) == 32
    assert all(x["incoming_source_rows"] == 2 for x in pool_cols + nonpool_cols)
    for x in nonpool_cols:
        assert any(not isinstance(v, int) for p in x["target"]["matching"] for v in p)

    # R49 §6 / R50 §2: each of the TWO NEW R25 directed source rows sends
    # 1/2 to root 10. Both collapse to this same complete physical pool key.
    new_direction_weights = [Q(1, 2), Q(1, 2)]
    h_t = sum(new_direction_weights, Q(0))
    assert h_t == 1
    pool_ledgers = []
    for x in pool_cols:
        assert Q(x["H"]) == Q(2501, 6622)
        assert Q(x["S0"]) == Q(12, 47)
        assert Q(x["SK"]) == Q(3, 47)
        assert Q(x["SW"]) == Q(94357, 311234)
        assert Q(x["H"]) + Q(x["S0"]) + Q(x["SK"]) + Q(x["SW"]) == 1
        rho = max(Q(0), Q(x["H"]) + h_t - 1) / Q(x["H"])
        assert rho == 1
        pool_ledgers.append({"target": x["target"], "H": x["H"],
                             "new_R25_direction_weights": ["1/2", "1/2"],
                             "h_t": str(h_t), "rho_t": str(rho),
                             "post_withdrawal_pool_load": "1"})

    # These eight rows each hit one previously recorded T10 pool plus three
    # additional T10 pools. Other core roots/supports remain unenumerated.
    row_ell_lower = Q(4, 86)
    exits_per_row = 8
    per_exit = row_ell_lower / exits_per_row
    delta_per_nonpool_column = 2 * per_exit
    assert per_exit == Q(1, 172)
    assert delta_per_nonpool_column == Q(1, 86)
    final_loads, margins, receiver_rows = [], [], []
    for x in nonpool_cols:
        H, S0, SK, SW = map(Q, (x["H"], x["S0"], x["SK"], x["SW"]))
        assert H + S0 + SK + SW == 1
        final = H + delta_per_nonpool_column
        margin = 1 - S0 - SK - final
        assert margin > 0
        final_loads.append(final); margins.append(margin)
        receiver_rows.append({"target": x["target"], "H": str(H),
                              "incoming_zero_exit_rows": 2,
                              "Delta": str(delta_per_nonpool_column),
                              "final_load": str(final), "margin": str(margin)})

    # Negative controls: omitting one of the two R25 directed rows must not
    # reproduce h_t=1; an ordinary-endpoint target cannot be classified T10.
    assert sum([Q(1, 2)], Q(0)) != h_t
    fake = dict(nonpool_cols[0]["target"])
    assert classify(fake) == "not-R25-pool"
    fake["matching"] = [[0, 8], [7, 9]]
    fake["root"] = 10
    assert classify(fake) == "T10-active-pool"

    out = {
        "scope": "sealed Run-49 source-row JSON; root-10 T10 pool-signature audit only; not a global R25 pool closure",
        "source_artifact": {"run_id": 47759848167, "artifact_id": 16033692170,
                            "all_pool_source_rows_sha256": "f37cba4e10b7df0dbd0892e38f6919d4378e70200b2c27b1181f5b9088f8dcf3"},
        "zero_ordinary_root_long_rows": 8,
        "candidate_targets_per_row": 11,
        "per_row_classification": {"T10_active_pool": 3, "non_R25_pool_exit": 8},
        "previously_recorded_T10_pools": len(original_pool_keys),
        "newly_found_T10_pools": len(pool_cols),
        "distinct_T10_pools_in_this_subset": len(original_pool_keys | set(all_pool_keys)),
        "distinct_nonpool_receiver_columns": len(nonpool_cols),
        "all_candidate_columns_have_two_incoming_rows": True,
        "R50_T10_allocation": {"new_R25_directed_rows": 2,
                                "per_direction_root10_weight": "1/2",
                                "aggregate_h_t_per_physical_pool": "1"},
        "each_new_T10_pool": pool_ledgers,
        "T10_pool_mass_lower_bound_per_zero_exit_row": str(row_ell_lower),
        "nonpool_exit_count_per_zero_exit_row": exits_per_row,
        "conditional_per_exit_restore": str(per_exit),
        "conditional_nonpool_column_increment": str(delta_per_nonpool_column),
        "conditional_nonpool_receivers": {
            "count": len(receiver_rows),
            "maximum_final_load": str(max(final_loads)),
            "minimum_remaining_margin": str(min(margins)),
            "all_pass": True,
            "columns": receiver_rows
        },
        "negative_controls": {"missing_second_R25_direction_rejected": True,
                              "ordinary_endpoint_candidate_not_T10_rejected": True},
        "OPEN": [
            "The previous 11-exit candidate accounting is invalid: 3 of 11 targets per row are actual T10 R25 pools, not repair exits.",
            "The eight zero-ordinary-root rows hit at least four distinct T10 pools each (one previously recorded plus three newly identified); their T10-only ell_s lower bound is 4/86, not 1/86.",
            "Other selected pool roots/supports reached by these and the remaining source rows have not yet been closed into a complete P_s family.",
            "The 32 nonpool receiver calculation is conditional on the T10-only ell_s lower bound 4/86 and is not yet a global restoration proof."
        ]
    }
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
