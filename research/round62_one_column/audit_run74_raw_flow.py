#!/usr/bin/env python3
"""Deterministically audit the original Run-74 flow artifact, including source-row budgets."""
import copy
import hashlib
import json
import sys
import zipfile
from fractions import Fraction as Q
from pathlib import Path

FLOW_SHA256 = "cb7021913dd6c9eead717ba6067aac0102d52aac099e135cfdf8062d946ad917"
EXPECTED_SUMMARY_SHA256 = "4d92d419a1b1f17754c03359c110e899ce36a0d3af6d3784cb476e7654ffd160"
FLOW_MEMBER = "tmp/narayanan-r62/m4c4_high_group_flow.json"


def load_flow(path):
    p = Path(path)
    if p.is_file() and zipfile.is_zipfile(p):
        with zipfile.ZipFile(p) as zf:
            raw = zf.read(FLOW_MEMBER)
    elif p.is_dir():
        matches = list(p.rglob("m4c4_high_group_flow.json"))
        if len(matches) != 1:
            raise AssertionError(f"expected one Run-74 flow JSON, found {len(matches)}")
        raw = matches[0].read_bytes()
    else:
        raw = p.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == FLOW_SHA256, {"flow_sha256": digest}
    return json.loads(raw)


def audit(data):
    counts = data["counts"]
    assert counts["high_groups"] == 4
    assert counts["possible_and_valid_arrangements"] == 5280
    assert counts["pool_target_records"] == 31400
    pools = data["pool_targets"]
    arrangements = data["arrangement_summaries"]
    assert len(pools) == 31400 and len(arrangements) == 5280

    for pool in pools:
        H, h, rho = Q(pool["H_t"]), Q(pool["h_t"]), Q(pool["rho_t"])
        assert H > 0 and 0 <= rho <= 1
        expected_rho = max(Q(0), H + h - 1) / H
        assert rho == expected_rho
        computed_post = (1 - rho) * H + h
        recorded_post = Q(pool["post_withdrawal_load"])
        assert recorded_post == computed_post
        assert computed_post <= 1
        assert pool["overloaded"] is (computed_post > 1)

    for row in arrangements:
        f_s, sum_rho, ell = Q(row["f_s"]), Q(row["sum_rho_t"]), Q(row["ell_s"])
        assert f_s > 0 and sum_rho >= 0
        assert ell == f_s * sum_rho
        assert Q(row["K"]) >= 1 and Q(row["W"]) >= 1
        assert row["ordinary_root_exits_forward"] > 0
        assert row["ordinary_root_exits_reverse"] > 0
        assert row["overloaded_receiver_columns"] == 0
        assert Q(row["maximum_final_receiver_load"]) <= 1

    empty = [row for row in arrangements if row["pool_targets"] == 0]
    assert len(empty) == 80
    by_group = {str(i): sum(row["group_index"] == i for row in empty) for i in range(4)}
    assert by_group == {"0": 40, "1": 0, "2": 0, "3": 40}
    assert all(Q(row["sum_rho_t"]) == 0 and Q(row["ell_s"]) == 0 for row in empty)
    assert all(row["ordinary_root_exits_forward"] > 0 and
               row["ordinary_root_exits_reverse"] > 0 for row in empty)

    max_pool_rho = max(Q(pool["rho_t"]) for pool in pools)
    max_pool_post = max(Q(pool["post_withdrawal_load"]) for pool in pools)
    max_pool_h = max(Q(pool["h_t"]) for pool in pools)
    max_receiver = max(Q(row["maximum_final_receiver_load"]) for row in arrangements)
    max_empty = max(Q(row["maximum_final_receiver_load"]) for row in empty)
    return {
        "source_run_id": 47708902141,
        "source_artifact_id": 16012973172,
        "source_flow_sha256": FLOW_SHA256,
        "high_groups": 4,
        "arrangements": len(arrangements),
        "pool_records": len(pools),
        "pool_rho_and_post_load_identities_checked": len(pools),
        "arrangement_row_withdrawal_identities_checked": len(arrangements),
        "pool_overloaded_count": sum(Q(pool["post_withdrawal_load"]) > 1 for pool in pools),
        "maximum_pool_rho": str(max_pool_rho),
        "maximum_pool_post_withdrawal_load": str(max_pool_post),
        "maximum_pool_demand_h": str(max_pool_h),
        "maximum_arrangement_receiver_load": str(max_receiver),
        "arrangement_overloaded_columns": sum(row["overloaded_receiver_columns"] for row in arrangements),
        "cross_support_target_collisions": counts["cross_support_target_collisions"],
        "empty_pool_arrangements": len(empty),
        "empty_pool_by_group": by_group,
        "empty_pool_all_have_zero_withdrawal_and_bidirectional_exits": True,
        "maximum_empty_pool_receiver_load": str(max_empty),
        "minimum_empty_pool_receiver_slack": str(1 - max_empty),
    }


def main():
    data = load_flow(sys.argv[1])
    result = audit(data)
    encoded = (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()
    digest = hashlib.sha256(encoded).hexdigest()
    assert digest == EXPECTED_SUMMARY_SHA256, {"summary_sha256": digest}

    # Corrupt original records in copies of the parsed artifact. The same
    # end-to-end audit must reject both pool inconsistency and receiver overload.
    bad_pool = copy.deepcopy(data)
    bad_pool["pool_targets"][0]["post_withdrawal_load"] = "5/4"
    try:
        audit(bad_pool)
    except AssertionError:
        pass
    else:
        raise AssertionError("raw-pool-load negative control was accepted")

    bad_receiver = copy.deepcopy(data)
    bad_receiver["arrangement_summaries"][0]["maximum_final_receiver_load"] = "5/4"
    try:
        audit(bad_receiver)
    except AssertionError:
        pass
    else:
        raise AssertionError("raw-receiver-overload negative control was accepted")

    print(encoded.decode(), end="")
    print("PASS: Run-74 raw artifact SHA, 31,400 pool identities, 5,280 source-row identities, 80 empty rows, and both full-pipeline negative controls", file=sys.stderr)


if __name__ == "__main__":
    main()
