#!/usr/bin/env python3
"""Reconstruct one production-valid R25/R52 source outside the sealed T10 component.

This is a minimal positive-flow witness, not a reconstruction of the historical
11,520-row external set and not a 44,640-column capacity audit.  It imports the
pinned production fixed-point module and uses the immutable fixed-point artifact
only to establish that the constructed source/pools are outside that 5,760-row
component.
"""
from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

# python -I omits the repository root and script directory from sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round62_one_column"))
import r62_t10_independent_fixed_point as prod

FIXED_SHA = "21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
SUMMARY_GIT_BLOB_SHA1 = "77d8ee5779d88edc5947e7089df49c5f3d347db5"
PRODUCTION_MODULE_BLOB = "8414f6f64cd8aa2edad910a9a8df6fc457db40c4"

# Q is disjoint from M and E.  E is a 14-cycle whose consecutive edges are
# all checked against the exact production F predicate.
SOURCE_Q = (10, ("o", 5), ("o", 10))
SOURCE_M = ((0, 8), (7, 9), (("o", 1), ("o", 2)))
RETAINED_EVEN = ((
    ("o", 0), 1, ("o", 3), 2, ("o", 4), 3, ("o", 6),
    4, ("o", 7), 5, ("o", 8), 6, ("o", 9), 11,
),)
REVERSE_Q = (10, ("o", 10), ("o", 5))


class WitnessReject(Exception):
    pass


def need(ok: bool, message: str) -> None:
    if not ok:
        raise WitnessReject("R62_EXT_WITNESS_REJECT: " + message)


def source_key_from_json(row: dict):
    q = tuple(prod.freeze(v) for v in row["Q"])
    m = tuple(tuple(prod.freeze(v) for v in p) for p in row["matching"])
    e = tuple(tuple(prod.freeze(v) for v in c) for c in row["retained_even"])
    return prod.source_key(q, m, e)


def ledger(target: dict) -> dict:
    slots = prod.inverse_slots(target)
    qualified = [s for s in slots if s["K_W_qualified"]]
    H = sum((s["beta"] / s["W"] for s in qualified), Q(0))
    S0 = sum((s["beta"] for s in slots if not s["endpoint_legal"]), Q(0))
    SK = sum((s["beta"] for s in slots
              if s["endpoint_legal"] and not s["K_W_qualified"]), Q(0))
    SW = sum((s["beta"] * (1 - 1 / s["W"]) for s in qualified), Q(0))
    beta_total = sum((s["beta"] for s in slots), Q(0))
    need(len(slots) == 36, "receiver inverse-slot count is not 36")
    need(beta_total == 1, "inverse-slot beta weights do not sum to one")
    need(H + S0 + SK + SW == 1, "H/S0/SK/SW decomposition is not exact")
    return {
        "formal_inverse_slots": len(slots),
        "qualified_inverse_slots": len(qualified),
        "H": H, "S0": S0, "SK": SK, "SW": SW,
    }


def serialize_source(q, m, e):
    return prod.source_json(prod.source_key(q, m, e))


def verify_witness(
    fixed: dict,
    q: tuple,
    m: tuple,
    e: tuple,
    reverse_q: tuple,
    expected_pool_keys: set | None = None,
    expected_borrowed_pair=None,
    expected_receiver_keys: set | None = None,
) -> dict:
    """One positive verifier entrypoint, also used by every mutation control."""
    need(reverse_q == (q[0],) + tuple(reversed(q[1:])),
         "opposite source Q is not the exact direction reversal")

    q_vertices = set(q)
    m_vertices = {v for p in m for v in p}
    e_vertices = {v for c in e for v in c}
    need(len(q_vertices) == len(q), "Q repeats a vertex")
    need(len(m_vertices) == 2 * len(m), "matching repeats an endpoint")
    need(len(e_vertices) == sum(len(c) for c in e), "retained even family repeats a vertex")
    need(q_vertices.isdisjoint(m_vertices) and q_vertices.isdisjoint(e_vertices)
         and m_vertices.isdisjoint(e_vertices), "Q/M/E supports are not pairwise disjoint")
    need(all(prod.F(q[i], q[(i + 1) % len(q)]) for i in range(len(q))),
         "source Q contains a non-F edge")
    need(all(prod.F(c[i], c[(i + 1) % len(c)])
             for c in e for i in range(len(c))),
         "retained even cycle contains a non-F edge")
    need(all(prod.F(p[0], p[1]) for p in m), "source matching contains a non-F edge")

    stats = prod.source_stats(q, m, e)
    need(stats["D_I"] == 28 and stats["K"] == Q(91, 47)
         and stats["W"] == Q(91, 47) and stats["f_s"] == Q(1, 28),
         "source qualification/weight differs from exact production statistics")

    signatures, _ = prod.derive_positive_root_signatures()
    hits, selected = prod.positive_pool_outputs(q, m, prod.SATELLITES, e, signatures)
    reverse_hits, reverse_selected = prod.positive_pool_outputs(
        reverse_q, m, prod.SATELLITES, e, signatures
    )
    need(len(selected) == 1 and len(reverse_selected) == 1,
         "source does not have exactly one positive R25 root operation")
    for record in (selected[0], reverse_selected[0]):
        need(record["root"] == 10 and record["support"] == "T"
             and Q(record["per_direction_weight"]) == Q(1, 2),
             "positive R25 operation is not T@10 with per-direction weight 1/2")

    selected_pair = prod.pair_key(
        tuple(prod.freeze(v) for v in selected[0]["borrowed_pair"])
    )
    if expected_borrowed_pair is not None:
        need(selected_pair == prod.pair_key(expected_borrowed_pair),
             "selected R25 borrowed-pair identity differs from expected witness")

    P_s = set(hits)
    reverse_P_s = set(reverse_hits)
    need(len(P_s) == 4 and len(P_s) == len(hits),
         "source does not generate four distinct full directed P_s keys")
    need(P_s == reverse_P_s,
         "opposite directed source does not generate the same complete P_s keys")
    if expected_pool_keys is not None:
        need(P_s == expected_pool_keys,
             "complete P_s key set differs from supplied manifest")

    fixed_source_keys = {source_key_from_json(r["source_key"])
                         for r in fixed["source_rows"]}
    source_key = prod.source_key(q, m, e)
    need(source_key not in fixed_source_keys,
         "constructed source is already in the sealed 5,760-row source component")
    fixed_pool_keys = {prod.physical_key(r["pool_key"]) for r in fixed["pool_keys"]}
    need(P_s.isdisjoint(fixed_pool_keys),
         "constructed P_s intersects the sealed 1,440-pool component")

    pool_rows = []
    rho_by_key = {}
    for key in sorted(P_s, key=repr):
        target = prod.key_json(key)
        pool_ledger = ledger(target)
        proofs = hits[key] + reverse_hits[key]
        need(len(proofs) == 2, "each P_s key must have one proof from each direction")
        h_t = sum((proof["root_weight"] for proof in proofs), Q(0))
        need(h_t == 1, "derived two-direction R25 weight h_t is not one")
        rho_t = max(Q(0), pool_ledger["H"] + h_t - 1) / pool_ledger["H"]
        need(rho_t == 1, "this positive-loss witness requires rho_t=1")
        rho_by_key[key] = rho_t
        pool_rows.append({
            "pool_key": target,
            "support": "T",
            "root": 10,
            "per_direction_root_weight": "1/2",
            "direction_count": 2,
            "h_t": str(h_t),
            "rho_t": str(rho_t),
            **{k: str(v) if isinstance(v, Q) else v for k, v in pool_ledger.items()},
        })

    loss = stats["f_s"] * sum((rho_by_key[k] for k in P_s), Q(0))
    need(loss == Q(1, 7), "rho-weighted source loss is not 1/7")

    # Exact production R52 short-core branch: two core matching pairs, choose
    # the canonical minimum pair, then regenerate all four directed outputs.
    core_pairs = [
        prod.pair_key(p) for p in m
        if all(isinstance(v, int) and 0 <= v < 12 for v in p)
    ]
    need(len(core_pairs) == 2, "short-core R52 source does not have two core pairs")
    chosen_pair = min(core_pairs, key=lambda p: tuple(map(prod.atom, p)))
    borrowed = next(p for p in m if prod.pair_key(p) == chosen_pair)
    r52_outputs = prod.forward_outputs(q, m, prod.SATELLITES, e, borrowed)
    receiver_keys = {x[0] for x in r52_outputs}
    need(len(r52_outputs) == 4 and len(receiver_keys) == 4,
         "production R52 short-core operation did not generate four distinct keys")
    need(receiver_keys.isdisjoint(P_s),
         "R52 recovery outputs unexpectedly collide with this source's R25 P_s")
    if expected_receiver_keys is not None:
        need(receiver_keys == expected_receiver_keys,
             "complete directed R52 receiver-key set differs from supplied manifest")

    per_exit = loss / len(r52_outputs)
    need(per_exit == Q(1, 28), "per-exit R52 restoration weight is not 1/28")
    fixed_receiver_keys = {
        prod.physical_key(r["receiver_key"]) for r in fixed["receiver_columns"]
    }
    receiver_rows = []
    for key, endpoint_order, direction, directed_even in r52_outputs:
        target = prod.key_json(key)
        receiver_ledger = ledger(target)
        available = 1 - receiver_ledger["S0"] - receiver_ledger["SK"]
        final_load = receiver_ledger["H"] + per_exit
        margin = available - final_load
        need(margin >= 0, "R52 receiver column exceeds its reconstructed capacity")
        receiver_rows.append({
            "receiver_key": target,
            "operation": {
                "kind": "short-core",
                "root": 10,
                "borrowed_pair": [list(v) if isinstance(v, tuple) else v for v in borrowed],
                "endpoint_order": endpoint_order,
                "directed_output_direction": direction,
                "directed_even": [list(v) if isinstance(v, tuple) else v
                                  for v in directed_even],
            },
            "per_exit_restore": str(per_exit),
            "available_after_S0_SK": str(available),
            "final_load": str(final_load),
            "remaining_margin": str(margin),
            **{k: str(v) if isinstance(v, Q) else v for k, v in receiver_ledger.items()},
        })

    return {
        "source_key": serialize_source(q, m, e),
        "source_stats": {k: str(v) if isinstance(v, Q) else v
                         for k, v in stats.items()},
        "selected_R25_operation": {
            "root": 10, "support": "T",
            "borrowed_pair": [list(v) if isinstance(v, tuple) else v
                              for v in m[next(i for i,p in enumerate(m)
                                  if prod.pair_key(p) == selected_pair)]],
            "per_direction_weight": "1/2",
        },
        "P_s_count": len(P_s),
        "P_s_pool_keys": pool_rows,
        "source_loss": str(loss),
        "R52_operation": {
            "kind": "short-core",
            "borrowed_pair": [list(v) if isinstance(v, tuple) else v for v in borrowed],
            "exit_count": len(r52_outputs),
            "per_exit_restore": str(per_exit),
        },
        "R52_receivers": receiver_rows,
        "R52_receiver_keys_in_fixed_21600": len(receiver_keys & fixed_receiver_keys),
        "outside_fixed_5760_source_component": True,
        "outside_fixed_1440_pool_component": True,
        "historical_11520_row_membership": "UNCONFIRMED_NO_ROW_LEVEL_MANIFEST",
    }


def expect_rejection(name: str, call) -> dict:
    try:
        call()
    except WitnessReject as exc:
        return {"name": name, "rejected": True, "diagnostic": str(exc)}
    raise AssertionError("R62_EXT_WITNESS_NEGATIVE_CONTROL_NOT_REJECTED: " + name)


def main(fixed_path: str, report_path: str) -> None:
    fixed_raw = Path(fixed_path).read_bytes()
    fixed_sha = hashlib.sha256(fixed_raw).hexdigest()
    need(fixed_sha == FIXED_SHA, "fixed-point artifact member SHA mismatch")
    fixed = json.loads(fixed_raw)

    summary_path = Path("audit/narayanan01/r62_full_t10/external_receiver_competition_summary.json")
    summary_raw = summary_path.read_bytes()
    summary_blob_sha1 = hashlib.sha1(
        b"blob " + str(len(summary_raw)).encode("ascii") + b"\\0" + summary_raw
    ).hexdigest()
    need(summary_blob_sha1 == SUMMARY_GIT_BLOB_SHA1,
         "historical aggregate summary Git blob SHA-1 mismatch")
    historical_summary = json.loads(summary_raw)

    q, m, e = SOURCE_Q, SOURCE_M, RETAINED_EVEN
    reverse_q = REVERSE_Q
    borrowed = (("o", 1), ("o", 2))
    positive = verify_witness(
        fixed, q, m, e, reverse_q, expected_borrowed_pair=borrowed
    )
    P_s = {
        prod.physical_key(row["pool_key"])
        for row in positive["P_s_pool_keys"]
    }
    R52_keys = {
        prod.physical_key(row["receiver_key"])
        for row in positive["R52_receivers"]
    }

    controls = []
    controls.append(expect_rejection(
        "wrong_reverse_source_direction",
        lambda: verify_witness(fixed, q, m, e, q),
    ))
    controls.append(expect_rejection(
        "wrong_selected_R25_borrowed_pair",
        lambda: verify_witness(
            fixed, q, m, e, reverse_q, expected_borrowed_pair=(0, 8)
        ),
    ))
    controls.append(expect_rejection(
        "missing_P_s_pool_key",
        lambda: verify_witness(
            fixed, q, m, e, reverse_q,
            expected_pool_keys=P_s - {next(iter(P_s))},
        ),
    ))
    reversed_receiver_keys = set(R52_keys)
    first_key = next(iter(R52_keys))
    first_target = next(
        row["receiver_key"] for row in positive["R52_receivers"]
        if prod.physical_key(row["receiver_key"]) == first_key
    )
    mutated_target = json.loads(json.dumps(first_target))
    mutated_target["even_cycles"][1] = list(reversed(mutated_target["even_cycles"][1]))
    reversed_receiver_keys.remove(first_key)
    reversed_receiver_keys.add(prod.physical_key(mutated_target))
    controls.append(expect_rejection(
        "wrong_directed_R52_receiver_orientation",
        lambda: verify_witness(
            fixed, q, m, e, reverse_q,
            expected_receiver_keys=reversed_receiver_keys,
        ),
    ))
    need(all(c["rejected"] for c in controls),
         "one or more same-entry negative controls were not rejected")

    report = {
        "status": "PRODUCTION_VALID_CONSTRUCTED_EXTERNAL_SOURCE_WITNESS",
        "production_module": {
            "path": "research/round62_one_column/r62_t10_independent_fixed_point.py",
            "git_blob_sha": PRODUCTION_MODULE_BLOB,
            "fixed_artifact_run_id": 47847555674,
            "fixed_artifact_id": 16073620534,
            "fixed_member_sha256": fixed_sha,
            "fixed_member_bytes": len(fixed_raw),
        },
        "historical_aggregate": {
            "path": str(summary_path),
            "git_blob_sha1": SUMMARY_GIT_BLOB_SHA1,
            "status": historical_summary["status"],
            "reported_external_pool_affected_source_rows":
                historical_summary["external_pool_affected_sources"],
            "reported_external_pool_affected_inverse_incidences":
                historical_summary["external_pool_affected_inverse_incidences"],
            "row_level_source_manifest_present": False,
        },
        "witness": positive,
        "membership_boundary": {
            "source_key_in_fixed_5760_rows": False,
            "P_s_intersection_with_fixed_1440_pools": 0,
            "R52_outputs_in_fixed_21600_receiver_columns":
                positive["R52_receiver_keys_in_fixed_21600"],
            "historical_11520_source_membership":
                "UNCONFIRMED_NO_ROW_LEVEL_MANIFEST",
            "historical_44640_receiver_membership":
                "UNCONFIRMED_NO_COMPLETE_RECEIVER_KEY_MANIFEST",
        },
        "same_entry_negative_controls": controls,
        "scope": [
            "This is one constructed source satisfying the pinned production R21/R25/R52 operations and exact F relation.",
            "It proves positive pool withdrawal outside the sealed 5,760-source/1,440-pool component.",
            "It is not identified as a member of the historical 11,520-row set.",
            "It does not reconstruct the 44,640 historical receiver keys or establish a global external-flow/capacity bound.",
            "It is not a Lean proof or an arbitrary-n theorem.",
        ],
    }
    report["checks"] = {
        "positive_source_weight": positive["source_stats"]["f_s"] == "1/28",
        "four_positive_R25_pool_keys": positive["P_s_count"] == 4,
        "all_four_pool_rho_one": all(x["rho_t"] == "1" for x in positive["P_s_pool_keys"]),
        "source_loss_positive": positive["source_loss"] == "1/7",
        "four_actual_R52_exits": positive["R52_operation"]["exit_count"] == 4,
        "all_R52_receivers_within_capacity":
            all(Q(x["remaining_margin"]) >= 0 for x in positive["R52_receivers"]),
        "all_same_entry_negative_controls_rejected":
            all(x["rejected"] for x in controls),
    }
    need(all(report["checks"].values()), "final witness report checks failed")
    Path(report_path).write_text(
        json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "status": report["status"],
        "checks": report["checks"],
        "source_stats": positive["source_stats"],
        "P_s_count": positive["P_s_count"],
        "source_loss": positive["source_loss"],
        "R52_exit_count": positive["R52_operation"]["exit_count"],
        "historical_11520_source_membership":
            report["membership_boundary"]["historical_11520_source_membership"],
        "negative_controls": controls,
    }, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: audit_production_valid_external_source.py fixed-point.json report.json")
    main(sys.argv[1], sys.argv[2])
